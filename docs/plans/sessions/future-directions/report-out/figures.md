# Report-out of the future-directions spikes — the specification of the figures

**Status:** stage 1 of the report-out, written on 23 December 2026 with the first report under
the [brief](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/brief.md) and its rulings 1 to 3. It specifies every figure and animation that stage 2
builds, and builds none. Planning only, not normative requirements: `SPECIFICATION.md` always
governs. The first report was removed on 26 December 2026 and stands last at `98ec6da03`. *The
report* means that one here. [paper/figures.md](paper/figures.md) builds on this list.

## How to read an entry

- **The identifier** starts with the kind: `S` for a static figure, `I` for an interactive one and
  `A` for an animation. It then names the spike, and `0` is the front part.
- **The kinds.** A static figure is drawn from committed tables and has its caption in the report.
  An interactive figure is drawn from the same tables, for the page and the slides, and has its
  caption here alone. An animation is an illustration solved anew, with its caption in the report.
- **The status** is *registered* where the figure shows a measure that the spike's brief registered,
  *exploratory* where it shows what was found after the scores were seen, and *illustration* for an
  animation. A figure that mixes two marks which is which.
- **The data.** A path is relative to the spike's folder under
  `docs/plans/sessions/future-directions/spikes/`, on the spike's branch at the commit that
  [sources.md](sources.md) and the report's last part give. Stage 2 reads each file with `git show
  <commit>:<path>` and changes nothing on a spike's branch.
- **A check** is a number of the report that the drawn data must return. Where it does not, stage 2
  stops and reports, and corrects nothing.

Spike 4's three static figures were added on 25 December 2026, under ruling 15, when its slot was
filled. The spike has no interactive figure and no animation.

## The front part

### I0-1 — the waves of the replan with their verdicts

- **Spike and claim.** All eight spikes; the front table of the report.
- **Kind and status.** Interactive; registered, with each ruling shown beside its verdict.
- **Data.** The table of *In brief* in the first report, as the author approves it: its seven
  columns, one row for each item of the replan.
- **Layout.** One band for each wave, in the order Wave 1, Wave 2, Wave 2b, Wave 3 and *v1's own
  phases*, with one card for each row. A card shows the item, the spike and the verdict in its
  registered words and, set apart from the verdict, the author's ruling on it with its date, or
  "none". Opening a card shows the other three columns and links to the spike's section.
- **What the reader must read off.** Which items may be planned, and which failed as registered.
- **What would mislead.** A colour or a mark that ranks a verdict beyond its words; a ruling shown
  in place of a registered verdict; a failure drawn smaller than a pass.
- **Caption.** The items of the replan, wave by wave, with the verdict each spike registered. A
  ruling stands beside its verdict and never replaces it.
- **Text alternative.** The front table of the report, read row by row.

## Spike 5a

The files are in `spike-5a-consistent-pair/` on `claude/spike-5a-consistent-pair` at `b7869d9`.

### S5a-1 — the flow at rest against the mesh

- **Spike and claim.** Spike 5a; the bound on the prototype's flow at rest holds on the brief's
  meshes and its ratio to v1's still rises on a fifth level.
- **Kind and status.** Static, two panels. Registered for the four levels of mark S3; the fifth
  level is exploratory, run after the verdict and outside every mark.
- **Data.**
  - `results/runs.csv`: rows with `case` = `k1`, `bias_V` = 0, `model` in `A`, `C`, `mesh` in
    `level1` to `level4`, both values of `concentration_M`; the column `velocity_l2` is the rest
    norm.
  - `results/after-check.csv`: the same columns for `mesh` = `level5`, whose column `measured` reads
    "after the verdict, outside every mark". It adds to `runs.csv` and supersedes nothing.
  - The wall's element size of each level is the brief's: 0.2, 0.1, 0.05 and 0.025 nm, and 0.0125 nm
    for the fifth.
- **Axes.** The wall's element size in nm, logarithmic, finer to the right. Upper panel: the rest
  norm in the solve's units, logarithmic, for v1 and C at 0.1 M and at 1 M. Lower panel: C's norm
  over v1's, linear, with the registered bound of 3 as a line.
- **What the reader must read off.** Both norms fall at every level. At 0.1 M the ratio is 1.79 at
  the fourth level and 2.63 at the fifth.
- **What would mislead.** The fifth level drawn as the other four are; a fitted slope, because the
  levels refine the wall alone and no order of convergence is claimed; the curve at 1 M left out,
  where the ratio does not climb steadily.
- **A check.** 1.79 and 2.63, the ratios of `velocity_l2` at `level4` and `level5` at 0.1 M.
- **Caption.** The rest norm of v1 and of the prototype C on case K1, against the wall's element
  size, with their ratio and the registered bound of 3. The four levels of the brief are registered;
  the fifth was run after the verdict and lies outside every mark.
- **Text alternative.** Two line charts over five wall sizes. The rest norm falls for both models.
  The prototype's norm over v1's rises from about 1.2 to 2.63 at 0.1 M, below the bound of 3.

### S5a-2 — the spread of the potential

- **Spike and claim.** Spike 5a; the prototype's potentials are constant at rest and v1's are not.
- **Kind and status.** Static; registered, mark S1.
- **Data.** `results/runs.csv`: rows with `case` = `k1`, `bias_V` = 0, `model` in `A`, `E`, `C`,
  every `mesh`; the column `spread Na+`.
- **Axes.** The wall's element size in nm, logarithmic, with the working mesh as a marked point. The
  spread in units of RT, logarithmic, with the registered ceiling of 0.01 as a line.
- **What the reader must read off.** v1's spread near 0.32 at every level, the control's near 0.022,
  and C's between 0.005 and 0.007 on the meshes of S1.
- **What would mislead.** The first and the second level drawn without the note that S1 leaves them
  out: the brief registers S1 on the working mesh and the two finest levels. At the first level C's
  spread is close to the ceiling. The figure read as a test of the decrement, which the check says
  S1 tests less sharply than the Einstein relation.
- **A check.** 0.32, 0.022 and 0.005 to 0.007 for Na⁺ at 0.1 M.
- **Caption.** The spread of the Na⁺ potential on case K1 against the wall's element size, for v1,
  for the control with the Einstein relation exact alone, and for C, with the registered ceiling of
  0.01.
- **Text alternative.** Three nearly flat lines on a logarithmic axis: v1 at about 0.32, the control
  at about 0.022 and the prototype below the ceiling of 0.01.

### I5a-1 — rest and spread, by salt, case and model

- **Spike and claim.** Spike 5a; the same two measures for every model and case the spike ran.
- **Kind and status.** Interactive; registered, with the fifth level marked as exploratory.
- **Data.** `results/runs.csv` and `results/after-check.csv`, as for S5a-1 and S5a-2, with the rows
  of `case` = `k2` and the models `B` and `C_S` added, and the column `spread Cl-`.
- **Controls.** The salt (0.1 M, 1 M), the case (K1, K2), the measure (the spread of each ion, the
  rest norm, the rest norm over v1's) and the models shown.
- **Axes.** As S5a-1 and S5a-2, with the bound of the chosen measure drawn.
- **What the reader must read off.** On K2 the blend keeps C's rest norm at or near v1's, and the
  control without the cancelling force lies far above both.
- **What would mislead.** K2 drawn on K1's four levels: it ran on the third and fourth alone.
- **Caption.** The spread and the rest norm of every model of Spike 5a, by salt and case. The fifth
  level of K1 lies outside every mark.
- **Text alternative.** The table `results/runs.csv`, filtered by the chosen salt, case and models.

## Spike 5b

The files are in `spike-5b-coupled-flux/` on `claude/spike-5b-coupled-flux` at `08427d0`.

### S5b-1 — the bias a stabilised mode adds, against the mesh

- **Spike and claim.** Spike 5b; the bias vanishes with the mesh, and the coupled law's bias is the
  diagonal law's.
- **Kind and status.** Static; registered, mark T1.
- **Data.** `results/modes.csv`: the columns `model`, `mode`, `wall_h_nm`, `bias_of_current_%` and
  `uncertainty_%`, for `mode` = `sl`.
- **Axes.** The wall's element size, 0.8, 0.4 and 0.2 nm, logarithmic, finer to the right. The bias
  of the current in per cent, logarithmic, with the uncertainty as a bar. The registered bound, 1.5
  times v1's bias at each level, is drawn as a line above v1's.
- **What the reader must read off.** The bias falls from each level to the next for all three
  models, and S's and C⁺'s lie together above v1's and below the bound.
- **What would mislead.** The mode `slcw` drawn as a second set of curves: at 0.4 and 0.2 nm the
  crosswind is off and the two modes are one. Any wording that these are the program's own runs:
  every solve took the exact wall distance.
- **A check.** S's bias over v1's at 0.8 nm is 1.355.
- **Caption.** The bias that the streamline term adds to the current on pore P, against the wall's
  element size, for v1, the diagonal law C⁺ and the coupled law S, with the disagreement of the two
  current routes as the uncertainty. Every solve took the exact wall distance.
- **Text alternative.** Three falling lines over three wall sizes. The coupled law and the diagonal
  law add about a third more bias than v1 at every size.

### S5b-2 — the rescue, by configuration and mode

- **Spike and claim.** Spike 5b; the rescue was shown at one configuration, and the streamline term
  alone is the more robust.
- **Kind and status.** Static. The first configuration is registered: mark T2 judges the mode with
  the crosswind term, and the bars of the streamline term are what the brief orders to be reported
  beside it. The other two configurations are exploratory, run after the independent check.
- **Data.**
  - `results/rescue.csv`, for the pinned configuration: the columns `model`, `mode`, `status`,
    `last_wall_charge_C_m2` and `iterations`.
  - `results/after-check-rescue.csv`, for the two further configurations: one row for each step,
    with `wall_h_nm`, `model`, `mode`, `last_wall_charge_C_m2`, `wall_charge_C_m2`, `bias_V`,
    `status` and `iterations`. A path's total is the sum of its rows, and a path has stalled where a
    row's `status` is not `ok`.
  - Neither file supersedes the other: the pinned configuration is in the first alone.
- **Axes.** The three configurations as groups: a wall size of 1.0 nm at −0.12 C/m², 1.0 nm at
  −0.16 C/m², and 1.2 nm at −0.12 C/m². Newton iterations in total, linear, for each model under
  `sl` and under `slcw`. A stalled path is a marked bar that ends at the charge it reached.
- **What the reader must read off.** Under `sl` every model converges at every configuration, in
  fewer iterations than under `slcw`. At 1.2 nm under `slcw` S and v1 stall.
- **What would mislead.** The three groups drawn alike, without the registered one set apart; a
  ratio to v1 drawn across the groups, because the check shows that the total hides the harder
  steps.
- **A check.** 121, 86 and 122 iterations under `slcw` and 92 for S under `sl`, at the pinned
  configuration.
- **Caption.** Newton iterations on the path to three under-resolved configurations of pore P, for
  v1, C⁺ and S, under the streamline term alone and with the crosswind term; a stalled path is
  marked. The first configuration is the registered mark T2; the other two were run after the
  independent check and are exploratory.
- **Text alternative.** Bars of iteration counts in three groups. All bars under the streamline term
  are complete. Under the crosswind term two bars of the third group stop early.

### I5b-1 — what a Newton step costs

- **Spike and claim.** Spike 5b; the cost of a step is a range.
- **Kind and status.** Interactive. The first run is registered, mark T4; the second run was made
  after the independent check and is exploratory.
- **Data.** `results/after-check-step-times.csv`: the columns `run`, `case`, `mesh`, `mode`,
  `model`, `step` and `seconds`. It supersedes `results/timing.csv`, which holds the first run's
  medians alone. Each solve's first step is left out of a median, as the report's choices say.
- **Controls.** The case (K1, P), the mode (`none`, `slcw`), the run (first, second) and the
  reference of the ratio (C⁺, v1).
- **Axes.** The model. The seconds of each step as points, with the median as a line, and the ratio
  of medians beside it.
- **What the reader must read off.** S over C⁺ is about 1.2 to 1.4 in the second run. The first
  run's 1.66 and 1.92 are withdrawn. S over v1 is 2.1 to 3.7 without stabilisation and 5.6 to 6.4
  with the crosswind term.
- **What would mislead.** The first run's ratios shown without the second's; the seconds of
  `results/profile.csv`, which the report says should not be used.
- **Caption.** The time of each Newton step of v1, the diagonal law and the coupled law, in two
  timed runs. The second run was made after the independent check.
- **Text alternative.** The medians and ratios of the report's table *The cost of a step is a
  range*.

### A5b-1 — Stabilisation rescue

- **Spike and claim.** Spike 5b; a stabilised mode rescues an under-resolved double layer for the
  coupled law, and the streamline term alone suffices.
- **Kind and status.** Animation; illustration.
- **The pore.** Case P: a cylinder of radius 2 nm through a 13 nm membrane, with `maxh_nm: 5`, a
  reservoir radius of 25 nm and a wall size of 1.0 nm, which is the pinned configuration.
- **The electrolyte.** NaCl at 0.5 M, the coupled law S, with every correction on.
- **The swept quantity.** The wall charge at zero bias: 0, −0.02, −0.04, −0.06, −0.08, −0.10 and
  −0.12 C/m², then the bias at −0.12 C/m²: +25 and +50 mV. Two runs take the path, one under `none`
  and one under `sl`.
- **Which points the spike ran.** All of them: the path is mark T2's. None is new. The spike
  committed no field, so every frame is solved anew.
- **The fields shown.** Cl⁻'s concentration near the wall, which is where the positivity gate fails;
  the cell Péclet number; and the two runs' progress along the path, side by side.
- **How far each converges.** Under `none` S aborts at the positivity gate on the step to
  −0.08 C/m². Under `sl` it converges to +50 mV. The animation stops the first run where it aborts
  and says so on the frame.
- **The script.** `scripts/run.py --groups rescue` with `scripts/lab.py` (`Walk`, `charge_path`,
  `exact_wall_distance`) and the two extensions, as the spike's report gives under *Reproducing it*.
  It records measures of each point and no field. Stage 2 has to write the export of the fields at
  each step, and of the last accepted iterate of the run that aborts.
- **What must be said.** Every solve takes the analytic distance to the pore wall, by the author's
  ruling of 22 December 2026, and the program refuses this mesh on its own field. A manifest of P
  does not record the substitution. The rescued currents are not accurate.
- **Caption.** Stabilisation rescue. The wall charge of pore P rises at a wall size of 1.0 nm, for
  the coupled law S without stabilisation and with the per-species streamline term, as far as each
  converges. An illustration solved for the report, not the spike's own data. The exact wall
  distance was supplied, and the rescued currents are not accurate: the mode buys convergence on
  such a mesh, not a result.
- **Text alternative.** Two panels step through rising wall charge. The run without stabilisation
  stops before the full charge, where the co-ion's concentration turns negative at the wall. The run
  with the streamline term reaches the full charge and the full bias.

## Spike 5c

The files are in `spike-5c-species-buffer-cost/` on `claude/spike-5c-species-buffer-cost` at
`542fe70`.

### S5c-1 — the cost of a Newton step, with each bound

- **Spike and claim.** Spike 5c, Parts I and III; further species scale, and the consistent model's
  assembly is bounded with a thin margin.
- **Kind and status.** Static, two panels; registered, marks X1, Y1 and Y2.
- **Data.**
  - `results/marks-species.csv` and `results/marks-consistent.csv`: the columns `mark`, `where`,
    `value`, `bound` and `holds`. They hold each ratio of medians with its bound.
  - For the quartiles: `results/species-times-working.csv`, `results/species-times-level4.csv`,
    `results/consistent-times-working.csv`, `results/consistent-times-level4.csv` and
    `results/consistent-times-clya.csv`, with the columns `entry`, `solver` (Part I alone),
    `step_median_s`, `step_q1_s`, `step_q3_s` and the ratios `over_A2_median`, `over_A_median` and
    `over_B_median`.
  - `results/species-times-level4-void.csv` and `results/consistent-times-level4-void.csv` are void
    sets and are superseded by the files without `void`. `results/consistent-times-clya-Y1.csv`
    supersedes Y1's entries of `results/consistent-times-clya.csv`.
- **Axes.** Left panel: the four models with further species, on both meshes and under both solvers;
  the step's time over the two-ion step's, linear from 1, with X1's four bounds as marks. Right
  panel: C⁺ over v1 and over B, on K1's two meshes and on ClyA, with the bounds of 3 and 1.25.
- **What the reader must read off.** Two tracers cost 1.49 and 1.56 times the two-ion step, and two
  further ions 2.33 and 2.24 times. C⁺ costs 2.70 times v1's step on K1 and 2.24 times on ClyA.
- **What would mislead.** The margin of Y2 drawn without the check's own value of 2.83, which is in
  `check.md` and in no table; a void set drawn beside its retake.
- **A check.** 1.49, 1.56, 2.33, 2.24, 2.70 and 2.24.
- **Caption.** The time of one Newton step against its reference, with each registered bound: with
  one and two tracers and one and two further ions against the two-ion step, under both solvers, and
  for the clean build of the consistent model against v1 and against v1 with its dielectric pair.
- **Text alternative.** Bars of cost ratios, each below its bound. The closest are one tracer on the
  finest mesh, at 1.26 against 1.4, and the consistent model, at 2.70 against 3.

### S5c-2 — the pH along the axis, for three models of the buffer

- **Spike and claim.** Spike 5c, Part II; in the case run equilibrium is not reached.
- **Kind and status.** Static, two panels; registered, as the measure the brief orders to be
  reported beside mark Q6 and as its third expectation.
- **Data.** `results/buffer/limit-acetate-like-plus100mV.json` and
  `results/buffer/limit-acetate-like-minus100mV.json`: under `profiles`, the entries `Bf`, `s=1` and
  `s=0`, each with a list `axis` of 481 values of the pH. Stage 2 confirms against `axis_profile` in
  `scripts/lab.py` that they run evenly over z from −6 to +6 nm, the range that `axis_half_nm`
  gives.
- **Axes.** z along the axis in nm, with the membrane's faces marked. The pH, linear. One panel for
  each bias.
- **What the reader must read off.** The reacting species at the published rate lie beside the model
  with no reaction, and both lie away from the reduction: the reacting species by up to 0.152 in pH,
  and the model with no reaction by up to 0.165.
- **What would mislead.** A title that says equilibrium is not reached in a pore of this length: the
  statement holds for this buffer, total, pH and pore alone. The Tris-like buffer drawn beside it
  without the note that it cannot show the difference.
- **A check.** The largest gap between `s=1` and `Bf` is 0.152.
- **Caption.** The pH along the axis of the 6 nm pore at +100 and −100 mV, with 10 mM of the
  acetate-like buffer at pH 4, for the reduction, for four reacting species at the published rate
  and for no reaction.
- **Text alternative.** Three curves of pH through the pore at each bias. Two of them, the reacting
  species and no reaction, nearly coincide. The reduction's curve differs from the reacting species'
  by up to 0.152 and from the curve with no reaction by up to 0.165.

### I5c-1 — the reacting species against the reduction, as the rate rises

- **Spike and claim.** Spike 5c, Part II; the reduction is the limit of the reacting species.
- **Kind and status.** Interactive; registered, mark Q6.
- **Data.** The four files `results/buffer/limit-<buffer>-<bias>.json`: in `points`, each entry's
  `model`, `rate_factor`, `flux_over_Bf_less_1` and `axis_pH_gap`; and the `profiles` of S5c-2 for
  every rate factor.
- **Controls.** The buffer (acetate-like, Tris-like), the bias (+100 mV, −100 mV) and the rate
  factor *s*, from 0 and 1 to 10⁶.
- **Axes.** Left: the pH along the axis for the chosen *s* beside the reduction's. Right: the
  largest difference of a conserved flux and of the pH against *s*, both logarithmic, with Q6's
  bounds of 0.2 % and 0.002.
- **What the reader must read off.** The flux difference falls from 19 % to 3 × 10⁻⁵ as *s* rises to
  10⁶.
- **What would mislead.** The plateau of the pH gap near 4 × 10⁻⁴ read as a lag of the reaction: its
  cause is open, and the session reads it as the mesh's.
- **Caption.** Four reacting species against the buffer's two equations, as both reactions are made
  faster by the factor *s*.
- **Text alternative.** A curve of differences that falls by about a decade for each decade of *s*
  above 10³, and the profiles of S5c-2 at the chosen rate.

### A5c-1 — pH through the pore

- **Spike and claim.** Spike 5c, Part II; the pH through the pore depends on how the buffer is
  modelled, and in this case the kinetic model lies beside no reaction.
- **Kind and status.** Animation; illustration.
- **The pore.** Case K1 on its working mesh: a cylinder of radius 2 nm through a 6 nm membrane, with
  a wall charge of −0.05 C/m² and a sharp wall.
- **The electrolyte.** NaCl at 0.15 M with 10 mM of the acetate-like buffer at a reservoir pH of 4.
- **The models.** The reduction, which is the model the spike judges; four reacting species at the
  published rate, *s* = 1; and no reaction, *s* = 0.
- **The swept quantity.** The bias: −100, −75, −50, −25, 0, +25, +50, +75 and +100 mV.
- **Which points the spike ran.** The reduction at −100, −50, 0, +25, +50 and +100 mV; the point at
  +25 mV is in `results/buffer/length-6nm.csv`, with the reacting species'. The reacting species at
  the published rate at −100, +25, +50 and +100 mV. No reaction at −100 and +100 mV. Every other
  point is new. The sweep stays between −100 and +100 mV, the states at which the spike ran all
  three.
- **The fields shown.** The pH along the axis for z from −6 to +6 nm, one curve for each model, with
  the gap from the reduction beneath.
- **The script.** `scripts/buffer.py limit --model acetate-like --bias=<V>` solves the reduction and
  the reacting species at one bias, up the whole ladder of *s*, and writes the axis's and the wall's
  profiles. It can produce every frame. Stage 2 runs it into a folder of its own, and may write a
  wrapper that stops the ladder at *s* = 1.
- **What must be said.** The case is one buffer, one pH and one pore. Every path starts at rest,
  because a cold start under bias can stop at v1's positivity gate.
- **Caption.** pH through the pore. The pH along the axis as the bias changes, for the reduction,
  which is the model judged, for the reacting species at the published rate and for no reaction. An
  illustration solved for the report, not the spike's own data.
- **Text alternative.** Three curves of pH along the pore's axis move as the bias goes from −100 to
  +100 mV. The curve of the reacting species stays beside the curve with no reaction at every bias,
  and both part from the reduction's as the bias grows.

## Spike 3

The files are in `spike-3-open-pore-route/` on `claude/spike-3-open-pore-route` at `87110b6`.

### S3-1 — the landscape's error against the ratio

- **Spike and claim.** Spike 3; the force routes hold up to a ratio of 0.2 and are undecided at 0.3,
  and the error does not grow steadily with the ratio.
- **Kind and status.** Static; registered, mark L1.
- **Data.** `results/marks-landscape.csv`: the columns `route`, `ratio`, `bias_mV`, `charge_e`,
  `difference_kT`, `mark_kT` and `L1`.
- **Axes.** The ratio, at its five values. The largest difference of the landscape in kT, linear,
  one series for each condition, for O1 and for O2. Each point's mark is drawn with its band of
  0.1 kT, and the point's state is its symbol.
- **What the reader must read off.** At +100 mV with −4 e the error is larger at 0.1 than at 0.2 and
  0.3, and 0.3 is undecided because its mark is 0.5 kT there.
- **What would mislead.** One line of marks at 1 kT: the mark differs by condition. The ratio drawn
  as the only variable: it moves the sphere's surface potential and screening with it.
- **A check.** 0.511 kT for O1 and 0.525 kT for O2 at 0.3, +100 mV and −4 e.
- **Caption.** The largest difference between each force route's energy landscape and the
  reference's, against the ratio, for each condition of bias and analyte charge, with the mark of
  each condition and its band of 0.1 kT.
- **Text alternative.** Points of error in kT at five ratios and five conditions. Every point at 0.1
  and 0.2 lies below its mark, one at 0.3 lies on its mark's band, and several at 0.5 and 0.7 lie
  above.

### S3-2 — the blockade along the axis

- **Spike and claim.** Spike 3; a charged sphere changes the current as no excluded volume
  describes, and the slice formula holds for an uncharged one.
- **Kind and status.** Static, four panels; registered, mark L3 and the measures reported beside it
  at the mouths.
- **Data.** `results/reference.csv`: `ratio`, `z_nm`, `bias_mV`, `charge_e` and `blockade`, for
  `bias_mV` = 50 and `charge_e` in 0 and −4. `results/routes.csv`: the same keys with `C1` and `C2`.
- **Axes.** The sphere's axial position in nm, with the lumen's ends marked. The blockade in per
  cent of the open pore's current, linear, with zero drawn. Panels: the ratios 0.1 and 0.3, each
  uncharged and with −4 e.
- **What the reader must read off.** At 0.1 the charged sphere's blockade is negative on one side
  and positive on the other. The routes give nothing outside the mouths, where the reference still
  shows a blockade.
- **What would mislead.** The panels on one vertical scale, which hides the ratio 0.1; the positions
  outside the lumen drawn as if L3 judged them.
- **A check.** At the ratio 0.1 with −4 e the reference's blockade at −6.5 and +6.5 nm is −0.22 and
  +0.20 %, by the report's table *The mouths and the reservoirs*.
- **Caption.** The current blockade against the sphere's axial position at the ratios 0.1 and 0.3,
  for the uncharged and the charged sphere at +50 mV: the blocked-pore reference, the excluded
  section C1 and the slice formula C2.
- **Text alternative.** Curves of blockade along the pore. For the uncharged sphere the slice
  formula follows the reference inside the lumen. For the charged sphere at the smaller ratio the
  reference changes sign across the pore, and neither route does.

### I3-1 — the energy landscapes

- **Spike and claim.** Spike 3; where each force route departs from the blocked-pore reference.
- **Kind and status.** Interactive; registered, mark L1.
- **Data.** `results/reference.csv`: `ratio`, `z_nm`, `bias_mV`, `charge_e`, `F_pN`, `F_em_pN` and
  `F_hd_pN`. `results/routes.csv`: `O1_pN`, `O2_pN`, `flow_O1_pN`, `flow_O2_pN` and `charge_pN`. The
  landscape is the brief's: minus the integral of the force from −14 nm, by the trapezoidal rule on
  the fifteen positions, in kT.
- **Controls.** The ratio, the condition, and the part shown (the whole force, the flow's part, the
  charge's part).
- **Axes.** z in nm. The force in pN, and the landscape in kT beneath it.
- **What the reader must read off.** The flow's part follows the reference, and the charge's part is
  too large, the more so near the `cis` mouth.
- **What would mislead.** A landscape integrated by another rule than the brief's: the margin at 0.3
  depends on the quadrature.
- **A check.** The steps of `results/marks-landscape.csv`, columns `reference_step_kT` and
  `route_step_kT`.
- **Caption.** The force on the sphere and its energy landscape along the axis, by the blocked-pore
  reference and by the two open-pore routes.
- **Text alternative.** The table `results/marks-landscape.csv` for the chosen ratio and condition.

## Spike 2

The files are in `spike-2-1d-rom/` on `claude/spike-2-1d-rom` at `9e12d25`.

### S2-1 — the rank agreement in each cell

- **Spike and claim.** Spike 2; V3 misranks the conductance in wide pores at 0.3 M and below.
- **Kind and status.** Static; registered, mark M1.
- **Data.** `results/reference.csv`: rows with `phase` = `factorial` and `scored` = `yes`; the
  columns `concentration_M`, `radius_nm`, `thickness_nm`, `wall_charge_C_m2` and `conductance_S`.
  `results/rom.csv`: the same four keys with `V3_G_S` and `V0_G_S`. Stage 2 computes Spearman's ρ of
  the conductance over V0's value in each cell of concentration and radius, with average ranks for
  ties, as the brief defines it. No committed table holds the cells' values.
- **Axes.** The radius, six columns. The concentration, five rows. Each cell's ρ as a colour and a
  printed number, with the cells below the registered floor of 0.50 outlined and the two cells that
  are not scored hatched.
- **What the reader must read off.** Five cells lie below the floor, all at radii of 3.5 and 5 nm,
  and the cells at radii of 1 nm and below are high.
- **What would mislead.** The two unscored cells, at 1 M and radii of 3.5 and 5 nm, drawn with a
  value; a colour scale that makes 0.6 and 0.9 look alike.
- **A check.** A pooled ρ of 0.938, a median over cells of 0.864 and a lowest cell of 0.093. Where
  stage 2's values differ, the brief's rules on ties and on scored cells are the first thing to
  compare.
- **Caption.** Spearman's ρ of V3 against the 2D reference in each cell of concentration and radius,
  for the conductance over its bulk value, with the registered floor of 0.50 and the cells that are
  not scored.
- **Text alternative.** A grid of 30 cells. Rank agreement is high for narrow pores and falls below
  the floor in five cells of the two widest radii.

### S2-2 — the conductance, model against reference

- **Spike and claim.** Spike 2; V3 underpredicts the conductance of strongly charged pores at low
  salt.
- **Kind and status.** Static; registered, as the error the brief orders to be reported.
- **Data.** As S2-1.
- **Axes.** The reference's conductance over V0's, logarithmic. V3's, logarithmic, with the line of
  equality. Points coloured by concentration, and those at −0.1 C/m² ringed.
- **What the reader must read off.** The ringed points at 0.01 and 0.03 M lie well below the line.
- **What would mislead.** The figure read as the verdict: the marks judge ranks and not values.
- **A check.** V3's conductance over the reference's at 0.01 M, a radius of 5 nm and −0.1 C/m² is
  0.56 to 0.58, by `results/after-check.txt`.
- **Caption.** The conductance over its bulk value by V3 against the 2D reference's, on logarithmic
  axes, coloured by concentration, with the designs at the strongest wall charge marked.
- **Text alternative.** A scatter of 450 points about the line of equality. The points at the
  strongest charge and the lowest salt fall below it.

### I2-1 — every model, observable and range

- **Spike and claim.** Spike 2; the marks of the index and of each variant, and of the exploratory
  total-current variant.
- **Kind and status.** Interactive. Registered for the index, V1, V2 and V3; exploratory for the
  variant with one series for the total current, which is outside the brief and was tried after the
  reference was seen.
- **Data.** As S2-1, with every model's columns of `results/rom.csv` and the reference's
  `transport_number` and `eof_m3_s`. `results/after-check.txt` holds the exploratory variant's
  marks; no committed table holds its predictions, so it is shown by its marks alone.
- **Controls.** The model, the observable and the range (the whole set, radii of 1 nm and above).
- **Axes.** The grid of S2-1 and the scatter of S2-2 for the choice, with the marks M1 to M5 beside
  them and each failed number marked.
- **What the reader must read off.** The table of marks in the report's section.
- **What would mislead.** The exploratory variant shown as passing: it cannot carry a verdict.
- **Caption.** The rank agreement and the marks of each 1D model of Spike 2. The variant with one
  series for the total current is exploratory.
- **Text alternative.** The two tables of marks in the spike's report, and the numbers of
  `results/after-check.txt`.

### A2-1 — Ion cloud at the mouth

- **Spike and claim.** Spikes 2 and 2b; the counter-ion's cloud spills out of the mouths, where
  Spike 2's mouth term assumes bulk electrolyte and Spike 2b's term W2 assumes a raised
  concentration.
- **Kind and status.** Animation; illustration.
- **The pore.** A cylinder of Spike 2's set: a radius of 1 nm through a membrane of 6 nm, with the
  reservoir and the mesh of the refined reference.
- **The electrolyte.** NaCl at 0.01 M, at +50 mV, in v1 with every correction on.
- **The swept quantity.** The wall charge: 0, −0.01, −0.02, −0.03, −0.04, −0.055, −0.07, −0.085 and
  −0.1 C/m².
- **Which points the spike ran.** All nine. Four are scored designs of the factorial: 0, −0.01,
  −0.03 and −0.1 C/m². The other five are the stepping stones that the sweep solved and did not
  score. None is new. The spike's fields are not in the repository, so every frame is solved anew.
- **The fields shown.** Na⁺'s concentration over its bulk value around a mouth, on a logarithmic
  colour scale, and along the axis. Beside it, two 1D pictures of the same pore. V3's has its radial
  profile in the lumen and bulk electrolyte from the membrane's face outwards. W2's has the same
  lumen and, at the mouth, the geometric mean of the ion's mean concentration in the lumen and its
  bulk value, relaxing to the bulk outwards as a screened potential does, as Spike 2b's brief
  defines it.
- **The script.** `reference.py` builds each case and its sweep (`base_case`, `factorial_tasks`, the
  stepping stones) and keeps the solutions in a store outside the repository. `rom.py` gives V3's
  profile (`solve_profile`), and `terms.py` on Spike 2b's branch at `271764f` gives W2's mouth
  factor (`mouth_factor`). None writes a field. Stage 2 has to write the reading of the
  concentration from the stored solutions and the drawing of both pictures.
- **What must be said.** The pore is one of Spike 2's designs, on which W2 was developed, and not
  one of Spike 2b's 360. Spike 2's check gives Na⁺ on the axis at the mouths as 20 to 29 times its
  bulk value at this radius. It is a guide for the last frame and not a test, because the check does
  not give the thickness. The enrichment supports extra conduction at the mouths and does not show
  that a correction would repair the ranking.
- **Caption.** Ion cloud at the mouth. The counter-ion's concentration at a mouth as the wall charge
  rises at low salt, beside what each 1D model assumes there: bulk electrolyte in Spike 2's, and a
  raised concentration in Spike 2b's term W2. An illustration solved for the report, not the spikes'
  own data.
- **Text alternative.** As the wall charge rises, a cloud of counter-ions grows out of the pore's
  mouth into the reservoir. Spike 2's 1D picture keeps bulk concentration outside the pore at every
  charge, and W2's raises the concentration at the mouth with the charge.

## Spike 2b

The files are in `spike-2b-mouth-terms/` on `claude/spike-2b-mouth-terms` at `271764f`. Its
`check.md` is on `claude/festive-allen-gqh2w1` at `3c4d132`.

### S2b-1 — the rank agreement in each cell, for the two terms and the control

- **Spike and claim.** Spike 2b; W1 and W2 rank the conductance where the control fails, and W1's
  pass leans on two cells that the registered reference error leaves unscored.
- **Kind and status.** Static, three panels; registered, mark M1. The values in the two unscored
  cells are shown apart and enter no registered class.
- **Data.** `results/scores.md`, the section *The cells, against the corrected reference*: ρ of the
  conductance over V0's value in each cell of concentration and radius, for W1, W2 and V3. Where
  that table lacks a cell, stage 2 computes it from `results/reference.csv` (rows with `phase` =
  `factorial` and `scored` = `yes`; `conductance_unbounded_S`) and `results/rom.csv` (`W1_G_S`,
  `W2_G_S`, `V3_G_S` and `V0_G_S`), as the brief defines the mark. The corrected reference gives the
  verdict; the uncorrected one, `conductance_S`, is not drawn.
- **Axes.** The radius, six columns, and the concentration, four rows, one panel for each model.
  Each cell's ρ as a colour and a printed number, with the registered floor of 0.50. The two cells
  at 0.6 M and radii of 4 and 5 nm are hatched and carry their unscored value.
- **What the reader must read off.** V3's lowest scored cell is negative. W1's and W2's scored cells
  all lie above the floor. In the hatched cell at 5 nm W1's value is 0.454, under the floor.
- **What would mislead.** The hatched cells drawn as scored, or left blank: the first hides that the
  registered rule gives the verdict, and the second hides what the check found there.
- **A check.** Lowest scored cells of 0.718 for W1, 0.854 for W2 and −0.146 for V3, and 0.454 for W1
  in the unscored cell at 5 nm.
- **Caption.** Spearman's ρ of W1, W2 and the control V3 against the 2D reference in each cell of
  concentration and radius, for the conductance over its bulk value, with the registered floor of
  0.50. The two cells at 0.6 M and radii of 4 and 5 nm are not scored at the registered reference
  error; their values are shown apart.
- **Text alternative.** Three grids of 24 cells. The control has cells below the floor. The two
  repaired terms lie above it in every scored cell, and W1 lies below it in one of the two cells
  that are not scored.

### S2b-2 — the classes by the error in the rule

- **Spike and claim.** Spike 2b; the passes hold at the registered nominal reference error, and at
  the measured error nothing would pass.
- **Kind and status.** Static. The first row is registered and gives the verdict; the other three
  rows were computed after the independent check and are exploratory.
- **Data.** The table *The classes with every cell scored* in the spike's `report.md`, ll. 385 to
  390, which `check.md` repeats under *The spike's own answer*. No result file holds it.
- **Layout.** Four rows, one for each pair of errors in the rule, and four columns, W1 and W2 on
  each range. A cell shows *pass* or *fail*, and for a fail the mark and its value.
- **What the reader must read off.** W1 fails through the error on the conductance alone, and W2
  fails on the whole set through the tolerance on the transport number alone. W2 fails above 1 nm in
  every row.
- **What would mislead.** The fourth row drawn as the verdict. The registered row must stand first
  and be marked as the one that gives the classes.
- **A check.** M1 at 0.454 for W1 and M4 at 0.85 for W2, in the rows with the measured errors.
- **Caption.** The class of W1 and of W2 on each range, by the reference errors put in the scoring
  rule: the registered nominal errors, which give the verdict, and the errors the spike measured.
- **Text alternative.** A four-by-four table of passes and fails. Only the first row, with the
  registered errors, holds a pass for each term.

### I2b-1 — every term, observable, range and reference

- **Spike and claim.** Spike 2b; the marks of W1, W2, the control and the index, within the ranges
  and in the block outside them.
- **Kind and status.** Interactive; registered, with the fourth objective at 0.8 of the median as
  the measure the brief fixed outside the verdict.
- **Data.** `results/reference.csv` and `results/rom.csv`, as for S2b-1, with `transport_number`,
  `transport_number_unbounded`, `eof_m3_s` and each model's columns, and the rows with `phase` =
  `block`. `results/scores.md` holds every mark the scorer printed.
- **Controls.** The model, the observable, the range (the whole set, radii of 1 nm and above, the
  block outside) and the reference (corrected, uncorrected).
- **Axes.** The grid of S2b-1 and a scatter of model against reference for the choice, with the
  marks M1 to M5 beside them and each failed number marked.
- **What the reader must read off.** The table of marks in the report's section, and that W1's
  conductance lies above the reference's for every design.
- **What would mislead.** The block read as a wider test than it is: it extends the thickness and
  the charge alone.
- **Caption.** The rank agreement and the marks of each 1D term of Spike 2b, on designs not seen
  before. The passes hold at the registered nominal reference error.
- **Text alternative.** The tables of `results/scores.md` for the chosen range and reference.

## Spike 1

The files are in `spike-1-adjoint/` on `claude/spike-1-adjoint` at `3dbeea8`.

### S1-1 — the gradient's error in every direction

- **Spike and claim.** Spike 1; the adjoint gradient is exact for charge and for shape.
- **Kind and status.** Static; registered, marks C1 and S1.
- **Data.** `results/marks.json`: under `marks`, the entries `C1` and `S1`, each with `errors`, a
  map from "state, direction, quantity" to the gradient's error.
- **Axes.** The 13 directions, six of charge with their combination and five of shape with theirs.
  The error, logarithmic, one point for each state and quantity, with the registered bound of 10⁻⁶
  as a line.
- **What the reader must read off.** All 117 points lie below the bound, and the worst is the flow
  along the ring's axial position at 0.1 M and +100 mV.
- **What would mislead.** The worst point shown without the note that its size is the guard's and
  not the derivative's, where the check finds 2.2 × 10⁻⁷.
- **A check.** The worst error of C1 is 1.0 × 10⁻⁷.
- **Caption.** The error of the adjoint gradient against a central difference for every direction,
  state and quantity of the marks C1 and S1, on a logarithmic axis, with the registered bound of
  10⁻⁶.
- **Text alternative.** 117 points of error between about 10⁻¹¹ and 10⁻⁷, all under a line at 10⁻⁶.

### S1-2 — the gradient against freshly meshed pores

- **Spike and claim.** Spike 1; along the radius the gradient follows the pore, and along the
  thickness the mark resolves it less well.
- **Kind and status.** Static, two panels; registered, mark M1.
- **Data.** `results/marks-m1-s1-<offset>.json` and `results/marks-m1-s5-<offset>.json`: `offset_nm`
  and `values.I`. There are nine files for `s1` and eight for `s5`, whose ninth point is the base,
  `marks-m1-s1-0.json`. `results/marks.json`, under `marks.M1`, for the fits. The adjoint's gradient
  at the base is in `results/reported-gradients-0.1M+100mV-working.json`.
- **Axes.** The offset in nm, from −0.2 to +0.2. The current in pA, linear, as its difference from
  the base. The brief's quadratic fit as a curve and the adjoint's gradient as the tangent at zero.
- **What the reader must read off.** The tangent and the fit agree at the base, along the radius to
  0.019 % and along the thickness to 0.16 %.
- **What would mislead.** The thickness's 0.16 % shown alone: by a cubic fit the gap is 0.57 %, and
  the check puts the mark's resolution there at about 1 %.
- **A check.** 110.08 pA/nm for the adjoint's gradient along the radius.
- **Caption.** The current through freshly meshed pores, nine for the radius and nine for the
  membrane's thickness, 17 in all with the base shared, with M1's quadratic fit and the adjoint's
  tangent at the base.
- **Text alternative.** Nine points on a gentle curve in each panel, with a straight tangent at the
  middle point that matches the curve's slope there.

### I1-1 — the sensitivity along the wall

- **Spike and claim.** Spike 1; the rim holds about half of the shape sensitivity in 17 % of the
  wall.
- **Kind and status.** Interactive; registered, as a measure the brief orders to be reported outside
  the verdict.
- **Data.** `results/reported-wall-<state>.json` for the three states: `z_nm`, and under `I` and `Q`
  the lists `per_nm_of_normal_displacement_per_nm` and `per_C_m2_per_nm`, with the shares within
  0.5 nm of a rim.
- **Controls.** The state, the quantity (the current, the flow) and the parameter (the wall's
  displacement, its charge).
- **Axes.** z along the wall in nm. The sensitivity per nm of wall, linear, clipped at the rims with
  the clipped value printed.
- **What the reader must read off.** The curves rise towards both rims, and the share within 0.5 nm
  of a rim is printed for the choice.
- **What would mislead.** The rims' values read as the pore's: the corner is singular, and the nodal
  gradient there is the mesh's as much as the pore's. The check did not repeat this measure.
- **Caption.** The derivative of the current and of the flow with respect to the wall's normal
  displacement and to its charge, along the wall, from one adjoint solve each.
- **Text alternative.** The table of shares in the spike's report, *The sensitivity along the wall*.

### A1-1 — Sensitivity along the wall

- **Spike and claim.** Spike 1; one adjoint solve gives the gradient of the current at every point
  of the wall, for its shape and for its charge.
- **Kind and status.** Animation; illustration.
- **The pore.** The spike's base: a cylinder of radius 2 nm through a 6 nm membrane, with a wall
  charge of −0.05 C/m² and a ring of fixed charge in the membrane, on the working mesh, in the mode
  `none`.
- **The electrolyte.** NaCl at 0.1 M. The state at 1 M and +100 mV closes the animation as a still
  frame.
- **The swept quantity.** The bias at 0.1 M: −100, −50, 0, +50 and +100 mV.
- **Which points the spike ran.** The gradients at −100 and +100 mV, and at 1 M and +100 mV. The
  states at −50, 0 and +50 mV were solved on the way to those and no gradient was taken there, so
  their three frames are new.
- **The fields shown.** Along the wall, the derivative of the current with respect to the wall's
  normal displacement and with respect to its charge, with the pore's outline above.
- **The script.** `reported.py wall <state>` computes both curves for a state named in `kit.py`'s
  table `STATES`, which holds the spike's three. Stage 2 has to add the three new states to its own
  copy of that table. It changes nothing on the spike's branch.
- **What must be said.** At the rims the curves run off the scale, and the nodal gradient there is
  the mesh's as much as the pore's. The displacement's curve depends on how the displacement is
  extended into the mesh. The check did not repeat this measure.
- **Caption.** Sensitivity along the wall. The adjoint gradient of the current with respect to the
  wall's normal displacement and to its charge, along the wall, as the bias changes. An illustration
  solved for the report, not the spike's own data. At the rims the nodal gradient is the mesh's as
  much as the pore's.
- **Text alternative.** Two curves along the pore's wall change as the bias goes from −100 to +100
  mV. The sensitivity to the wall's shape is largest near the two rims at every bias but zero. That
  to the wall's charge is, at 0.1 M, large near one rim and smaller near the other, and the larger
  rim changes with the sign of the bias; at 1 M it is large near both. At 0 mV both are zero. The
  values are those of Spike 1's reported wall files, `results/reported-wall-<state>.json`, and of
  the new frames.

## Spike 4

The files are in `spike-4-md-calibration/` on `claude/spike-4-md-calibration` at `9d404b2`. The
check is `check.md` of that folder on `claude/festive-allen-gqh2w1` at `5c3efe9`.

### S4-1 — the calibration, each property against its band

- **Spike and claim.** Spike 4; neither force field is calibrated, model M narrowly and model O
  clearly.
- **Kind and status.** Static, two panels; registered, the marks of the calibration.
- **Data.** `results/analysis/calibration-M.json` and `calibration-O.json`: under `marks`, one entry
  for each property and concentration (`b1` for 1 mol/kg, `b01` for 0.1 mol/kg), with `value`, `se`,
  `target`, `band` and `mark`. A point is `value` less `target`, over `band`, and its bar is two
  `se` over `band` each way.
- **Axes.** One panel for each concentration. The difference from the target in bands, linear, from
  −4 to +3, with zero as a line and the band from −1 to +1 shaded. One row for each property, in the
  order density, `D` of Na⁺, `D` of Cl⁻, conductivity, transport number and permittivity, and in
  each row model M's point above model O's, told apart by shape as well as colour. The permittivity
  stands at 0.1 mol/kg alone.
- **Labels.** Beside each property its band: 0.5 %; 10 %; 10 %; 10 % at 1 mol/kg and 15 % at
  0.1 mol/kg; 0.04 and 0.05; 10 %. Beside each point its mark: *holds*, *fails* or *undecided*.
- **What the reader must read off.** Model O lies far outside the band in both diffusivities and the
  conductivity at 1 mol/kg. Model M fails on the transport number at 1 mol/kg, where the end of its
  bar almost touches the band, and on `D` of Na⁺ at 0.1 mol/kg.
- **What would mislead.** The permittivity's failure in model M drawn as one that decides the class:
  *not calibrated* rests on the transport properties, and the permittivity divides the calibrated
  classes alone. The near miss at 1 mol/kg shown without the note that the mark reads *undecided*
  with blocks longer than the registered 2 ns, by the check's finding 1. Model M's conductivity
  shown without the note that it is scored with whole charges, as the brief says: with the charges
  as simulated it is 4.62 ± 0.14 S/m at 1 mol/kg, for a target of 8.41.
- **A check.** Model M's transport number at 1 mol/kg is 0.4316 for 0.3664, 1.63 bands off, with a
  bar of 0.58. Model O's conductivity at 1 mol/kg is 3.17 bands low.
- **Caption.** Each bulk property of the two models at the two concentrations, as its difference
  from v1's corrections file over the band registered for it, with two standard errors.
- **Text alternative.** Two panels of points around a shaded band. At 1 mol/kg model M holds the
  density, the cation's diffusivity and the conductivity, sits on the band's edge with the anion's
  diffusivity and fails narrowly on the transport number; model O fails on both diffusivities and
  the conductivity. At 0.1 mol/kg both fail on the cation's diffusivity, and model M on the
  permittivity too.

### S4-2 — the cost, in T4-hours

- **Spike and claim.** Spike 4; a state point and the friction share are *cheap* at 1 mol/kg and
  *rentable* at 0.1 mol/kg.
- **Kind and status.** Static, one panel; registered, the classes of the cost model.
- **Data.** `results/analysis/cost-M.json` and `cost-O.json`: `state point_h` and `friction_h` under
  `b1` and `b01`. The limits of 50 and 500 and the factors 0.77 and 1.35 are the brief's, *The cost
  model*.
- **Axes.** T4-hours, logarithmic, from 5 to 1,000, with the limits of 50 and 500 as lines and the
  classes *cheap*, *rentable* and *cluster* named between them. Four rows: a state point and the
  friction share, each at 1 and at 0.1 mol/kg. In each row one point for each model with its value
  printed, and a thin line from 0.77 to 1.35 times that value, which is its range at 95 % from the
  averaging blocks alone.
- **What the reader must read off.** 10.5 and 10.0 hours for a state point at 1 mol/kg, 60 and 72 at
  0.1 mol/kg; 42 and 25 for the friction share, and 178 and 192. The worse model gives each class:
  model M's line for a state point at 0.1 mol/kg runs from 46 to 81 hours and crosses 50, and the
  class follows model O's, which begins at 55.
- **What would mislead.** The friction's class at 1 mol/kg read as certain: its line runs from 32 to
  57 hours, across the limit of 50. A line read as all of the uncertainty: if the errors at
  0.1 mol/kg are low by the scatter between replicas, the check's finding 7, the two costs there are
  120 and 320 hours, still *rentable*, and both lie past the ends of their lines. The viscosity left
  out without a word: it has no class, because its set-up mark failed, and a note under the panel
  says so.
- **A check.** 10.5, 72, 42 and 192, the four that decide the classes, and 55 for the lower end of
  model O's line for a state point at 0.1 mol/kg.
- **Caption.** The T4-hours that a state point and the friction share need, for each model and
  concentration, against the limits of the classes *cheap* and *rentable*.
- **Text alternative.** Four rows of two points on a scale of hours. The two rows at 1 mol/kg lie
  below 50 hours, with the friction share's 42 close to the limit. The two rows at 0.1 mol/kg lie
  between 50 and 500.

### S4-3 — the wall, and how far the ions are counted

- **Spike and claim.** Spike 4; whole wall charges distort the layer of scaled ions, by a class that
  holds only while the ions are counted to about 0.8 nm.
- **Kind and status.** Static, two panels. Registered for the three shares and for the distortion at
  0.575 nm; the distortion at every other distance is exploratory, read after the result.
- **Data.**
  - `results/analysis/wall.json`: `share`, each with its standard error; `each replica`;
    `distortion`, `distortion_se` and `range_nm`.
  - `results/analysis/wall-profiles.csv`: `distance_nm` and, for `W1` and `W2p`, the columns `Na+`
    and `Cl-`. The distortion at a distance is the sum of `Na+` less `Cl-` over the rows up to it,
    in W1 over W2p, less one.
- **Axes.** Left panel: the compensated share, linear from 0 to 1, for W1, W2′ and W2, each as a bar
  with its five replicas as points and its sites named. The bars carry no error bars: their standard
  errors, 0.004, 0.005 and 0.009, hardly show at this scale, and a note under the panel gives them.
  Right panel: the distortion, linear from 0 to 0.5, against the distance counted, from 0.45 to
  1.5 nm, as one curve; a line at the threshold of 0.15; and the registered 0.575 nm as an upright
  line, with its point and two standard errors.
- **Labels.** Along the right panel's top, the class by the same rule, as a mark at each distance
  for which the spike's report gives one: *distorts* at 0.45, 0.50, 0.575, 0.70 and 0.80 nm,
  *undecided* at 0.85 nm, and *does not distort at this charge* at 1.0 and 1.5 nm. The gaps between
  the marks carry no label. A note reads "a class counts two standard errors either way": the curve
  is still above 0.15 at 0.85 nm, where the class is *undecided*. The marks are the table of the
  report's section *The wall*, ll. 189–192 at `9d404b2`, because no result file holds a standard
  error away from 0.575 nm.
- **What the reader must read off.** Shares of 0.846, 0.638 and 0.587, and a distortion of 0.326 at
  0.575 nm. The curve falls under 0.15 before 1.0 nm.
- **What would mislead.** The registered distance left unmarked, or the curve drawn as if every
  point of it were registered. W2 read as the partner of the distortion: that is W2′, which carries
  the same face charge as W1.
- **A check.** 0.326 at 0.575 nm, and 0.45, 0.40, 0.24, 0.19, 0.12 and 0.05 at 0.45, 0.50, 0.70,
  0.80, 1.0 and 1.5 nm.
- **Caption.** The share of its face's charge that the nearby ions compensate at the three walls,
  and the distortion against the distance to which the ions are counted, with the registered
  0.575 nm marked. The distortion at every other distance was read after the result.
- **Text alternative.** Three bars: at the wall of whole charges the ions near it compensate 0.85 of
  its charge, at the wall of the same charge in scaled sites 0.64, and at the wall scaled throughout
  0.59. Beside them a curve falls from 0.45 to 0.05 as the ions are counted from 0.45 to 1.5 nm, and
  crosses the threshold of 0.15 between 0.8 and 1.0 nm.
