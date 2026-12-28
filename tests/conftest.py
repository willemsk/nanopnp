"""Fixtures every tier shares: the vendored 2WCD, its prepared and seeded stores, the backends."""

from __future__ import annotations

import logging
import math
import os
import pickle
import shutil
import subprocess
import sys
import warnings
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

import numpy as np
import pytest
import yaml
from filelock import FileLock
from xdist.scheduler import LoadFileScheduling, LoadScheduling, WorkStealingScheduling

from nanopnp import Case, Session
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.pipeline.case import resolve
from nanopnp.validation.charged_tube import (
    CHARGED_TUBE_ATOMS,
    CHARGED_TUBE_RADIUS_A,
    CHARGED_TUBE_SECOND_FRAME_E,
    write_charged_tube,
    write_parallelogram_profile,
)
from nanopnp.validation.ledger import (
    LEDGER_SCHEMA,
    RECORD_COMMAND,
    LedgerFile,
    Measurement,
    compare,
    read_ledger,
    write_ledger,
)
from nanopnp.validation.stability import environment
from tests.ci_selection import Marker, Recorder

if TYPE_CHECKING:
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents
    import ngsolve
    from xdist.remote import Producer
    from xdist.scheduler import Scheduling
    from xdist.workermanage import WorkerController

logger = logging.getLogger(__name__)

STRUCTURES = Path(__file__).parent / "data" / "structures"
DEPOSITED_2WCD = STRUCTURES / "2wcd.pdb.gz"
DODECAMER = "A,B,C,D,E,F,G,H,I,J,K,L"

REQUIRE_GMSH = "NANOPNP_REQUIRE_GMSH"

NIGHTLY = "--nightly"
SLOW = "--slow"
GUI_SHARD = "--gui-shard"
RECORD_CI_TESTS = "--record-ci-tests"
RECORD_ANSWERS = "--record-answers"

# A `nightly`, `slow`, Tier 3 or Tier 4 test is bounded here; every other test by
# pyproject.toml's `timeout`, PER_TEST_TIMEOUT_S = 600, measured on the per-push selection,
# which a Tier 3 solve of ClyA can exceed. Example 05's own walk is bounded at 7,200 s.
LONG_TEST_TIMEOUT_S = 7200
LONG_MARKERS = ("nightly", "slow", "tier3", "tier4")

# From a worker's broken pipe to its closed channel, which takes milliseconds.
WORKER_END_WAIT_S = 30.0


@pytest.fixture(scope="session", autouse=True)
def _isolate_git_config() -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        if "GIT_CONFIG_GLOBAL" not in os.environ:
            patch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        yield


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        NIGHTLY,
        action="store_true",
        help="also run the tests marked nightly: the executed examples and the 2WCD "
        "walks, which CI runs every night (SPECIFICATION.md section 7.6)",
    )
    parser.addoption(
        SLOW,
        action="store_true",
        help="also run the tests marked slow: the measured budgets and benchmarks, which CI "
        "runs every night and before a release; it alone selects a test marked both slow and "
        "nightly (SPECIFICATION.md section 7.6)",
    )
    parser.addoption(
        GUI_SHARD,
        metavar="K/N",
        help="run the K-th of N shards of the browser suite, cut by the tests' times on CI "
        "(tests/gui/gui_shards.py), and leave every other test as it is",
    )
    parser.addoption(
        RECORD_CI_TESTS,
        action="store_true",
        help="time the tests run and write those too slow for the push gate to tests/ci_tests.txt "
        "(tests/ci_selection.py); `just ci-tests` runs it on the right selection",
    )
    parser.addoption(
        RECORD_ANSWERS,
        metavar="FOLDER",
        help="record a folder of the component tests' answers, <suite>/<state>, `writes` for the "
        "arguments of each write, or `all`, before "
        "tests/tier1/gui/test_gui_answers.py compares it; `just web-answers` runs it. "
        "`explainers`, given to tests/tier1/validation/test_explainers.py, records its small study",
    )


def pytest_configure(config: pytest.Config) -> None:
    recording = config.getoption(RECORD_CI_TESTS)
    config.pluginmanager.register(Recorder(config) if recording else Marker())


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    # Whatever `-m` says, a `slow` test runs only under --slow, and a `nightly` one only under
    # --nightly or where its file is named. A test marked both is `slow`'s alone: --slow selects
    # it, with or without --nightly, and --nightly alone does not.
    slow, nightly = config.getoption(SLOW), config.getoption(NIGHTLY)
    named = {
        Path(argument.split("::")[0]).resolve()
        for argument in config.args
        if Path(argument.split("::")[0]).is_file()
    }

    def left_out(item: pytest.Item) -> bool:
        if item.get_closest_marker("slow"):
            return not slow
        return (
            not nightly
            and item.get_closest_marker("nightly") is not None
            and Path(item.path).resolve() not in named
        )

    kept: list[pytest.Item] = []
    deselected: list[pytest.Item] = []
    for item in items:
        (deselected if left_out(item) else kept).append(item)
    if deselected:
        config.hook.pytest_deselected(items=deselected)
        items[:] = kept
    named_slow = sum(
        1
        for item in deselected
        if item.get_closest_marker("slow") and Path(item.path).resolve() in named
    )
    # A warning, not a terminal line: an xdist worker's terminal output never reaches the console.
    if named_slow:
        warnings.warn(
            f"{named_slow} slow test(s) of the named files deselected: pass {SLOW} to run them",
            pytest.PytestWarning,
            stacklevel=1,
        )
    for item in items:
        long = any(item.get_closest_marker(name) for name in LONG_MARKERS)
        if long and not item.get_closest_marker("timeout"):
            item.add_marker(pytest.mark.timeout(LONG_TEST_TIMEOUT_S))


# A worker can end between xdist's look at it and a send to it, and the send's error would stop the
# whole run. What was sent never reached it, so it goes back to the queue's front: left with the
# worker, a test in it could be named as the one that ended it, and not run.
#
# The send can also go through to a worker that is ending, whose pipe is still open: on Windows
# the venv's `python.exe` starts the interpreter as a child, which holds the pipe a moment after
# that `python.exe` ends. So a send says nothing of a start; the worker's own word does. A worker
# that started no test was ended by none, and its tests go back whole. Where xdist replaces no more
# workers they stay in the queue, so a run that ends with tests waiting has failed. So has one that
# ends before every worker has collected, when no test was given out.
class _KnowsWhatStarted:
    def __init__(self, config: pytest.Config, log: Producer) -> None:
        super().__init__(config, log)
        self._started: set[str] = set()
        self._has_run: set[WorkerController] = set()

    def pytest_runtest_logstart(self, nodeid: str) -> None:
        self._started.add(nodeid)

    def pytest_sessionfinish(self, session: pytest.Session) -> None:
        unrun = self.collection is None or self.has_pending
        if unrun and session.exitstatus == pytest.ExitCode.OK:
            session.exitstatus = pytest.ExitCode.TESTS_FAILED

    def mark_test_complete(
        self, node: WorkerController, item_index: int, duration: float = 0
    ) -> None:
        self._has_run.add(node)
        super().mark_test_complete(node, item_index, duration)

    def _started_none(self, node: WorkerController, waiting: set[str]) -> bool:
        return node not in self._has_run and waiting.isdisjoint(self._started)


# Under `--dist loadfile` xdist hands a dead worker's file out again with the test that killed it
# still in it. On Windows a test that meets its bound ends its worker, so it would run once more for
# each restart xdist allows, its whole bound each time, and spend the leg's limit before the summary
# that names it. That test counts as run before the file goes back: `pytest_handlecrashitem` comes
# only once another worker may hold the file.
class _EndedTestRunsOnce(_KnowsWhatStarted, LoadFileScheduling):
    def _assign_work_unit(self, node: WorkerController) -> None:
        file = next(iter(self.workqueue))
        try:
            super()._assign_work_unit(node)
        except OSError:
            if not _has_ended(node):
                raise
            self.workqueue[file] = self.assigned_work[node].pop(file)
            self.workqueue.move_to_end(file, last=False)

    def remove_node(self, node: WorkerController) -> str | None:
        waiting = {
            test
            for unit in self.assigned_work[node].values()
            for test, done in unit.items()
            if not done
        }
        if self._started_none(node, waiting):
            super().remove_node(node)
            return None
        for unit in self.assigned_work[node].values():
            for test, done in unit.items():
                if not done:
                    unit[test] = True
                    super().remove_node(node)
                    return test
        return super().remove_node(node)


# `load` and `worksteal` hold each worker's tests as numbers in one list, and take the test that
# ended a worker out of it themselves.
class _TakesBackTheUnsent(_KnowsWhatStarted):
    def _send_tests(self, node: WorkerController, num: int) -> None:
        tests = self.pending[:num]
        try:
            super()._send_tests(node, num)
        except OSError as error:
            if not _has_ended(node):
                # Not an OSError, which `worksteal` below would take for its own request's.
                raise RuntimeError("a worker that is still up took no tests") from error
            del self.node2pending[node][-len(tests) :]
            self.pending[:0] = tests

    def remove_node(self, node: WorkerController) -> str | None:
        held = self.node2pending[node]
        if held and self._started_none(node, {self.collection[test] for test in held}):
            self.pending[:0] = held
            held.clear()
        return super().remove_node(node)


class _LoadTakesBackTheUnsent(_TakesBackTheUnsent, LoadScheduling):
    pass


# This one also asks the worker with the longest queue for tests back. One that has ended gives them
# all up at its removal, which xdist has queued by then.
class _WorkStealingTakesBackTheUnsent(_TakesBackTheUnsent, WorkStealingScheduling):
    def check_schedule(self) -> None:
        up = [node for node in self.nodes if not node.shutting_down]
        try:
            super().check_schedule()
        except OSError:
            if not _has_ended(max(up, key=lambda node: len(self.node2pending[node]))):
                raise


# The channel closes only after xdist has queued the worker's end, so a worker that has ended is
# always removed and replaced. One that is still up after the wait failed to take what was sent
# for another reason.
def _has_ended(node: WorkerController) -> bool:
    try:
        node.channel.waitclose(WORKER_END_WAIT_S)
    except node.channel.TimeoutError:
        return False
    except (EOFError, node.channel.RemoteError):
        pass
    return True


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_make_scheduler(config: pytest.Config, log: Producer) -> Scheduling | None:
    schedulers = {
        "loadfile": _EndedTestRunsOnce,
        "load": _LoadTakesBackTheUnsent,
        "worksteal": _WorkStealingTakesBackTheUnsent,
    }
    if (dist := config.getvalue("dist")) not in schedulers:
        return None
    scheduler = schedulers[dist](config, log)
    config.pluginmanager.register(scheduler)  # for the hook that says a test started
    return scheduler


def import_gmsh() -> ModuleType:
    try:
        import gmsh
    except (ImportError, OSError) as error:  # pragma: no cover - environment-dependent
        reason = f"gmsh does not import: {type(error).__name__}: {error}"
        if os.environ.get(REQUIRE_GMSH) == "1":
            pytest.fail(
                f"{REQUIRE_GMSH}=1 and {reason}. On Debian or Ubuntu: apt-get install -y "
                "--no-install-recommends libglu1-mesa libxft2 libxinerama1 libxcursor1"
            )
        pytest.skip(reason)
    return gmsh


@pytest.fixture
def gmsh_module() -> ModuleType:
    return import_gmsh()


def require_apbs() -> None:
    from nanopnp.validation.apbs import REQUIRE_APBS, apbs_available

    reason = apbs_available()
    if reason is None:
        return
    if os.environ.get(REQUIRE_APBS) == "1":  # pragma: no cover - environment-dependent
        pytest.fail(f"{REQUIRE_APBS}=1 and {reason}")
    pytest.skip(reason)  # pragma: no cover - environment-dependent


@pytest.fixture(scope="session")
def apbs() -> None:
    require_apbs()


PREPARED_TILT_DEG = 4.0

PREPARED_SHIFT_NM = (0.6, -0.35, 1.2)


@dataclass(frozen=True)
class Prepared2WCD:
    path: Path
    tilt_deg: float
    rotation: np.ndarray
    shift_nm: np.ndarray


def rotation_about(axis: np.ndarray, angle: float) -> np.ndarray:
    k = np.asarray(axis, dtype=np.float64) / np.linalg.norm(axis)
    skew = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + math.sin(angle) * skew + (1.0 - math.cos(angle)) * (skew @ skew)


def _prepared_rotation(group: mda.AtomGroup) -> np.ndarray:
    # The deposited +z end is trans, so the axis is taken to -z
    # (knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md).
    from nanopnp.structure.axis import measure_axis

    chains = []
    for chain in DODECAMER.split(","):
        ca = group.select_atoms(f"chainID {chain} and name CA and resid 8:292")
        chains.append(ca.positions / 10.0)
    record = measure_axis(np.asarray(chains), 12)
    flat = np.concatenate(chains)
    height = (flat - record.centroid_nm) @ record.axis
    radial = np.linalg.norm((flat - record.centroid_nm) - np.outer(height, record.axis), axis=1)
    top = radial[height > np.quantile(height, 0.8)].mean()
    bottom = radial[height < np.quantile(height, 0.2)].mean()
    cis = record.axis if top > bottom else -record.axis
    logger.info("deposited 2WCD: +axis end radius %.2f nm, -axis end %.2f nm", top, bottom)
    to_z = (
        rotation_about(np.cross(cis, [0, 0, 1.0]), math.acos(float(cis[2])))
        if cis[2] < 1
        else np.eye(3)
    )
    tilt = rotation_about(np.array([1.0, 1.0, 0.0]), math.radians(PREPARED_TILT_DEG))
    return tilt @ to_z


@pytest.fixture(scope="session")
def dodecamer_2wcd() -> mda.AtomGroup:
    from nanopnp.structure.read import load_universe

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        universe = load_universe(DEPOSITED_2WCD)
    return universe.select_atoms("protein and chainID " + " ".join(DODECAMER.split(",")))


def shared_directory(tmp_path_factory: pytest.TempPathFactory) -> Path:
    base = tmp_path_factory.getbasetemp()
    return base.parent if os.environ.get("PYTEST_XDIST_WORKER") else base


# No shipped file fits the solvent permittivity to the wall distance; the tests that check its
# gradient build one from the shipped file, with the ion wall function's form.
PERMITTIVITY_WALL_FIT: Mapping[str, object] = {
    "form": "exponential_saturation_plus",
    "P1": 1.5,
    "P2": 0.3,
}


@pytest.fixture(scope="session")
def permittivity_wall_fit(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from nanopnp.core.paths import correction_file

    document = yaml.safe_load(correction_file("willems2020_nacl").read_text(encoding="utf-8"))
    document["solvent"]["permittivity"]["fw"] = dict(PERMITTIVITY_WALL_FIT)
    path = tmp_path_factory.mktemp("corrections") / "permittivity_wall_fit.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    return path


@pytest.fixture(scope="session")
def prepared_2wcd(
    dodecamer_2wcd: mda.AtomGroup, tmp_path_factory: pytest.TempPathFactory
) -> Prepared2WCD:
    # Imported here: this conftest loads on every run, and listing the stages must import no extra.
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents
    from MDAnalysis.coordinates.memory import MemoryReader

    group = dodecamer_2wcd
    rotation = _prepared_rotation(group)
    shift = np.asarray(PREPARED_SHIFT_NM)
    shared = shared_directory(tmp_path_factory)
    path = shared / "prepared" / "2wcd-prepared.pdb"
    with FileLock(str(shared / "prepared.lock")):
        if not path.is_file():
            moved = group.positions @ rotation.T + shift * 10.0
            universe = mda.Merge(group)
            universe.load_new(np.asarray(moved[None], dtype=np.float32), format=MemoryReader)
            path.parent.mkdir(parents=True, exist_ok=True)
            staging = path.with_suffix(f".{os.getpid()}.pdb")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                universe.atoms.write(str(staging))
            staging.replace(path)
    return Prepared2WCD(path=path, tilt_deg=PREPARED_TILT_DEG, rotation=rotation, shift_nm=shift)


SEED_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: 2wcd-seed
structure:
  source: {{path: {pdb}}}
  symmetry: {{point_group: C12}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
"""
)

SEED_UPTO = "mesh"

AS_LOADED_DENSITY = "density: {atoms: as_loaded}"
"""The ``geometry:`` entry that keeps the reference's density, from the atoms as stage 1 loaded."""


def _structure_case(directory: Path, pdb: Path, name: str = "seed.case.yaml") -> Path:
    case = directory / name
    text = SEED_CASE.format(pdb=pdb).replace(
        "electrolyte:", f"geometry: {{{AS_LOADED_DENSITY}}}\nelectrolyte:", 1
    )
    case.write_text(text, encoding="utf-8")
    return case


@pytest.fixture(scope="session")
def structure_2wcd(prepared_2wcd: Prepared2WCD, tmp_path_factory: pytest.TempPathFactory) -> Path:
    from nanopnp.io.store import Store

    shared = shared_directory(tmp_path_factory)
    seed = shared / "2wcd-structure"
    ready = seed / "READY"
    with FileLock(str(shared / "2wcd-structure.lock")):
        if not ready.is_file():
            seed.mkdir(parents=True, exist_ok=True)
            case = _structure_case(seed, prepared_2wcd.path)
            Session(Store(seed / "store"), write=False).run(Case.load(case), upto="structure")
            ready.write_text("", encoding="utf-8")
    return seed / "store"


@dataclass(frozen=True)
class Seed2WCD:
    store: Path
    centre_z_nm: float

    @property
    def geometry(self) -> str:
        return (
            f"geometry: {{{AS_LOADED_DENSITY}, membrane: {{centre_z_nm: {self.centre_z_nm!r}}}}}\n"
        )

    def __call__(self, root: Path) -> Path:
        shutil.copytree(self.store / "artefacts", root / "artefacts", dirs_exist_ok=True)
        return root


def register_2wcd(structure_artefact: object) -> float:
    from nanopnp.structure.ensemble import PAYLOAD_NAME, AlignedEnsemble
    from nanopnp.validation.geometry import register_by_centroid

    ensemble = AlignedEnsemble.read(structure_artefact.payload[PAYLOAD_NAME])  # type: ignore[attr-defined]
    return register_by_centroid(
        ensemble.positions_nm, name=ensemble.name, resid=ensemble.resid, chain=ensemble.chain
    )


@pytest.fixture(scope="session")
def seeded_2wcd(
    prepared_2wcd: Prepared2WCD,
    structure_2wcd: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> Seed2WCD:
    from nanopnp.io.store import Store

    shared = shared_directory(tmp_path_factory)
    seed = shared / "2wcd-seed"
    ready = seed / "READY"
    centre_file = seed / "centre_z_nm"
    with FileLock(str(shared / "2wcd-seed.lock")):
        if not ready.is_file():
            seed.mkdir(parents=True, exist_ok=True)
            store = Store(seed / "store")
            # dirs_exist_ok: a worker whose seeding raised left the copy behind,
            # and the next worker to take the lock must meet that error, not this.
            shutil.copytree(
                structure_2wcd / "artefacts", store.root / "artefacts", dirs_exist_ok=True
            )
            case = _structure_case(seed, prepared_2wcd.path)
            stage4 = Session(store, write=False).run(Case.load(case), upto="contour")
            centre = register_2wcd(stage4.artefacts["structure"])
            seeded = Seed2WCD(store=store.root, centre_z_nm=centre)
            meshed = seed / "mesh.case.yaml"
            meshed.write_text(
                SEED_CASE.format(pdb=prepared_2wcd.path).replace(
                    "electrolyte:", seeded.geometry + "electrolyte:", 1
                ),
                encoding="utf-8",
            )
            walked = Session(store, write=False).run(Case.load(meshed), upto=SEED_UPTO)
            # The one place stages 4 to 6 of the default-size 2WCD are computed in a
            # session: the modules that read them log a store lookup, not this.
            logger.info(
                "2WCD seed, centre_z_nm = %.4f nm: stage times %s s",
                centre,
                {
                    record.name: round(record.seconds, 2)
                    for record in (*stage4.stages, *walked.stages)
                    if not record.cached
                },
            )
            centre_file.write_text(repr(centre), encoding="utf-8")
            ready.write_text("", encoding="utf-8")
    return Seed2WCD(store=seed / "store", centre_z_nm=float(centre_file.read_text("utf-8")))


@pytest.fixture(scope="session")
def clya_reference_mesh(tmp_path_factory: pytest.TempPathFactory) -> Callable[[], ngsolve.Mesh]:
    shared = shared_directory(tmp_path_factory)
    path = shared / "reference-mesh" / "mesh.pickle"
    with FileLock(str(shared / "reference-mesh.lock")):
        if not path.is_file():
            from nanopnp.mesh.reference import ReferenceGeometry

            mesh = ReferenceGeometry.from_fixture().generate(check_quality=False)
            path.parent.mkdir(parents=True, exist_ok=True)
            # A pickle, not a .vol: the .vol text moves vertices by up to 5.6e-17 nm and
            # changes the geometry digest
            # (knowledge/06-numerics-fem/17-tier-3-test-evidence-the-mesh-geometry.md).
            staging = path.with_suffix(f".{os.getpid()}.pickle")
            staging.write_bytes(pickle.dumps(mesh))
            staging.replace(path)

    def load() -> ngsolve.Mesh:
        mesh: ngsolve.Mesh = pickle.loads(path.read_bytes())
        return mesh

    return load


SYNTHETIC_RESIDUES = 8

_ALANINE_NM: dict[str, tuple[float, float, float]] = {
    # A rough alanine about its C-alpha, in nm: bond lengths of 0.13-0.15 nm.
    "N": (-0.12, 0.06, -0.05),
    "CA": (0.0, 0.0, 0.0),
    "C": (0.12, 0.07, 0.05),
    "O": (0.13, 0.19, 0.06),
    "CB": (0.0, -0.15, 0.03),
}


def synthetic_c12_positions_nm(turn_rad: float = 0.0) -> tuple[np.ndarray, list[str], list[str]]:
    positions: list[np.ndarray] = []
    names: list[str] = []
    chains: list[str] = []
    for chain in range(12):
        angle = turn_rad + 2.0 * math.pi * chain / 12
        rotation = rotation_about(np.array([0.0, 0.0, 1.0]), angle)
        for residue in range(SYNTHETIC_RESIDUES):
            radius = 2.6 + 0.1 * residue
            phase = 0.06 * residue
            centre = np.array([radius * math.cos(phase), radius * math.sin(phase), 0.45 * residue])
            for name, offset in _ALANINE_NM.items():
                positions.append(rotation @ (centre + np.asarray(offset)))
                names.append(name)
                chains.append("ABCDEFGHIJKL"[chain])
    return np.asarray(positions), names, chains


def write_synthetic_pdb(path: Path, positions_nm: np.ndarray, names: list[str]) -> Path:
    lines = []
    for index, (position, name) in enumerate(zip(positions_nm, names, strict=True)):
        chain = "ABCDEFGHIJKL"[index // (5 * SYNTHETIC_RESIDUES)]
        resid = 1 + (index // 5) % SYNTHETIC_RESIDUES
        x, y, z = position * 10.0
        lines.append(
            f"ATOM  {index + 1:5d} {name:<4s} ALA {chain}{resid:4d}    "
            f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           {name[0]}"
        )
    path.write_text("\n".join([*lines, "END"]) + "\n", encoding="utf-8")
    return path


@pytest.fixture(scope="session")
def synthetic_c12(tmp_path_factory: pytest.TempPathFactory) -> Path:
    positions, names, _ = synthetic_c12_positions_nm()
    return write_synthetic_pdb(tmp_path_factory.mktemp("synthetic") / "c12.pdb", positions, names)


@pytest.fixture(scope="session")
def c12_assembly() -> Callable[[float], tuple[np.ndarray, list[str], list[str]]]:
    return synthetic_c12_positions_nm


TUBE_NAMES = ("N", "CA", "C", "O", "CB")


def write_tube_pdb(path: Path) -> Path:
    lines = []
    serial = 0
    for chain in range(12):
        points = [
            (rho, 2.0 * math.pi * (5 * chain + k) / 60, 0.3 * layer)
            for layer in range(9)
            for rho in (2.7, 3.0, 3.3)
            for k in range(5)
        ]
        for index, (rho, angle, z) in enumerate(points):
            serial += 1
            name = TUBE_NAMES[index % 5]
            x, y = 10 * rho * math.cos(angle), 10 * rho * math.sin(angle)
            lines.append(
                f"ATOM  {serial:5d} {name:<4s} ALA {'ABCDEFGHIJKL'[chain]}{1 + index // 5:4d}    "
                f"{x:8.3f}{y:8.3f}{10 * z:8.3f}  1.00  0.00           {name[0]}"
            )
    path.write_text("\n".join([*lines, "END"]) + "\n", encoding="utf-8")
    return path


@pytest.fixture(scope="session")
def tube_pdb(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return write_tube_pdb(tmp_path_factory.mktemp("tube") / "tube.pdb")


@pytest.fixture(scope="session")
def parallelogram_profile(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return write_parallelogram_profile(tmp_path_factory.mktemp("parallelogram") / "profile.yaml")


@dataclass(frozen=True)
class ChargedTube:
    write: Callable[..., Path]
    atoms: tuple[tuple[str, float, float, float, float], ...]
    radius_A: float
    second_frame_e: tuple[float, float]


@pytest.fixture(scope="session")
def charged_tube() -> ChargedTube:
    return ChargedTube(
        write=write_charged_tube,
        atoms=CHARGED_TUBE_ATOMS,
        radius_A=CHARGED_TUBE_RADIUS_A,
        second_frame_e=CHARGED_TUBE_SECOND_FRAME_E,
    )


def cut_2wcd(chain: str, first: int, last: int) -> list[str]:
    import gzip

    with gzip.open(DEPOSITED_2WCD, "rt", encoding="ascii") as handle:
        return [
            line.rstrip("\n")
            for line in handle
            if line.startswith("ATOM")
            and line[21] == chain
            and first <= int(line[22:26]) <= last
            and line[16] in " A"
        ]


@pytest.fixture(scope="session")
def fragment_2wcd() -> Callable[..., object]:
    from nanopnp.structure.ensemble import AlignedEnsemble

    def fragment(first: int, last: int, *, chain: str = "A", frames: int = 1) -> AlignedEnsemble:
        lines = cut_2wcd(chain, first, last)
        positions = np.array(
            [[float(line[30:38]), float(line[38:46]), float(line[46:54])] for line in lines]
        )
        return AlignedEnsemble(
            positions_nm=np.repeat((positions / 10.0)[None], frames, axis=0).astype(np.float32),
            element=np.array([line[76:78].strip() for line in lines]),
            name=np.array([line[12:16].strip() for line in lines]),
            resname=np.array([line[17:20].strip() for line in lines]),
            resid=np.array([int(line[22:26]) for line in lines]),
            icode=np.array([line[26].strip() for line in lines]),
            chain=np.array([chain] * len(lines)),
            header={"frames": {"indices": list(range(frames))}},
        )

    return fragment


PROTONATED_2WCD_CASE = SEED_CASE.replace("name: 2wcd-seed", "name: 2wcd-protonated")


@dataclass(frozen=True)
class Protonated2WCD:
    store: Path
    case: Path
    structure: str
    protonation: str
    seconds: float


@pytest.fixture(scope="session")
def protonated_2wcd(
    prepared_2wcd: Prepared2WCD,
    structure_2wcd: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> Protonated2WCD:
    import time

    from nanopnp.core.stages import create
    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.store import Store
    from nanopnp.pipeline.case import load_case

    shared = shared_directory(tmp_path_factory)
    root = shared / "2wcd-protonated"
    ready = root / "READY"
    with FileLock(str(shared / "2wcd-protonated.lock")):
        # Seeded once. A later worker that re-seeded it would rewrite files that a
        # worker already past this lock may be copying out (:func:`seeded_protonated_2wcd`);
        # on Windows that copy fails on the open file (WinError 32).
        store = Store(root / "store")
        if not ready.is_file():
            shutil.copytree(
                structure_2wcd / "artefacts", store.root / "artefacts", dirs_exist_ok=True
            )
        case = root / "protonated.case.yaml"
        if not case.is_file():
            case.write_text(PROTONATED_2WCD_CASE.format(pdb=prepared_2wcd.path), encoding="utf-8")
        document = load_case(case)
        structure_stage = create("structure")
        key = structure_stage.key(StageInputs(resolved=resolve(document)))  # type: ignore[attr-defined]
        structure = store.get(key.schema, key.hash)
        assert structure is not None, "the seed holds stage 1 of the prepared 2WCD"
        inputs = StageInputs(resolved=resolve(document), upstream={"structure": structure})
        stage = create("protonation", workspace=root / "workspace", store=store)
        started = time.perf_counter()
        protonation = store.get_or_compute(
            stage.key(inputs),  # type: ignore[attr-defined]
            lambda: stage.run(inputs),
        )
        seconds = time.perf_counter() - started
        ready.write_text("", encoding="utf-8")
    return Protonated2WCD(
        store=store.root,
        case=case,
        structure=structure.hash,
        protonation=protonation.hash,
        seconds=seconds,
    )


@pytest.fixture(scope="session")
def seeded_protonated_2wcd(
    seeded_2wcd: Seed2WCD, protonated_2wcd: Protonated2WCD
) -> Callable[[Path], Path]:

    def seed_store(root: Path) -> Path:
        seeded_2wcd(root)
        shutil.copytree(protonated_2wcd.store / "artefacts", root / "artefacts", dirs_exist_ok=True)
        return root

    return seed_store


CYLINDRICAL_PORE_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: run-probe
inputs:
  mesh:
    path: {mesh_path}
    format: vol
    groups: {{default: interface}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  temperature_K: 298.15
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: none}}
    mobility:     {{model: none}}
    viscosity:    {{model: none}}
    permittivity: {{model: none}}
    density:      {{model: none}}
boundary_conditions:
  bias_V: 0.02
  ground: cis
physics:
  model: epnp-ns
  solid_permittivities: {{membrane: 3.2}}
numerics:
  continuation: default_ladder
  stabilisation: none
outputs: [current, transport_numbers, eof_rate]
"""
)


@pytest.fixture(scope="session")
def cylindrical_pore_case(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from nanopnp.geometry.pore import CylinderPore
    from nanopnp.mesh.primitives import mesh_cylinder_pore

    shared = shared_directory(tmp_path_factory)
    pore_dir = shared / "cylindrical_pore"
    lock = shared / "cylindrical_pore.lock"
    mesh_path = pore_dir / "pore.vol"
    case_path = pore_dir / "case.yaml"

    with FileLock(str(lock)):
        if not case_path.is_file():
            pore_dir.mkdir(parents=True, exist_ok=True)
            if not mesh_path.is_file():
                staging_mesh = mesh_path.with_suffix(f".{os.getpid()}.vol")
                pore = CylinderPore(
                    pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0
                )
                mesh_cylinder_pore(pore, maxh_nm=4.0, wall_h_nm=1.0).ngmesh.Save(str(staging_mesh))
                staging_mesh.replace(mesh_path)
            staging_case = case_path.with_suffix(f".{os.getpid()}.yaml")
            staging_case.write_text(
                CYLINDRICAL_PORE_CASE.format(mesh_path=mesh_path), encoding="utf-8"
            )
            staging_case.replace(case_path)

    return case_path


# VER-85: an installed package's extension, as a fresh process finds it through PYTHONPATH:
# a module and its `.dist-info` with one `nanopnp.extensions` entry point.
FIXTURE_EXTENSION_PACKAGE = "nanopnp-fixture-ext"
FIXTURE_EXTENSION_VERSION = "1.2.3"
FIXTURE_EXTENSION_SOURCE = """
from nanopnp.physics import nernst_planck
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term


def _half(context, side, species):
    return 0.5 * nernst_planck.migration_drift(context, side, species)


def _term(case, name="Extra migration"):
    shown = Term(
        name,
        "PHY-04",
        r"+ \\tfrac{1}{2} z_i\\, \\mu_i\\, c_i \\nabla \\phi",
        joins="Nernst\\N{EN DASH}Planck",
    )
    return KernelTerm(
        name,
        "PHY-04",
        shown,
        drift=_half,
        drift_text="0.5 z_i mu_i grad(phi~)",
        verified_by=case,
    )


def register(registrar):
    registrar.written_for(0)
    registrar.variant("fixture-pnp", of="pnp", add=(_term("VER-85"),))
    registrar.variant("fixture-pnp-unverified", of="pnp", add=(_term(""),))
    registrar.term(_term("VER-85", "Extra migration alone"))
"""


# VER-94: a second package, through the doors of a shape's wall, a shape's drawing, a charge form
# and a stage.
FIXTURE_DOORS_PACKAGE = "nanopnp-fixture-doors"
FIXTURE_DOORS_VERSION = "2.0.0"
FIXTURE_DOORS_SOURCE = """
ELEMENTARY_CHARGE_C = 1.602176634e-19  # exact, SI 2019


def _cone(parameters, thickness_nm):
    half = 0.5 * thickness_nm
    return [(parameters["trans_radius_nm"], -half), (parameters["cis_radius_nm"], half)]


def _polygon(points, name):
    import netgen.occ as occ

    plane = occ.WorkPlane().MoveTo(*points[0])
    for point in points[1:]:
        plane = plane.LineTo(*point)
    face = plane.Close().Face()
    face.name = name
    return face


def _drawn_cone(parameters, thickness_nm, reservoir_radius_nm):
    import netgen.occ as occ

    from nanopnp.geometry.pore import CylinderPore

    half = 0.5 * thickness_nm
    radius = reservoir_radius_nm
    (trans, _), (cis, _) = _cone(parameters, thickness_nm)
    lumen = _polygon([(0.0, -half), (trans, -half), (cis, half), (0.0, half)], "electrolyte")
    membrane = _polygon([(trans, -half), (radius, -half), (radius, half), (cis, half)], "membrane")
    reservoirs = CylinderPore(1.0, thickness_nm, radius).faces()[2:]
    glued = occ.Glue([lumen, membrane, *reservoirs])
    for edge in glued.edges:
        start, end = edge.parameter_interval
        point = edge.Value(0.5 * (start + end))
        r, z = float(point[0]), float(point[1])
        if abs(r) < 1e-9:
            edge.name = "axis"
        elif abs(z) < half - 1e-9:
            edge.name = "wall" if r < radius - 1e-9 else "membrane_outer"
        elif abs(abs(z) - half) < 1e-9:
            edge.name = "interface" if r < (cis if z > 0 else trans) else "membrane"
        else:
            edge.name = "cis" if z > 0 else "trans"
    return glued


def _ring(r_nm, z_nm, parameters):
    import numpy as np

    r0 = float(parameters["centre_r_nm"])
    z0 = float(parameters["centre_z_nm"])
    width_m = float(parameters["width_nm"]) * 1e-9
    charge_C = float(parameters["charge_e"]) * ELEMENTARY_CHARGE_C
    dr = (r_nm[None, :] - r0) * 1e-9
    dz = (z_nm[:, None] - z0) * 1e-9
    return charge_C / (np.pi * width_m**2) * np.exp(-(dr**2 + dz**2) / width_m**2)


def resistance(qoi):
    return {"resistance_ohm": 1.0 / qoi.summary["conductance_S"]}


def register(registrar):
    registrar.written_for(0)
    names = ("trans_radius_nm", "cis_radius_nm")
    registrar.pore_shape("fixture-cone", _cone, parameters=names)
    registrar.pore_drawing("fixture-drawn-cone", _drawn_cone, parameters=names)
    registrar.charge_form("fixture-ring", _ring, charge_parameter="charge_e")
    registrar.stage(resistance)
"""


def write_extension_distribution(
    directory: Path,
    *,
    package: str = FIXTURE_EXTENSION_PACKAGE,
    version: str = FIXTURE_EXTENSION_VERSION,
    source: str = FIXTURE_EXTENSION_SOURCE,
) -> Path:
    module = package.replace("-", "_")
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{module}.py").write_text(source, encoding="utf-8")
    info = directory / f"{module}-{version}.dist-info"
    info.mkdir()
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {package}\nVersion: {version}\n", encoding="utf-8"
    )
    (info / "entry_points.txt").write_text(
        f"[nanopnp.extensions]\n{module} = {module}:register\n", encoding="utf-8"
    )
    return directory


@pytest.fixture(scope="session")
def extension_distribution() -> Callable[..., Path]:
    return write_extension_distribution


def write_doors_distribution(directory: Path, version: str = FIXTURE_DOORS_VERSION) -> Path:
    return write_extension_distribution(
        directory, package=FIXTURE_DOORS_PACKAGE, version=version, source=FIXTURE_DOORS_SOURCE
    )


@pytest.fixture(scope="session")
def doors_distribution() -> Callable[..., Path]:
    return write_doors_distribution


# Reference COMSOL mesh: SPECIFICATION.md section 5.2.2.
VAL05_REFERENCE_TRIANGLES = 120_917

# Reference mesh quality: SPECIFICATION.md section 5.2.2;
# knowledge/09-comsol-reference-settings/index.md.
VAL05_REFERENCE_MIN_QUALITY = 0.6378

# Reference mesh quality: SPECIFICATION.md section 5.2.2.
VAL05_REFERENCE_MEAN_QUALITY = 0.9765

VAL05_FROZEN_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: {name}
{source}electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: none}}
    mobility:     {{model: none}}
    viscosity:    {{model: none}}
    permittivity: {{model: none}}
    density:      {{model: none}}
    steric:       {{model: none}}
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics:
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{protein: 20.0, membrane: 3.2}}
numerics:
  continuation: none
  stabilisation: none
  mesh: {{size_scale: {size_scale}}}
outputs: [current]
"""
)


@dataclass(frozen=True)
class D10Figures:
    triangles: int = VAL05_REFERENCE_TRIANGLES
    min_quality: float = VAL05_REFERENCE_MIN_QUALITY
    mean_quality: float = VAL05_REFERENCE_MEAN_QUALITY


@pytest.fixture(scope="session")
def reference_triangles() -> int:
    return VAL05_REFERENCE_TRIANGLES


@pytest.fixture(scope="session")
def d10_figures() -> D10Figures:
    return D10Figures()


@pytest.fixture(scope="session")
def val05_frozen_case() -> str:
    return VAL05_FROZEN_CASE


@pytest.fixture(scope="session")
def as_yaml() -> Callable[[object], str]:
    return lambda record: yaml.safe_dump(record.model_dump(mode="json"), sort_keys=False)  # type: ignore[attr-defined]


@dataclass(frozen=True)
class Exclusion2WCD:
    offset_nm: float = 0.25
    delta_nm: float = 0.15
    h_c_nm: float = 0.05


@pytest.fixture(scope="session")
def exclusion_2wcd() -> Exclusion2WCD:
    return Exclusion2WCD()


STABILITY_GOLDEN = Path(__file__).parent / "tier2" / "data" / "number_stability.json"

STABILITY_RECORD = "NANOPNP_RECORD_STABILITY"

STABILITY_QUANTITIES = ("current_A", "currents_A", "conductance_S", "transport_number", "eof_m3_s")

STABILITY_PROPERTY = "number_stability"


def stability_values(
    quantities: Mapping[str, object], extra: Mapping[str, float] | None = None
) -> dict[str, float]:
    values: dict[str, float] = {}
    for name in STABILITY_QUANTITIES:
        value = quantities.get(name)
        if isinstance(value, Mapping):
            values.update({f"{name}[{species}]": float(v) for species, v in value.items()})
        elif value is not None:
            values[name] = float(value)  # type: ignore[arg-type]
    values.update(extra or {})
    return values


@dataclass(frozen=True)
class NumberStability:
    record_property: Callable[[str, object], None]

    values = staticmethod(stability_values)

    def __call__(
        self,
        walk: str,
        mesh_hash: str,
        quantities: Mapping[str, object],
        extra: Mapping[str, float] | None = None,
    ) -> None:
        from nanopnp.validation.stability import StabilityGolden, compare, entry_for, environment

        values = stability_values(quantities, extra)
        where = environment()
        directory = os.environ.get(STABILITY_RECORD)
        if directory:
            if os.environ.get("CI"):
                pytest.fail(f"{STABILITY_RECORD} is refused under CI: a gate never records itself")
            zero = sorted(q for q, v in values.items() if v == 0.0 or not math.isfinite(v))
            if zero:
                pytest.fail(f"{walk}: {zero} are zero or not finite; a golden cannot hold them")
            path = Path(directory) / f"{walk}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(entry_for(walk, mesh_hash, values, where) + "\n", encoding="utf-8")
            return
        verdict = compare(StabilityGolden.read(STABILITY_GOLDEN), walk, mesh_hash, values, where)
        for quantity, drift in verdict.drifts.items():
            self.record_property(STABILITY_PROPERTY, (walk, verdict.mode, quantity, drift))
        if verdict.failure is not None:
            pytest.fail(verdict.failure, pytrace=False)


@pytest.fixture
def number_stability(record_property: Callable[[str, object], None]) -> NumberStability:
    return NumberStability(record_property)


LEDGER_FILE = Path(__file__).parent / "data" / "ledger.json"

LEDGER_RECORD = "NANOPNP_RECORD_LEDGER"

LEDGER_PROPERTY = "ledger"

_stored_ledger: list[LedgerFile] = []


def _read_stored_ledger() -> LedgerFile:
    if not _stored_ledger:
        if not LEDGER_FILE.is_file():
            pytest.fail(
                f"{LEDGER_FILE} is missing ({LEDGER_SCHEMA}); record it with `{RECORD_COMMAND}`",
                pytrace=False,
            )
        _stored_ledger.append(read_ledger(LEDGER_FILE))
    return _stored_ledger[0]


Ledger = Callable[[str, str, str, float, float], None]


def _past_its_limit(measurement: Measurement) -> bool:
    # Written so that NaN is past its limit too.
    if measurement.kind == "order":
        return not measurement.value > measurement.limit
    return not measurement.value <= measurement.limit


@pytest.fixture
def ledger(
    request: pytest.FixtureRequest, record_property: Callable[[str, object], None]
) -> Ledger:
    test = request.node.nodeid

    def measure(case: str, quantity: str, kind: str, value: float, limit: float) -> None:
        measurement = Measurement.model_validate(
            {
                "case": case,
                "test": test,
                "quantity": quantity,
                "kind": kind,
                "value": float(value),
                "limit": float(limit),
            }
        )
        record_property(LEDGER_PROPERTY, measurement.model_dump())
        if os.environ.get(LEDGER_RECORD):
            if os.environ.get("CI"):
                pytest.fail(f"{LEDGER_RECORD} is refused under CI: a gate never records itself")
            if not sys.platform.startswith("linux"):
                pytest.fail(f"{LEDGER_RECORD} records on Linux alone, the ledger's platform")
            return
        if _past_its_limit(measurement):
            # The test's own assertion reports the breach; a drift message would ask to record it.
            return
        message = compare(_read_stored_ledger(), measurement)
        if message is not None:
            pytest.fail(message, pytrace=False)

    return measure


def pytest_itemcollected(item: pytest.Item) -> None:
    if LEDGER_PROPERTY in getattr(item, "fixturenames", ()):
        item.add_marker(pytest.mark.ledger)


def _write_recorded_ledger(terminalreporter: pytest.TerminalReporter, path: Path) -> None:
    measurements: list[Measurement] = []
    for reports in terminalreporter.stats.values():
        for report in reports:
            if getattr(report, "when", None) != "call":
                continue
            for name, value in getattr(report, "user_properties", ()):
                if name == LEDGER_PROPERTY:
                    measurements.append(Measurement.model_validate(value))
    terminalreporter.section("verification ledger")
    failed = len(terminalreporter.stats.get("failed", ())) + len(
        terminalreporter.stats.get("error", ())
    )
    if failed:
        terminalreporter.write_line(f"{path} not written: {failed} tests failed or erred")
        return
    if not measurements:
        terminalreporter.write_line(f"{path} not written: no test measured a case")
        return
    if path.is_file():
        unmeasured = {m.test for m in read_ledger(path).measurements} - {
            m.test for m in measurements
        }
        if unmeasured:
            terminalreporter.write_line(
                f"{path} not written: this run measured none of {len(unmeasured)} stored tests, "
                f"such as {min(unmeasured)}; record the whole ledger with `{RECORD_COMMAND}`, "
                "and delete the file first where a measuring test was removed"
            )
            return
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    write_ledger(path, environment(), commit, measurements)
    terminalreporter.write_line(f"{path}: {len(measurements)} measurements, on {commit[:12]}")


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    largest: dict[str, tuple[float, str, str]] = {}
    for reports in terminalreporter.stats.values():
        for report in reports:
            for name, value in getattr(report, "user_properties", ()):
                if name != STABILITY_PROPERTY:
                    continue
                walk, mode, quantity, drift = value
                if walk not in largest or drift > largest[walk][0]:
                    largest[walk] = (float(drift), str(mode), str(quantity))
    if largest:
        from nanopnp.validation.stability import environment

        terminalreporter.section(f"number stability on {environment()}")
        for walk, (drift, mode, quantity) in sorted(largest.items()):
            terminalreporter.write_line(
                f"{walk}: {mode}, largest relative drift {drift:.3e} ({quantity})"
            )
    recorded = os.environ.get(LEDGER_RECORD)
    if recorded and not hasattr(terminalreporter.config, "workerinput"):
        _write_recorded_ledger(terminalreporter, Path(recorded))
