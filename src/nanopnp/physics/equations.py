"""A coupled model's equations with every part and factor that can be switched marked."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.errors import listed as in_words
from nanopnp.io.switches import governing, switch_at
from nanopnp.materials.electrolyte import NO_STERIC_MODEL, VALIDATED_STERIC_MODEL
from nanopnp.materials.models import applied_parts
from nanopnp.physics.coupled import applies_force
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.kernel import part_names
from nanopnp.physics.registry import TERMS_PATH, Control, case_model, controls, every_term
from nanopnp.physics.terms import CORRECTED, FORCES, Term, Written, symbols_in, written

if TYPE_CHECKING:
    from nanopnp.io.resolved import ResolvedCase

__all__ = ["FACTOR_MEANINGS", "Mark", "SwitchableEquation", "switchable"]

_CORRECTIONS = "electrolyte.corrections"
_FACTORS = {"concentration": ("c", "salt"), "wall": ("w", "wall")}
FACTOR_MEANINGS: dict[str, str] = {
    "salt": "how the concentration of the ions changes a property",
    "wall": "how a nearby wall changes it",
}
"""What each kind of factor stands for, by its label in the equations."""
_FACTORS_NOTE = (
    "Above, a superscript $c$ marks a property's salt factor $f^c$, which is its bulk part, and a "
    "superscript $w$ its wall factor $f^w$."
)
_PLAIN_VALUE = (r"X^0", "value of a property $X$ at infinite dilution, far from a wall")
"""The meaning of the superscript 0, given where an equation first writes it on some property."""
_LAW = "Corrections"
_NEW_LINE = r" \\ &\qquad "
_ROOMY_LINE = r" \\[1.3em] &\qquad "
"""A new line of an equation, with room for the names below the first and above the second."""
_HELD = "Always on here."
_WHOLE = "This equation is always solved."
_ONE_SETTING = "This model takes it at one setting alone."
_IN_TEXT = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
"""What LaTeX writes in text for a character that a backslash before it does not make plain."""

Kind = Literal["switch", "factor", "held", "fixed"]


@dataclass(frozen=True)
class Mark:
    r"""One part or factor of an equation, and what switches it.

    Parameters
    ----------
    id
        The name of the part in the LaTeX: ``\htmlData{part=<id>}`` holds each place where it
        stands and ``\htmlData{name=<id>}`` each place where its name does.
    name
        Its whole name, as a list of the parts writes it.
    label
        The name as the equation writes it.
    kind
        ``"switch"``, a part that a term's control switches; ``"factor"``, a correction's;
        ``"held"``, one of either that the model can switch and the caller does not; and
        ``"fixed"``, one that nothing switches.
    path
        The case path that switches it, or None for a fixed one.
    on, off
        What the path holds with the part and without it. On the path of the list of terms, on is
        the term's name, which the list holds, and off is None.
    needs
        The paths that must be true for the part to be in force, beside its own.
    within
        For a factor, the ids of the parts that hold it: with each of them off, it changes nothing.
    why
        Why the part is held or fixed; empty for one that switches.
    place
        Where the name stands: above the part, below it, or as the equation's title.
    """

    id: str
    name: str
    label: str
    kind: Kind
    path: str | None = None
    on: bool | str | None = None
    off: bool | str | None = None
    needs: tuple[str, ...] = ()
    within: tuple[str, ...] = ()
    why: str = ""
    place: Literal["above", "below", "title"] = "above"


@dataclass(frozen=True)
class SwitchableEquation:
    """One equation in LaTeX with its parts and factors marked.

    Parameters
    ----------
    clause
        The PHY or NUM clause the equation is written from.
    equation
        The equation, with every part that is shown in it.
    defines
        Definitions written under it.
    notes
        Sentences under it, their mathematics between ``$`` signs.
    symbols
        The LaTeX and the meaning of each symbol that no equation before it writes. A meaning's
        mathematics stands between ``$`` signs.
    marks
        The parts and factors of its text, in reading order.
    """

    title: str
    clause: str
    equation: str
    defines: tuple[str, ...]
    notes: tuple[str, ...]
    marks: tuple[Mark, ...]
    symbols: tuple[tuple[str, str], ...] = ()


@dataclass
class _Factors:
    # The factors of each corrected property that the equations show, and the parts that hold each.
    marks: dict[str, tuple[Mark, ...]]
    holders: dict[str, list[str]] = field(default_factory=dict)

    def run(self, name: str, holder: str) -> str:
        # The property at infinite dilution times its factors, each marked with its name below.
        symbol = CORRECTED[name].symbol
        texts = [f"{symbol}^0"]
        for mark in self.marks[name]:
            held = self.holders.setdefault(mark.id, [])
            if holder not in held:
                held.append(holder)
            letter = _FACTORS[str(mark.path).rpartition(".")[2]][0]
            texts.append(rf"\underset{{{_named(mark)}}}{{{_part(mark.id, f'{symbol}^{letter}')}}}")
        return r"\, ".join(texts)

    def written_in(self, text: str, holder: str) -> str:
        for name in self.marks:
            varying = CORRECTED[name].varying
            if varying and varying in text:
                text = text.replace(varying, self.run(name, holder))
        return text


def _part(identifier: str, text: str) -> str:
    return rf"\htmlData{{part={identifier}}}{{{text}}}"


def _named(mark: Mark) -> str:
    # The space on each side keeps two short names that stand together apart.
    label = re.sub(r"[#$%&_{}\\^~]", lambda each: _IN_TEXT.get(each[0], rf"\{each[0]}"), mark.label)
    return rf"\htmlData{{name={mark.id}}}{{\;\text{{{label}}}\;}}"


def _identifier(name: str, taken: Collection[str]) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "part"
    found, count = base, 1
    while found in taken:
        count += 1
        found = f"{base}-{count}"
    return found


def _factor_marks(model: CoupledModel, offered: Collection[str] | None) -> _Factors:
    found: dict[str, tuple[Mark, ...]] = {}
    for name in CORRECTED:
        choice = getattr(model.electrolyte.switches, name)
        fitted = applied_parts(choice.model, name)  # type: ignore[arg-type]
        marks = []
        for part, (_, label) in _FACTORS.items():
            path = f"{_CORRECTIONS}.{name}.{part}"
            switched = offered is None or path in offered
            if part not in fitted or not (getattr(choice, part) or switched):
                continue
            marks.append(
                Mark(
                    id=f"{name}-{part}",
                    name=f"{name.capitalize()}, {label}",
                    label=label,
                    kind="factor" if switched else "held",
                    path=path,
                    on=True,
                    off=False,
                    why="" if switched else _HELD,
                    place="below",
                )
            )
        if marks:
            found[name] = tuple(marks)
    return _Factors(found)


def _term_mark(
    control: Control,
    model: CoupledModel,
    admitted: Mapping[str, tuple[bool, ...]],
    offered: Collection[str] | None,
    terms: Collection[str],
    named: tuple[str, str],
) -> Mark:
    name = control.term.name
    records = governing(name)
    path, why = control.path, control.why
    if control.by == "fixed" and control.term.essential and records:
        # Its equation is solved only while the switch of its field is on.
        path, why = records[0].path, ""
    record = next((each for each in records if each.path == path), None)
    if record is not None and set(admitted.get(record.name, ())) != {True, False}:
        path, why = None, _ONE_SETTING
    on: bool | str | None = None
    off: bool | str | None = None
    if path == TERMS_PATH:
        on = name
    elif control.by == "correction":
        steric = model.electrolyte.switches.steric
        on = VALIDATED_STERIC_MODEL if steric == NO_STERIC_MODEL else steric
        off = NO_STERIC_MODEL
    elif path is not None:
        on, off = True, False
    switched = offered is None or (name in terms if path == TERMS_PATH else path in offered)
    kind: Kind = "fixed" if path is None else "switch" if switched else "held"
    display = control.term.display
    title = display is not None and display.joins is None and not display.own
    if title and kind == "fixed" and control.term.essential:
        # The reason names a part of an equation, and this is the whole of one.
        why = _WHOLE
    needs = dict.fromkeys((*(each.path for each in records), *control.needs))
    return Mark(
        id=named[0],
        name=named[1],
        label=named[1],
        kind=kind,
        path=path,
        on=on,
        off=off,
        needs=tuple(each for each in needs if each != path),
        why=_HELD if kind == "held" else why,
        place="title" if title else "above",
    )


def _shown(
    control: Control,
    model: CoupledModel,
    listed: Collection[str],
    offered: Collection[str] | None,
    terms: Collection[str],
) -> bool:
    # Whether the term is in the base case's model, or a switch that is offered can bring it in.
    if not control.fits:
        return False
    if offered is None:
        return True
    term = control.term
    values = model.switch_values()
    if any(
        not values.get(record.name, record.default) and record.path not in offered
        for record in (*governing(term.name), *filter(None, map(switch_at, control.needs)))
    ):
        return False
    if control.by == "correction":
        return model.steric or control.path in offered
    return term.name in listed or term.name in terms


def _known(control: Control, admitted: Mapping[str, tuple[bool, ...]]) -> tuple[str, ...]:
    # The paths that switch the term, at both of whose settings the model can be solved.
    if not control.fits:
        return ()
    records = [
        *governing(control.term.name),
        *filter(None, map(switch_at, (control.path or "", *control.needs))),
    ]
    paths = [each.path for each in records if set(admitted.get(each.name, ())) == {True, False}]
    own = [control.path] if control.by in ("correction", "list") and control.path else []
    return (*paths, *own)


def _check_offered(
    resolved: ResolvedCase,
    model: CoupledModel,
    every: Collection[Control],
    offered: Collection[str] | None,
    terms: Collection[str],
) -> None:
    # A name passed over here would leave its part on the page with no button and no reason.
    def refuse(given: Collection[str], known: Iterable[str], what: str) -> None:
        choices = tuple(dict.fromkeys(known))
        unknown = [each for each in given if each not in choices]
        if unknown:
            raise UnknownNameError(
                f"No part of the equations of {resolved.model} is switched by {what} "
                f"{in_words(unknown)}. The choices are {in_words(choices)}.",
                case_paths=(TERMS_PATH,) if given is terms else unknown,
            )

    paths = [path for each in every for path in _known(each, resolved.declaration.switches)]
    for name in CORRECTED:
        fitted = applied_parts(
            getattr(model.electrolyte.switches, name).model,
            name,  # type: ignore[arg-type]
        )
        paths += [f"{_CORRECTIONS}.{name}.{part}" for part in _FACTORS if part in fitted]
    refuse(offered or (), paths, "the path")
    named = [each.term.name for each in every if each.fits and each.by == "list"]
    refuse(terms, named, "listing the term")


def _marked(term: Term, mark: Mark, factors: _Factors) -> Term:
    # The record with its factors written out, and what it adds itself marked under its name.
    def text(given: str) -> str:
        return factors.written_in(given, mark.id)

    def braced(given: str) -> str:
        # The sign that joins the part to its neighbour stays outside its brace.
        lead = given[:2] if given.startswith(("+ ", "- ")) else ""
        tail = given[-2:] if given.endswith(" +") else ""
        rest = given[len(lead) : len(given) - len(tail)]
        body = rf"\overbrace{{{_part(mark.id, text(rest))}}}^{{{_named(mark)}}}"
        return f"{lead}{body}{tail}"

    defines = tuple(_part(mark.id, text(each)) for each in term.defines)
    if term.joins is not None and mark.place != "title":
        return replace(term, equation=braced(term.equation), defines=defines)
    if term.own:
        equation = term.equation.replace(term.own, braced(term.own))
        return replace(term, equation=equation, defines=defines)
    return replace(term, equation=text(term.equation), defines=defines)


def _lines(item: Written, mark: Mark | None, factors: _Factors) -> SwitchableEquation:
    equation, defines, notes = item.equation, list(item.defines), list(item.notes)
    equation = equation.replace(_NEW_LINE, _ROOMY_LINE)
    if mark is not None and mark.place == "title":
        equation = _part(mark.id, equation)
    for name, corrected in CORRECTED.items():
        if name in factors.marks and corrected.under == item.declared.name and mark is not None:
            defines.append(f"{corrected.symbol} = {factors.run(name, mark.id)}")
    if item.term.name == _LAW and factors.marks:
        notes.append(_FACTORS_NOTE)
    return SwitchableEquation(
        item.term.name, item.term.clause, equation, tuple(defines), tuple(notes), ()
    )


def switchable(
    resolved: ResolvedCase,
    *,
    paths: Collection[str] | None = None,
    terms: Collection[str] = (),
) -> tuple[SwitchableEquation, ...]:
    """Return the equations of a case's coupled model, each part that can be switched marked.

    The text is :func:`written`'s with every shown term in force, whatever the case switches off,
    so that a part keeps its place while it is off. A term is shown where the case has it in force
    or a switch that the caller offers brings it in.

    Parameters
    ----------
    paths
        The case paths that the caller switches; None offers every switch, correction and term
        that the model admits.
    terms
        The terms, by name, that the caller takes into the case's list of terms and out of it.

    Raises
    ------
    InvalidValueError
        The case's model is not a coupled one.
    UnknownNameError
        A path or a term offered switches no part of the model's equations.
    """
    model = case_model(resolved)
    if not isinstance(model, CoupledModel):
        raise InvalidValueError(
            f"The model {resolved.model} solves no ion's flux, so none of its equations has a part "
            "to switch.",
            case_paths=("physics.model",),
        )
    listed = {term.name for term in resolved.declaration.kernel_terms}
    known = controls(resolved.model)
    _check_offered(resolved, model, known, paths, terms)
    shown = [control for control in known if _shown(control, model, listed, paths, terms)]
    factors = _factor_marks(model, paths)
    constant = [name for name in CORRECTED if name not in factors.marks]
    marks = _marks_of(shown, model, resolved, paths, terms, factors)

    every = [control.term.display for control in known if control.term.display]
    forces = [control.term.name for control in shown if applies_force(control.term)]
    if any(marks[name].kind == "switch" for name in forces):
        what = "each of these forces" if len(forces) > 1 else "this force"
        said = f"The solve applies {what} here while it is switched on: {in_words(forces)}."
        every = [replace(term, note=term.note.replace(FORCES, said)) for term in every]
    alone = _alone([term for term in every if term.name in marks])
    drawn = []
    for term in every:
        if term.name in alone:
            marks[term.name] = replace(marks[term.name], place="title")
        if term.name in marks:
            term = _marked(term, marks[term.name], factors)
        drawn.append(term)
    texts = written(
        drawn,
        lambda term: term.name in marks,
        constant=constant,
        driver="ionic_strength" if model.electrolyte.driver == "ionic_strength" else "average",
        forces=forces,
    )
    lines = [_lines(item, marks.get(item.declared.name), factors) for item in texts]
    found = {mark.id: mark for mark in marks.values()}
    # A part that adds nothing with a property held constant is in no equation, and holds nothing.
    standing = {each for line in lines for each in _reached(line)}
    for each in factors.marks.values():
        for mark in each:
            within = [part for part in factors.holders.get(mark.id, ()) if part in standing]
            found[mark.id] = replace(mark, within=tuple(within))
    return _explained([_finished(line, found) for line in lines])


def _alone(records: Collection[Term]) -> set[str]:
    # Each part that joins a host that is not shown and has no other part: it is the whole of the
    # equation that the two still write.
    names = {record.name for record in records}
    parts: dict[str, list[str]] = {}
    for record in records:
        if record.joins is not None and record.joins not in names:
            parts.setdefault(record.joins, []).append(record.name)
    return {each[0] for each in parts.values() if len(each) == 1}


def _marks_of(
    shown: Collection[Control],
    model: CoupledModel,
    resolved: ResolvedCase,
    offered: Collection[str] | None,
    terms: Collection[str],
    factors: _Factors,
) -> dict[str, Mark]:
    names = part_names(every_term(resolved.model, [control.term for control in shown]))
    taken = {mark.id for each in factors.marks.values() for mark in each}
    marks: dict[str, Mark] = {}
    for control in shown:
        name = names[control.term.name]
        identifier = _identifier(name, taken)
        taken.add(identifier)
        marks[control.term.name] = _term_mark(
            control, model, resolved.declaration.switches, offered, terms, (identifier, name)
        )
    return marks


def _reached(line: SwitchableEquation) -> tuple[str, ...]:
    # The ids of the marks of an equation, in the order in which its text reaches them.
    text = " ".join((line.equation, *line.defines))
    return tuple(dict.fromkeys(re.findall(r"\\htmlData\{(?:part|name)=([^}]*)\}", text)))


def _explained(lines: Sequence[SwitchableEquation]) -> tuple[SwitchableEquation, ...]:
    # Each symbol's meaning goes with the first equation that writes it.
    given: set[str] = set()
    found = []
    for line in lines:
        texts = [
            re.sub(r"\\htmlData\{[^}]*\}", "", text) for text in (line.equation, *line.defines)
        ]
        said = " ".join(line.notes)
        used = [(symbol.tex, symbol.meaning) for symbol in symbols_in(texts)]
        if any(re.search(r"\w\}?\^0", text) for text in texts):
            used = [*(each for each in used if each[0] != _PLAIN_VALUE[0]), _PLAIN_VALUE]
        # A symbol that a note under the same equation explains needs no second line.
        new = tuple(
            each for each in used if each[0] not in given and f"${each[0]}$ is " not in said
        )
        given |= {tex for tex, _ in used}
        found.append(replace(line, symbols=new))
    return tuple(found)


def _finished(line: SwitchableEquation, marks: Mapping[str, Mark]) -> SwitchableEquation:
    return replace(line, marks=tuple(marks[each] for each in _reached(line)))
