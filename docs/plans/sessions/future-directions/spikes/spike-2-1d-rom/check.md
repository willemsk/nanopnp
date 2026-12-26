# Spike 2 — the independent check of the result

**Status:** record of the parent session, 23 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-2-1d-rom`, in this folder, at `8fcb129` as checked and at
`9e12d25` with the section its report gained afterwards; this file records the check that the
[brief](brief.md) asks for before `00-overview.md` links the outcome.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: the fail stands on both ranges, with a caveat about what it means.** The
checker's own 1D models, written from the brief, reproduce the session's values; its own scorer
reproduces every mark and every class; and no error of the reference that it could find or
simulate brings the best variant, V3, near passing M1. The caveat is that the fail belongs to the
brief's ion-by-ion mouth term and not to 1D models in general, and that the report misnames the
cause. The checker was a fresh agent on Opus 5.6 at high effort, in its own worktree, told to try
to break the result in either direction. Its solves took about two core-hours, and no tracked file
changed.

## What was checked, and how

- **The 1D models.** The checker solved the radial Poisson–Boltzmann equation by shooting, where
  the session uses finite volumes. V1 and V2 agree on all 450 designs to 7 × 10⁻⁵ in `G` and
  10⁻⁴ in `Q`, and V3 to 3 × 10⁻⁵ and 8 × 10⁻⁵. The units, the access term and the uncharged limit
  are right: at zero charge V1 and V2 return Maxwell–Hall.
- **The marks.** M1 to M6, on both ranges, for every variant and the index, recompute to the
  stored values at the report's precision, and every class agrees. The bootstrap intervals differ
  by up to 0.01, from the order in which rows are drawn.
- **The 2D reference.** A repeat of nine designs at the session's settings matches to the printed
  digits. Every solve the checker ran passed the gates a library solve skips: the two current
  routes agree to 1.3 × 10⁻⁷, the smallest wall distance is positive, and the mesh's quality is
  above its limits. The finest mesh of the pilot moves `G` by at most 0.18 %.
- **The mouth seams.** A detector of the checker's own, which tests an edge's end points, finds no
  faulty geometry among all 52 at their actual reservoir radii, and catches both known-bad
  controls. The session's own check of its 102 stored meshes found none either.
- **Robustness.** In 150 trials each of random errors of 0.65, 1 and 2 % on the reference, V3
  never passes M1 or the fourth objective of M4. With every design corrected for its finite
  reservoir, V3's M1 is unchanged on the whole set and moves from a median of 0.705 to 0.709 above
  1 nm. Dropping all of 0.01 M, or 0.01 and 0.03 M together, leaves the lowest cell at 0.093.
- **The ranges.** The brief defines exactly two and no narrower one, and *fail* is its class for
  these numbers.
- **The process.** The brief is the same blob at its approval, on the parent branch and at the
  head. Nothing changed under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`. The
  models are unchanged since `d3b38aa`, before the factorial, and running V3 again returns the
  stored `G` to 5 × 10⁻¹². The scorer gained its figures and a diagnosis and no mark or limit.

## The caveats

1. **The failure is the brief's ion-by-ion mouth term's, and the report misnames it.** The report
   blames "the access term of an uncharged pore". An uncharged pore's mouths have a resistance of
   `1/(2Rκ)`, with `κ` summed over both ions, and at −0.1 C/m² and 0.01 M the reference's mouths
   are 0.94 to 1.36 times that, so the uncharged term is roughly right there. V3 is too large
   because the brief gives each ion a series of its own, `1/(2Rκ_i)`: a pore that carries Na⁺
   alone then gets 2.55 times the uncharged mouth resistance. This is a fault of the brief, which
   the parent session wrote, and not of the session's work.
2. **One series for the total current would have met every mark, which cannot carry a verdict.**
   With V3's lumen and transport number kept and one series for the total current, the same
   series the brief already uses for the lumen's field, the checker finds:

   | Range | M1: pooled, median, lowest cell | M4: recall and regret on objectives 1, 2 and 4 | M5 |
   |---|---|---|---|
   | Whole set | 0.975, 0.907, 0.629 | 1.00 and 0.000 on each | +0.201, interval 0.156 to 0.252 |
   | Radii of 1 nm and above | 0.975, 0.843, 0.629 | 1.00 and 0.000 on each | +0.238, interval 0.176 to 0.312 |

   The variant lies outside the brief and was tried after the reference was seen. It is not shown
   to be right physics either: it overpredicts `G` by about 35 % at 5 nm, 0.01 M and −0.1 C/m²,
   so errors may cancel. What it shows is that "this evidence does not support planning the
   filter" is not "a 1D filter cannot rank cylinders". A second brief, with this term registered
   beforehand and scored on designs not yet seen, would be a cheap test.
3. **The pilot understates the reference's reservoir error.** Its corners are not the worst
   designs. At 0.01 M, a radius of 2 nm, a thickness of 12 nm and −0.1 C/m², doubling the
   reservoir moves `G` by −1.40 %, beyond the brief's 1 %, and no pilot design was there. An
   ion-by-ion estimate of the resistance beyond the reservoir, `1/(πκ_i R_res)`, matches the
   checker's solves at strong charge and low salt to about 0.1 of a point; against an infinite
   reservoir it puts the worst design at −2.75 % and 35 designs beyond 1 %. The brief's rule was
   followed, because it judges pilot designs alone, but "a reference error of 1 %" is not a bound
   over the set. No class changes.
4. **The two ranges fail with different strength.** On the whole set V3 passes M1's pooled and
   median limits and fails on the floor, which five cells miss, and it fails M4. Above 1 nm it
   fails all three parts of M1, and M4.

## What carries the failure

- Five cells fall below 0.50: 5 nm at 0.01, 0.03, 0.1 and 0.3 M, and 3.5 nm at 0.3 M.
- The designs at −0.1 C/m² carry it. V3 ranks them at or near the bottom of each cell, where the
  reference ranks the 12 nm ones at or near the top. Without them V3's lowest cell is 0.59 and
  M4's recall is 1.00.
- The session's ratio of mouth resistances, 1.8 to 2.7 at −0.1 C/m² and 0.01 M, is right. The
  checker's own integral of Na⁺'s driving force along the axis gives 4.2, 2.5 and 1.2 × 10⁹ Ω at
  1, 2 and 5 nm, against the session's intercepts of 4.25, 2.49 and 1.15 × 10⁹ Ω.
- **The mechanism.** The counter-ion cloud spills out of the pore: on the axis at the mouths, Na⁺
  is 20 to 29 times its bulk value at a radius of 1 nm and 3 to 4 times at 5 nm. That supports
  extra conduction by the double layer at the mouths. It does not show that a published
  surface-conduction correction would repair the ranking, and in these cases the lumen's wall
  alone is charged, not the membrane's faces.

## Smaller points

- M4's admission has a second reading. The brief says "`G` is at least the median" and the session
  read `G` itself, the literal reading. On `G` over V0's instead, V3's fourth objective passes on
  the whole set and fails above 1 nm. No class changes, because M1 fails either way.
- Three claims cannot be checked from the repository: the 22.1 core-hours, whose log is not
  committed; the author's two approvals of a larger budget; and that the marks ran once.
- The refinement of the pilot was settled in three commits: a doubling set while the first pilot
  still ran, then a tripling, then a halved element share after a mesh gate failed. The check
  counts this as the one refinement the brief allows, and the report lists it.

## Not checked

No 2D solve of the checker's lies in the failing cells at 0.03 and 0.3 M; the estimate for an
infinite reservoir covers them. The session's stored meshes, manifests and core-hours log are not
in the repository. The total-current variant was not tried on designs outside this set, nor any
published access correction. Lee *et al.* (2012), which the session could not open, was read in
its abstract alone.

## The spike's own answer

The spike's session appended a dated section to its report, at `9e12d25`, changing no mark, no
reported number and no existing file of results, and confirmed the check's numbers with its own
code and no further 2D solve. It agrees that it misnamed the cause, and it disagrees with one
word of this record.

- **The mouth term is a choice of the brief's and, in the session's reading, not a fault.** The
  reference's reservoirs do conduct ion by ion: over the 59 reservoir doublings of the refined
  pilot, an ion-by-ion estimate misses the change of `G` by 0.028 % in the root mean square, and a
  total-current estimate by 0.125 %. The agreement of the reference's mouths with `1/(2Rκ)` is
  particular to −0.1 C/m² and 0.01 M: at a radius of 0.5 nm and −0.1 C/m² they rise to 1.26, 1.81
  and 2.55 times it at 0.03, 0.1 and 0.3 M, and at 0.3 M that is 0.96 of Na⁺'s own term. The
  session reads ion by ion as right far from the pore, and the double layer's conduction close to
  the mouths as what is missing. The checker's enrichment of Na⁺ at the mouths supports that
  reading, and neither proves it. The parent session takes the point: caveat 1's "fault" is better
  read as "a term that lacks the double layer's conduction near the mouths".
- **The total-current variant.** Its marks are confirmed as the table gives them. It is too high
  in `G` for 98 % of designs, by 35 to 38 % at the checker's corner and by a factor of 3.3 at
  worst, and its median error in `ln G` is 0.112 against V3's 0.044. It ranks better and predicts
  worse. The report suggests that a second brief register it beside an ion-by-ion variant with the
  double layer's conduction at the mouths.
- **The reservoir.** From the estimate, 2 designs move beyond 1 % on doubling and 35 against an
  infinite reservoir, the worst by −2.75 %. The estimate runs up to a quarter low for the pilot's
  narrowest, thickest pores, so the counts may be slightly low.
- **The record.** The core-hours log is now committed, 162 entries and 22.1 core-hours. Only one
  refined set of the pilot was ever judged against the limits. The store of solutions, meshes and
  manifests, 869 MB, exists in the session's container alone.
