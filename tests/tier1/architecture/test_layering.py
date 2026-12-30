"""VER-61, the subpackages' import relation, and VER-134 (b) and (c), what no module may import."""

from __future__ import annotations

import ast
import tomllib
from pathlib import Path

import pytest

from nanopnp_dev.findings import ITEM_ID, REPOSITORY
from nanopnp_dev.logs import parse_log, read_items
from nanopnp_dev.modularity import (
    DEFERRED_UPWARD,
    LAYER_ORDER,
    PACKAGE,
    RATCHETS,
    REVIEW_ROW,
    TOOLS,
    UPWARD,
    AcceptedEdge,
    ImportEdge,
    accepted_relation,
    accepted_upward,
    compare,
    component_edges,
    components,
    import_edges,
    measured_relations,
    module_graph,
    node_graph,
    node_of,
    parse_package,
    subpackage_relation,
    upward_edges,
)

CONSTANTS = PACKAGE / "core" / "constants.py"
ANALYTE = PACKAGE / "geometry" / "analyte.py"


def test_ver61_live_relation_equals_the_recorded_layering() -> None:
    comparison = compare(measured_relations(import_edges()), accepted_relation())
    assert comparison.equal, comparison.describe()


@pytest.mark.records
def test_ver61_every_annotated_edge_names_a_finding_of_the_log() -> None:
    modularity = parse_log(REPOSITORY / "records" / "project" / "modularity-findings.md")
    ids = {row.id for row in modularity.rows} | {item.id for item in read_items()}
    recorded = (*accepted_relation(), *(e for r in RATCHETS for e in accepted_upward(ratchet=r)))
    named = {edge.finding for edge in recorded} - {None}
    assert named <= ids, sorted(named - ids)


def test_ver61_every_ratchet_row_names_its_finding() -> None:
    for ratchet in RATCHETS:
        unexplained = [e for e in accepted_upward(ratchet=ratchet) if e.finding is None]
        assert unexplained == [], (ratchet, unexplained)


def test_ver61_the_measurement_adds_no_edge_of_its_own() -> None:
    own = {"nanopnp_dev/modularity.py", "nanopnp_dev/findings.py"}
    assert own <= {module.path for module in parse_package(tools=True)}
    assert [edge for edge in import_edges(tools=True) if edge.path in own] == []


def test_ver61_the_measurement_names_a_review_item_as_the_register_does() -> None:
    assert REVIEW_ROW.pattern == rf"\b{ITEM_ID}\b"


def test_ver61_upward_top_edges_equal_the_recorded_ratchet() -> None:
    comparison = compare({UPWARD: upward_edges(import_edges())}, accepted_upward())
    assert comparison.equal, comparison.describe()
    assert {(edge.source, edge.target) for edge in accepted_upward()} == set()


def test_ver61_a_stage_importing_the_assembler_fails_naming_the_edge() -> None:
    ingest = PACKAGE / "mesh" / "ingest.py"
    text = ingest.read_text(encoding="utf-8")
    line = len(text.splitlines()) + 1
    edges = import_edges(
        sources={"mesh/ingest.py": f"{text}from nanopnp.pipeline.case import resolve\n"}
    )
    comparison = compare({UPWARD: upward_edges(edges)}, accepted_upward())
    assert [pair for _, pair, _ in comparison.added] == [("mesh", "pipeline")]
    message = comparison.describe()
    assert "new upward edge mesh -> pipeline" in message
    assert f"mesh/ingest.py:{line}" in message


def test_ver61_the_base_importing_materials_at_run_time_fails_naming_the_edge() -> None:
    resolved = PACKAGE / "io" / "resolved.py"
    text = resolved.read_text(encoding="utf-8")
    guarded = "    from nanopnp.materials.electrolyte import Electrolyte\n"
    assert guarded in text
    moved = text.replace(guarded, "") + "from nanopnp.materials.electrolyte import Electrolyte\n"
    edges = import_edges(sources={"io/resolved.py": moved})
    assert compare(measured_relations(edges), accepted_relation()).equal
    comparison = compare({UPWARD: upward_edges(edges)}, accepted_upward())
    assert [pair for _, pair, _ in comparison.added] == [("io", "materials")]
    assert "new upward edge io -> materials" in comparison.describe()


def test_ver61_upward_deferred_edges_equal_the_recorded_ratchet() -> None:
    measured = upward_edges(import_edges(), kinds=RATCHETS[DEFERRED_UPWARD])
    accepted = accepted_upward(ratchet=DEFERRED_UPWARD)
    comparison = compare({DEFERRED_UPWARD: measured}, accepted)
    assert comparison.equal, comparison.describe()
    assert {(edge.source, edge.target) for edge in accepted} == set()


def test_ver61_an_annotation_cut_deferred_into_a_function_fails_as_deferred_upward() -> None:
    text = ANALYTE.read_text(encoding="utf-8")
    line = len(text.splitlines()) + 2
    late = "def _late():\n    from nanopnp.mesh.primitives import mesh_cylinder_pore\n"
    deferred = f"{text}{late}"
    edges = import_edges(sources={"geometry/analyte.py": deferred})
    relation = compare(measured_relations(edges), accepted_relation())
    assert [(kind, pair) for kind, pair, _ in relation.added] == [("static", ("geometry", "mesh"))]
    assert compare({UPWARD: upward_edges(edges)}, accepted_upward()).equal
    comparison = compare(
        {DEFERRED_UPWARD: upward_edges(edges, kinds=RATCHETS[DEFERRED_UPWARD])},
        accepted_upward(ratchet=DEFERRED_UPWARD),
    )
    assert [pair for _, pair, _ in comparison.added] == [("geometry", "mesh")]
    message = comparison.describe()
    assert "new deferred_upward edge geometry -> mesh" in message
    assert f"geometry/analyte.py:{line}" in message
    assert "only shrinks" in message
    assert "a deferred import is not a cut" in message


def test_ver61_accepted_upward_refuses_an_unknown_ratchet() -> None:
    with pytest.raises(ValueError, match="'edges' is not a ratchet"):
        accepted_upward(ratchet="edges")


def test_ver61_the_layer_order_places_every_subpackage_once() -> None:
    assert len(set(LAYER_ORDER)) == len(LAYER_ORDER)
    assert set(LAYER_ORDER) == {node_of(module.name) for module in parse_package()}


def test_ver61_an_annotation_cut_returning_to_module_scope_fails_as_upward() -> None:
    text = ANALYTE.read_text(encoding="utf-8")
    line = len(text.splitlines()) + 1
    restored = f"{text}from nanopnp.mesh.primitives import mesh_cylinder_pore\n"
    edges = import_edges(sources={"geometry/analyte.py": restored})
    relation = compare(measured_relations(edges), accepted_relation())
    assert [(kind, pair) for kind, pair, _ in relation.added] == [("static", ("geometry", "mesh"))]
    comparison = compare({UPWARD: upward_edges(edges)}, accepted_upward())
    assert [pair for _, pair, _ in comparison.added] == [("geometry", "mesh")]
    message = comparison.describe()
    assert "new upward edge geometry -> mesh" in message
    assert f"geometry/analyte.py:{line}" in message
    # The ratchet only shrinks, so its diagnostic must not offer recording the edge.
    assert "only shrinks" in message
    assert "record the edge" not in message


def test_ver61_an_unplaced_subpackage_is_refused_naming_it() -> None:
    edges = (ImportEdge("nanopnp.core.x", "nanopnp.extra.y", "top", 1, "core/x.py"),)
    with pytest.raises(ValueError, match="extra has no place in the layer order"):
        upward_edges(edges)


def test_ver61_accepted_upward_refuses_a_repeated_row(tmp_path: Path) -> None:
    path = tmp_path / "layering.yaml"
    row = "  - {from: mesh, to: io, finding: MOD-04}\n"
    path.write_text(f"upward:\n{row}{row}", encoding="utf-8")
    with pytest.raises(ValueError, match="upward edge 2 repeats mesh -> io"):
        accepted_upward(path)


def test_ver61_top_level_module_imports_are_acyclic() -> None:
    edges = import_edges(tools=True)
    assert any(edge.source.startswith(f"{TOOLS}.") for edge in edges)
    assert components(module_graph(edges, {"top"}, packages=True)) == ()
    assert components(node_graph(subpackage_relation(import_edges(), {"top"}))) == ()


def test_ver61_a_cycle_between_two_development_tools_is_found() -> None:
    sources = {
        f"{TOOLS}/one.py": "from nanopnp_dev.two import b\n",
        f"{TOOLS}/two.py": "import nanopnp.core.constants\nfrom nanopnp_dev import one\n",
    }
    edges = import_edges(sources=sources, tools=True)
    assert (
        ImportEdge(f"{TOOLS}.two", "nanopnp.core.constants", "top", 1, f"{TOOLS}/two.py") in edges
    )
    graph = module_graph(edges, {"top"}, packages=True)
    assert components(graph) == ((f"{TOOLS}.one", f"{TOOLS}.two"),)


def test_ver61_top_subpackage_cycle_is_detected_naming_components() -> None:
    text = ANALYTE.read_text(encoding="utf-8")
    restored = f"{text}from nanopnp.mesh.primitives import mesh_cylinder_pore\n"
    edges = import_edges(sources={"geometry/analyte.py": restored})
    sccs = components(node_graph(subpackage_relation(edges, {"top"})))
    assert sccs == (("geometry", "mesh"),)


def test_ver61_a_cycle_through_a_package_init_is_a_cycle() -> None:
    edges = (
        ImportEdge("nanopnp.a.m", "nanopnp.b.n", "top", 1, "a/m.py"),
        ImportEdge("nanopnp.b", "nanopnp.b.k", "top", 1, "b/__init__.py"),
        ImportEdge("nanopnp.b.k", "nanopnp.a.m", "top", 1, "b/k.py"),
        ImportEdge("nanopnp.b.k", "nanopnp.b.n", "top", 2, "b/k.py"),
    )
    assert components(module_graph(edges, {"top"})) == ()
    graph = module_graph(edges, {"top"}, packages=True)
    assert graph["nanopnp.a.m"] == {"nanopnp.b.n", "nanopnp.b"}
    # ``b.k`` reaches ``a``'s ``__init__`` on the way to ``a.m``, but not its own ``b``'s.
    assert graph["nanopnp.b.k"] == {"nanopnp.a", "nanopnp.a.m", "nanopnp.b.n"}
    assert components(graph) == (("nanopnp.a.m", "nanopnp.b", "nanopnp.b.k"),)


def test_ver61_upward_import_fails_naming_edge_module_and_line() -> None:
    text = CONSTANTS.read_text(encoding="utf-8")
    line = len(text.splitlines()) + 1
    edges = import_edges(sources={"core/constants.py": f"{text}import nanopnp.gui\n"})
    comparison = compare(measured_relations(edges), accepted_relation())
    assert not comparison.equal
    assert [(relation, pair) for relation, pair, _ in comparison.added] == [
        ("static", ("core", "gui"))
    ]
    message = comparison.describe()
    assert "core -> gui" in message
    assert f"core/constants.py:{line}" in message
    assert "modularity-layering.yaml" in message


def test_ver61_recorded_edge_without_an_import_fails_as_removed() -> None:
    accepted = (*accepted_relation(), AcceptedEdge("symmetry", "gui", "static"))
    comparison = compare(measured_relations(import_edges()), accepted)
    assert comparison.removed == (("static", ("symmetry", "gui")),)
    assert "removed static edge symmetry -> gui" in comparison.describe()


def test_ver61_accepted_relation_refuses_a_repeated_row(tmp_path: Path) -> None:
    path = tmp_path / "layering.yaml"
    row = "  - {from: io, to: core, relation: static, finding: null}\n"
    path.write_text(f"edges:\n{row}{row}", encoding="utf-8")
    with pytest.raises(ValueError, match="edge 2 repeats io -> core"):
        accepted_relation(path)


SYNTHETIC = {
    "__init__.py": '"""Root; ``nanopnp.y.n`` in a docstring is not an edge."""\n',
    "x/__init__.py": "",
    "x/m.py": (
        "from __future__ import annotations\n"  # 1
        "from typing import TYPE_CHECKING\n"  # 2
        "import nanopnp.y.n\n"  # 3
        "if TYPE_CHECKING:\n"  # 4
        "    from nanopnp.z import w\n"  # 5
        "try:\n"  # 6
        "    from ..z.w import thing\n"  # 7
        "except ImportError:\n"  # 8
        "    pass\n"  # 9
        "def f() -> None:\n"  # 10
        '    """Names nanopnp.y.n, as text."""\n'  # 11
        "    from nanopnp.z.w import thing\n"  # 12
        'TARGET = "nanopnp.y.n:thing"\n'  # 13
        'MISSING = "nanopnp.y.absent"\n'  # 14
    ),
    "y/__init__.py": "",
    "y/n.py": "thing = 1\n",
    "z/__init__.py": "",
    "z/w.py": "thing = 2\n",
}
"""Three subpackages; ``x/m.py`` imports in every kind, its line numbers written by hand."""


def test_ver61_classifier_assigns_each_kind_by_hand(tmp_path: Path) -> None:
    for relative, text in SYNTHETIC.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    edges = set(import_edges(tmp_path))
    assert edges == {
        ImportEdge("nanopnp.x.m", "nanopnp.y.n", "top", 3, "x/m.py"),
        ImportEdge("nanopnp.x.m", "nanopnp.z.w", "typing", 5, "x/m.py"),
        ImportEdge("nanopnp.x.m", "nanopnp.z.w", "top", 7, "x/m.py"),
        ImportEdge("nanopnp.x.m", "nanopnp.z.w", "deferred", 12, "x/m.py"),
        ImportEdge("nanopnp.x.m", "nanopnp.y.n", "string", 13, "x/m.py"),
    }
    relations = measured_relations(edges)
    assert set(relations["static"]) == {("x", "y"), ("x", "z")}
    assert set(relations["string"]) == {("x", "y")}


def test_ver61_components_match_a_graph_solved_by_hand() -> None:
    graph = {
        "a": {"b"},
        "b": {"c"},
        "c": {"a", "d"},
        "d": {"e"},
        "e": {"d"},
        "f": {"a"},
        "g": set(),
    }
    assert components(graph) == (("a", "b", "c"), ("d", "e"))
    edge = ImportEdge("nanopnp.a", "nanopnp.b", "top", 1, "a.py")
    relation = {
        ("a", "b"): (edge, ImportEdge("nanopnp.a", "nanopnp.b", "top", 2, "a.py")),
        ("b", "c"): (ImportEdge("nanopnp.b", "nanopnp.c", "top", 1, "b.py"),),
        ("c", "a"): (ImportEdge("nanopnp.c", "nanopnp.a", "top", 1, "c.py"),),
        ("c", "d"): (ImportEdge("nanopnp.c", "nanopnp.d", "top", 1, "c.py"),),
    }
    assert component_edges(("a", "b", "c"), relation) == (
        ("b", "c", 1),
        ("c", "a", 1),
        ("a", "b", 2),
    )


WEB = "nanopnp.gui.web"
WORKBENCH = "nanopnp.gui.workbench"


def _upward(edges: tuple[ImportEdge, ...]) -> set[tuple[str, str, int]]:
    """Return each import of the workbench by a view-model: its file, its kind and its line."""
    return {
        (edge.path, edge.kind, edge.line)
        for edge in edges
        if (edge.source == WEB or edge.source.startswith(f"{WEB}."))
        and (edge.target == WORKBENCH or edge.target.startswith(f"{WORKBENCH}."))
    }


def test_ver134_b_no_view_model_imports_the_workbench_that_serves_it() -> None:
    edges = import_edges()
    assert sum(edge.source.startswith(f"{WEB}.") for edge in edges) > 200
    assert _upward(edges) == set()


@pytest.mark.parametrize("module", ["route", "__init__"])
@pytest.mark.parametrize(
    ("added", "kind"),
    [
        ("from nanopnp.gui.workbench.interface import Context\n", "top"),
        ("def late():\n    from nanopnp.gui.workbench import app\n", "deferred"),
        (
            "if TYPE_CHECKING:\n    from nanopnp.gui.workbench.interface import Context\n",
            "typing",
        ),
    ],
    ids=["module", "function", "annotation"],
)
def test_ver134_b_an_import_of_the_workbench_is_found_in_each_place(
    added: str, kind: str, module: str
) -> None:
    path = f"gui/web/{module}.py"
    text = (PACKAGE / path).read_text(encoding="utf-8")
    line = len(text.splitlines()) + len(added.splitlines())
    edges = import_edges(sources={path: f"{text}{added}"})
    assert _upward(edges) == {(path, kind, line)}


AGENT = {"agent", "api", "core"}


def _past_api(edges: tuple[ImportEdge, ...]) -> set[tuple[str, str, int]]:
    """Return each import by the agent of what lies below ``api``: its file, kind and line."""
    return {
        (edge.path, edge.kind, edge.line)
        for edge in edges
        if node_of(edge.source) == "agent" and node_of(edge.target) not in AGENT
    }


def test_ver139_b_no_action_reaches_past_the_librarys_interface() -> None:
    edges = import_edges()
    assert {node for edge in edges if edge.nodes[0] == "agent" for node in edge.nodes} == AGENT
    assert _past_api(edges) == set()


@pytest.mark.parametrize(
    ("added", "kind"),
    [
        ("from nanopnp.io.project import read_project\n", "top"),
        ("def late():\n    from nanopnp import Project\n", "deferred"),
        ("if TYPE_CHECKING:\n    from nanopnp.sweep.plan import Point\n", "typing"),
    ],
    ids=["module", "function", "annotation"],
)
def test_ver139_b_an_import_past_the_librarys_interface_is_found(added: str, kind: str) -> None:
    path = "agent/actions/base.py"
    text = (PACKAGE / path).read_text(encoding="utf-8")
    line = len(text.splitlines()) + len(added.splitlines())
    edges = import_edges(sources={path: f"{text}{added}"})
    assert _past_api(edges) == {(path, kind, line)}


def _named_tools(text: str) -> list[int]:
    """Return the line of each import of ``nanopnp_dev`` and of each string that names it."""
    lines = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            named = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            named = [node.module or ""]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            named = [node.value]
        else:
            continue
        lines += [node.lineno for name in named if TOOLS in name]
    return lines


def test_ver134_c_no_module_of_the_library_names_the_development_tools() -> None:
    sources = sorted(PACKAGE.rglob("*.py"))
    assert len(sources) > 200
    found = {
        path.relative_to(PACKAGE).as_posix(): lines
        for path in sources
        if (lines := _named_tools(path.read_text(encoding="utf-8")))
    }
    assert found == {}


@pytest.mark.parametrize(
    "added",
    [
        "from nanopnp_dev.modularity import surface",
        "import nanopnp_dev.modularity",
        "from nanopnp_dev import modularity",
        "def late():\n    import nanopnp_dev",
        'TARGET = "nanopnp_dev.modularity:surface"',
        'WHERE = f"src/nanopnp_dev/{TARGET}"',
    ],
    ids=["from", "import", "package", "deferred", "string", "f-string"],
)
def test_ver134_c_an_import_or_a_string_naming_the_tools_is_found(added: str) -> None:
    text = CONSTANTS.read_text(encoding="utf-8")
    assert _named_tools(f"{text}{added}\n") == [len(text.splitlines()) + len(added.splitlines())]


def test_ver134_c_no_distribution_carries_the_development_tools() -> None:
    config = tomllib.loads((REPOSITORY / "pyproject.toml").read_text(encoding="utf-8"))
    targets = config["tool"]["hatch"]["build"]["targets"]
    assert targets["wheel"]["packages"] == ["src/nanopnp"]
    assert f"src/{TOOLS}" in targets["sdist"]["exclude"]
