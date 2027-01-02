"""The verdicts of the comparison, and the range that they validate."""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Literal, NamedTuple, cast

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.constants import thermal_voltage
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.post.qoi import rectification_ratio
from nanopnp.validation.validated_range import RANGE_SCHEMA, Grid, Line, ValidatedRange
from nanopnp.validation.validated_range import Verdict as Judged
from nanopnp_dev.comparison.accepted import Accepted, read_accepted
from nanopnp_dev.comparison.cases import Pore, case
from nanopnp_dev.comparison.marks import Marks
from nanopnp_dev.comparison.quantities import FLOWS, MARK_OF, RECTIFICATION, REVERSAL, significant
from nanopnp_dev.comparison.sets import (
    ABLATIONS,
    HELD,
    KNOWN,
    SHARDS,
    Key,
    Model,
    expected,
    millivolts,
)
from nanopnp_dev.comparison.shapes import Point, Shard, solved
from nanopnp_dev.comparison.tables import Tables
from nanopnp_dev.reference_index import Point as At

__all__ = [
    "GATING",
    "MEASURED_JUNCTION_V",
    "MEASURED_PERMEABILITY_RATIO",
    "Comparison",
    "Table",
    "Verdict",
    "from_shards",
    "judge",
    "permeability_ratio",
    "validated_range",
]

Table = Literal["VAL-16", "VAL-17", "VAL-10", "measured", "ablation", "reversal"]
Word = Literal["pass", "miss", "accepted", "refused", "held", "missing", "shown"]

GATING: tuple[Table, ...] = ("VAL-16", "VAL-17", "VAL-10")
"""The tables whose misses fail the comparison, unless a ruling accepts them."""

# A measured current's least mark, the uncertainty of the pore's wall (section 7.5's NOTE).
_WALL_SHARE = 0.05

# Franceschini et al., ACS Nano 10, 8394 (2016): a permeability ratio of 1.9 for ClyA-AS between 1 M
# in cis and 0.15 M in trans, over salt bridges. The potential is Table 4 of US patent 10976300 B2.
MEASURED_JUNCTION_V = (11.5e-3, 0.7e-3)
MEASURED_PERMEABILITY_RATIO = 1.9


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Verdict(_Strict):
    """What was found of one quantity at one solve.

    Parameters
    ----------
    reference
        The published or the measured value, in the unit of ours.
    difference, allowed
        Ours less the reference and how far it may be: relative to the reference, or in the
        quantity's unit for a transport number, an excess, a potential and a charge.
    sd
        The standard deviation of a measured rectification.
    item
        The review item that holds a refused solve, or the ruling that accepts a miss.
    """

    table: Table
    model: Model
    concentration_M: float
    bias_V: float
    quantity: str
    verdict: Word
    ours: float | None = None
    reference: float | None = None
    difference: float | None = None
    allowed: float | None = None
    sd: float | None = None
    item: str | None = None

    @property
    def at(self) -> At:
        """The salt and the bias."""
        return (self.concentration_M, self.bias_V)

    @property
    def share(self) -> float:
        """The difference as a share of what is allowed."""
        if self.difference is None or self.allowed is None:
            return 0.0
        return abs(self.difference) / self.allowed


class Comparison(_Strict):
    """A set's solves with every verdict on them.

    Parameters
    ----------
    missing
        Each file or solve that is missing, in words.
    """

    set: str
    commit: str
    points: tuple[Point, ...]
    verdicts: tuple[Verdict, ...]
    missing: tuple[str, ...] = Field(default=())

    def failures(self) -> list[str]:
        """Return in words everything that fails the comparison; empty where it passes.

        A measured current that misses fails nothing, and neither does a miss that a ruling
        accepts or an ablation that was refused.
        """
        failed = [f"missing: {words}" for words in self.missing]
        for found in self.verdicts:
            missed = found.verdict == "miss" and found.table in GATING
            refused = found.verdict == "refused" and found.table != "ablation"
            if missed or refused or found.verdict == "missing":
                failed.append(
                    f"{found.verdict}: {found.quantity} of the {found.model} model at "
                    f"{found.concentration_M:g} M and {millivolts(found.bias_V)} ({found.table})"
                )
        return failed


class _State(NamedTuple):
    """Whether a solve can be judged, and the verdict that stands in where it cannot."""

    word: Word | None
    item: str | None = None


@dataclass(frozen=True)
class _Judge:
    points: Mapping[Key, Point]
    marks: Marks
    tables: Tables
    held: Mapping[Key, str]
    asked: frozenset[Key]

    def state(self, *keys: Key) -> _State:
        """Return the worst state of several solves that a quantity is made of."""
        found = [self._one(key) for key in keys]
        for word in ("missing", "refused", "held"):
            for state in found:
                if state.word == word:
                    return state
        return _State(None)

    def _one(self, key: Key) -> _State:
        if key not in self.points:
            return _State("missing")
        if self.points[key].outcome == "solved":
            return _State(None)
        return _State("held", self.held[key]) if key in self.held else _State("refused")

    def verdict(
        self,
        table: Table,
        key: Key,
        quantity: str,
        state: _State,
        compare: Callable[[], _Compared],
        *,
        judged: bool = True,
    ) -> Verdict:
        """Return the verdict on one quantity; ``compare`` is asked only where it was solved."""
        found = compare() if state.word is None else None
        word = state.word
        if word is None:
            assert found is not None
            word = "shown"
            if judged and found.allowed is not None:
                word = "pass" if found.passes() else "miss"
        return Verdict(
            table=table,
            model=key.model,
            concentration_M=key.concentration_M,
            bias_V=key.bias_V,
            quantity=quantity,
            verdict=word,
            item=state.item,
            **({} if found is None else found._asdict()),
        )

    def value(self, key: Key, name: str) -> float:
        point = self.points[key]
        if name not in point.values:
            raise InvalidValueError(f"The {key.words()} gives no {name}. Solve it again.")
        return point.values[name]

    def against_mark(self, name: str, ours: float, published: float) -> _Compared:
        """Return a value beside the published one, under the quantity's own mark."""
        mark = self.marks.marks[MARK_OF[name]]
        gap = ours - published
        relative = mark.kind == "relative"
        return _Compared(
            ours, published, gap / published if relative else gap, mark.allowed(published)
        )

    # --- the full model --------------------------------------------------------------------

    def full(self, key: Key) -> Iterable[Verdict]:
        state = self.state(key)
        for name, published in self._published(key):
            flow = name in FLOWS
            yield self.verdict(
                "VAL-16" if flow else "VAL-17",
                key,
                name,
                state,
                lambda name=name, published=published: self.against_mark(  # type: ignore[misc]
                    name, self.value(key, name), published
                ),
                judged=not (flow and key.at in KNOWN),
            )
        if key.at in self.tables.measured:
            yield self._measured(key, state)
        reverse = key._replace(bias_V=-key.bias_V)
        if key.bias_V > 0.0 and reverse in self.asked:
            yield from self._rectified(key, reverse)

    def _published(self, key: Key) -> Iterable[tuple[str, float]]:
        flows = self.tables.flows["full"].get(key.at, {})
        yield from ((name, flows[name]) for name in FLOWS if name in flows)
        yield from self.tables.averages.get(key.at, {}).items()

    def _measured(self, key: Key, state: _State) -> Verdict:
        row = self.tables.measured[key.at]
        value, sd = row["measured_A"], row["sd_A"]

        def compare() -> _Compared:
            ours = self.value(key, "current_A")
            if key.bias_V == 0.0:
                return _Compared(ours, value, None, None)
            allowed = max(2.0 * sd, _WALL_SHARE * abs(value)) / abs(value)
            return _Compared(ours, value, (ours - value) / value, allowed)

        return self.verdict("measured", key, "current_A", state, compare)

    def _rectified(self, key: Key, reverse: Key) -> Iterable[Verdict]:
        state = self.state(key, reverse)
        published, measured = self.tables.flows["full"], self.tables.measured

        def ours() -> float:
            return rectification_ratio(
                self.value(key, "current_A"), self.value(reverse, "current_A")
            )

        if key.at in published and reverse.at in published:
            paper = rectification_ratio(
                published[key.at]["current_A"], published[reverse.at]["current_A"]
            )
            yield self.verdict(
                "VAL-16",
                key,
                RECTIFICATION,
                state,
                lambda: self.against_mark(RECTIFICATION, ours(), paper),
                judged=not ({key.at, reverse.at} & KNOWN),
            )
        if key.at in measured and reverse.at in measured:
            plus, minus = measured[key.at], measured[reverse.at]
            ratio = rectification_ratio(plus["measured_A"], minus["measured_A"])
            sd = ratio * math.hypot(
                plus["sd_A"] / plus["measured_A"], minus["sd_A"] / minus["measured_A"]
            )
            yield self.verdict(
                "measured",
                key,
                RECTIFICATION,
                state,
                lambda: _Compared(ours(), ratio, (ours() - ratio) / ratio, None, sd),
            )

    # --- the other models ------------------------------------------------------------------

    def classical(self, key: Key) -> Verdict:
        full = key._replace(model="full")
        paper = self.tables.flows
        excess = paper["classical"][key.at]["current_A"] / paper["full"][key.at]["current_A"] - 1.0
        mark = self.marks.marks["current_A"].mark

        def compare() -> _Compared:
            ours = self.value(key, "current_A") / self.value(full, "current_A") - 1.0
            return _Compared(ours, excess, ours - excess, 2.0 * mark * (1.0 + excess))

        found = self.verdict("VAL-10", key, "excess", self.state(key, full), compare)
        if found.verdict == "pass" and cast(float, found.ours) * excess <= 0.0:
            return found.model_copy(update={"verdict": "miss"})
        return found

    def ablation(self, key: Key) -> Iterable[Verdict]:
        published = self.tables.flows[key.model][key.at]
        state = self.state(key)
        for name in FLOWS:
            yield self.verdict(
                "ablation",
                key,
                name,
                state,
                lambda name=name: self.against_mark(  # type: ignore[misc]
                    name, self.value(key, name), published[name]
                ),
                judged=False,
            )

    def reversal(self, key: Key) -> Iterable[Verdict]:
        state = self.state(key)
        potential, _ = MEASURED_JUNCTION_V

        def junction() -> float:
            return math.fsum(self.value(key, name) for name in REVERSAL)

        def ratio() -> float:
            return permeability_ratio(junction(), key.concentration_M, cast(float, key.trans_M))

        yield self.verdict(
            "reversal",
            key,
            "junction_potential_V",
            state,
            lambda: _Compared(
                junction(), potential, junction() - potential, None, MEASURED_JUNCTION_V[1]
            ),
        )
        yield self.verdict(
            "reversal",
            key,
            "permeability_ratio",
            state,
            lambda: _Compared(
                ratio(), MEASURED_PERMEABILITY_RATIO, ratio() - MEASURED_PERMEABILITY_RATIO, None
            ),
        )


class _Compared(NamedTuple):
    """A result beside its reference; with no ``allowed`` it is shown and not judged."""

    ours: float
    reference: float
    difference: float | None
    allowed: float | None
    sd: float | None = None

    def passes(self) -> bool:
        return (
            self.difference is not None
            and self.allowed is not None
            and abs(self.difference) <= self.allowed
        )


def permeability_ratio(junction_V: float, cis_M: float, trans_M: float) -> float:
    """Return the cation's permeability over the anion's, from a reversal potential.

    The article's equation with concentrations, ``(c_t - c_c x) / (c_t x - c_c)`` with
    ``x = exp(E / V_T)``, for the potential without the electrodes' part.
    """
    x = math.exp(junction_V / thermal_voltage())
    return (trans_M - cis_M * x) / (trans_M * x - cis_M)


def judge(
    name: str,
    points: Mapping[Key, Point],
    marks: Marks,
    tables: Tables,
    *,
    held: Mapping[Key, str] | None = None,
    accepted: Accepted | None = None,
) -> list[Verdict]:
    """Return every verdict on a set's solves; a solve with no point is missing.

    Parameters
    ----------
    held
        Each refused solve that a review item holds; the set's own list where it is left out.
    accepted
        The misses that a ruling accepts; the committed list where it is left out.
    """
    asked = frozenset(key for keys in expected(name).values() for key in keys)
    judging = _Judge(points, marks, tables, HELD if held is None else held, asked)
    found: list[Verdict] = []
    for key in sorted(asked, key=lambda key: (key.trans_M is not None, key[:4])):
        if key.trans_M is not None:
            found += judging.reversal(key)
        elif key.model == "classical":
            found.append(judging.classical(key))
        elif key.model in ABLATIONS:
            found += judging.ablation(key)
        else:
            found += judging.full(key)
    listed_misses = read_accepted() if accepted is None else accepted
    return [_settled(one, listed_misses) for one in found]


def _settled(one: Verdict, accepted: Accepted) -> Verdict:
    if one.verdict != "miss" or one.table not in GATING:
        return one
    place = (one.model, *one.at, one.quantity)
    ruling = accepted.ruling_on(place, cast(float, one.difference), cast(float, one.allowed))
    return one.model_copy(update={"verdict": "accepted", "item": ruling}) if ruling else one


def from_shards(
    name: str,
    shards: Mapping[str, Shard],
    marks: Marks,
    tables: Tables,
    *,
    held: Mapping[Key, str] | None = None,
    accepted: Accepted | None = None,
) -> Comparison:
    """Return the comparison of a set from its shards' files.

    Raises
    ------
    InvalidValueError
        If the shards were solved on several commits, so that no one code was compared.
    """
    commits = sorted({shard.commit for shard in shards.values()})
    if len(commits) > 1:
        raise InvalidValueError(
            f"The shards were solved on the commits {listed(commits)}. Solve the set on one."
        )
    points, missing = solved(name, shards)
    return Comparison(
        set=name,
        commit=commits[0] if commits else "none",
        points=tuple(points.values()),
        verdicts=tuple(judge(name, points, marks, tables, held=held, accepted=accepted)),
        missing=tuple(missing),
    )


# --- the range -----------------------------------------------------------------------------


def _line(salt_M: float, at: Mapping[float, list[Verdict]]) -> Line:
    biases = sorted(at)
    verdicts: list[Judged] = []
    worst: list[Verdict] = []
    for bias in biases:
        found = at[bias]
        stopped = [one for one in found if one.verdict in ("refused", "held")]
        # A held solve has not passed either, whatever the comparison makes of it.
        worst.append(stopped[0] if stopped else max(found, key=lambda one: one.share))
        # Nor has an accepted miss: a ruling lets the comparison pass, and not the point.
        # A shown verdict reaches here only where it lies beyond its tolerance.
        missed = any(one.verdict in ("miss", "accepted", "shown") for one in found)
        verdicts.append("refused" if stopped else "miss" if missed else "pass")
    items = tuple(one.item if one.verdict == "held" else None for one in worst)
    return Line(
        concentration_M=salt_M,
        biases_V=tuple(biases),
        verdicts=tuple(verdicts),
        quantities=tuple(None if one.ours is None else one.quantity for one in worst),
        differences=tuple(
            None if one.difference is None else significant(one.difference, 4) for one in worst
        ),
        items=items if any(items) else (),
    )


def _grid(found: Iterable[tuple[At, Verdict]]) -> Grid:
    salts: dict[float, dict[float, list[Verdict]]] = {}
    for (salt, bias), one in found:
        salts.setdefault(salt, {}).setdefault(bias, []).append(one)
    return Grid(lines=tuple(_line(salt, salts[salt]) for salt in sorted(salts)))


def _published(verdicts: Iterable[Verdict]) -> Iterable[tuple[At, Verdict]]:
    for one in verdicts:
        if one.table not in ("VAL-16", "VAL-17"):
            continue
        # What is not judged at a point of WP7.17 still takes it out of the range where it lies
        # beyond its tolerance (RUL-12.03-6).
        if one.verdict == "shown" and one.share <= 1.0:
            continue
        if one.quantity != RECTIFICATION:
            yield one.at, one
        elif one.verdict in ("pass", "miss", "accepted", "shown"):
            # It belongs to both of its solves. A refusal is its own solve's alone.
            salt, bias = one.at
            yield from (((salt, side), one) for side in (bias, -bias))


def validated_range(compared: Comparison, pore: Pore) -> ValidatedRange:
    """Return where a full comparison's solves pass.

    Raises
    ------
    InvalidValueError
        If a solve is missing, which says nothing of its point.
    """
    absent = [words for words in compared.failures() if words.startswith("missing")]
    if absent or compared.set != "full":
        raise InvalidValueError(
            f"The range is drawn from the whole set full. This one is {compared.set}, and "
            f"{len(absent)} of its results are missing."
        )
    electrolyte = case(SHARDS[next(iter(expected("full")))][0], pore).electrolyte
    measured = (
        (one.at, one)
        for one in compared.verdicts
        if one.table == "measured" and one.quantity == "current_A" and one.bias_V != 0.0
    )
    return ValidatedRange(
        schema=RANGE_SCHEMA,
        pore=pore.name,
        species=tuple(species.name for species in electrolyte.species),
        temperature_K=electrolyte.temperature_K,
        commit=compared.commit,
        measured=_grid(measured),
        published=_grid(_published(compared.verdicts)),
    )
