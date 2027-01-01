"""The terms of each registered model's equations in LaTeX, from sections 4 and 6, for display."""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass
from typing import Literal

from nanopnp.core.errors import UnknownNameError, listed
from nanopnp.io.switches import governing
from nanopnp.materials.electrolyte import CONCENTRATION_FLOOR_M

__all__ = [
    "CLASSICAL",
    "CONDITIONS",
    "CORRECTED",
    "EPNP_NS_TERMS",
    "LINEARISED_POISSON_BOLTZMANN",
    "POISSON_ALONE",
    "POISSON_BOLTZMANN",
    "PORE_CHARGE_FORCE_RECORD",
    "SYMBOLS",
    "WITHOUT_FLOW",
    "Corrected",
    "Symbol",
    "Term",
    "Written",
    "alone",
    "held_by",
    "marked_part",
    "symbols_in",
    "written",
]

PARTS = "<parts>"
"""Where a host equation takes the parts that join it, on the right of its flux or force."""

PARTS_BELOW = "<parts-below>"
"""Where a host equation written in lines takes the parts that join it, on a line of their own."""

INLINE = "<inline>"
"""Where a host equation takes the parts that stand on its own line, before the others."""

LEFT = "<left>"
"""Where a host equation takes the parts that join its left side."""

READS = "<reads>"
"""Where a note names the corrected properties the model reads."""

FORCES = "<forces>"
"""Where a note names the forces that the solve applies to the fluid."""

_FORCE = r"\mathbf{f}"


@dataclass(frozen=True)
class Term:
    """One term of a model's equations as the specification states it and the model assembles it.

    Parameters
    ----------
    clause
        The PHY or NUM clause the term is written from.
    equation
        The term in LaTeX: a whole equation, or, with ``joins``, the part it adds to another.
    correction
        The case leaf whose ``none`` model leaves the term out, or None.
    joins
        The name of the term whose equation this part is written into, or None.
    left
        Whether the part joins its host's left side rather than its right.
    inline
        Whether the part stands on its host's own line, before the parts that join the right side.
    defines
        Definitions in LaTeX, written under the equation the term is part of.
    note
        A sentence written under the equation, its mathematics between ``$`` signs.
    absent
        A symbol, and what every equation and definition writes in its place while the term is
        not in force and no other term in force has an equation for the symbol; the notes keep it.
    shell
        What a host writes, its parts in it, while it is not in force and a part that joins it is;
        without one, those parts are left out with it.
    part
        The name of what an equation writes itself, beside the parts that join it; empty where it
        is the term's own name.
    own
        What the term itself adds to the equation it writes, in the equation's own LaTeX; empty
        where that is the whole of it, with the parts that join it.
    """

    name: str
    clause: str
    equation: str
    correction: str | None = None
    joins: str | None = None
    left: bool = False
    inline: bool = False
    defines: tuple[str, ...] = ()
    note: str = ""
    absent: tuple[str, str] | None = None
    shell: str = ""
    part: str = ""
    own: str = ""

    @property
    def switches(self) -> tuple[str, ...]:
        """Return the switches that must all be true for the term to be in force: its records'."""
        return tuple(record.name for record in governing(self.name))


@dataclass(frozen=True)
class Written:
    """One equation of a model as its terms in force write it.

    ``term`` is the record written, and ``declared`` the model's own term it is written for: the
    two differ where the corrections' law gives way to the classical record. Where a host is out
    and its shell is written, both are the first part in it. ``marked`` is the equation with each
    of ``joined`` marked by its index there, as :func:`marked_part` marks it.
    """

    term: Term
    equation: str
    marked: str
    defines: tuple[str, ...]
    notes: tuple[str, ...]
    joined: tuple[Term, ...]
    declared: Term


@dataclass(frozen=True)
class Corrected:
    """A property the corrections' law corrects, as the equations write it and at ``X^0``.

    Parameters
    ----------
    symbol
        The property's symbol in LaTeX, as a note names it.
    swaps
        Each text the equations write while the property is corrected, and what they write in
        its place while its correction is none, applied in order.
    read_by
        The term whose being in force makes the model read the property, or None: always.
    vanish
        The terms that add nothing while the property is held at ``X^0``.
    note
        A sentence written under an equation that a swap changes.
    varying
        The property as an equation writes it corrected, for which its value at ``X^0`` times its
        factors can stand; empty where the equations write it only inside another quantity.
    under
        The term under whose equation such a property's factors are written, on a line of their
        own, or None.
    """

    symbol: str
    swaps: tuple[tuple[str, str], ...]
    read_by: str | None = None
    vanish: tuple[str, ...] = ()
    note: str = ""
    varying: str = ""
    under: str | None = None


_DRIVER = r"\langle c \rangle"
_ARGUMENTS = rf"({_DRIVER}, d)"

CORRECTED: dict[str, Corrected] = {
    "diffusivity": Corrected(
        r"D_i", ((rf"D_i{_ARGUMENTS}", r"D_i^0"),), varying=rf"D_i{_ARGUMENTS}"
    ),
    "mobility": Corrected(
        r"\mu_i",
        ((rf"\mu_i{_ARGUMENTS}", r"\mu_i^0"),),
        read_by="Migration",
        varying=rf"\mu_i{_ARGUMENTS}",
    ),
    "permittivity": Corrected(
        r"\varepsilon_{r,f}",
        (
            # The electrolyte's own gradient is zero, and the blend keeps the solid's parts.
            (r"(1 - \chi)\, \nabla \varepsilon_{r,f} + ", ""),
            (rf"\varepsilon_r({_DRIVER}, \mathbf{{x}})", r"\varepsilon_r(\mathbf{x})"),
            (r"\varepsilon_{r,f}", r"\varepsilon_{r,f}^0"),
        ),
        vanish=("Dielectric decrement",),
        note=r"In the electrolyte, $\varepsilon_{r,f} = \varepsilon_{r,f}^0$.",
        under="Poisson",
    ),
    "viscosity": Corrected(
        r"\eta",
        ((rf"\eta{_ARGUMENTS}", r"\eta^0"),),
        read_by="Momentum",
        varying=rf"\eta{_ARGUMENTS}",
    ),
    "density": Corrected(
        r"\varrho",
        ((r"\varrho", r"\varrho^0"),),
        read_by="Variable density",
        vanish=("Variable density", "Density continuity"),
        varying=rf"\varrho({_DRIVER})",
    ),
}
"""The five corrected properties, by the name of their case leaf, in the order a note
names them."""

_IONIC_STRENGTH = r"I = \tfrac{1}{2} \sum_i z_i^2 c_i"


def held_by(name: str, constant: Collection[str]) -> str | None:
    """Return the property held at ``X^0`` that makes the term ``name`` add nothing, or None."""
    for each, corrected in CORRECTED.items():
        if each in constant and name in corrected.vanish:
            return each
    return None


def _gives(terms: Iterable[Term], symbol: str) -> bool:
    # Whether one of the terms is an equation for the symbol, as a package's own force is.
    return any(
        term.joins is None and re.match(rf"{re.escape(symbol)}\s*=", term.equation)
        for term in terms
    )


def _swapped(text: str, swaps: Iterable[tuple[str, str]]) -> str:
    for symbol, instead in swaps:
        # A replacement string would read its backslashes as escapes, so it is escaped.
        text = re.sub(rf"{re.escape(symbol)}(?![A-Za-z^_])", instead.replace("\\", "\\\\"), text)
    return text


def _named(symbols: Iterable[str]) -> str:
    items = [f"${symbol}$" for symbol in symbols]
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def marked_part(index: int, text: str) -> str:
    """Return a part of an equation marked for display, which leaves how it is set as it was."""
    return rf"\htmlData{{term={index}}}{{{text}}}"


def written(
    terms: Iterable[Term],
    in_force: Callable[[Term], bool],
    *,
    constant: Collection[str] = (),
    driver: Literal["average", "ionic_strength"] = "average",
    forces: Collection[str] = (),
) -> tuple[Written, ...]:
    """Return each equation a model's terms in force write, the parts that join it written in.

    A part joins its host only while both are in force; a host's slots with no part are removed.
    Each property of :data:`CORRECTED` that ``constant`` names is written ``X^0``, and a term it
    makes add nothing is left out; where the model reads no corrected property, the corrections'
    law gives way to the classical record. Under ``ionic_strength`` the driver is written ``I``.
    ``forces`` names the terms that apply a force to the fluid: while one of them is in force the
    momentum keeps its force symbol, and its note names each, whether or not an equation writes it.
    """
    unknown = set(constant) - set(CORRECTED)
    if unknown:
        raise UnknownNameError(
            f"There is no corrected property {', '.join(sorted(unknown))}. The properties are "
            f"{', '.join(CORRECTED)}."
        )
    every = list(terms)
    kept = [term for term in every if in_force(term) and held_by(term.name, constant) is None]
    names = {term.name for term in kept}
    joined = {term.joins for term in kept}
    out = [term for term in every if term not in kept]
    shells = [term for term in out if term.shell and term.name in joined]
    applied = [term.name for term in kept if term.name in forces]
    swaps = [
        term.absent
        for term in out
        if term.absent is not None
        and term not in shells
        and not _gives(kept, term.absent[0])
        and not (applied and term.absent[0] == _FORCE)
    ]
    swaps += [swap for each in CORRECTED if each in constant for swap in CORRECTED[each].swaps]
    read = [
        corrected
        for each, corrected in CORRECTED.items()
        if each not in constant and (corrected.read_by is None or corrected.read_by in names)
    ]
    steric = any(term.correction == _STERIC_MODEL for term in kept)

    def held(text: str) -> str:
        return _swapped(text, swaps)

    def varies(term: Term, parts: Sequence[Term] = ()) -> bool:
        # A term that writes a quantity the model holds constant has nothing to note of it, and
        # neither has one where a part on its own line writes it.
        inline = [part for part in parts if part.inline]
        text = _filled(term.equation, inline, [part.equation for part in inline])
        return held(text) == text

    def reads(note: str) -> str:
        if FORCES in note:
            what = "this force" if len(applied) == 1 else "these forces"
            said = f"The solve applies {what} here: {listed(applied)}." if applied else ""
            return note.replace(FORCES, said)
        if READS not in note:
            return note
        named = f"$X$ is {_named(corrected.symbol for corrected in read)}."
        return note.replace(READS, named)

    def driven(text: str) -> str:
        return text if driver == "average" else _swapped(text, ((_DRIVER, "I"),))

    hosts = [term for term in every if term.joins is None and (term in kept or term in shells)]
    found = []
    for host in hosts:
        parts = [term for term in kept if term.joins == host.name]
        if host in shells:
            found.append(_shell(host, parts, held, driven))
            continue
        record = host
        if READS in host.note and not read:
            # No corrected property is read: the law writes nothing the equations use.
            record = _NO_PROPERTY if steric else CLASSICAL["Corrections"]
        equation = record.equation
        if {"diffusivity", "mobility"} <= set(constant):
            # The bracket's coefficients are written without their arguments: a part fits.
            equation = equation.replace(PARTS_BELOW, PARTS)
        texts = [term.equation for term in parts]
        marked = _filled(equation, parts, [marked_part(k, text) for k, text in enumerate(texts)])
        equation = _filled(equation, parts, texts)
        defines = [held(item) for term in (record, *parts) for item in term.defines]
        noted = [record] if varies(record, parts) else []
        noted += [term for term in parts if varies(term)]
        notes = [reads(term.note) for term in noted if term.note]
        notes = [note for note in notes if note]
        # A property held constant is written X^0; where its swap hides it, a note names it.
        notes += [
            CORRECTED[each].note
            for each in CORRECTED
            if each in constant
            and CORRECTED[each].note
            and _swapped(equation, CORRECTED[each].swaps) != equation
        ]
        if driver != "average" and READS in record.note:
            defines.append(_IONIC_STRENGTH)
        found.append(
            Written(
                term=record,
                equation=driven(held(equation)),
                marked=driven(held(marked)),
                defines=tuple(driven(item) for item in defines),
                notes=tuple(driven(item) for item in notes),
                joined=tuple(parts),
                declared=host,
            )
        )
    return tuple(found)


def alone(
    term: Term,
    *,
    out: Iterable[Term] = (),
    constant: Collection[str] = (),
    driver: Literal["average", "ionic_strength"] = "average",
) -> str:
    """Return the equation, or the part of one, that a term writes with no part joined to it.

    It is written as the model's equations would write it with the term in force and the terms
    ``out`` still out of force. A property held constant that makes the term add nothing is
    written as the term needs it, corrected.
    """
    swaps = [
        each.absent
        for each in out
        if each.absent is not None and not _gives((term,), each.absent[0])
    ]
    swaps += [
        swap
        for name, corrected in CORRECTED.items()
        if name in constant and term.name not in corrected.vanish
        for swap in corrected.swaps
    ]
    text = _swapped(_filled(term.equation, (), ()), swaps)
    return text if driver == "average" else _swapped(text, ((_DRIVER, "I"),))


def _filled(equation: str, parts: Sequence[Term], texts: Sequence[str]) -> str:
    # A host's equation with its parts, each as its text writes it, in their places.
    pairs = list(zip(parts, texts, strict=True))
    joined_right = [text for term, text in pairs if not term.left and not term.inline]
    # Two parts or more go on a line of their own, where the host is written in lines.
    spaced = r" \\ &\qquad " if len(joined_right) > 1 and "aligned" in equation else " "
    right = " ".join(joined_right)
    left = " ".join(text for term, text in pairs if term.left)
    inline = "".join(f" {text}" for term, text in pairs if term.inline)
    equation = equation.replace(INLINE, inline)
    equation = equation.replace(PARTS, f"{spaced}{right}" if right else "")
    equation = equation.replace(PARTS_BELOW, rf" \\ &\qquad {right}" if right else "")
    return equation.replace(LEFT, f"{left} " if left else "")


def _shell(
    host: Term, parts: Sequence[Term], held: Callable[[str], str], driven: Callable[[str], str]
) -> Written:
    # A host that is out, as its parts in force write it. Its own definitions leave with it.
    first, *rest = (term.equation for term in parts)
    first = first.removeprefix("+ ")
    marks = (marked_part(k, text) for k, text in enumerate(rest))
    return Written(
        term=parts[0],
        equation=driven(held(host.shell.replace(PARTS, " ".join((first, *rest))))),
        marked=driven(held(host.shell.replace(PARTS, " ".join((first, *marks))))),
        defines=tuple(driven(held(item)) for term in parts for item in term.defines),
        notes=tuple(driven(term.note) for term in parts if term.note),
        joined=tuple(parts[1:]),
        declared=parts[0],
    )


@dataclass(frozen=True)
class Symbol:
    """A symbol the equations use, with its meaning and unit as section 4.1.2 states them."""

    tex: str
    meaning: str
    unit: str


# Section 4.1.2's symbols, and section 4's derived ones, in the order a reader meets them.
SYMBOLS: tuple[Symbol, ...] = (
    Symbol(r"\phi", "electric potential", "V"),
    Symbol(r"\varepsilon_0", "vacuum permittivity", "F m⁻¹"),
    Symbol(r"\varepsilon_r", "relative permittivity", "1"),
    Symbol(r"\varepsilon_{r,f}", "relative permittivity of the electrolyte", "1"),
    Symbol(r"\varepsilon_p", "relative permittivity of the solid the blend goes to", "1"),
    Symbol(r"\chi", "solid fraction of the dielectric blend", "1"),
    Symbol(r"\rho_{\mathrm{pore}}", "fixed space charge of the protein", "C m⁻³"),
    Symbol(r"F", "Faraday constant", "C mol⁻¹"),
    Symbol(r"z_i", "valence of ion $i$", "1"),
    Symbol(r"c_i", "concentration of ion $i$", "mol m⁻³"),
    Symbol(r"\langle c \rangle", "average ion concentration", "mol L⁻¹"),
    Symbol(r"I", "ionic strength, the corrections' driver in its place", "mol L⁻¹"),
    Symbol(r"d", "distance to the nearest pore wall", "nm"),
    Symbol(r"\mathbf{J}_i", "molar flux of ion $i$", "mol m⁻² s⁻¹"),
    Symbol(r"D_i", "diffusivity of ion $i$", "m² s⁻¹"),
    Symbol(r"\mu_i", "mobility of ion $i$", "m² V⁻¹ s⁻¹"),
    Symbol(r"\beta_i", "steric flux vector of ion $i$", "m⁻¹"),
    Symbol(r"a_i", "steric diameter of ion $i$", "m"),
    Symbol(r"a_0", "steric diameter of water", "m"),
    Symbol(r"N_A", "Avogadro constant", "mol⁻¹"),
    Symbol(r"\mathbf{u}", "fluid velocity", "m s⁻¹"),
    Symbol(r"p", "pressure", "Pa"),
    Symbol(r"\boldsymbol{\sigma}", "stress tensor", "Pa"),
    Symbol(r"\eta", "viscosity", "Pa s"),
    Symbol(r"\varrho", "mass density", "kg m⁻³"),
    Symbol(r"\mathbf{f}", "body force density", "N m⁻³"),
    Symbol(r"\mu_i^{\mathrm{ex}}", "excess chemical potential of ion $i$", "J mol⁻¹"),
    Symbol(r"R", "gas constant", "J mol⁻¹ K⁻¹"),
    Symbol(r"T", "temperature", "K"),
    Symbol(
        r"X", r"a corrected property: $D_i$, $\mu_i$, $\varepsilon_{r,f}$, $\eta$ or $\varrho$", "—"
    ),
    Symbol(
        r"X^0",
        r"the value of $X$ at infinite dilution and far from a wall; a superscript 0 has this "
        "meaning on each symbol",
        "—",
    ),
    Symbol(r"f^c", "concentration correction factor", "1"),
    Symbol(r"f^w", "wall correction factor", "1"),
    Symbol(r"\bar{c}", r"the corrections' driver, $\langle c \rangle$ or $I$, in M", "1"),
    Symbol(r"\bar{d}", "$d$ in nm", "1"),
    Symbol(r"\tilde{\phi}", r"potential in thermal voltages, $\phi / V_T$", "1"),
    Symbol(r"V_T", "thermal voltage, $RT/F$", "V"),
    Symbol(r"\lambda_D", "Debye length", "m"),
    Symbol(r"\mathbf{I}", "identity tensor", "1"),
    Symbol(r"\mathbf{n}", "unit normal of a boundary", "1"),
    Symbol(
        r"\mathbf{D}",
        r"electric displacement, $-\varepsilon_0 \varepsilon_r \nabla \phi$",
        "C m⁻²",
    ),
    Symbol(r"\mathbf{D}_s", r"$\mathbf{D}$ on the side of the solid", "C m⁻²"),
    Symbol(r"\mathbf{D}_f", r"$\mathbf{D}$ on the side of the electrolyte", "C m⁻²"),
    Symbol(r"\mathbf{x}", "position, $(r, z)$", "nm"),
    Symbol(r"\Omega", "the whole domain: the electrolyte, the protein and the membrane", "—"),
    Symbol(r"u_r", "radial velocity", "m s⁻¹"),
    Symbol(r"u_z", "axial velocity", "m s⁻¹"),
    Symbol(r"c_0", "concentration of the salt in the bulk", "mol m⁻³"),
    Symbol(r"\sigma_s", "surface charge density on a wall", "C m⁻²"),
    Symbol(r"\zeta", "zeta potential on a wall", "V"),
    Symbol(r"V_{\mathrm{bias}}", "bias on the electrode that is not grounded", "V"),
    Symbol(r"c_{\mathrm{bulk}}", "concentration of each ion in the reservoirs", "mol m⁻³"),
    Symbol(r"c_{\max}", "upper end of the parameter set's fitted concentration range", "mol L⁻¹"),
)


def symbols_in(texts: Iterable[str]) -> tuple[Symbol, ...]:
    """Return the symbols of :data:`SYMBOLS` that LaTeX texts use, in the table's order."""
    joined = " ".join(texts)
    # A symbol is used where its text stands alone: not followed by a letter, so ``\phi`` is
    # not found in ``\phi_x``'s name, and a bare letter only between non-letters and outside a
    # bold face, so ``I`` is not found in ``\mathbf{I}``.
    return tuple(
        symbol
        for symbol in SYMBOLS
        if re.search(
            rf"(?<![A-Za-z\\_^])(?<!\\mathbf\{{)(?<!\\boldsymbol\{{){re.escape(symbol.tex)}"
            r"(?![A-Za-z])",
            joined,
        )
    )


_STERIC_MODEL = "electrolyte.corrections.steric.model"
_FLUX = (
    r"\begin{aligned} \nabla \cdot \mathbf{J}_i &= 0, \\ "
    r"\mathbf{J}_i &= -\bigl[{bracket}<parts>\bigr] \end{aligned}"
)
_DIFFUSION = r"D_i(\langle c \rangle, d)\, \nabla c_i"
_CLASSICAL_DIFFUSION = r"D_i^0\, \nabla c_i"
_IONIC_FORCE = r"-\left( F \sum_i z_i c_i \right) \nabla \phi"
_SPACE_CHARGE = r"\rho_{\mathrm{pore}}(\mathbf{x}) + F \sum_i z_i c_i"

# Each equation is the one its clause states, in its symbols, as the model assembles it.
_POISSON = Term(
    "Poisson",
    "PHY-03",
    r"-\nabla \cdot \left( \varepsilon_0\, \varepsilon_r(\langle c \rangle, \mathbf{x})\, "
    rf"\nabla \phi \right) = {_SPACE_CHARGE}",
)
# The bracket's coefficients carry their arguments, so a part does not fit beside them.
_NERNST_PLANCK = Term(
    "Nernst–Planck",
    "PHY-04",
    _FLUX.replace("{bracket}", _DIFFUSION + INLINE).replace(PARTS, PARTS_BELOW),
    part="Diffusion",
    own=_DIFFUSION,
)


def _migration(mobility: str) -> Term:
    return Term(
        "Migration",
        "PHY-04",
        rf"+ z_i\, {mobility}\, c_i \nabla \phi",
        joins="Nernst–Planck",
        inline=True,
    )


_STERIC = Term(
    "Steric flux",
    "PHY-05",
    r"+ D_i(\langle c \rangle, d)\, \beta_i\, c_i",
    correction=_STERIC_MODEL,
    joins="Nernst–Planck",
    defines=(
        r"\beta_i = \frac{a_i^3}{a_0^3}\, \frac{\sum_j N_A a_j^3\, \nabla c_j}"
        r"{1 - \sum_j N_A a_j^3\, c_j}",
    ),
)
_ADVECTION = Term("Advection", "PHY-04", r"- \mathbf{u}\, c_i", joins="Nernst–Planck")
_BODY_FORCE = Term(
    "Body force",
    "PHY-08",
    rf"\mathbf{{f}} = {_IONIC_FORCE}<parts>",
    absent=(_FORCE, r"\mathbf{0}"),
    shell=r"\mathbf{f} = <parts>",
    own=_IONIC_FORCE,
)
_DIELECTRIC_FORCE = Term(
    "Dielectric-gradient force",
    "PHY-23",
    r"- \tfrac{1}{2}\, \varepsilon_0\, |\nabla \phi|^2\, \nabla \varepsilon_r",
    joins="Body force",
    defines=(
        r"\nabla \varepsilon_r = (1 - \chi)\, \nabla \varepsilon_{r,f} + "
        r"(\varepsilon_p - \varepsilon_{r,f})\, \nabla \chi + \chi\, \nabla \varepsilon_p",
    ),
    note=r"In the electrolyte, $\chi = 0$ unless a solid fraction is supplied.",
)
_DECREMENT = Term(
    "Dielectric decrement",
    "PHY-23",
    r"+ \frac{D_i(\langle c \rangle, d)\, c_i}{R T}\, \nabla \mu_i^{\mathrm{ex}}",
    joins="Nernst–Planck",
    defines=(
        r"\mu_i^{\mathrm{ex}} = -\tfrac{1}{2}\, \varepsilon_0\, |\nabla \phi|^2\, "
        r"(1 - \chi)\, \frac{\partial \varepsilon_{r,f}}{\partial c_i}",
    ),
)
_DEBYE = r"\lambda_D^2 = \frac{\varepsilon_0\, \varepsilon_{r,f}^0\, R T}{2 F^2 c_0}"
_CORRECTIONS_LAW = (
    r"\begin{aligned} X(\langle c \rangle, d) &= X^0\, f^c(\bar{c})\, f^w(\bar{d}), \\ "
    r"\bar{c} &= \frac{\langle c \rangle}{1\,\mathrm{M}}, \qquad "
    r"\bar{d} = \max\!\left(\frac{d}{1\,\mathrm{nm}}, 0\right) \end{aligned}"
)
_EXPONENT = math.floor(math.log10(CONCENTRATION_FLOOR_M))
_MANTISSA = f"{CONCENTRATION_FLOOR_M / 10.0**_EXPONENT:.3g}"
_FLOOR = ("" if _MANTISSA == "1" else rf"{_MANTISSA} \times ") + f"10^{{{_EXPONENT}}}"
_CLAMPS = (
    rf" Each $c_i$ is clamped to $[{_FLOOR}\,\mathrm{{M}}, c_{{\max}}]$ before "
    r"$\langle c \rangle$ is formed. A correction with its bulk part off, or no bulk fit, has "
    r"$f^c = 1$, and with its wall part off, or no wall fit, $f^w = 1$."
)


def _momentum(viscosity: str) -> Term:
    return Term(
        "Momentum",
        "PHY-07",
        r"<left>- \nabla \cdot \boldsymbol{\sigma} = \mathbf{f}",
        defines=(
            rf"\boldsymbol{{\sigma}} = -p\, \mathbf{{I}} + {viscosity} "
            r"\left[ \nabla \mathbf{u} + (\nabla \mathbf{u})^{\top} \right]",
        ),
        note=FORCES,
    )


def _inertia(density: str) -> Term:
    return Term(
        "Inertia",
        "NUM-04",
        rf"{density}\, (\mathbf{{u}} \cdot \nabla) \mathbf{{u}}",
        joins="Momentum",
        left=True,
    )


EPNP_NS_TERMS: tuple[Term, ...] = (
    _POISSON,
    _NERNST_PLANCK,
    _migration(r"\mu_i(\langle c \rangle, d)"),
    _STERIC,
    _ADVECTION,
    _DECREMENT,
    _momentum(r"\eta(\langle c \rangle, d)"),
    _inertia(r"\varrho"),
    Term(
        "Velocity continuity",
        "NUM-04",
        r"<left>\varrho\, \nabla \cdot \mathbf{u} = 0",
    ),
    Term(
        "Variable density",
        "NUM-04",
        r"\varrho = \varrho(\langle c \rangle)",
        note=r"Each equation above that writes $\varrho$ uses it.",
        absent=(r"\varrho", r"\varrho^0"),
    ),
    Term(
        "Density continuity",
        "PHY-07",
        r"\mathbf{u} \cdot \nabla \varrho +",
        joins="Velocity continuity",
        left=True,
    ),
    _BODY_FORCE,
    _DIELECTRIC_FORCE,
    Term(
        "Corrections",
        "PHY-10",
        _CORRECTIONS_LAW,
        note=READS + _CLAMPS,
    ),
)

CLASSICAL: dict[str, Term] = {
    "Poisson": Term(
        "Poisson",
        "PHY-03",
        r"-\nabla \cdot \left( \varepsilon_0\, \varepsilon_r(\mathbf{x})\, \nabla \phi \right) = "
        rf"{_SPACE_CHARGE}",
        note=r"In the electrolyte, $\varepsilon_{r,f} = \varepsilon_{r,f}^0$.",
    ),
    "Nernst–Planck": Term(
        "Nernst–Planck",
        "PHY-04",
        _FLUX.replace("{bracket}", _CLASSICAL_DIFFUSION + INLINE),
        part="Diffusion",
        own=_CLASSICAL_DIFFUSION,
    ),
    "Migration": _migration(r"\mu_i^0"),
    "Momentum": _momentum(r"\eta^0"),
    "Inertia": _inertia(r"\varrho^0"),
    "Velocity continuity": Term(
        "Velocity continuity", "NUM-04", r"\varrho^0\, \nabla \cdot \mathbf{u} = 0"
    ),
    "Corrections": Term(
        "No corrections",
        "PHY-21",
        r"\beta_i = 0, \qquad f^c = f^w = 1",
        note="The model reads no correction and no steric flux.",
    ),
}
"""The classical model's records, by the name of the term each stands in for."""

WITHOUT_FLOW: dict[str, Term] = {
    "Nernst–Planck": Term(
        "Nernst–Planck",
        "PHY-04",
        _NERNST_PLANCK.equation,
        note=r"The model solves no flow: $\mathbf{u} \equiv \mathbf{0}$.",
        part="Diffusion",
        own=_DIFFUSION,
    ),
}
"""The records of a model with no flow, by the name of the term each stands in for."""

_NO_PROPERTY = Term(
    "No corrections",
    "PHY-22",
    r"f^c = f^w = 1",
    note="The model reads no property's correction; the steric flux stays.",
)
"""The corrections' record where no property is corrected and the steric flux is in force."""

POISSON_BOLTZMANN = Term(
    "Poisson–Boltzmann",
    "PHY-21",
    r"\nabla^2 \tilde{\phi} = \frac{\sinh \tilde{\phi}}{\lambda_D^2}, \qquad "
    r"\tilde{\phi} = \frac{\phi}{V_T}",
    defines=(_DEBYE,),
    note=r"It is solved on all of $\Omega$, for a symmetric salt of unit valence.",
)

LINEARISED_POISSON_BOLTZMANN = Term(
    "Linearised Poisson–Boltzmann",
    "PHY-21",
    r"\nabla^2 \tilde{\phi} = \frac{\tilde{\phi}}{\lambda_D^2}, \qquad "
    r"\tilde{\phi} = \frac{\phi}{V_T}",
    defines=(_DEBYE,),
    note=r"It is solved on all of $\Omega$, for a symmetric salt of unit valence.",
)

POISSON_ALONE = Term(
    "Poisson",
    "PHY-21",
    r"-\nabla \cdot \left( \varepsilon_0\, \varepsilon_r(\mathbf{x})\, \nabla \phi \right) = "
    r"\rho_{\mathrm{pore}}(\mathbf{x})",
    note=r"The electrolyte is water with no ions, at $\varepsilon_{r,f}^0$.",
)

PORE_CHARGE_FORCE_RECORD = Term(
    "Pore-charge force",
    "NUM-28",
    r"-\rho_{\mathrm{pore}}(\mathbf{x})\, \nabla \phi",
    note="The force on the body subtracts its work in the electrolyte; the momentum does not "
    "carry it.",
)
"""The force on the fixed charge in the electrolyte, which the force split reads and no model."""

CONDITIONS: dict[str, tuple[str, str]] = {
    "phi = 0": (r"\phi = 0", "ground"),
    "phi = V_bias": (r"\phi = V_{\mathrm{bias}}", "the bias"),
    "n.D = 0, zero charge": (r"\mathbf{n} \cdot \mathbf{D} = 0", "zero charge"),
    "continuity of n.D; n.(D_f - D_s) = sigma_s where a wall charge is set": (
        r"\mathbf{n} \cdot (\mathbf{D}_f - \mathbf{D}_s) = \sigma_s",
        "continuity; $\\sigma_s$ only where a wall charge is set; $\\mathbf{n}$ points from "
        "the solid into the electrolyte",
    ),
    "n.grad phi = 0, natural, unless a ladder rung imposes zeta or sigma_s": (
        r"\mathbf{n} \cdot \nabla \phi = 0",
        "natural, unless a continuation step sets $\\zeta$ or $\\sigma_s$",
    ),
    "c_i = c_i,cis": (r"c_i = c_{i,\mathrm{cis}}", "the cis reservoir's bulk concentration"),
    "c_i = c_i,trans": (
        r"c_i = c_{i,\mathrm{trans}}",
        "the trans reservoir's bulk concentration, cis's unless it is set",
    ),
    "n.J_i = 0, natural": (r"\mathbf{n} \cdot \mathbf{J}_i = 0", "no flux, natural"),
    "u = 0": (r"\mathbf{u} = \mathbf{0}", "no slip"),
    "sigma.n = 0, natural": (
        r"\boldsymbol{\sigma} \cdot \mathbf{n} = \mathbf{0}",
        "no stress, natural",
    ),
    "u_r = 0 essential, u_z natural": (r"u_r = 0", "$u_z$ natural"),
    "natural": ("", "natural"),
}
"""Each boundary condition a registered model states (PHY-09), as LaTeX and its name in words."""
