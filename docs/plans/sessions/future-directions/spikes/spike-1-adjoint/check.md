# Spike 1 — the independent check of the result

**Status:** record of the parent session, 23 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-1-adjoint`, in this folder, at `74b2141` as checked and at
`3dbeea8` with the section its report gained afterwards; this file records the check that the
[brief](brief.md) asks for before `00-overview.md` links the outcome.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: *feasible* stands, with no qualifier and with caveats of scope.** The
checker could not break it. Its own forward solves agree with the session's adjoint gradient, and
the adjoint that the brief's reviewer had built beforehand, which the session never saw, agrees with
the session's for all eleven parameters and three quantities at two states to 1.4 × 10⁻¹². The
checker was a fresh agent on Opus 5.6 at high effort, in its own worktree, told to try to break the
result. Its solves took about 0.8 core-hours, and no tracked file changed.

## What was checked, and how

- **The route.** One gradient is one solve with the transposed inverse, one assembly of the shape
  derivative and one transposed pass through the distance chain, which give a vector on the mesh's
  vertices that is then taken against the five displacement fields. The charge parameters are
  integrals against the same multiplier. Tangent solves are called by the checks, A1 and the
  diagnostics alone.
- **The marks.** All 132 stored Taylor records rescore to the session's outcomes with the
  checker's own arithmetic. With its own perturbed solves, at steps of its own, S1 and C1 agree
  along `s1`, `s3`, `s5`, `q1`, `q4` and `q6` at two states, at orders of 1.99 to 2.00; so do N1,
  E1 with and without the `r₀/r` factor, E2 and the held deposit's control. M1's seventeen fresh
  meshes have the session's hashes and values, and five further fresh meshes at each of the other
  two states put the gradient along `s1` within 0.043 % of the fitted slope.
- **Whether the test can pass a wrong gradient.** Fed to the session's own scorer, a gradient with
  the chain dropped, with NGSolve's default quadrature, or with the inverse in place of its
  transpose fails along every shape. One with the `r` weight frozen fails along `s1` to `s4` and
  passes along `s5`, rightly, because no radius moves there.
- **The rules of the test.** The largest stored last update of a perturbed solve is 4.8 × 10⁻¹⁴.
  The residual assembled with a rule for each term equals production's bit for bit on the base,
  perturbed and deformed states. The flow's indicator is held in the runs and in the gradient
  alike. The deposit's factor agrees with one the checker built from the elements' areas, and the
  code leaves the charge term out of the shape derivative.
- **The gates and the seam.** The quality computed on moved vertices matches NGSolve's deformed
  areas to 4 × 10⁻¹⁵ and refuses a mesh pushed until it inverts. With the unpatched source exactly
  the seven pores the brief names are mislabelled; with the patch all seventeen are right and T's
  mesh is unchanged.
- **The process.** The brief is byte-identical to its approved commit `7fc6a30`. Nothing under
  `tests/`, `data/`, `specification/` or `knowledge/` changed. The one patch to `src/` is four
  lines of `geometry/pore.py`, and it is listed. The checks were committed seven minutes before
  the first mark ran, and each mark ran once.

## The reading of D2

The diagnostic D2 asks that the mollified chain's tangent and transposed pass "satisfy their
identity to 10⁻¹⁰". By the first measure the session wrote, the identity along `s5` read
1.02 × 10⁻¹⁰. That measure divides by one random product, which was 10⁻⁴ of the two vectors'
norms. After seeing the number the session added two measures, which read 7.8 × 10⁻¹⁴ and
2.0 × 10⁻¹⁴, judged D2 to hold, said so among its departures and kept both readings.

**The parent session reads D2 as holding, and the qualifier *no mollified chain* does not attach.**
The brief names no normalisation, which is the brief's fault and not the session's. Divided by the
product of the norms, the usual form of the test, the checker finds at worst 2.6 × 10⁻¹⁴ along
`s5` over 200 draws and at most 5.6 × 10⁻¹⁶ along the other four. Divided by the product itself,
about 1.5 % of draws along `s5` exceed 10⁻¹⁰, with a median of 8.8 × 10⁻¹³: round-off over a number
near zero. D2's other half holds too, to 8.6 × 10⁻¹³ for `I` along `s1`. This reading was made
after the result, under the author's delegation, and the author may overturn it; the class is the
same either way.

## The caveats

1. **What *feasible* establishes.** On this kernel, in the mode `none`, with affine elements and
   primitive variables, the discrete gradient of `I`, `I_Na` and `Q` in a finite set of shape and
   charge parameters is exact and costs less than one solve, and along the radius it is the pore's
   gradient and not only the mesh's. It does not establish:
   - a gradient for a curved or a real pore's wall, for a stabilised mode or for the log branch;
   - behaviour at an active clamp that carries weight: the concentration driver's clamps were
     never active, and only the distance's cap at 3 nm was;
   - that a free wall contour has a gradient independent of the mesh: two rim nodes hold 7 to 34 %
     of the shape derivative, as the report says;
   - a carried charge's gradient that does not depend on the extension, 0.17 % here on a smooth
     ring;
   - anything about the transfer of a state, meshing afresh within a loop, or an optimiser.

   "Level 2 may be planned" is fair, and "Level 2 works" would not be.
2. **M1 covers less than its name.** It compares `s1` and `s5` with fresh meshes at one state. The
   taper, the constriction and the bump at the mouth were never compared with one. Along `s1` the
   evidence is strong. Along `s5` the reported 0.16 % flatters: a cubic fit gives 0.57 % for `I`
   and 0.96 % for `Q`, so M1 resolves `s5` to about 1 %, inside its bound of 2 %.
3. **The cost depends on the solve it is set against.** K1's 0.40 is against a solve damped at
   0.2, five iterations, as the brief prescribes. Against the same solve started undamped, three
   iterations, the ratio is 0.67 on the working mesh, and that is the number for an optimiser's
   budget. The checker's machine was not quiet; its ratios are of CPU time.
4. **C1's headline rests on the size guard.** `Q` along `q4` at 0.1 M is the one combination where
   10⁻⁴ `|J|` stands in for the central difference. Against the derivative itself the error is
   2.2 × 10⁻⁷, which passes.
5. **One sentence of the report claims too much.** "No line of the adjoint or of the chain has
   changed since the first mark was seen" holds for those two files. The shared function that
   builds every term the adjoint differentiates was edited after the marks, for the rule control.
   Gradients run again at the head equal the stored ones to 2 × 10⁻¹², so nothing moved.
6. **`FR-47`.** The identity between adjoint and tangent was run along the wall's charge and the
   radius alone. The ring has finite differences and not the identity, and no atom's charge was
   differentiated.

## Smaller points

- Twenty-seven of the stored floors `φ_J` are exactly zero, which empties the rule of 100 `φ_J`
  there. With a common floor of 4 × 10⁻¹⁵ `|J|` every outcome is unchanged.
- The rule control is marginal for `Q` along `s1` at 1 M, 2 × 10⁻⁶ against S1's 10⁻⁶. The brief
  bounds it for `I` alone.
- The held deposit's control along `s1` at 1 M reads 7.8 × 10⁻⁴, short of 10⁻³, at a state the
  brief does not ask for. E2 is measured at 0.1 M, where the control reads 6.0 × 10⁻³.

## Not checked

The state at −100 mV by the checker's own differences, and `s2`, `s4`, `q2`, `q3` and `q5` alone,
which the comparison with the reviewer's adjoint covers at two states. The Jacobian's check, the
partial derivatives' and the grid control were read and not run again. None of the measures
reported outside the verdict was repeated: the reach, the sensitivity along the wall, the clamps'
counts, the memory and the second extension.

## A fault of `main`, for the author

`CylinderPore.name_edges` still names a mouth's seam an electrode for some radii and thicknesses,
and the run then exits cleanly with a wrong current. Three sessions have now confirmed it
independently. It deserves a fix of its own whatever becomes of this spike.

## The spike's own answer

The spike's session agreed with every point and appended a dated section to its report, at
`3dbeea8`, changing no mark, no reported number and no existing file of results.

- **The edit after the marks.** The 99 gradients stored after it equal the marks' own bit for bit.
  The residual check run after it returned production's bits; its record had not been kept, so the
  session ran it once more and kept the result.
- **M1.** The checker's fits reproduce: along `s5` a cubic gives 0.57 % and 0.96 %, and without the
  outer pair 0.41 % and 0.62 %; along `s1` every fit is within 0.036 %.
- **The cost.** 0.67 against the undamped solve, good to about a tenth: an earlier timing gave
  0.59. The section tells an optimiser to budget 0.67.
- **The report's opening** now says that Level 2 may be planned and no more, and its section on
  `FR-47` says that the identity was run along the wall's charge and the radius alone.

## The author's confirmation

The parent session approved the brief's marks and read D2 as holding, both under the author's
delegation. Asked on 23 December 2026 whether they confirm those two decisions, the author
answered **"Confirm both"**. Wave 2b may be planned on the result.
