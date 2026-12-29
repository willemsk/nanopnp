"""An explainer's index: its record, its compressed maps, and what a build and a close ask of it."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import math
import tarfile
import tomllib
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.errors import EXIT_GATE, NanopnpError, listed
from nanopnp.core.paths import correction_source
from nanopnp.io.case import CORRECTION_PROPERTIES, FieldValue, render_problems

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.validation.explainers import Compiled, Study

__all__ = [
    "INDEX_SCHEMA",
    "PART_SCHEMA",
    "Computed",
    "Confirmed",
    "ExplainerDataError",
    "FilePin",
    "Index",
    "MapFile",
    "MeshPin",
    "Outcome",
    "Part",
    "Pins",
    "Scale",
    "StateRecord",
    "checked",
    "compared",
    "correction_parameters",
    "decoded",
    "encoded",
    "fetched",
    "load_index",
    "map_of",
    "program_changes",
    "read_part",
    "scale_of",
    "solver_digest",
    "write_index",
]

INDEX_SCHEMA: Final = "nanopnp/explainer-index/v0.1"

PART_SCHEMA: Final = "nanopnp/explainer-part/v0.1"

WORTH_IT: Final = 0.01
"""The change of a current, of the full model's, at which the digits a reader copies change."""

SOLVER_LIBRARIES = ("ngsolve", "numpy", "scipy")

_NOT_THE_SOLVER = frozenset({"gui", "cli", "plot", "validation"})

Codes = Literal["linear", "log", "signed"]


class ExplainerDataError(NanopnpError):
    """An explainer's data cannot be made, read or trusted."""

    exit_code = EXIT_GATE


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Computed(_Strict):
    """Who computed the data and with what.

    Parameters
    ----------
    by
        ``"workflow"``, the job that a person starts, or ``"trial"``, a session's own solves,
        which no pull request may carry to ``main``.
    run
        The workflow's run.
    solver
        The digest of the solver's files and libraries, see :func:`solver_digest`.
    study
        The digest of the study's file and of its base case's, see ``Study.digest``.
    """

    by: Literal["workflow", "trial"]
    run: str | None = None
    version: str = Field(min_length=1)
    date: str
    solver: str
    study: str

    @model_validator(mode="after")
    def _a_workflow_has_a_run(self) -> Computed:
        if self.by == "workflow" and not self.run:
            raise ValueError("The data of a workflow name its run.")
        return self


class Confirmed(_Strict):
    """The version that the data were last compared with, by solving some states again."""

    version: str
    date: str
    solver: str


class FilePin(_Strict):
    """An input file by the SHA-256 of its bytes."""

    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    bytes: int


class MeshPin(FilePin):
    """A mesh file, with the hash of its content and its size."""

    content_hash: str = Field(min_length=1)
    elements: int = Field(ge=1)


class Pins(_Strict):
    """The files the states are solved from: a mesh, the check's mesh, and the atoms."""

    mesh: MeshPin
    check: MeshPin
    pqr: FilePin | None = None

    @model_validator(mode="after")
    def _two_meshes(self) -> Pins:
        if self.mesh.content_hash == self.check.content_hash:
            raise ValueError(
                "The mesh check was made on the mesh of the states it checks, so it shows "
                "nothing. Give mesh_check a set: that changes the mesh."
            )
        return self


class Refusal(_Strict):
    """What a gate refused, and where.

    Parameters
    ----------
    text
        The solver's own words.
    said
        The same for a reader of the page, without the place, written when the parts are joined;
        empty for a gate that has no such words.
    """

    gate: str
    quantity: str
    value: float | None
    r_nm: float | None
    z_nm: float | None
    text: str
    said: str = ""


class Outcome(_Strict):
    """What solving one state gave.

    Parameters
    ----------
    status
        ``"refused"`` by a gate of the solve; ``"not converged"`` where the solver found no
        solution from any start and no gate stopped it; ``"not computed"`` where no solve was made.
    current_A, currents_A
        The total and each species' current.
    terms_A
        What each term of a species' flux carries, over the run's own band, by species and part.
    driven
        False where nothing drives an ion, so that every current is round-off.
    refusal
        The gate's, for a refused state.
    why
        Why a state was not computed, or the solver's words where it did not converge.
    """

    status: Literal["solved", "refused", "not converged", "not computed"]
    current_A: float | None = None
    currents_A: dict[str, float] = Field(default_factory=dict)
    terms_A: dict[str, dict[str, float]] = Field(default_factory=dict)
    driven: bool = True
    refusal: Refusal | None = None
    why: str = ""

    @model_validator(mode="after")
    def _each_status_has_its_record(self) -> Outcome:
        if (
            (self.status == "solved") != (self.current_A is not None)
            or (self.status == "refused") != (self.refusal is not None)
            or (self.status in ("not converged", "not computed")) != bool(self.why)
        ):
            raise ValueError(f"The record of a state that is {self.status} is not complete.")
        return self


class StateRecord(Outcome):
    """One state of the study in the index.

    Parameters
    ----------
    point
        The index of its point of the axes.
    off
        The switches that are off, by their number.
    claim
        The claim whose group it stands for, by number.
    start
        The id of the state whose solution its solve started from; None for a solve from scratch,
        as every solve is that a gate refuses, after the starts beside it have failed.
    rest
        Whether the water is at rest, so that a map of it holds no velocity or only zeros.
    map
        The number of its map file and its place in the file; None without a solution.
    """

    id: str
    point: int
    off: list[int]
    claim: int | None = None
    start: str | None = None
    rest: bool = False
    map: tuple[int, int] | None = None


class Scale(_Strict):
    """How one quantity's bytes read back: 1 to 255 over ``lo`` to ``hi``, and 0 for no value.

    ``"linear"`` is even in the value, ``"log"`` in its logarithm, and ``"signed"`` in its signed
    square root about zero, whose code of 128 is exactly zero.
    """

    codes: Codes
    lo: float
    hi: float


class Quantity(_Strict):
    """One quantity on the maps.

    Parameters
    ----------
    field
        The entry of the study's ``fields:`` it belongs to.
    unit
        The unit of the values that the bytes read back.
    limits
        The range of its colours, fixed for the page. A concentration's is over its bulk.
    """

    name: str
    field: str
    unit: str
    codes: Codes
    over_bulk: bool = False
    limits: tuple[float, float]


class MapFile(_Strict):
    """One file of maps: for each quantity, for each state, the grid's rows from the lowest z."""

    name: str
    archive: str
    scales: dict[str, Scale]
    states: list[str]


class Profile(_Strict):
    """The currents through the lumen at some heights, each term's a mean over its band.

    Parameters
    ----------
    departure_A
        The most by which a species' current through a section departs from the run's own, which
        is the mesh's error: the exact one is the same at every height.
    """

    z_nm: list[float]
    half_nm: list[float]
    departure_A: float
    currents_A: dict[str, list[float]]
    terms_A: dict[str, dict[str, list[float]]]


class ClaimRecord(_Strict):
    """A claim of the study and what its samples showed."""

    when: dict[str, bool]
    depends_on: list[str]
    why: str
    samples: int
    largest: float


class CouplingRecord(_Strict):
    """A switch that takes those of ``takes`` off with it, all by their number, and why.

    Turning one of ``takes`` back on turns ``switch`` back on.
    """

    switch: int
    takes: list[int]
    why: str


class PointRecord(_Strict):
    """One point of the axes: its values, each species' bulk in M and its equations' number."""

    at: dict[str, FieldValue]
    bulk_M: dict[str, float]
    equations: int


class SwitchRecord(_Strict):
    """One switch by the study's name for it, and the marks of the equations that it moves.

    Parameters
    ----------
    without
        What a case holds, by path, with the switch off. On the path of the list of terms it is
        the list, and two switches off leave what both their lists hold.
    """

    key: str
    marks: list[str]
    without: dict[str, FieldValue]


class MeshCheckRecord(_Strict):
    """The states solved on the second mesh too, by their id.

    Parameters
    ----------
    moved
        The largest change of the total current from the states' mesh to the check's, relative,
        over the states solved on both; None where none was.
    missing
        The states of the check that no solve covers, in a trial.
    """

    set: dict[str, FieldValue]
    states: dict[str, Outcome]
    moved: float | None
    missing: list[str] = Field(default_factory=list)


class GridRecord(_Strict):
    """The points of the maps: ``count`` even steps from ``first`` in r and in z, in nm."""

    step_nm: float
    r_nm: tuple[float, int]
    z_nm: tuple[float, int]


class _Common(_Strict):
    study: str
    computed: Computed


class Part(_Common):
    """What one job of a computation gave: its states, its maps and what they span."""

    schema_: Literal["nanopnp/explainer-part/v0.1"] = Field(alias="schema")
    job: str
    mesh: str
    states: dict[str, Outcome]
    starts: dict[str, str] = Field(default_factory=dict)
    places: dict[str, tuple[str, int]] = Field(default_factory=dict)
    rest: list[str] = Field(default_factory=list)
    files: list[MapFile] = Field(default_factory=list)
    extents: dict[str, tuple[float, float]] = Field(default_factory=dict)
    profiles: dict[str, Profile] = Field(default_factory=dict)
    samples: dict[int, float] = Field(default_factory=dict)
    archive: FilePin | None = None


class Index(_Common):
    """Everything a page reads of its study but the maps.

    ``combinations`` gives, for each point of the axes, the number of the state of each
    combination of the switches; bit ``k`` of a combination's number is set where the ``k``-th
    switch is off. A combination that ``couplings`` does not admit points at the state of the one
    that they turn it into. ``band_nm`` holds the heights between which a state's current by term is
    a mean: a term's own current changes from height to height, and only their sum does not.
    ``factors`` says what each kind of factor in the equations stands for, by its label there, and
    ``titles`` what a reader calls the path of an axis.
    """

    schema_: Literal["nanopnp/explainer-index/v0.1"] = Field(alias="schema")
    confirmed: Confirmed | None = None
    base: str = Field(min_length=1)
    pins: Pins
    deviations: list[str]
    parameters: dict[str, dict[str, float | str]]
    mesh_check: MeshCheckRecord
    band_nm: tuple[float, float]
    page: list[str]
    grid: GridRecord
    quantities: list[Quantity]
    switches: list[SwitchRecord]
    equations: list[list[dict[str, Any]]]
    factors: dict[str, str]
    axes: list[list[dict[str, FieldValue]]]
    titles: dict[str, str]
    points: list[PointRecord]
    presets: dict[str, int]
    couplings: list[CouplingRecord]
    claims: list[ClaimRecord]
    archives: list[FilePin]
    files: list[MapFile]
    states: list[StateRecord]
    combinations: list[list[int]]
    profiles: dict[str, Profile]

    @model_validator(mode="after")
    def _every_number_is_held(self) -> Index:
        count = 1 << len(self.switches)
        if len(self.combinations) != len(self.points) or any(
            len(numbers) != count or not all(0 <= each < len(self.states) for each in numbers)
            for numbers in self.combinations
        ):
            raise ValueError("The table of combinations does not match the states.")
        named = {key for each in self.couplings for key in (each.switch, *each.takes)}
        if not named <= set(range(len(self.switches))):
            raise ValueError("A coupling names a switch that the index does not hold.")
        for point, numbers in enumerate(self.combinations):
            if any(self.states[each].point != point for each in numbers):
                raise ValueError("A combination points at a state of another point of the axes.")
            if any(numbers[each] != numbers[self.coupled(each)] for each in range(count)):
                raise ValueError("A combination points at another state than its couplings give.")
        starts = {state.id: state.start for state in self.states}
        for state in self.states:
            before, passed = state.start, {state.id}
            while before is not None and before not in passed:
                passed.add(before)
                before = starts.get(before)
            if before is not None:
                raise ValueError(f"The state {state.id} starts from itself, through others.")
        archives = {each.sha256 for each in self.archives}
        if any(each.archive not in archives for each in self.files):
            raise ValueError("A file of maps names an archive that the index does not hold.")
        for state in self.states:
            if (state.status == "solved") != (state.map is not None):
                raise ValueError(f"The state {state.id} and its maps do not match.")
            if state.map is not None:
                file, place = state.map
                if not 0 <= file < len(self.files) or self.files[file].states[place] != state.id:
                    raise ValueError(f"The maps named for the state {state.id} are another's.")
        return self

    def coupled(self, combination: int) -> int:
        """Return a combination's number with every switch off that its couplings turn off."""
        found = combination
        while True:
            more = found
            for each in self.couplings:
                if found >> each.switch & 1:
                    more |= sum(1 << key for key in set(each.takes))
            if more == found:
                return found
            found = more

    def full(self, point: int) -> StateRecord:
        """Return the state of a point with every switch on."""
        return self.states[self.combinations[point][0]]


def _read[M: BaseModel](path: Path, model: type[M], what: str) -> M:
    try:
        return model.model_validate_json(path.read_text(encoding="utf-8"))
    except ValidationError as error:
        raise ExplainerDataError(f"{what} {render_problems(str(path), error)}") from None


def load_index(path: str | Path) -> Index:
    """Read an index strictly.

    Raises
    ------
    ExplainerDataError
        The file lacks a field of the label, or its parts do not match one another.
    """
    return _read(Path(path), Index, "The index cannot be read.")


def read_part(path: str | Path) -> Part:
    """Read one job's part of an index strictly."""
    return _read(Path(path), Part, "The part of an index cannot be read.")


def write_index(index: Index, path: str | Path) -> Path:
    """Write an index with one line for each state, so that a change shows only what moved."""
    body = index.model_dump(by_alias=True, mode="json")
    lines = []
    for key, value in body.items():
        if isinstance(value, list) and value:
            inner = ",\n  ".join(_compact(each) for each in value)
            lines.append(f" {json.dumps(key)}: [\n  {inner}\n ]")
        else:
            lines.append(f" {json.dumps(key)}: {_compact(value)}")
    target = Path(path)
    target.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8", newline="\n")
    return target


def _compact(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def rounded(value: float) -> float:
    """Return a number to the six figures that the index keeps."""
    return float(f"{value:.6g}")


def file_pin(path: Path) -> FilePin:
    """Return the record of a file as it is on disk."""
    held = path.read_bytes()
    return FilePin(sha256=hashlib.sha256(held).hexdigest(), bytes=len(held))


def scale_of(codes: Codes, held: Sequence[np.ndarray]) -> Scale:
    """Return the range that some states of one file span, its ends moved outwards."""
    import numpy as np

    values = np.concatenate([each[np.isfinite(each)].ravel() for each in held])
    low, high = (float(values.min()), float(values.max())) if values.size else (0.0, 0.0)
    if codes == "signed":
        high = max(abs(low), abs(high))
        low = -high
    if codes == "log" and not low > 0.0:
        raise ExplainerDataError(f"A quantity on a logarithmic scale is {low}. It must be > 0.")
    return Scale(codes=codes, lo=outwards(low, math.floor), hi=outwards(high, math.ceil))


def outwards(value: float, towards: Callable[[float], int]) -> float:
    """Return a number to four figures, rounded by ``math.floor`` or ``math.ceil``."""
    if value == 0.0:
        return 0.0
    digits = 3 - math.floor(math.log10(abs(value)))
    return float(f"{towards(value * 10.0**digits)}e{-digits}")


def encoded(values: np.ndarray, scale: Scale) -> np.ndarray:
    """Return one byte for each value, 0 where there is none; see :class:`Scale`."""
    import numpy as np

    known = np.isfinite(values)
    held = np.where(known, values, scale.hi)
    if scale.codes == "signed":
        size = np.sqrt(np.abs(held) / scale.hi) if scale.hi else np.zeros_like(held)
        # The code of zero is zero's alone, so a slow flow keeps its direction.
        steps = np.where(held == 0.0, 0, np.clip(np.rint(127.0 * size), 1, 127))
        codes = 128 + np.sign(held) * steps
    else:
        low, high = scale.lo, scale.hi
        if scale.codes == "log":
            held, low, high = np.log(held), math.log(low), math.log(high)
        share = (held - low) / (high - low) if high > low else np.zeros_like(held)
        codes = 1 + np.clip(np.rint(254.0 * share), 0, 254)
    return np.where(known, codes, 0).astype(np.uint8)


def decoded(codes: np.ndarray, scale: Scale) -> np.ndarray:
    """Return the values that bytes read back, NaN where there is none."""
    import numpy as np

    found = codes.astype(np.float64)
    if scale.codes == "signed":
        share = (found - 128.0) / 127.0
        values = np.sign(share) * share**2 * scale.hi
    elif scale.codes == "log":
        low, high = math.log(scale.lo), math.log(scale.hi)
        values = np.exp(low + (found - 1.0) / 254.0 * (high - low))
    else:
        values = scale.lo + (found - 1.0) / 254.0 * (scale.hi - scale.lo)
    return np.where(codes == 0, np.nan, values)


def map_of(index: Index, state: StateRecord, quantity: str, folder: Path) -> np.ndarray:
    """Return one map of a state from its file, ``(z, r)``, NaN where the quantity has no value.

    Water at rest reads as zero wherever the file holds no velocity.

    Raises
    ------
    ExplainerDataError
        The state has no solution, or its file does not hold the quantity.
    """
    import numpy as np

    if state.map is None:
        raise ExplainerDataError(f"The state {state.id} has no solution, so it has no maps.")
    number, place = state.map
    file = index.files[number]
    shape = (index.grid.z_nm[1], index.grid.r_nm[1])
    if quantity not in file.scales:
        raise ExplainerDataError(f"The maps of the state {state.id} hold no {quantity}.")
    held = gzip.decompress((folder / file.name).read_bytes())
    size = shape[0] * shape[1]
    start = (list(file.scales).index(quantity) * len(file.states) + place) * size
    codes = np.frombuffer(held, dtype=np.uint8)[start : start + size].reshape(shape)
    return decoded(codes, file.scales[quantity])


def correction_parameters(compiled: Compiled) -> dict[str, dict[str, float | str]]:
    """Return every number of the correction files that the base case names, by set and leaf."""
    electrolyte = compiled.base.electrolyte
    names = {electrolyte.parameters}
    names |= {getattr(electrolyte.corrections, each).model for each in CORRECTION_PROPERTIES}
    beside = compiled.study.base_path().parent
    found: dict[str, dict[str, float | str]] = {}
    for name in sorted(names - {"none"}):
        source = correction_source(name, base=beside)
        held = yaml.safe_load(source.read_text(encoding="utf-8"))
        found[Path(name).stem] = dict(_leaves(held))
    return found


def _leaves(held: FieldValue, path: str = "") -> Iterable[tuple[str, float | str]]:
    if isinstance(held, Mapping):
        for key, value in held.items():
            if key != "notes":
                yield from _leaves(value, f"{path}.{key}" if path else str(key))
    elif isinstance(held, list):
        for at, value in enumerate(held):
            yield from _leaves(value, f"{path}.{at}")
    elif held is not None:
        number = isinstance(held, int | float) and not isinstance(held, bool)
        yield path, float(held) if number else str(held)


def fetched(index: Index, folder: Path, get: Callable[[str], bytes]) -> tuple[Path, ...]:
    """Unpack an index's maps into ``folder``, each archive refused where its digest differs.

    Parameters
    ----------
    get
        Returns the bytes of a file of the release, by its name.
    """
    folder.mkdir(parents=True, exist_ok=True)
    wanted: dict[str, set[str]] = {}
    for file in index.files:
        wanted.setdefault(file.archive, set()).add(file.name)
    written: list[Path] = []
    for pin in index.archives:
        held = get(f"{pin.sha256}.tar")
        found = hashlib.sha256(held).hexdigest()
        if found != pin.sha256:
            raise ExplainerDataError(
                f"The archive {pin.sha256[:12]} of {index.study}'s maps has the digest "
                f"{found[:12]}. It is not the file that was exported."
            )
        with tarfile.open(fileobj=io.BytesIO(held)) as archive:
            for name in sorted(wanted.get(pin.sha256, ())):
                try:
                    member = archive.extractfile(name)
                except KeyError:
                    member = None
                if member is None:
                    raise ExplainerDataError(f"The archive {pin.sha256[:12]} holds no {name}.")
                target = folder / name
                target.write_bytes(member.read())
                written.append(target)
    return tuple(written)


def solver_digest(repository: Path) -> str:
    """Return a digest of all that decides a state's numbers: the solver, and what it runs on.

    It is over the files of ``data/corrections/``, of each folder of ``src/nanopnp/`` but those
    of the shells, the drawings and the checks, and of this exporter, and over the locked
    versions of the solver's libraries and of all that they require.
    """
    package = repository / "src" / "nanopnp"
    folders = [repository / "data" / "corrections"]
    folders += sorted(
        each for each in package.iterdir() if each.is_dir() and each.name not in _NOT_THE_SOLVER
    )
    files = [
        path
        for folder in folders
        for path in sorted(folder.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]
    for pattern in ("explainer*.py", "explainer*/*.py"):
        files += sorted((package / "validation").glob(pattern))
    digest = hashlib.sha256()
    for path in files:
        name = path.relative_to(repository).as_posix()
        # A checkout may end its lines otherwise than the repository does.
        held = path.read_bytes().replace(b"\r\n", b"\n")
        digest.update(f"{name}\0{hashlib.sha256(held).hexdigest()}\n".encode())
    for name, version in _locked(repository / "uv.lock"):
        digest.update(f"{name}\0{version}\n".encode())
    return digest.hexdigest()


def _locked(lock: Path) -> list[tuple[str, str]]:
    packages: dict[str, list[dict[str, Any]]] = {}
    for each in tomllib.loads(lock.read_text(encoding="utf-8")).get("package", []):
        packages.setdefault(str(each["name"]), []).append(each)
    reached: set[str] = set()
    left = [name for name in SOLVER_LIBRARIES if name in packages]
    while left:
        name = left.pop()
        if name in reached:
            continue
        reached.add(name)
        for each in packages.get(name, []):
            left += [str(need["name"]) for need in each.get("dependencies", [])]
    return sorted(
        (name, str(each.get("version", ""))) for name in reached for each in packages[name]
    )


def checked(study: Study, index: Path, repository: Path) -> tuple[list[str], list[str]]:
    """Return what is wrong with a study's committed index, and what is only worth knowing.

    The first list stops a build of the documentation: the index does not read, or its study's
    file or its base case has changed since. The second does not: there is no index yet, or the
    solver has moved.
    """
    if not index.is_file():
        return [], [f"{study.name}: there is no index yet, so its page has no data."]
    try:
        held = load_index(index)
    except ExplainerDataError as error:
        return [str(error)], []
    if held.study != study.name:
        return [f"{index} is the index of {held.study}, not of {study.name}."], []
    if held.computed.study != study.digest:
        return [
            f"{study.name}: {study.source.name} or its base case {study.base.name} has changed "
            "since the data were computed, so the page would describe other data. Undo the change, "
            "or compute the data again."
        ], []
    known = held.confirmed or held.computed
    if known.solver != solver_digest(repository):
        return [], [
            f"{study.name}: the data are not confirmed since {known.version}. The next phase's "
            "close compares them."
        ]
    return [], []


def program_changes(index: Index, compiled: Compiled) -> list[str]:
    """Return what of the program's equations, controls and parameters differs from the index's."""
    found: list[str] = []
    for at, equations in enumerate(compiled.equations):
        then = {str(each["title"]): each for each in index.equations[index.points[at].equations]}
        now = json.loads(json.dumps({line.title: asdict(line) for line in equations}))
        for title in sorted({*then, *now}):
            if title not in then or title not in now:
                found.append(f"The equation {title} is {'new' if title in now else 'gone'}.")
                continue
            before, after = (
                {mark["name"]: mark for mark in side[title]["marks"]} for side in (then, now)
            )
            found += [
                f"The control {name} of {title} has changed."
                for name in sorted({*before, *after})
                if before.get(name) != after.get(name)
            ]
            if any(then[title][key] != now[title][key] for key in ("equation", "defines", "notes")):
                found.append(f"The text of the equation {title} has changed.")
    now_held = correction_parameters(compiled)
    for name in sorted({*index.parameters, *now_held}):
        then_set, now_set = index.parameters.get(name, {}), now_held.get(name, {})
        found += [
            f"The parameter {leaf} of {name} was {then_set.get(leaf, 'absent')} and is "
            f"{now_set.get(leaf, 'absent')}."
            for leaf in sorted({*then_set, *now_set})
            if then_set.get(leaf) != now_set.get(leaf)
        ]
    return list(dict.fromkeys(found))


def compared(index: Index, results: Mapping[str, Outcome]) -> list[str]:
    """Return each state whose status changed, or whose current moved by a share worth a refresh.

    A current's change is relative to the full model's largest species current at the state's
    voltage, or to the state's own where the full model has none.
    """
    found: list[str] = []
    for state in index.states:
        now = results.get(state.id)
        if now is None or state.status == "not computed":
            continue
        off = [index.switches[at].key for at in state.off]
        place = ", ".join(
            f"{path} = {value}" for path, value in index.points[state.point].at.items()
        )
        what = f"{state.id} ({place or 'the base case'}, " + (
            f"without {listed(off)})" if off else "the full model)"
        )
        if now.status != state.status:
            found.append(f"{what} was {state.status} and is {now.status}.")
            continue
        if not state.driven and not now.driven:
            # Nothing drives an ion, as at no voltage, so each current is round-off.
            continue
        largest = max(
            (
                abs(each)
                for each in (index.full(state.point).currents_A or state.currents_A).values()
            ),
            default=0.0,
        )
        for name, current in state.currents_A.items():
            gap = abs(now.currents_A.get(name, math.nan) - current)
            if not gap <= WORTH_IT * largest:
                found.append(
                    f"{what}: the current of {name} was {current * 1e12:.5g} pA and is "
                    f"{now.currents_A.get(name, math.nan) * 1e12:.5g} pA."
                )
    return found
