# Spike 2b — two repaired mouth terms for the 1D model, on designs not yet seen: brief

**Status:** approved by the author on 23 December 2026, as written, after an independent review of
the first draft and that reviewer's second pass (Opus 5.6 at high effort, the same day). The author
asked for the brief ("Draft the brief now"), answered "Approve and launch" to the whole, and
answered "Keep Spike 2's mark" on M4's fourth objective. This commit precedes every reference solve
of the spike, the reviewer's 28 probes apart, and the file is not edited afterwards; the spike's
report records every departure from it. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

This spike follows Spike 2 of [00-overview.md](../../00-overview.md), whose
[brief](../spike-2-1d-rom/brief.md) failed as registered on both ranges and whose
[check](../spike-2-1d-rom/check.md) placed the failure in the brief's mouth term. It gates the same
thing: the multi-fidelity pre-filter of Tier B Level 1 in Wave 2
([reverse-design-tier-b.md](../../reverse-design-tier-b.md)).

## The question

With one of two mouth terms registered here in place of Spike 2's, does the 1D model rank
cylindrical pore designs as 2D ePNP-NS ranks them, on designs whose reference no session has seen,
closely enough that a Level 1 optimiser may discard candidates on the 1D model alone?

**What a verdict covers** is what Spike 2's would have: uniformly charged straight cylinders at
one bias, within the ranges of the design set. It says nothing about a shaped pore, a charge that
varies along the axis, charged membrane faces, or rectification.

**Why the designs must be new.** Both terms were chosen with Spike 2's 450 reference values in
view, and [development.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/development.md) records what was tried. On those designs their scores
are a fit and not a test.

**How far the new designs test.** Every level of the factorial below lies between levels that Spike
2 solved. The brief's reviewer interpolated Spike 2's reference onto the new designs, with an error
of 1.3 to 1.7 % in the root mean square, and that forecast has W1 passing on both ranges, V3 failing
on both, and W2 at the limit of M4. The factorial therefore tests mainly that the terms' scores are
smooth between the seen levels and do not hang on the old grid. A block of designs outside Spike 2's
ranges, scored apart, tests more. The reviewer also solved 28 designs of the new set and of the
block in 2D, to probe the sweeps, and compared them with no model; apart from those, no session has
seen a reference value of the new set.

## What Spike 2 left

Spike 2's best variant, V3, puts each ion's lumen conductance `g_i` in series with that ion's own
Maxwell–Hall mouths, `1/(2Rκ_i)`. Two things were found wrong with that series.

- **The counter-ion's cloud spills out of the mouths.** On the axis at the mouths Na⁺ is 20 to 29
  times its bulk value at a radius of 1 nm and 0.01 M. The mouths conduct the counter-ion better
  than bulk electrolyte does, and V3 gives `G` at 0.39 to 0.58 of the reference at 0.01 M and
  −0.1 C/m².
- **Advection is not conduction.** `g_i` holds the charge that ion carries in the electro-osmotic
  flow. In a wide pore at 0.1 M and above that flow moves bulk salt: the cation's conductance per
  length rises and the anion's falls by the same amount, and the two cancel in the current. A
  series for each ion puts each half against that ion's mouths, where they no longer cancel, and
  V3 ranks a strongly charged wide pore below an uncharged one. The flow carries bulk salt through
  the mouths without any conduction there.

## The models

All of Spike 2's models are taken from its `rom.py` on `claude/spike-2-1d-rom` at `9e12d25`,
unchanged: V0, the three indices, and V3 with its profile, properties and local factors. The
session fits no parameter of any model to any reference.

**The lumen's parts**, from V3's section integrals at unit axial field, ions in the order Na⁺,
Cl⁻:

- `m_i = F ∫ c_i μ_i dA`, the migration's conductance per length;
- `a_i = F ∫ c_i u₁ dA`, the charge the ion carries in the flow `u₁(r)` at unit field, so that
  V3's `g₊ = m₊ + a₊` and `g₋ = m₋ − a₋`;
- `q₁ = ∫ u₁ dA`, the flow at unit field, and `c̄_i`, the section's mean of the ion's
  concentration;
- `κ_i`, the ion's bulk conductivity, `κ = κ₊ + κ₋`, `g = g₊ + g₋`, and `λ`, the variant's
  screening length, `λ⁻² = F c₀ (μ₊/D₊ + μ₋/D₋)/ε`.

The flow is V3's: the lumen's share of the field is `s = (L/g)/(L/g + 1/(2Rκ))`, the mouths'
hydrodynamic factor is `h = 1/(1 + 3πR/(8L))`, and the field that drives the flow, per volt
applied, is `e = s h/L`. `Q = q₁ e V` for every model here.

**W1, one series for the total current.** `G = [L/g + 1/(2Rκ)]⁻¹`, the series V3 already uses for
the lumen's field. The transport number is V3's, from V3's two series.

**W2, each ion's migration in series with its own mouths, with advection given by the flow.**

- *The mouths.* Each ion's two mouths have the resistance `ρ_i = f_i/(2Rκ_i)`, where
  `f_i = R ∫ exp(−ψ_i(ρ)) ρ⁻² dρ` from `R` to infinity and
  `ψ_i(ρ) = ½ ln(c̄_i/c₀) · (R/ρ) · exp(−(ρ − R)/λ)`. The ion's concentration at a mouth is thus
  the geometric mean of its mean in the lumen and its bulk value, and it relaxes to the bulk as a
  screened potential does. The half is the linear result for the end of a long charged cylinder
  in a uniform medium, taken here as an assumption: the membrane breaks that symmetry, and at
  0.02 M the screening length of 2.2 nm is not small against a membrane of 5 nm. The advection of
  the spilled cloud outside the pore is left out; the reviewer puts it at 1.5 to 12 % of `I₊` at
  −0.1 C/m². `f_i` is 1
  for an uncharged pore, below 1 for the counter-ion and above 1 for the co-ion. It is computed by
  the trapezium rule on 4,000 equal intervals of `t = R/ρ`.
- *The currents*, per volt applied:
  `I₊ = [1 + a₊ e L/m₊ + F c₀ q₁ e ρ₊] / (L/m₊ + ρ₊)` and
  `I₋ = [1 − a₋ e L/m₋ − F c₀ q₁ e ρ₋] / (L/m₋ + ρ₋)`.
  They follow from two statements for each ion. In the lumen its current is its migration under
  its own drop plus the advection the flow gives it. In the mouths the drop is the resistance
  times the current less the bulk salt the flow carries, `F c₀ Q`.
- `G = I₊ + I₋` and `t₊ = I₊/G`.

**Checks before any comparison**, committed with the models' code before the new reference is
scored:

1. `rom.py` is the same blob as at `9e12d25`, and its own checks print what Spike 2's
   `results/rom-checks.txt` holds, the lines of machine timings apart. The checks rewrite that file,
   so they run on a copy of `spike2/`.
2. At zero wall charge W1 and W2 return V3's `G`, and W2 V3's `t₊`, to 10⁻⁹ on every uncharged
   design of the new set.
3. With `a₊ = a₋ = F c₀ q₁` and `f_i = 1`, for three arbitrary values of `q₁`, W2's currents are
   `1/(L/m_i + ρ_i) ± F c₀ q₁ e` to 10⁻¹²: a flow through an uncharged pore adds bulk salt's
   advection to each ion and nothing to the current.
4. `f` is 1 at `c̄_i = c₀`; it is 0.506228 and 3.266831 for `c̄_i/c₀` of 100 and 0.01 at
   `R` = 1 nm and `λ` = 3 nm, to 10⁻⁵; and doubling the intervals moves no `f` of the new set by
   more than 10⁻⁴.
5. On Spike 2's 450 designs, with its stored reference and its `score.py`, both unchanged in
   `spike2/`, the session's W1 and W2 return every number of
   [development.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/development.md) to 0.002. If they do not, the brief
   and the development script disagree, and the session stops and reports to the parent session.

A variant beyond W1 and W2 is exploratory and cannot carry a verdict.

## The design set

The reference is Spike 2's: the validated `epnp-ns` model on `willems2020_nacl` with every
correction on, `solid_permittivities: {membrane: 3.2}`, no switch away from the validated default,
+50 mV with `cis` grounded, and a uniform wall charge. The factorial has 360 designs:

| Parameter | Levels |
|---|---|
| NaCl concentration `c₀` | 0.02, 0.06, 0.2, 0.6 M |
| Pore radius `R` | 0.6, 0.85, 1.5, 2.5, 4, 5 nm |
| Wall charge `σ` | −0.1, −0.06, −0.02, 0, +0.02 C/m² |
| Membrane thickness `L` | 5, 8, 12 nm |

No concentration is one of Spike 2's, so every design is new. The ranges of each parameter lie
inside Spike 2's, and the strongest charge and the widest pore, which carried its failure, are
kept.

**The block outside** has 48 further designs at 0.06 and 0.2 M and radii of 1.5, 2.5 and 4 nm:
a membrane of 20 nm at wall charges of −0.15, −0.1, −0.06, −0.02, 0 and +0.02 C/m², and
membranes of 5 and 12 nm at −0.15 C/m². The thickness of 20 nm and the charge of −0.15 C/m² lie
beyond every design of Spike 2. The block enters no cell and no mark of the two ranges.

- **The mesh and the reservoir** are those Spike 2 settled after its refinement: `wall_h_nm: auto`;
  `R_res = 3 max(20 nm, 10 λ_D, 100/(π [L/(πR²) + 1/(2R)]))`; and `maxh_nm = max(4, R_res/40)`. No
  mesh-error ladder is run again for the factorial, because every design of it lies inside the
  corners that Spike 2's refined pilot covered at these settings. The block outside has two ladders:
  `nanopnp mesh-error` at −0.15 C/m² and 20 nm, at 0.06 M with a radius of 1.5 nm and at 0.2 M with
  a radius of 4 nm, the charge swept from zero at each mesh size. The block's reference is accepted
  where `mesh-error`'s bar is within the reference error of each observable at both, each taken on
  that design's own value; where it is not, or a ladder aborts, the block is reported as *not
  resolved* and scores nothing. Spike 2's finest ladder meshes needed about 6 GB, so each ladder
  runs alone on the machine.
- **The code.** The spike runs on `claude/festive-allen-gqh2w1`, not on `main`. Its `src/`, `data/`
  and `uv.lock` are those of `a89c64a`, the commit of Spike 2's reference. The session shows that
  with `git diff` and stops if they differ.
- **The reservoir's correction.** A finite reservoir leaves out each ion's resistance beyond it.
  The reference is corrected to an unbounded reservoir, ion by ion:
  `1/G_i^∞ = 1/G_i + 1/(π κ_i R_res)`, with `G_i = I_i/V`, `G = G₊^∞ + G₋^∞` and
  `t₊ = G₊^∞/G`. `Q` is not corrected. Spike 2's session found this estimate within 0.028 % in
  the root mean square over 59 doublings of the reservoir, and the reviewer found 0.12 % at
  worst. It ignores the bulk salt the flow carries, which is worth at most 0.12 % of `G`.
- **The pilot** is four designs at 0.02 M and −0.1 C/m², with `R` and `L` of 0.6 and 12 nm,
  2.5 and 12 nm, 5 and 5 nm, and 5 and 12 nm, each solved again at twice the reservoir with the
  element size kept. The reference is accepted where the doubling moves the corrected `G` by at
  most 0.3 %, `t₊` by at most 0.005 and `Q` by at most 3 %. If a design misses, the spike stops
  and reports to the parent session: a larger reservoir for the whole set does not fit the
  budget.
- **The reference error** of each observable is Spike 2's: 1 % of `G`, 0.005 of `t₊` and 3 % of
  `Q`, the two relative ones taken on the median magnitude of the designs compared.
- **The order.** Within each concentration, radius and thickness the wall charge is swept outwards
  from zero, so that each solve warm-starts the next (`FR-17`). At radii below 1 nm the sweep also
  solves −0.04, −0.05, −0.07, −0.08 and −0.09 C/m², as stepping stones that are not scored. A
  wider pore whose sweep aborts at a step is swept again with them. In the block outside, a sweep
  to −0.15 C/m² also solves −0.125 C/m², and one that aborts is swept again in steps of
  0.01 C/m².
- **The mouths' seams.** `CylinderPore.name_edges` names a mouth's seam an electrode at some
  radii and thicknesses, and such a run ends cleanly with a wrong current. Before any solve the
  session checks every distinct geometry at its own reservoir radius, as Spike 2's
  `reference.py mouths` does. A faulty geometry is replaced by the same design with `L` raised in
  steps of 0.01 nm, at most five, until the check passes; the models are evaluated at the raised
  `L`, and the report lists each. The reviewer found none faulty among the factorial's 72
  geometries.
- **A design that aborts at a gate** is recorded as infeasible with the gate's name, counts as
  missing from its cell, and is never replaced by a number from a relaxed gate.

## Marks

The marks, their limits and every definition are Spike 2's, repeated here so that this brief
stands alone.

**Definitions.** The observables are `G = I/V`, `t₊ = I₊/(I₊ + I₋)` with convection, and the
electro-osmotic flow rate `Q`. A *cell* is one concentration and one radius, 15 designs. A cell is
scored on an observable where at least 10 designs are feasible and the reference's range, largest
less smallest, is at least five times that observable's reference error. `G` is ranked after
division by V0's value. Designs at zero wall charge are left out of every measure on `Q`.
Spearman's ρ uses average ranks for ties. *Pooled* means over all feasible designs of the range
judged.

**Coverage.** A range is judged only if at least four fifths of its cells are scored on `G` and
on `t₊`, with one or more at each of its concentrations and each of its radii. Otherwise the
verdict on that range is *inconclusive*, and the fault is the reference's.

**The filter's objectives**, each within one concentration of the range judged: the largest
`G`/V0; the largest `t₊`; the largest `Q`; and the largest `t₊` among the designs *admitted*,
those whose `G` is at least the median, the reference admitting on its own `G` and median and a
model on its own. For the first three every feasible design is admitted. The *best* are the first
tenth, rounded up, of the designs the reference admits, and a *near-best* design is any of those
it admits whose reference value is no more than one reference error below the last of the best.
The model *keeps* the first three tenths, rounded up, of the designs it admits, and only a kept
design that the reference also admits counts. *Recall* is the count of kept near-best designs
over the count of the best, capped at 1. *Regret* is the reference's best value less the best
reference value among the kept, over the reference's range on its admitted designs, and is 1
where none counts.

| Mark | Measure | Passes at |
|---|---|---|
| M1 | ρ of `G`/V0 | ≥ 0.90 pooled; median over scored cells ≥ 0.80; no scored cell below 0.50 |
| M2 | ρ of `t₊` | ≥ 0.90 pooled; median over scored cells ≥ 0.80 |
| M3 | ρ of `Q` | ≥ 0.85 pooled; median over scored cells ≥ 0.70 |
| M4 | The four objectives | Mean recall over concentrations ≥ 0.90 and regret ≤ 0.05 at every concentration, for the first, second and fourth. With four concentrations and five best designs at each, a mean of 0.90 is 18 kept of 20 and can be met exactly, so each limit of this table is compared with a tolerance of 10⁻⁹ |
| M5 | Advantage over the index on `G`/V0 | The model's pooled ρ exceeds the index's by at least 0.03, the 95 % interval of the difference excluding zero under a paired bootstrap over designs (2,000 resamples, seed 2) |
| M6 | Median cost of one evaluation on one thread, NumPy and SciPy alone (`CON-07`) | ≤ 50 ms |

Every mark is scored by Spike 2's `score.py`, copied and changed for six things alone: the new
levels and designs, which `rom.py` holds for the old set and which a module of the session's own now
gives; the models' names; the two references; the timing of W1 and W2 for M6, which `rom.evaluate`
does not know; the tolerance of 10⁻⁹ on each limit; and the three things this brief adds beside the
marks, which are the fourth objective at 0.8 of the median, the block's ρ, and a class given both
ways. The report lists each changed line, and check 5 runs the unchanged copy.

M3 cannot tell the models apart, because W1, W2 and V3 share one `Q`.

**What the development showed, and what it means for M4.** On Spike 2's designs W1 meets every mark,
and its `G` is too high for 98 % of designs, by a median of 12 %. W2 meets M1, M2 and M5 with a
median error in `G` of 4 %, which is V3's too; its gain is in the tail, a 95th percentile of 0.40 in
`ln G` against V3's 0.56. One design in six is still more than 20 % off, the worst is 2.75 times too
high, at 0.01 M, 0.5 nm, 4 nm and −0.01 C/m², and the 95th percentile of its error in `t₊` is 0.073.
At that worst design the fault is W2's mouth term: the mouths hold 83 % of the reference's
resistance, W2 gives them 0.29 of it, and V3 is 1.69 times too high there. In a narrow, weakly
charged pore at low salt the repair overshoots. W2 misses M4 on the fourth objective's recall, 0.84
and 0.80 against 0.90, with a regret of at most 0.011. The designs it loses lie within 20 % of the
reference's median `G`, where a model 15 % low at the strongest charge does not admit them. The
fourth objective therefore asks of a filter with a hard threshold an accuracy in `G` that W2 does
not have. The verdict keeps M4 as Spike 2 had it. The report also gives, outside the verdict, the
fourth objective with the model admitting every design whose `G` is at least 0.8 of its own median
and keeping the first three tenths of those, the reference admitting as before, which is how a
filter with a tolerance would be used.

**The verdict** is given for each of W1 and W2 on exactly two ranges, the whole set and the radii
of 1 nm and above, against the corrected reference.

- **Pass:** M1, M2, M4, M5 and M6.
- **Pass without advantage:** M1, M2, M4 and M6 but not M5.
- **Fail:** otherwise.

M3 decides only whether objectives on the flow may use the pre-filter.

**What each outcome means for Wave 2**, on a range:

- *W2 passes:* the pre-filter is planned with W2 for ranking. No mark here tests a model's
  values, so a constraint on a value is filtered with a tolerance drawn from the errors the
  report gives, or not at all.
- *W1 passes and W2 does not*, a W2 that is inconclusive by the reservoir included: the pre-filter
  may rank with W1, and no constraint on a conductance's value is ever filtered on W1, whose `G` is
  not a prediction.
- *The better of the two passes without advantage:* ranking cylinders needs no 1D model on that
  range, and Wave 2 plans none on this evidence, as Spike 2's brief had it.
- *Both fail:* Level 1 is planned without the pre-filter, and no third brief follows.
- *Inconclusive*, by coverage or by the reservoir: the fault is the reference's and decides
  nothing about the models. The parent session and the author decide whether to repair the
  reference.

**Three qualifiers.**

- *On a set that V3 also passes.* V3 is scored on the new set as a control. Where V3 itself
  passes on a range, the new set did not reproduce Spike 2's failure, and a pass there is no
  evidence for the repair: the filter may be planned on that range with any model that passes,
  and the report says so.
- *Inconclusive, by the reservoir.* The marks are also scored against the uncorrected reference.
  Where a model's class differs between the two references, that is that model's verdict on the
  range, and the other model's stands.
- *Outside the ranges.* On the block outside, at each of its two concentrations, the report gives ρ
  of `G`/V0 and of `t₊` over the feasible designs of its 24, which must number at least 20 or the
  block is *not resolved*. A model *holds outside* where all four are at least 0.80, and a pass then
  carries *and outside the ranges*; otherwise it carries *within the ranges alone*, or *outside not
  resolved* where the block's reference was not accepted.

Where a class turns on whether one cell is scored, its range lying between four and six reference
errors, the report names the cell and gives the class both ways. The rule of five reference errors,
as registered, gives the verdict.

The report also gives, outside the verdict: each model's error in `G`, `t₊` and `Q` as the median
and the 95th percentile of the logarithm of its ratio to the reference, with the share of designs
too high; M4's third objective; every measure for V0, each index and V3; and the map of scored,
unscored and infeasible cells.

## Rules of the spike

- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`,
  and adds no dependency. Its files live in this folder; Spike 2's are copied from `9e12d25`, and
  the report lists every line changed in a copy.
- Reference solves go through the public interface, one thread each.
- No fitted coefficient is written into the scripts.
- The session scores each model once on the new set. A change to a model after its scores are
  seen is the repair of a bug or nothing, and the report lists each.
- Where the brief contradicts itself or cannot be followed, the session stops and reports to the
  parent session.
- **Budget:** one session and 12 core-hours of reference solves, the pilot and the two ladders
  included. Spike 2's factorial of 450 designs took about 6, and the reviewer estimates the same
  for this one.

## What the session hands back

Spike 2's files unchanged in `spike2/`; `terms.py` with W1 and W2, `reference.py` and `score.py`;
`results/reference.csv` with each run's manifest hash and `results/rom.csv`, both of the new set;
and `report.md`, which gives the nanopnp commit, the checks' output, the pilot's numbers, each
mark's number and class for W1, W2 and V3 on both ranges and against both references, the block
outside, and what the result means for the Tier B row on Level 1. It commits on its own branch,
opens no pull request, and messages the parent session with the verdicts and every departure from
this brief. The parent session has the result checked independently before `00-overview.md` links
it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
