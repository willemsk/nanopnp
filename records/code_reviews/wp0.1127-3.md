# Code review wp0.1127-3: Currents by term, the lumen beyond the membrane, and the marked equations, part 2 of 5

2026-12-28 · PR #1130, base `0b544891`, head `85ab9feb` · scope: `git diff 0b544891...85ab9feb`, items 7 to 10 of the
plan [`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against NUM-23, NUM-24, PHY-10, FR-23, FR-40, QR-04, QR-13, VER-130 and VER-131 · reviewer: `np-reviewer`, Opus 5.6,
with the `/code-review` hunt's ten leads · status: completed. Part 1's review is [`wp0.1127-2.md`](wp0.1127-2.md).

Checks run: the diff of the code, the clauses, the guide and the tests, read against D2, D3, D12, Q4 and Q13. The new
assertions were run on the reviewed head's code, and each failed there.
KaTeX, the copy in
`web/vendor/`, was given the escaped names of finding 8. Tests run, all passing with the fixes:
`tests/tier1/physics/test_switchable_equations.py`, `test_composition.py` and `test_kernel.py`; `tests/tier1/post/`;
`tests/tier1/architecture/`; `tests/tier1/pipeline/test_extensions.py`; `tests/tier2/numerics/test_current_routes.py`;
and the `records` tests. No gate by hand, no benchmark, no sweep, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 10 are the hunt's leads, 11 and 12 the reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/physics/equations.py:256`; specification axis (VER-131; Q13) | Confirmed. A listed force on the water was shown in a base without the flow, though no state solves the water | Fixed: the switches that a term's slots need are read with those that name it. New test |
| 2 | Important | `src/nanopnp/physics/equations.py:127`; specification axis (VER-131) | Confirmed. With no correction of the permittivity, `within` named the dielectric decrement, which no equation then holds | Fixed: `within` holds only the ids that the finished equations hold. New test |
| 3 | Important | `src/nanopnp/physics/equations.py:285`; specification axis (VER-131) | Confirmed. Of two forces left without the body force, the first one's mark held the whole equation, the second force in it | Fixed: a part is marked as the whole equation only where it is the only one in it; otherwise each has its own mark. New test |
| 4 | Important | `src/nanopnp/physics/kernel.py:318`; specification axis (VER-130 (b)) | Confirmed. A name was resolved over the terms in force for a current and over those shown for a mark, so a package's term called *Diffusion* moved it from state to state | Fixed: both resolve it over every term that the model can hold (`registry.every_term`). VER-130 (b) says so. Two new tests |
| 5 | Important | `src/nanopnp/physics/equations.py:353`; specification axis (VER-131; PHY-08) | Confirmed. The momentum's note said that the solve applies forces that are only offered | Fixed: where a force switches, the note reads "The solve applies each of these forces here while it is switched on: …". Where none does, it is `written`'s. The test of the text compares the note in that form |
| 6 | Minor | `src/nanopnp/physics/equations.py:344`; specification axis (VER-131) | Confirmed. The definitions and the factors of a force that stands for its host had no mark | Fixed with 3: it is marked as every other part is. Asserted in the test of such a force |
| 7 | Minor | `src/nanopnp/post/sections.py:313`; standards axis | Confirmed. No section, by term, gave no species | Fixed: each species keeps its key, with an empty array. Asserted in the test of `by_term` |
| 8 | Minor | `src/nanopnp/physics/equations.py:146`; standards axis | Confirmed for the backslash and for `^`, which KaTeX refuses in text. It reads `~` as a space, so the character was lost | Fixed: the three are written by their text commands. The test's name holds all three |
| 9 | Minor | `src/nanopnp/physics/equations.py:293`; standards axis | Confirmed | Fixed: `switchable` raises `UnknownNameError` for a path that switches no term or fitted factor of the model, or that the model takes at one setting alone, and for a term that is not on the list of terms. No test, by §8.2.13 N1: the refusal guards no number |
| 10 | Minor | `src/nanopnp/post/indicator.py:239`; physics axis (NUM-24, NUM-26) | Confirmed. Beside an analyte the fluid is a ring that does not reach the axis, and the section was refused for a false reason | Fixed: the slice starts from the axis and from an analyte's surface, and what separates the reservoirs is checked as before. NUM-24's NOTE and VER-130 say so. New test: the indicator equals `axial_indicator`'s there |
| 11 | Minor | `src/nanopnp/physics/kernel.py:318`; physics axis (VER-130) | Confirmed by reading. Two terms could still get one name, where one's `part` is the other's own name and that other's `part` is taken too. The second current would then replace the first, and the sum would lose a term | Fixed: a `part` is used only where no other term has it as its name or its `part`, so the names are always distinct. No test of its own |
| 12 | Trivial | `specification/07-verification/02-tier-1.md:109`; specification axis | VER-131 did not say what 1 to 3, 5 and 6 hold | Fixed: a new (f) |

## Left to the author

Nothing.

## Checked and found true

- **A term's current (NUM-23, NUM-24, QR-13).** Each term's integrand is built among all the terms in force, closed by
  the residual's own slot and integrated by the whole flux's rule over the fluid, so no formula of the model is written
  twice. The sign, the valence and the azimuthal factor are those of `indicator_currents`. The flux form has no `1/r`,
  and a slot that had one would keep its minimum order. A vector that is not finite is refused.
- **The stabilisation.** It has a vector of its own, built with every term in force, because its wind sums their drifts.
- **The tests' oracle.** The sum is compared with the whole flux's own integral, whose code does not use the vectors, and
  each term of the extended flux is held above 10⁻⁶ of the largest, so none passes by being absent.
- **The lumen's indicator.** Any `ψ` that is 1 on cis and 0 on trans gives the run's current, and `check_indicator` holds
  both. The refusals leave no case where the slice reaches an electrode, or where the fluid beside it joins its two
  faces.
- **What a user is offered (RUL-8.24-2, Q4).** `lumen_currents` is in no `__all__` and no public function reaches it, and
  a section at or beyond a face is refused as before. The kept answers are keyed by `by_term`.
- **The equations (PHY-10, D12).** Each factor is `X⁰` times `f^c` and `f^w`, marked only where the file fits it.
  Diffusion is fixed and gives the registry's reason.
- **The test scope (§8.2.13 N1).** No test is dropped: each is of VER-130 or VER-131.
- **Layering and guards (QR-13, CON-07, CON-10, CON-12).** No weak form is added, no import edge moves, and no dependency
  is added.
