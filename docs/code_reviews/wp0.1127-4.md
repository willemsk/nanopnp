# Code review wp0.1127-4: The study file, the exporter and the job that computes the data, part 3 of 5

2026-12-28 · PR #1136, base `f5d6a025`, head `1de2bcf8` · scope: `git diff f5d6a025...1de2bcf8`, items 11 to 15 of the
plan [`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against VER-132 (a) to (i), VER-46, §5.3.4, §2.6, §8.4.1, VER-70, NUM-17, NUM-18, NUM-23, NUM-24, CON-09 and
RUL-0.1127-1 to RUL-0.1127-20 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's fifteen leads, judged
after the reviewer's own findings · status: completed. Part 2's review is [`wp0.1127-3.md`](wp0.1127-3.md).

Checks run: the diff of the code, the workflow, the clauses and the tests, read against D1 to D15 and Q1 to Q16. The
stored records of the rehearsal behind Q14 were read, both voltages, 32 states. The fields of 84 stored solves of ClyA
(`wall/`) were read on the page's grid from a copy. The upload script was run against a stand-in for `gh`. Tests run,
all passing with the fixes: `tests/tier1/validation/test_explainers.py` and `test_nan_gates.py`;
`tests/tier1/architecture/test_layering.py`; `tests/tier1/sweep/`;
`tests/tier1/solve/test_warm_start_fallback.py`; `tests/tier2/sweep/test_sweep.py`; and the `records` tests. The new
tests of findings 1, 3 and 4 fail on the reviewed head's `explainer_export.py`, and each new test of findings 7, 8, 10 to
14 and 16 to 18 on the code before its fix. No gate by hand, no benchmark, no sweep, no `--nightly`, and the job was not
started.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the reviewer's own, and the hunt's leads 1, 2, 3, 4 and 7 are
the same faults. Findings 10 to 19 are the hunt's other leads. *The hunt's leads* gives each its outcome.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/validation/explainer_export.py:316`; physics axis (RUL-0.1127-20; NUM-18) | Confirmed. A solve that fails from a neighbour's state is begun again from scratch (`solve/stage.py:346`), and only that second refusal was recorded. It is the same whichever neighbour was offered, so the first further start always looked like a repeat, and the second was never tried | Fixed: the solve chains the neighbour's refusal to its own, a sweep's row keeps it as `start_refusal`, and two refusals are compared only where they come from two starts. New tests of the solve, the row and the retries; §5.3.4 and VER-132 (d) say so |
| 2 | Important | the plan, Q14; `specification/history/wp0.1127-interactive-explainers.md:57`; specification axis (RUL-0.1127-20) | Confirmed from the rehearsal's records. In all 11 states "refused again at the same value" the values are equal to the last bit, over two or three tries: the solve from scratch, repeated. A log holds the neighbours' own refusals for two solves, −0.360891 and −0.0564391, which differ from the solve from scratch's and lie elsewhere. So "it is the solution on that mesh that fails" was not shown | Fixed: the plan and the ruling's record say so. The author's choice stands. To be measured again |
| 3 | Important | `src/nanopnp/validation/explainer_export.py:309`; physics axis (RUL-0.1127-20) | Confirmed. A group's first state is solved after its approach and again, from scratch, in the group's sweep. Where it was refused, the two refusals of the one solve counted as two starts, so the state that every other in its group starts from got no further start | Fixed with 1. New test |
| 4 | Important | `src/nanopnp/validation/explainer_export.py:477`; specification axis (D4; QR-12) | Confirmed. One solve that did not converge got no further start and then stopped the export, which ends with the runner: up to 442 states lost | Fixed: it, and an iterative solve that misses its gate, gets the same further starts, and then is a state `not converged`, whose `why` holds the solver's words. It holds no refusal, so the page can tell the two apart. Any other failure stops the export as before. New test; VER-132 (d) |
| 5 | Important | `src/nanopnp/validation/explainer_export.py:311`; specification axis (VER-132 (g)) | Confirmed. The index named the planned neighbour as a state's start, also where that neighbour had no solution or its state failed and the solve was from scratch | Fixed: the start is read from the solution's own record. None is a solve from scratch |
| 6 | Important | `.github/scripts/explainer-upload.sh:28`; standards axis | Confirmed by reading. One failed call at the end of a job lost its solves | Fixed: each upload is tried four times over some two minutes. Run against a stand-in for `gh` that fails twice, and always |
| 7 | Minor | `src/nanopnp/validation/explainer_export.py:443`; physics axis (NUM-17; VER-132 (c)) | Doubt. The positivity gate reads the nodes, and between them a quadratic can dip below zero. One such grid point stopped the export of the whole job. None of the 84 stored solves has one; the least value is 0.5% of the bulk's | Fixed: a point under a tenth of the ion's least nodal value has no value on the map, so a dip that stays just above zero does not stretch the scale either. 42 stored solves read again lose no point. New test |
| 8 | Minor | `src/nanopnp/validation/explainer_export.py:677`; standards axis (D1) | Confirmed by reading. How a quantity is coded was looked up with every field taken for an ion, which is right only where a study lists the concentrations first, as both do | Fixed: the coding travels with the state's values. New test |
| 9 | Minor | `tests/tier1/validation/test_explainers.py:277`, `:285`; standards axis (§8.2.13 N1) | Confirmed. Two tests and one assertion held refusals of a wrong name in a study's file, which guard no number and stand in no clause | Dropped, in a commit of their own |
| 10 | Important | `docs/scripts/explainers.py:293`; physics axis (VER-132 (g); RUL-0.1127-14) | Confirmed. The check at a phase's close kept its store, so a second one was given the first one's states and could record a version that solved nothing | Fixed: each check solves into an empty store, and `confirmation` refuses a store that holds one of its states. New test |
| 11 | Important | `src/nanopnp/validation/explainer_export.py:825`; specification axis (VER-132 (f)) | Confirmed. An edited base case joined and passed the check, though the index holds its text, equations and deviations | Fixed: the study's digest covers both files, so `take` and `check` refuse the difference. The index gains no key. New test |
| 12 | Important | `src/nanopnp/validation/explainer_export.py:445`; specification axis (D1) | Confirmed. A field that only the flow brings in, as the pressure, stopped the export of a study that switches the flow | Fixed: a map leaves out what its run does not hold. New test |
| 13 | Important | `src/nanopnp/validation/explainer_export.py:773`; physics axis (VER-132 (b)) | Confirmed. Where the full model was refused, a sample's gap in amperes was compared with a relative limit, so its currents always passed. The maps' ranges had the reverse fault there: the round-off of an even field would have counted as a contradiction | Fixed: without a full model the state's own currents and largest values are the measure, with a floor of 10⁻¹⁸ A. New test, of an honest and of a wrong sample |
| 14 | Important | `src/nanopnp/validation/explainer_export.py:655`; specification axis (D4) | Confirmed. A job whose states are all refused could not be exported | Fixed: it names the pinned mesh, the one it solves on. New test |
| 15 | Minor | `src/nanopnp/validation/explainer_index.py:637`; standards axis | Confirmed. `extractfile` raises for an absent name | Fixed. No test, by §8.2.13 N1: the build failed before too, in other words |
| 16 | Minor | `src/nanopnp/validation/explainer_index.py:782`; physics axis | Confirmed. At 0 mV the current is round-off, and another round-off was printed as a change | Fixed: where nothing drives an ion in either, only the status is compared. New assertion |
| 17 | Minor | `src/nanopnp/validation/explainer_export.py:443`; specification axis (VER-132 (c)) | Confirmed. Without the velocity among its fields a study had its water at rest everywhere | Fixed: rest is read from the run. New test |
| 18 | Minor | `src/nanopnp/validation/explainer_export.py:767`; specification axis (VER-132 (b); RUL-0.1127-20) | Confirmed. A sample refused from its one start was said to contradict its claim | Fixed: it is solved again from the state that it should equal, to which it converges only where the claim holds. Without a solution it still stops the export, since the claim is then not tested, and the message says that. New test |
| 19 | Minor | `src/nanopnp/validation/explainers.py:932`; standards axis | Confirmed. A wrong entry of `confirm:`, `mesh_check: of` or `fields:` was found only after the solves | Fixed: `compiled` reads all three, so `prepare` and `plan` refuse first. A logarithmic scale is refused for anything but a concentration. No test, by §8.2.13 N1 |

## The hunt's leads

All fifteen are confirmed and fixed; none is refuted.

| Lead | Finding | Lead | Finding | Lead | Finding |
|---|---|---|---|---|---|
| 1 | 1, 2, 3 | 6 | 11 | 11 | 16 |
| 2 | 5 | 7 | 8 | 12 | 17 |
| 3 | 4 | 8 | 12 | 13 | 15 |
| 4 | 7 | 9 | 13 | 14 | 18 |
| 5 | 10 | 10 | 14 | 15 | 19 |

Lead 2 also names a circle of starts. With the starts really used none can arise, and the index's reader refuses one, so
`_grown` never meets it. Lead 4 proposed the lowest code for a dip; it has no value instead, since the lowest code would
show a number that no solution has.

## Left to the author

Nothing.

## Decided by the main session

- **A job that ends before its export loses its solves.** A crash of the exporter, a claim that a sample contradicts, a
  worker killed twice, a matrix that cannot be factorised or the limit of 350 minutes discards up to 442 states, one to
  two hours of solves. A state's store is some 6 MB, so a voltage's is some 2.6 GB, past the 2 GB of one file of a
  release. **Decided under the author's delegation (RUL-0.1127-15), 28 December 2026: the run starts as it is,** because
  a failed voltage can be run again alone in one to two hours. The alternative, option A, was a step that keeps `out/`
  with `actions/upload-artifact` for a week where the job failed; it needs the author to run `gh actions-lock` first.

## Checked and found true

- **A state's own numbers.** Each state is found by its assignments, its maps by its id, and each combination by a table
  that the reader checks against the couplings. An export in a step of its own repeats the solves' order from disk.
- **The currents by term (NUM-23, NUM-24).** They are taken over the run's own band and held to its currents. The profile
  is held to 10⁻³ of the largest term's current; the largest departure measured is 4.7 × 10⁻⁵.
- **The two meshes.** The pinned case holds no key of the mesher, and `prepare`, `export` and the reader each refuse a
  check on the states' own mesh.
- **A person starts the job (RUL-0.1127-11).** `workflow_dispatch` is its only trigger, no other workflow names it, and
  only the steps that upload hold the token. `actions.lock` needs no new entry.
- **The release (§8.4.1).** Its tag has no digit, it is never the latest, and a file named by its digest is not
  replaced by other bytes.
- **Layering and dependencies (CON-07, CON-09, CON-10, QR-13).** No import edge moves, no weak form is written again, and
  the site's scripts take only KaTeX and Inter.
