# Spike 2b — two repaired mouth terms for the 1D model, on designs not yet seen: brief

**Status:** draft of the parent session, 23 December 2026, asked for by the author the same day
("Draft the brief now"). Not approved: no reference solve of this spike runs before the author
approves the marks and this line says so. Planning only, not normative requirements:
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
one bias. It says nothing about a shaped pore, a charge that varies along the axis, charged
membrane faces, or rectification.

**Why the designs must be new.** Both terms were chosen with Spike 2's 450 reference values in
view, and [development.md](development.md) records what was tried. On those designs their scores
are a fit and not a test.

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
  in a uniform medium, taken here as an assumption: the membrane breaks that symmetry. `f_i` is 1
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
   `results/rom-checks.txt` holds.
2. At zero wall charge W1 and W2 return V3's `G`, and W2 V3's `t₊`, to 10⁻⁹ on every uncharged
   design of the new set.
3. With `a₊ = a₋ = F c₀ q₁` and `f_i = 1`, for three arbitrary values of `q₁`, W2's currents are
   `1/(L/m_i + ρ_i) ± F c₀ q₁ e` to 10⁻¹²: a flow through an uncharged pore adds bulk salt's
   advection to each ion and nothing to the current.
4. `f` is 1 at `c̄_i = c₀`; it is 0.506228 and 3.266831 for `c̄_i/c₀` of 100 and 0.01 at
   `R` = 1 nm and `λ` = 3 nm, to 10⁻⁵; and doubling the intervals moves no `f` of the new set by
   more than 10⁻⁴.
5. On Spike 2's 450 designs, with its stored reference and its `score.py`, the session's W1 and W2
   return every number of [development.md](development.md) to 0.002. If they do not, the brief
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

- **The mesh and the reservoir** are those Spike 2 settled after its refinement:
  `wall_h_nm: auto`; `R_res = 3 max(20 nm, 10 λ_D, 100/(π [L/(πR²) + 1/(2R)]))`; and
  `maxh_nm = max(4, R_res/40)`. No mesh-error ladder is run again, because every design lies
  inside the corners that Spike 2's refined pilot covered at these settings.
- **The reservoir's correction.** A finite reservoir leaves out each ion's resistance beyond it.
  The reference is corrected to an unbounded reservoir, ion by ion:
  `1/G_i^∞ = 1/G_i + 1/(π κ_i R_res)`, with `G_i = I_i/V`, `G = G₊^∞ + G₋^∞` and
  `t₊ = G₊^∞/G`. `Q` is not corrected. Spike 2's session found this estimate within 0.028 % in
  the root mean square over 59 doublings of the reservoir.
- **The pilot** is four designs at 0.02 M and −0.1 C/m², with `R` and `L` of 0.6 and 12 nm,
  2.5 and 12 nm, 5 and 5 nm, and 5 and 12 nm, each solved again at twice the reservoir with the
  element size kept. The reference is accepted where the doubling moves the corrected `G` by at
  most 0.5 %, `t₊` by at most 0.005 and `Q` by at most 3 %. If a design misses, the factor of 3
  becomes 6 for the whole set, once; if one still misses, the spike stops and reports.
- **The reference error** of each observable is Spike 2's: 1 % of `G`, 0.005 of `t₊` and 3 % of
  `Q`, the two relative ones taken on the median magnitude of the designs compared.
- **The order.** Within each concentration, radius and thickness the wall charge is swept outwards
  from zero, so that each solve warm-starts the next (`FR-17`). At radii below 1 nm the sweep also
  solves −0.04, −0.05, −0.07, −0.08 and −0.09 C/m², as stepping stones that are not scored. A
  wider pore whose sweep aborts at a step is swept again with them.
- **The mouths' seams.** `CylinderPore.name_edges` names a mouth's seam an electrode at some
  radii and thicknesses, and such a run ends cleanly with a wrong current. Before any solve the
  session checks every distinct geometry at its own reservoir radius, as Spike 2's
  `reference.py mouths` does. A faulty geometry is replaced by the same design with `L` raised in
  steps of 0.01 nm, at most five, until the check passes; the report lists each.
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
| M4 | The four objectives | Mean recall over concentrations ≥ 0.90 and regret ≤ 0.05 at every concentration, for the first, second and fourth |
| M5 | Advantage over the index on `G`/V0 | The model's pooled ρ exceeds the index's by at least 0.03, the 95 % interval of the difference excluding zero under a paired bootstrap over designs (2,000 resamples, seed 2) |
| M6 | Median cost of one evaluation on one thread, NumPy and SciPy alone (`CON-07`) | ≤ 50 ms |

Every mark is scored with Spike 2's `score.py`, changed only in the levels, the models' names and
the reference's correction, and the report lists each changed line.

**What the development showed, and what it means for M4.** On Spike 2's designs W1 meets every
mark, and its `G` is too high for 98 % of designs, by a median of 12 %. W2 meets M1, M2 and M5
with a median error in `G` of 4 %, and misses M4 on the fourth objective's recall, 0.84 and 0.80
against 0.90, with a regret of at most 0.011. The designs it loses lie within 20 % of the
reference's median `G`, where a model 15 % low at the strongest charge does not admit them. The
fourth objective therefore asks of a filter with a hard threshold an accuracy in `G` that W2 does
not have. The verdict keeps M4 as Spike 2 had it. The report also gives, outside the verdict, the
fourth objective with the model admitting every design whose `G` is at least 0.8 of its own
median, which is how a filter with a tolerance would be used.

**The verdict** is given for each of W1 and W2 on exactly two ranges, the whole set and the radii
of 1 nm and above, against the corrected reference.

- **Pass:** M1, M2, M4, M5 and M6.
- **Pass without advantage:** M1, M2, M4 and M6 but not M5.
- **Fail:** otherwise.

M3 decides only whether objectives on the flow may use the pre-filter.

**What each outcome means for Wave 2**, on a range:

- *W2 passes:* the pre-filter is planned with W2, which also states `G` and `t₊`.
- *W1 passes and W2 does not:* the pre-filter may rank with W1, and no constraint on a
  conductance's value is ever filtered on W1, whose `G` is not a prediction.
- *Neither passes:* Level 1 is planned without the pre-filter, and no third brief follows.

**Two qualifiers.** V3 is scored on the new set as a control: where V3 itself passes on a range,
the set is easier than Spike 2's, and a pass there carries *on a set that V3 also passes*. The
marks are also scored against the uncorrected reference: where a model's class differs between
the two references, the verdict on that range is *inconclusive, by the reservoir*.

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
- **Budget:** one session and 10 core-hours of reference solves, the pilot included. Spike 2's
  factorial of 450 designs took about 6.

## What the session hands back

`rom.py` unchanged, `terms.py` with W1 and W2, `reference.py` and `score.py`;
`results/reference.csv` with each run's manifest hash and `results/rom.csv`; and `report.md`,
which gives the nanopnp commit, the checks' output, the pilot's numbers, each mark's number and
class for W1, W2 and V3 on both ranges and against both references, and what the result means for
the Tier B row on Level 1. It commits on its own branch, opens no pull request, and messages the
parent session with the verdicts and every departure from this brief. The parent session has the
result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
