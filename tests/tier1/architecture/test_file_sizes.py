"""VER-134 (a): a source file holds at most 1,000 lines, and one listed over it never grows."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests import REPOSITORY

LIMIT = 1000
"""The lines a source file may hold: pylint's default for ``max-module-lines``."""

SOURCES = {
    "src/nanopnp": (".py",),
    "src/nanopnp_dev": (".py",),
    "web/src": (".ts", ".tsx"),
    "web/plugins": (".ts", ".tsx"),
}
"""Each folder whose files the limit holds, with their suffixes."""

OVER = {
    "src/nanopnp/api/project/models.py": 1662,
    "src/nanopnp/api/project/results.py": 1044,
    "src/nanopnp/api/project/runs.py": 1225,
    "src/nanopnp/charge/fields.py": 1226,
    "src/nanopnp/charge/protonation.py": 1500,
    "src/nanopnp/charge/stage.py": 1294,
    "src/nanopnp/geometry/contour.py": 1123,
    "src/nanopnp/geometry/region.py": 1322,
    "src/nanopnp/gui/web/meso.py": 1475,
    "src/nanopnp/gui/web/molview.py": 1239,
    "src/nanopnp/gui/web/physics.py": 1133,
    "src/nanopnp/gui/web/plane.py": 2123,
    "src/nanopnp/gui/web/study.py": 1886,
    "src/nanopnp/gui/workbench/frame.py": 1594,
    "src/nanopnp/gui/workbench/scenes.py": 2539,
    "src/nanopnp/gui/workbench/suites/analysis.py": 4640,
    "src/nanopnp/gui/workbench/suites/continuum.py": 1184,
    "src/nanopnp/gui/workbench/suites/library.py": 1025,
    "src/nanopnp/gui/workbench/suites/meso.py": 2265,
    "src/nanopnp/gui/workbench/suites/molecular.py": 2429,
    "src/nanopnp/gui/workbench/suites/physics.py": 1715,
    "src/nanopnp/gui/workbench/suites/study.py": 3241,
    "src/nanopnp/io/case.py": 1230,
    "src/nanopnp/io/models.py": 1283,
    "src/nanopnp/pipeline/checks.py": 1266,
    "src/nanopnp/pipeline/run.py": 1898,
    "src/nanopnp/plot/data.py": 2390,
    "src/nanopnp/sweep/plan.py": 1156,
    "src/nanopnp/validation/apbs.py": 1487,
    "src/nanopnp/validation/errors.py": 1006,
    "src/nanopnp/validation/explainer_export.py": 1307,
    "src/nanopnp/validation/explainers.py": 1075,
    "src/nanopnp/validation/modularity.py": 1755,
    "web/plugins/views/map/furniture.ts": 1381,
    "web/plugins/views/map/view.ts": 2109,
    "web/plugins/views/molecule/view.ts": 1213,
    "web/plugins/views/plot/view.ts": 1146,
    "web/plugins/views/table/view.ts": 1384,
    "web/src/frame/Form.tsx": 1264,
    "web/src/frame/commands.ts": 1114,
}
"""Each file over the limit with its count of lines. A file may shrink, and its count here follows
it; none is added, and one that moves is listed at its new path."""


def line_counts(root: Path) -> dict[str, int]:
    return {
        path.relative_to(root).as_posix(): len(path.read_bytes().splitlines())
        for folder, suffixes in SOURCES.items()
        for path in sorted((root / folder).rglob("*"))
        if path.suffix in suffixes
    }


def size_faults(counts: dict[str, int], listed: dict[str, int]) -> list[str]:
    faults = [
        f"{path} has {lines} lines, over the limit of {LIMIT}: split it"
        for path, lines in counts.items()
        if lines > LIMIT and path not in listed
    ]
    for path, recorded in listed.items():
        lines = counts.get(path)
        if lines is None:
            faults.append(f"{path} is gone, and OVER lists it with {recorded} lines: remove it")
        elif lines <= LIMIT:
            faults.append(
                f"{path} has {lines} lines and OVER lists {recorded}: it is within the limit of "
                f"{LIMIT}, so remove it from OVER"
            )
        elif lines > recorded:
            faults.append(f"{path} grew from {recorded} lines to {lines}: make the change fit")
        elif lines < recorded:
            faults.append(f"{path} shrank from {recorded} lines to {lines}: set its count in OVER")
    return faults


def test_ver134_a_no_source_file_passes_the_limit_or_outgrows_its_count() -> None:
    counts = line_counts(REPOSITORY)
    unread = [
        folder
        for folder in ("src/nanopnp", "web/src", "web/plugins")
        if not any(path.startswith(f"{folder}/") for path in counts)
    ]
    assert unread == []
    faults = size_faults(counts, OVER)
    assert faults == [], "\n".join(faults)


def _write(root: Path, path: str, lines: int) -> None:
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text("x = 1\n" * lines, encoding="utf-8")


@pytest.mark.parametrize("listed", ["src/nanopnp/a.py", "web/src/frame/a.tsx"])
@pytest.mark.parametrize(
    ("lines", "said"),
    [
        (1201, ("1200", "1201")),
        (1199, ("1200", "1199")),
        (LIMIT, ("1200", "1000")),
        (None, ("1200", "gone")),
    ],
    ids=["grown", "shrunk", "within", "gone"],
)
def test_ver134_a_a_listed_file_off_its_count_is_named_with_both_counts(
    tmp_path: Path, listed: str, lines: int | None, said: tuple[str, str]
) -> None:
    if lines is not None:
        _write(tmp_path, listed, lines)
    (fault,) = size_faults(line_counts(tmp_path), {listed: 1200})
    assert fault.startswith(listed)
    assert all(word in fault for word in said), fault


@pytest.mark.parametrize(
    "path",
    [
        "src/nanopnp/io/new.py",
        "src/nanopnp_dev/new.py",
        "web/src/new.ts",
        "web/plugins/views/map/new.tsx",
    ],
)
def test_ver134_a_an_unlisted_file_one_line_over_the_limit_is_named(
    tmp_path: Path, path: str
) -> None:
    _write(tmp_path, path, LIMIT)
    assert size_faults(line_counts(tmp_path), {}) == []
    _write(tmp_path, path, LIMIT + 1)
    (fault,) = size_faults(line_counts(tmp_path), {})
    assert fault.startswith(f"{path} has 1001 lines")
