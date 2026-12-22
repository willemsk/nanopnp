# Spike 5a — the independent check of the result

**Status:** record of the parent session, 22 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-5a-consistent-pair`, in this folder, at `aa1c4f6` as checked and at
`b7869d9` with the section its report gained afterwards; this file records
the check that the [brief](brief.md) asks for before `00-overview.md` links the outcome. Planning
only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: *sound* stands, with caveats.** Every mark holds as the brief wrote it, and
the prototype C is the brief's model. The checker was a fresh agent on Opus 5.6 at high effort, in
its own worktree, told to try to break the result. Its solves took about 1.1 core-hours, and no
tracked file changed.

## What was checked, and how

- **The model, by reading and by running.** The extension's signs, its factors of ½, the factor
  `1 − χ` with its `∇χ` part and the cancelled solid force match the brief, and E and C_S differ
  from C only as the brief says. The checker then wrote C's weak form by hand from the corrections
  file and applied it to the stored converged states: the free residual is 10⁻⁹ of the migration
  term on the fluxes and 10⁻⁶ of the ionic force on the momentum. With the decrement or its force
  dropped it is 0.2, and with the solid part left in it is 0.76, so the test tells a wrong model
  from the right one.
- **The marks, recomputed** from `results/runs.csv` without the spike's scorer: 77 comparisons, all
  passing, against the 79 stored. The other two are constant rows of N1, which `runs.csv` confirms:
  134 of 134 rows converged, with no forced step.
- **A sample, solved again** with the checker's own script for the spread and the rest norm, and
  its own solid-fraction field on K2: K1 at 0.1 M for A and C on the second to fourth levels, and
  K2 at the third level for A, C and C_S. Every value agrees with the stored one to every digit
  compared.
- **The process.** The brief is byte-identical to its approved commit `af5e1f3`. Nothing under
  `src/`, `tests/`, `data/`, `specification/` or `knowledge/` changed against `35b72a9`. The checks
  were committed before the marks, and the extension and the scorer have not changed since. None of
  the report's choices favours passing. Commit order shows what was committed and cannot show that
  no mark was looked at earlier.

**Not checked:** K3, K4, the log branch, N1's path and every bias other than zero were recomputed
from stored records and not solved again.

## The caveats

1. **S3's factor of three against v1 depends on the mesh.** The checker added a fifth level to K1
   (`maxh_nm` 0.25, `wall_h_nm` 0.0125). At 0.1 M the ratio of C's rest norm to A's is 1.24, 1.23,
   1.45 and 1.79 at the brief's four levels and **2.63** at the fifth, still rising; at 1 M it is
   1.34 at the fifth. C's norm itself falls at every step, by 0.46, 0.51, 0.66 and 0.60. The mark
   was fixed on four levels and holds on them. It would probably fail one or two levels finer.
2. **The cause is the decrement at the mouths' sharp rims.** The checker split C's force at rest
   into a pure gradient and the part out of equilibrium, `−Σ c_i ∇μ̃_i`, and drove a Stokes solve
   with each. Of the squared out-of-equilibrium force, 88 %, 98.5 % and 99.7 % lies within 0.05 nm
   of a rim at wall sizes of 0.05, 0.025 and 0.0125 nm, and its norm grows with refinement. The
   flow it drives falls by only 0.6 a level and exceeds the gradient part's at the fifth level.
   E, which has no decrement, shows no such trend, and K2's blend removes it. The report's
   statement that the flow at rest is not concentrated at the rims is true of the velocity and not
   of its source.
3. **The 24 % of salt flux on K3 is a loss against v1, not against a measurement.** v1's `D_i` are
   fitted per ion; the figure is what the two sets of coefficients imply. On K3 the total current
   also falls, by 4.4 %, so "leaves the conduction alone" is K1's result.
4. **S1 tests the Einstein relation more sharply than the decrement.** The decrement's whole
   contribution to the spread on K1 at 0.1 M is about 0.022, twice S1's ceiling, and C's 0.005 to
   0.0067 is 20 to 30 % of it. S2, where C's spread on K2 is 0.0016 against E's 0.025 at 0.1 M, and
   the residual test above are the stronger evidence.

## The spike's own answer

The spike's session then added a section, *After the independent check*, to its report at
`b7869d9`, changing no mark and no stored result.

- **It reproduced the fifth level** with its own harness, to every digit quoted here
  (`results/after-check.csv`), and its own split of the force gives the same shares at the rims
  (`results/after-check-source.csv`): 87.9 %, 98.5 % and 99.7 % at 0.1 M, and 91 %, 98.9 % and
  99.8 % at 1 M.
- **It added an estimate for Wave 1.** The part out of equilibrium is the force a reduced-pressure
  form would keep, so the split estimates that form's flow at rest on K1: 12 to 19 % smaller at
  0.1 M, and 5 to 6 times larger at 1 M, where the two parts nearly cancel. The ions were held as C
  left them and the form itself was not solved.
- **It added a number for Spike 5b.** C's largest cell Péclet number on K1 at 0.1 M rises with
  refinement, 0.61, 0.82 and 1.19 over the third to fifth levels, and sits at a rim.

## What the caveats mean

- **For the verdict:** nothing. Spikes 5b and 5c build on C.
- **For Wave 1:** the state of rest of the consistent model at a sharp rim is limited by the
  decrement's second derivatives of the potential, not by the pressure's formulation. A
  reduced-pressure form would address the gradient part alone, and by the spike's estimate would
  make rest worse at 1 M. A blend of the permittivity across
  the wall addresses the rim's part, as K2 shows; a mesh refined at the rims is untested. Phase A's
  plan should state which of the two it takes.
- **For Spike 5b:** its marks on rest compare the coupled prototype with C on the same mesh, so the
  rim's part cancels in them.
