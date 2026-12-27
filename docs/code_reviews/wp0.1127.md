# Code review wp0.1127: Interactive explainers in the documentation, the plan's review

2026-12-27 · PR #1127, head `a5df064` · scope: the plan
[`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md) and
its amendments (VER-130 to VER-133, their lines in Appendix A, and the ruling record with its sidecar), against
`SPECIFICATION.md`, RUL-0.1127-1 to RUL-0.1127-15, RUL-8.24-2, the code at that head and `np-plan/wp.md` · reviewer: the
main session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Opus 5.6 at high · status: completed.

Checks run by the fixer: each finding read against the code it names. One trial outside the repository: example 07's case
resolved beside a supplied mesh and PQR file, with each of its sections kept and dropped in turn. No solve, and no test of
the repository but the `records` tests.

## Findings

All twelve are the review's, in its order; line numbers are the reviewed head's. Each was confirmed, two of them with a
correction to one of their statements (2 and 8). None changes a ruling of the author's. One new choice was taken under the
delegation of RUL-0.1127-15 and stands in the plan as Q9, and Q4 is narrowed.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Plan, line 341; D11; item 1 | A coupled state solved before the split would be found by its unmoved key and then refused by `solve/state.py:_gate`, whose `model` record gains `migration`. Confirmed | Fixed as first proposed: `_load_descriptor` reads a record without the key as true, as `_named_by_identity` does for the materials. The same loss stood in the plan's own text for a case that lists its terms, whose key was to gain *Migration*: the key now leaves that name out while the switch is on, so no key moves at all. VER-133 (g) and criterion 1 say so, and `test_solution_state.py` restores such a state |
| 2 | Important | Line 448; items 11 to 14 | The step from the base to a case on the pinned mesh was missing, and a mesh check could compare the pinned mesh with itself. Confirmed. One statement was too broad: the program does refuse a mesher's key beside `inputs.mesh`, but only one off its default (`io/case.py`), and the check's `size_scale: 1.0` is the default, so exactly that key passes unread | Fixed: *The pinned case* says what is dropped and added. A mesh check is a second exported mesh, never a key, and `prepare`, `export` and the index's reader each refuse equal mesh hashes (VER-132 (e)). The second page had no check of its own mesh: Q9 gives it one, two solves more |
| 3 | Important | Line 382; line 155; item 2 | Migration off was taken as round-off whatever else drives an ion. Confirmed: `decrement_drift` and the dielectric force do not vanish at bulk concentrations, nor need a registered drift | Fixed: the check is skipped only where every term in force is one of the library's that vanish there, so a registered term always keeps it. NUM-26's and NUM-27's amendments say the same. VER-133 (f) tests it with the installed package's drift, half of migration's, whose conductance has a closed form |
| 4 | Important | Line 503; step 5 | The confirmation at a close waited for a notice that could be missing. Confirmed against RUL-0.1127-14 | Fixed: every close runs it. The digest behind the notice gains the exporter and the locked versions of `ngsolve`, `numpy`, `scipy` and what they require (VER-132 (f)) |
| 5 | Important | Line 655; item 7 | VER-130 (a)'s pores have diffusion and migration alone. Confirmed: both fixtures keep the rungs up to 5 | Fixed as proposed: a second pore, solved as `epnp-ns` at its defaults, where each of the four terms must be present and above 10⁻⁶ of the largest |
| 6 | Important | Line 569; item 2 | `sweep/collect.py:_rectification` would divide round-off. Confirmed | Fixed: a note in place of the ratio, read from `routes_checked` or from a total that NUM-27's floor leaves unresolved, with a test (VER-133 (h)). `slope_conductance`, which the finding did not name, has the same fault and gives null. A sweep's crossing cannot meet it, being refused between equal reservoirs |
| 7 | Nit | Line 105; Q4; item 8 | The public API would have offered a current beyond the membrane's faces, which RUL-8.24-2 does not. Confirmed; the ruling's text allows no more | Fixed: no public argument. `post/sections.py:lumen_currents` is called by the exporter alone, and the test holds `RunData.section_currents` to its refusal |
| 8 | Nit | Line 588; item 5 | The salt test named no mesh. Confirmed. A base with an automatic wall size would mesh each salt at its own size, so the failure described needs the prototype's mesh to be supplied; either way it is not the page's mesh | Fixed: the eight solves use the second page's mesh |
| 9 | Nit | Line 558; item 1 | The test of the descriptor's partition was not in the done-criterion. Confirmed | Fixed: `test_warm_start_descriptor.py` is named |
| 10 | Nit | `wp0.1127-interactive-explainers.holds.yaml:3` | Three unbuilt rulings read as holding. Confirmed | Fixed: `open: WP0.1127` for RUL-0.1127-3, -6 and -9, and item 22 names the clause of each once it is built |
| 11 | Nit | Line 156; item 3 | VER-47 would contradict the schema. Confirmed, with the NOTE on PHY-21 already in the row and Appendix A's IF-03 not | Fixed: VER-47 has a row of its own, and item 3 amends it with the other two |
| 12 | Nit | `specification/a-traceability-matrix.md:86` | Four requirements lacked their link. Confirmed | Fixed: QR-04, QR-13, FR-24 and FR-25 gain their rows, and the closing paragraph names all eight |

**What the fixes moved besides.** The mesh checks go from four to six solves on the default mesh, whose time
the plan still lists as not known, so its estimate of two to seven hours stands unproven as before. Item 2 grows by `sweep/collect.py` and `post/reversal.py`. The In brief changes by one
word.

## The word targets

With the fixes the plan holds about 12,900 words against a target of 3,500: 1,500 in the grounding, 3,150 in the details
against 1,000, and 8,200 elsewhere against 1,500. Before the review it held 11,300, 1,250, 2,600 and 7,500. The growth is
the pinned case, the rule for round-off currents, the states already stored and the tests of each; every one is a check or
a fact that a builder would otherwise guess (RUL-p988-3).
