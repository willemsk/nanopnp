"""Each number in the assistant's text, linked to what holds it or marked (VER-151)."""

# ruff: noqa: RUF001 - the signs that a text may hold are what is tested

from __future__ import annotations

import json
import random
import re
import unicodedata
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.agent.actions.reading import results_document
from nanopnp.agent.chat.numbers import (
    RESULTS,
    Had,
    Now,
    Part,
    Source,
    checked,
    named_by,
    results_value,
)
from nanopnp.api.results import RunData, compare_runs
from nanopnp.sweep.collect import read_dataset
from tests.tier1.agent.test_agent_actions import STUDY, Solved, asked, shelf, solved
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, tube

__all__ = ["shelf", "solved", "tube"]

RUN = "runs/tube/2ee5aa57b58e"

HAD = {
    "a1": Had(
        "read_run",
        {
            "run": RUN,
            "record": {
                "quantities": {
                    "current_A": -4.8e-11,
                    "currents_A": {"Na+": -3.1e-11},
                    "tolerance": 0.001,
                    "converged": True,
                    "label": "4.8",
                    "unread": float("nan"),
                }
            },
            "state": "solved",
        },
    ),
    "a2": Had("forecast_study", {"study": "tube", "points": 4, "timed": {"seconds": 12.5}}),
}
"""Two answers, of which the first alone holds numbers of a run."""

CURRENT = "[[a1/record/quantities/current_A]]"

NAMES = {"study/100mV", "100mV", "-50mV", "run2", RUN, "current_A", "x2.radius_nm"}
"""The names that the conversation has met. Two of them read as a number on their own."""


def _never(item: str, path: str, field: str) -> object:
    raise AssertionError(f"{item} was asked for {path}, and a run's number does not change.")


def _parts(text: str) -> tuple[Part, ...]:
    return checked(text, HAD, NAMES, _never)


def _drawn(parts: tuple[Part, ...]) -> str:
    # The text with each marked part between ⟦ and ⟧, and each linked one between ⟪ and ⟫.
    around = {"text": ("", ""), "marked": ("⟦", "⟧"), "linked": ("⟪", "⟫")}
    return "".join(f"{around[part.kind][0]}{part.text}{around[part.kind][1]}" for part in parts)


@pytest.mark.parametrize(
    "drawn",
    [
        # Signs, of both kinds, and none where a hyphen joins words.
        "It is ⟦\u22120.05 V⟧, or ⟦-50 mV⟧, and not ⟦+3⟧.",
        "About ⟦~5 nm⟧, ⟦± 0.2⟧ and ⟦minus 5 nm⟧.",
        # Powers of ten.
        "⟦1.2e-9 A⟧, ⟦1.2 × 10⁻⁹ A⟧, ⟦1.2 \\times 10^{-9} A⟧ and ⟦10⁻⁹⟧.",
        "⟦1.2E\u22129⟧ and ⟦1.2 x 10^-9⟧ and ⟦1.2·10**-9⟧",
        # Ranges.
        "From ⟦5 to 10 nm⟧, ⟦5–10 nm⟧, ⟦5 nm - 10 nm⟧, ⟦\u22120.1 V to +0.1 V⟧.",
        "On ⟦2026-12-30⟧ and at ⟦5 ± 2 pA⟧",
        # Percentages and factors.
        "⟦12 %⟧, ⟦12.5%⟧, ⟦5 percent⟧, a ⟦10-fold⟧ rise, ⟦3x⟧ and ⟦2nd⟧.",
        # Units, with and without a space, and none where a word follows.
        "⟦100mV⟧, ⟦20 °C⟧, ⟦1 mol/L⟧, ⟦0.02 C m⁻²⟧, ⟦5 nm²⟧, ⟦3 V/nm⟧, ⟦2 nanometres⟧",
        "⟦5⟧ as shown, ⟦5⟧ e.g. here, ⟦4⟧ studies, ⟦2\u202fnA⟧",
        # Decimal commas, thousands and fractions.
        "⟦0,05 V⟧, ⟦1,000,000⟧, ⟦1\u202f000 nm⟧, ⟦1'000⟧, ⟦1/2⟧, ⟦½⟧, ⟦2½ nm⟧, ⟦.5⟧",
        # Digits of another script, and characters that no pattern knows.
        "⟦٣٫٥⟧ and ⟦५⟧ and ⟦𝟓⟧, area nm⟦²⟧, chapter ⟦Ⅳ⟧, step ⟦①⟧",
        # Number words, and no word that only holds one.
        "⟦Two⟧ runs, ⟦twenty-five nanometres⟧, ⟦one hundred and five⟧, ⟦half⟧ of it, ⟦a third⟧",
        "⟦Twice⟧ as high, ⟦doubled⟧, ⟦tenfold⟧, a ⟦dozen⟧, ⟦two and a half⟧, ⟦two⟧ and ⟦three⟧",
        "⟦one volt⟧, ⟦one million⟧, ⟦zero⟧ and ⟦one point five nm⟧, ⟦two thirds⟧",
        "One run often weighs none, someone in the network, a tension, a manifold, the third.",
        # Dutch ones, and no "een" that is an article.
        "De ⟦twee⟧ routes, ⟦vijfentwintig⟧ punten, ⟦tweeëndertig⟧, ⟦één⟧ run, ⟦drie nanosiemens⟧",
        "De stroom ⟦verdubbelt⟧, ⟦anderhalf⟧ keer, ⟦een derde⟧, de ⟦helft⟧, ⟦tweehonderd⟧",
        "Een run is een oplossing, ten opzichte van de eerste, ten minste achteraf, de tweede.",
        "⟦Zestig⟧ van de ⟦tien⟧. Of the ⟦ten⟧ runs, ⟦ten nanometres⟧.",
        "⟦Driekwart⟧ of ⟦tweederde⟧, ⟦Eén⟧ van de ⟦honderdeen⟧, een ⟦tiental⟧, ⟦tweeënhalf uur⟧",
        "⟦Halveren⟧ of een ⟦halvering⟧, ⟦vertienvoudigd⟧ en ⟦vijf ampère⟧, ⟦min vijf procent⟧",
        "De vijftiende, ten tijde van, ten goede, ten grondslag, het aantal en nu eenmaal.",
        # A table, and code.
        "| bias | current |\n|---|---|\n| ⟦50 mV⟧ | ⟦\u22121.2 nA⟧ |",
        "```\nbias_V = ⟦0.05⟧\n⟦1⟧. x\n```",
        # Names: in backticks and met before, as themselves; else their digits are marked.
        "`study/100mV` ran as `run2`, and `x2.radius_nm` is set.",
        "`⟦100mV⟧` and `⟦-50mV⟧` read as numbers, and run⟦2⟧ and `run⟦3⟧` were not met.",
        "A 2D model of H2O and 3D, and ⟦\u22123⟧Ds or ⟦5⟧Ds.",
        # A linked number, and what beside it would change what it says.
        f"The current is ⟪{CURRENT}⟫.",
        f"⟦\u2212⟧⟪{CURRENT}⟫, ⟦minus⟧ ⟪{CURRENT}⟫, and ⟪{CURRENT}⟫ ⟦%⟧",
        f"- ⟪{CURRENT}⟫ ⟦nA⟧ of ⟦-48 pA⟧\n- **⟪{CURRENT}⟫** × ⟦10⁻³⟧",
        f"⟦min⟧ ⟪{CURRENT}⟫, een ⟦negatieve⟧ ⟪{CURRENT}⟫, ⟪{CURRENT}⟫ ⟦procent⟧",
        f"⟪{CURRENT}⟫ ⟦ampère⟧ en ⟪{CURRENT}⟫ ⟦uur⟧",
        f"⟪`{CURRENT}`⟫",
        "⟪[[a1/record/quantities/currents_A/Na+]]⟫",
        # References to no number of a run or a setting.
        "⟦[[a9/record/quantities/current_A]]⟧, ⟦[[a1/record/quantities/gone]]⟧, ⟦[[a1]]⟧",
        "⟦[[a1/record/quantities/label]]⟧ ⟦[[a1/record/quantities/converged]]⟧",
        "⟦[[a1/record/quantities/unread]]⟧ ⟦[[a1/record/quantities]]⟧ ⟦[[a1/state]]⟧",
        "⟦[[a2/points]]⟧ and ⟦[[a2/timed/seconds]]⟧ of a forecast",
        "[[a⟦1⟧/record/quantities/current_A] was cut short",
    ],
)
def test_ver151_a_each_number_of_a_text_is_linked_or_marked_as_written(drawn: str) -> None:
    text = re.sub("[⟦⟧⟪⟫]", "", drawn)
    assert _drawn(_parts(text)) == drawn
    assert "".join(part.text for part in _parts(text)) == text


@pytest.mark.parametrize(
    ("text", "drawn"),
    [
        ("1. Read it.\n2. Set 5 nm.\n   10) Run.", "- Read it.\n- Set ⟦5 nm⟧.\n   - Run."),
        # Within a paragraph this is a number and no marker of a list.
        ("The current is\n20. That is all.", "The current is\n⟦20⟧. That is all."),
        ("![48 pA](https://x.org/1.png) is shown", "⟦48 pA⟧ is shown"),
        (f"[Run {CURRENT}](https://x.org/a(1)) and [b](c)", f"Run ⟪{CURRENT}⟫ and b"),
        ("[![5](a)](b)", "⟦5⟧"),
        ('[the paper](<a b> "of 2020") says', "the paper says"),
        # Neither of these is a link, and the number stays.
        ("At [KCl](1 M) it is higher", "At [KCl](⟦1 M⟧) it is higher"),
        ("`rows[0](5)`\n```\nrows[0](5)\n```", "`rows[⟦0⟧](⟦5⟧)`\n```\nrows[⟦0⟧](⟦5⟧)\n```"),
    ],
)
def test_ver151_a_a_list_gets_dashes_and_a_link_its_words(text: str, drawn: str) -> None:
    assert _drawn(_parts(text)) == drawn


PIECES = (
    *("\u22120.05 V", "-50 mV", "1.2e-9 A", "1.2 × 10⁻⁹", "1.2 \\times 10^{-9}", "5–10 nm", "12 %"),
    *("100mV", "20 °C", "0,05", "1 000 000", "1/2", "½", "٣٫٥", "५", "nm²", "Ⅳ", "①", "𝟓", "10^3"),
    *(
        "two",
        "one volt",
        "twice",
        "twee",
        "één",
        "verdubbelt",
        "ten opzichte",
        "1. ",
        "\n2. ",
        "\n- ",
        "\n\n3) ",
        "| 7 | 8 |",
        "`x = 9`",
        "```",
    ),
    *(
        "`study/100mV`",
        "`run2`",
        "`100mV`",
        "run2",
        "2D",
        "H2O",
        "the bias",
        "**",
        "`",
        "[",
        "](4)",
    ),
    *(CURRENT, "[[a1/record/quantities/gone]]", "[[a2/points]]", "[[a", "]]", "-", "~", "/", "."),
)


def test_ver151_b_no_digit_of_a_text_drawn_at_random_stands_outside_a_part_or_a_name() -> None:
    draw = random.Random(151)
    linked = 0
    for _ in range(500):
        text = "".join(
            draw.choice(PIECES) + draw.choice((" ", " ", "", "\n"))
            for _ in range(draw.randint(1, 25))
        )
        parts = _parts(text)
        linked += sum(part.kind == "linked" for part in parts)
        for part in parts:
            assert (part.kind == "linked") == (part.value is not None) == (part.of is not None)
            if part.kind == "linked":
                assert part.text.strip("`") == CURRENT and part.value == -4.8e-11
        plain = "\0".join(part.text for part in parts if part.kind == "text")
        for name in ("`study/100mV`", "`run2`", "2D", "H2O"):
            plain = plain.replace(name, "")
        left = [each for each in plain if unicodedata.category(each).startswith("N")]
        assert not left, f"{left} stand unmarked in {text!r}"
    assert linked > 100


def _had(root: Path, action: str, given: dict[str, Any]) -> Had:
    outcome = asked(root, action, given)
    assert outcome.status == "done", outcome.message
    return Had(action, json.loads(json.dumps(outcome.payload)))


def _now(root: Path) -> Now:
    # What the project's files hold, as the workbench reads it for a setting's number.
    def now(item: str, path: str, field: str) -> object:
        project = Project.open(root, index=False)
        if item == RESULTS:
            return results_value(results_document(project.results.read()), path)
        kind, _, name = item.partition("/")
        if name not in project.items(kind):  # type: ignore[arg-type]
            return None
        if kind != "study":
            return project.value(kind, name, path)  # type: ignore[arg-type]
        if path.startswith("variables."):
            held = project.studies.case(name).variables.get(path.removeprefix("variables."))
            return None if held is None else dict(held).get(field)
        found = [value for value in project.studies.values(name) if value.path == path]
        return getattr(found[0], field) if found else None

    return now


def _one(root: Path, had: dict[str, Had], reference: str) -> Part:
    (part,) = checked(f"[[{reference}]]", had, (), _now(root))
    return part


def test_ver151_c_a_linked_number_is_the_stored_one_and_names_its_run_or_item(
    solved: Solved,
) -> None:
    given, root, (first, second) = solved.arguments(), solved.root, solved.runs
    had = {
        "a1": _had(root, "read_run", given["read_run"]),
        "a2": _had(root, "compare_runs", given["compare_runs"]),
        "a3": _had(root, "read_sweep", given["read_sweep"]),
        "a4": _had(root, "read_item", given["read_item"]),
        "a5": _had(root, "read_item", {"item": f"continuum/{TUBE}"}),
        "a6": _had(root, "read_results", {}),
        "a7": _had(root, "read_item", {"item": f"physics/{TUBE}"}),
    }
    record = RunData.open(root / first).record.document()
    library = compare_runs(RunData.open(root / first), RunData.open(root / second))
    dataset: Any = read_dataset(root / solved.sweep).summary
    row = dataset["rows"][1]
    point = Path(row["directory"]).relative_to(root).as_posix()
    quantity = library.quantities[0]
    of_first, of_both = (Source(kind="run", names=each) for each in ((first,), (first, second)))
    study, rows = Source(kind="item", names=(STUDY,), path=BIAS), had["a4"].data["values"]  # type: ignore[index]
    assert len(rows) > 1 and {BIAS, "charge.ph"} < {value["path"] for value in rows}
    norms = "field_norms"
    expected: dict[str, tuple[object, str | None, Source]] = {
        "a1/record/quantities/bias_V": (record["quantities"]["bias_V"], "volt", of_first),
        f"a1/record/{norms}/potential/l2": (record[norms]["potential"]["l2"], None, of_first),
        "a1/trust/charge_conservation/values/boundary_ring/r_nm": (5.2, "nanometer", of_first),
        "a2/quantities/0/left": (quantity.first, "volt", of_first),
        "a2/quantities/0/right": (quantity.second, "volt", Source(kind="run", names=(second,))),
        "a2/quantities/0/relative_difference": (quantity.share, None, of_both),
        "a2/case/0/left": (library.case[0][1], "volt", of_first),
        f"a3/dataset/rows/{row['id']}/quantities/bias_V": (
            row["quantities"]["bias_V"],
            "volt",
            Source(kind="run", names=(point,)),
        ),
        f"a3/points/{row['id']}/assignments/{BIAS}": (
            0.02,
            "volt",
            Source(kind="run", names=(point,)),
        ),
        "a3/dataset/seconds": (
            dataset["seconds"],
            "second",
            Source(kind="sweep", names=(solved.sweep,)),
        ),
        f"a4/values/{BIAS}/value": (0.03, "volt", study),
        f"a4/values/{BIAS}/model": (0.05, "volt", study),
        "a4/values/charge.ph/value": (
            7.5,
            None,
            Source(kind="item", names=(STUDY,), path="charge.ph"),
        ),
        "a4/variables/width/value": (
            2.0,
            "nanometer",
            Source(kind="item", names=(STUDY,), path="variables.width"),
        ),
        "a5/changes/geometry.reservoir.radius_nm/value": (
            30.0,
            "nanometer",
            Source(kind="item", names=(f"continuum/{TUBE}",), path="geometry.reservoir.radius_nm"),
        ),
        "a6/results/cuts/0/at_nm": (
            0.0,
            "nanometer",
            Source(kind="results", names=(RESULTS,), path="cuts/axis/at_nm"),
        ),
        "a7/changes/physics.solid_permittivities/value/protein": (
            20.0,
            None,
            Source(kind="item", names=(f"physics/{TUBE}",), path="physics.solid_permittivities"),
        ),
    }
    for reference, (value, unit, of) in expected.items():
        part = _one(root, had, reference)
        assert (part.kind, part.value, part.unit, part.of) == ("linked", value, unit, of), reference
        assert not part.changed, reference
        # Written out and read again, as the conversation's file keeps it.
        assert Part.model_validate_json(part.model_dump_json()) == part


def test_ver151_c_a_number_whose_unit_stands_elsewhere_is_not_linked_without_it() -> None:
    estimate = {
        "quantity": "currents_A.Na+",
        "value": 1.0,
        "bar": 0.1,
        "order": 2.0,
        "elements": [90],
    }
    deviation = {"path": "charge.exclusion_offset_nm", "value": 0.2}
    quantities = [{"name": "currents_A.Na+", "left": 1.0, "right": 2.0}]
    case = [{"path": "numerics.planes_nm.0", "left": 1.0, "right": 2.0}]
    had = {
        "a1": Had(
            "read_run",
            {
                "run": RUN,
                "record": {"stages": [{"seconds": 0.5, "built_seconds": 1.5}]},
                "trust": {
                    "mesh_error": {"values": {"sweeps": [{"entries": [estimate]}]}},
                    "deviations": {"values": {"switches": [deviation]}},
                },
            },
        ),
        "a2": Had(
            "compare_runs", {"left": RUN, "right": RUN, "quantities": quantities, "case": case}
        ),
        "a3": Had("read_sweep", {"sweep": "sweeps/a", "dataset": {"mesh_error": [estimate]}}),
    }
    entry = "a1/trust/mesh_error/values/sweeps/0/entries/0"
    for reference, unit in {
        f"{entry}/value": "ampere",
        f"{entry}/bar": "ampere",
        f"{entry}/order": None,
        f"{entry}/elements/0": None,
        "a1/trust/deviations/values/switches/0/value": "nanometer",
        "a1/record/stages/0/seconds": "second",
        "a1/record/stages/0/built_seconds": "second",
        "a2/quantities/0/left": "ampere",
        "a2/case/0/right": "nanometer",
        "a3/dataset/mesh_error/0/bar": "ampere",
    }.items():
        (part,) = checked(f"[[{reference}]]", had, (), _never)
        assert (part.kind, part.unit) == ("linked", unit), reference


def test_ver151_c_an_entry_that_is_counted_wrongly_gives_no_number_of_another_one() -> None:
    # As the trial's model did: the mesh's 5.0 was written as the salt concentration.
    values = [
        {"path": "charge.ph", "name": "pH", "unit": "dimensionless", "value": 7.5},
        {"path": "numerics.mesh.size_scale", "name": "size_scale", "unit": "", "value": 5.0},
        {"path": "electrolyte.concentration_M", "name": "salt", "unit": "molar", "value": 0.3},
    ]
    estimates = [
        {"quantity": "current_A", "value": 1.0, "order": 2.0, "elements": [90, 180]},
        {"quantity": "conductance_S", "value": 3.0, "order": 1.5, "elements": [90, 180]},
    ]
    stages = [{"stage": "mesh", "seconds": 0.8}, {"stage": "solve", "seconds": 1.7}]
    # A sweep over three meshes at two voltages: each quantity stands once for each voltage.
    errors = [
        {"line": line, "quantity": quantity, "value": value}
        for line, quantity, value in (
            ([0, 2, 4], "conductance_S", 1e-10),
            ([0, 2, 4], "current_A", 1e-12),
            ([1, 3, 5], "conductance_S", 2e-10),
            ([1, 3, 5], "current_A", 2e-12),
        )
    ]
    had = {
        "a1": Had("read_item", {"item": "study/tube", "values": values}),
        "a2": Had("read_run", {"run": RUN, "record": {"stages": stages}, "trust": estimates}),
        "a3": Had("read_item", {"item": "study/tube", "values": [values[2], values[2]]}),
        "a4": Had("read_item", {"item": "study/tube", "values": values[2:]}),
        "a5": Had("read_sweep", {"sweep": "sweeps/tube-1", "dataset": {"mesh_error": errors}}),
        "a6": Had("read_sweep", {"sweep": "sweeps/tube-2", "dataset": {"mesh_error": errors[:2]}}),
    }
    for reference, held in {
        "a1/values/electrolyte.concentration_M/value": (0.3, "molar"),
        "a1/values/salt/value": (0.3, "molar"),
        "a4/values/0/value": (0.3, "molar"),
        "a2/record/stages/solve/seconds": (1.7, "second"),
        "a2/trust/conductance_S/value": (3.0, "siemens"),
        # The name of the entry gives its unit to none of the entry's other numbers.
        "a2/trust/conductance_S/order": (1.5, None),
        "a2/trust/conductance_S/elements/1": (180, None),
        "a1/values/1/value": None,
        "a1/values/2/value": None,
        "a1/values/gone/value": None,
        "a2/record/stages/1/seconds": None,
        "a3/values/electrolyte.concentration_M/value": None,
        "a5/dataset/mesh_error/current_A@1-3-5/value": (2e-12, "ampere"),
        "a5/dataset/mesh_error/current_A/value": None,
        "a5/dataset/mesh_error/3/value": None,
        "a6/dataset/mesh_error/current_A/value": (1e-12, "ampere"),
        "a6/dataset/mesh_error/current_A@0-2-4/value": (1e-12, "ampere"),
    }.items():
        (part,) = checked(f"[[{reference}]]", had, (), lambda item, path, field: 0.3)
        assert part.kind == ("marked" if held is None else "linked"), reference
        assert held is None or (part.value, part.unit) == held, reference


def test_ver151_c_a_bound_a_default_a_word_and_a_typed_stored_number_are_marked(
    solved: Solved,
) -> None:
    root, given = solved.root, solved.arguments()
    had = {
        "a1": _had(root, "read_item", {"item": STUDY}),
        "a2": _had(root, "read_item", {"item": f"continuum/{TUBE}"}),
        "a3": _had(root, "read_schema", {"path": "charge.ph"}),
        "a4": _had(root, "forecast_study", given["forecast_study"]),
        "a5": _had(root, "compare_runs", given["compare_runs"]),
        "a6": _had(root, "read_model_use", given["read_model_use"]),
    }
    for reference in (
        "a1/values/charge.ph/high",
        f"a1/values/{BIAS}/own",
        f"a1/values/{BIAS}/unit",
        "a1/values/3/value",
        "a1/values/03/value",
        "a1/values/-1/value",
        "a2/changes/geometry.reservoir.radius_nm/default",
        "a3/high",
        "a4/estimate/runs",
        "a4/points",
        "a4/timed/seconds",
        "a5/deviations/left/physics.model/validated_default",
        "a5/quantities/0/name",
        "a6/layers/0/opacity",
    ):
        assert _one(root, had, reference).kind == "marked", reference
    # The study's own bias, typed.
    (_, typed, _) = checked("It is 0.03 V.", had, (), _now(root))
    assert typed == Part(kind="marked", text="0.03 V")


def test_ver151_c_a_settings_number_changed_since_its_answer_says_so(tube: Tube) -> None:
    root, studies = tube.project.root, tube.project.studies
    studies.set_value(TUBE, BIAS, 0.1)
    before = _had(root, "read_item", {"item": STUDY, "path": BIAS})
    scale = _had(root, "read_item", {"item": f"continuum/{TUBE}", "path": SCALE})
    had = {"a1": before, "a2": scale}
    assert not _one(root, had, "a1/values/0/value").changed

    outcome = asked(root, "set_value", {"item": STUDY, "path": BIAS, "value": 0.05})
    assert outcome.status == "done", outcome.message
    had |= {"a3": _had(root, "read_item", {"item": STUDY, "path": BIAS})}
    old, new = (_one(root, had, f"{name}/values/0/value") for name in ("a1", "a3"))
    assert (old.value, old.changed) == (0.1, True)
    assert (new.value, new.changed) == (0.05, False)

    # The user's own edits count alike, back to the value that was read, and of a model.
    studies.set_value(TUBE, BIAS, 0.1)
    assert not _one(root, had, "a1/values/0/value").changed
    assert _one(root, had, "a3/values/0/value").changed
    tube.project.models.set_value("continuum", TUBE, SCALE, 4.0)
    changed = _one(root, had, "a2/changes/0/value")
    assert (changed.value, changed.changed) == (5.0, True)

    studies.delete(TUBE)
    gone = _one(root, had, "a1/values/0/value")
    assert (gone.kind, gone.value, gone.changed) == ("linked", 0.1, True)


def test_ver153_d_a_linked_number_is_named_by_its_row_or_by_the_way_to_it() -> None:
    had = {
        "a1": Had(
            "compare_runs",
            {
                "quantities": [{"name": "currents_A.Cl-", "left": 1.0, "right": 2.0}],
                "case": [
                    {"path": "boundary_conditions.bias_V", "left": 0.05, "right": 0.1},
                    {"path": "charge.ph", "left": 7.5, "right": 7.0},
                ],
            },
        ),
        "a2": Had(
            "read_run",
            {"record": {"quantities": {"current_A": 1.0, "currents_A": {"Na+": 0.5}}}},
        ),
    }
    named = {
        "[[a1/quantities/0/left]]": "currents_A.Cl-",
        "`[[a1/case/0/right]]`": "boundary_conditions.bias_V",
        # By its name, and by its place as an earlier conversation holds it.
        "[[a1/case/charge.ph/left]]": "charge.ph",
        "[[a1/case/1/left]]": "charge.ph",
        "[[a2/record/quantities/current_A]]": "current_A",
        "[[a2/record/quantities/currents_A/Na+]]": "currents_A.Na+",
        "[[a9/gone/current_A]]": "current_A",
        "1.0": None,
    }
    assert {text: named_by(text, had) for text in named} == named
