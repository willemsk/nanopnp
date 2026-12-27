# Interactive explainers in the documentation

**Status: drafted and ruled, 27 December 2026; no number and no pull request yet.** Written at `232a981db`, which stands
on Phase 8's unmerged close. The author answered twelve questions on that day ([Rulings](#rulings)); two follow from the
last answers ([Still the author's](#still-the-authors)). Next: those two, then `/np-plan new` opens the draft pull
request that names the package, and this file takes that name, the rulings' identifiers and the specification amendments
listed under *Scope*.

This plan has no phase plan above it. `SPECIFICATION.md` governs, and identifiers here are pointers into it. Nothing in
it is amended yet.

## In brief

**What changes.** The documentation gains pages you can operate. The first shows the model's full equations. You click a
term or a correction factor to switch it off or on, and the current, each flux's share and the maps of ions, potential
and water, side by side, follow from real solves of ClyA. The second moves the voltage and the salt. A short text file
describes each page, and the program supplies the equations and names, so a new term, plugin or model needs no new page
code. Electric drift becomes a switch in the program, on by default. Diffusion is shown as fixed, with the reason.

**Cost.** About four sessions, 17 to 32 agent hours and 13 of your touches. The pages keep one pinned set of results,
about 5 MB, and name the version that computed it. Computing it again takes roughly two to seven hours of free machine
time, and only you start that. A check of a few minutes at each phase's end says whether it is needed. No new dependency
is added.

**What could go wrong.** Readers may take coarse-mesh numbers as predictions; a fixed label and a mesh check guard
against that. The pinned results may lag behind the program; the label and the check show it. About a third of the
combinations fail a check, and the page says so.

**Your call.** Should the program still get a switch for diffusion that no page offers? *Recommendation:* no, because it
would most likely lead only to failed runs. Is a check at each phase's end, with the refresh left to you, what you
meant? *Recommendation:* yes.

## The request

The author's words, unchanged:

- "Ideally we compose them from re-usable assets (self made or otherwise) to maximise consistency and style."
- "visually appealing with all essential information on the graphs in a non-obtrusive way (Jean-luc Dumont-like)"
- "The figure format can be more flexible, interactive, and out-of-box compared to a static scientific paper."
- "Interactive, 3D, movies, etc. could all be great additions."
- "Interactive plots where one can toggle any combination of (e)PNP-NS fluxes and corrections (and later other models by
  extension) could be very instructive."
- "And whatever we choose to build, ensure we create durable, extensible systems, not one-shot patchworks!"
- "For the actual page, it would be best if we show the full equations, and the toggles are the actual parts of the
  equations that we can click to turn on/off. Each term can still have a name above or below its expression of course."
- "Beyond ion concentration, would be good to also see potential and velocity fields. Run each decision past me with an
  explanation and options."

The author approved building this into the repository properly, with a tested exporter, reusable viewer parts in the
house style and data rebuilt at each release, which ruling 11 has since replaced. The figure style is settled in
[figures.md](../../design/figures.md).

## Rulings

Given on 27 December 2026. They become `RUL-0.<pr>-1` to `RUL-0.<pr>-12` in `specification/history/` once the pull
request gives the number. All follow the recommendation but the eighth, the ninth and the eleventh, which is in the
author's own words.

| | Question | The author chose | What follows |
|---|---|---|---|
| 1 | Do the pages show computed numbers? | "Yes, labelled" | Currents in pA and maps in M, mV and mm/s, always beside "Illustration, not a prediction", the version, the mesh and how far the default mesh moves the result. VER-46 is amended |
| 2 | May they typeset equations? | "Generated ones only" | An equation read from the program's registry may be typeset, with its clause's link. Hand-written Markdown keeps RUL-p925-1 and RUL-p925-2 |
| 3 | Where do the correction factors stand? | "In the flux equation" | The sketch below. A factor that occurs twice switches in both places |
| 4 | How much comes first? | "Two pages first" | The machinery, *The equations at work* and *Voltage and salt*. The other views go to the next `/np-plan project` |
| 5 | Where do the data live? | "Split" | The index in the repository, the maps in one public GitHub release. When they are computed is ruling 11 |
| 6 | Which corrections and fluxes switch? | "Swap density for advection" | Ten switches. Density stays in the equations, shown as held on |
| 7 | In what order do the views ship? | "As planned" | After the first two: correction curves; the 3D cut-away; ions and water in motion; the workbench tour; the stages each input runs |
| 8 | Do diffusion and electric drift switch too? | "Switchable now", *against the recommendation*, "Keep fixed" | Drift, called migration, becomes a term with its own switch and new tests (D11). Diffusion's half: ruling 9 and Q13 |
| 9 | What does the page show for diffusion off, if it cannot be solved? | "Show it as fixed", *against the recommendation*, a switch that shows why | Diffusion is not clickable, and the reason stands under its name (D12) |
| 10 | Does the split travel in this package? | "Yes, as part 1 of 5" | D9 |
| 11 | What is solved again at each release? | "I think we should reserve such compute heavy updates for final releases of a phase only, or when manually triggered. Of course for the docs, we can have a primary set that is only updated when really needed." | One pinned set (D15). Replaces the rebuilding at each `vX.Y.0` that ruling 5 was asked with |
| 12 | How are the maps laid out? | "Side by side" | Ions, potential and water in one row on a wide screen, one at a time on a phone (D14) |

```
Jᵢ = −[ Dᵢ⁰ Dᵢᶜ Dᵢʷ ∇cᵢ  +  zᵢ μᵢ⁰ μᵢᶜ μᵢʷ cᵢ ∇φ  +  Dᵢ⁰ Dᵢᶜ Dᵢʷ βᵢ cᵢ  −  u cᵢ ]
            salt wall              salt wall             salt wall
        └── Diffusion ──┘     └── Migration ──┘      └─ Steric flux ─┘   Advection
```

The permittivity's factor stands in the line under Poisson's equation, because it applies in the electrolyte alone. The
author also asked for the potential and the velocity on the maps, which is taken as ruled: every page's maps carry both
ions, the potential and both components of the velocity, so that its direction shows (D14).

### Still the author's

Each recommendation is what the rest of this plan assumes. Neither blocks the pull request that names the package. Q13
is needed before item 1 and Q14 before item 12.

**Q13. Does the program still get a switch for diffusion?** Ruling 8 asked for one, and ruling 9, given for the case
that such a state cannot be solved, takes it off the page. What is left is a setting for case files and the workbench's
*Equations* screen, where every switch of a term stands (WB-157), and beside a charged wall it most likely ends in a
refused run ([Eleven switches](#eleven-switches)). Nobody has run it.

- **No: split off migration alone, and leave diffusion as the fixed part of the ion equation (Recommended).** The
  program already treats it so, with the reason "It is the main part of its equation, which cannot be solved without
  it." This narrows ruling 8 to migration. It saves about 2 to 3 agent hours, a change to the stabilisation, a change to
  the plugins' interface and a trial. *Risk:* if a state without diffusion does exist, nobody learns of it here. Undo:
  easy, a later package adds the switch. *It would change if* you want users to try it themselves.
- Try it first, as a spike (`/np-spike`): 24 states on two meshes, a state counting only if it passes every check on
  both and the two currents agree within 5%. If at least 18 count, the switch is built and the page offers it, as ruling
  8 meant. About 2 agent hours and an hour of machine time for a likely no.
- Yes, build it whatever the page shows, as ruling 8 said. The switch would stand in the workbench beside the others,
  and most users who press it would get a refused run.

**Q14. Is this how the pinned set should be kept?** Ruling 11 leaves open who says that a refresh is "really needed".
On 27 December 2026 the author confirmed the reading this rests on: the pages show one pinned primary set, refreshed only
when it really needs to be, and compute-heavy rebuilds run only at a phase's final release or when started by hand.

- **A short check at each phase's end, and the refresh when you say so (Recommended).** The close solves about 30 of the
  pinned states again, minutes of work, and its report says what moved and whether a refresh is worth it. You decide,
  and start it by hand. You can start one at any other time too. *Risk:* between two closes the pages can lag behind the
  program; they name their version.
- A refresh at every phase's final release, without asking. The data always match the release, for two to seven hours of
  machine time and about 5 MB each time, even where nothing moved.
- By hand alone, with no check. Nothing to run at a close, and nobody is told when the pages have gone out of date.

## Scope

**Delivers.** (1) Migration as a term of its own with a switch, on by default. (2) The current each flux term carries,
as conservative integrals inside `nanopnp`, at any height of the pore. (3) The model's equations from the registry with
every switchable part marked. (4) A study file that declares an explainer, compiled into ordinary sweeps. (5) An
exporter to a versioned index and compressed maps. (6) A workflow that computes them when started by hand, a fetch at
the site's build, and a short check at each phase's close. (7) Viewer parts in the house style. (8) Two pages, *The
equations at work* and *Voltage and salt*, and a page that says how to add one.

**Leaves out.** The later views (ruling 7); publishing a user's own sweep as a page; clicking parts in the workbench's
Equations screen, which gains the new switch in its own form.

**Completion criteria.** Each is checked by the row of *Verification* named.

1. With migration on, no stored number and no stage's key moves for an existing case; its own hash moves only with the
   schema's identifier. Migration off is a deviation in the manifest (VER-133, VER-62, VER-80).
2. The terms' currents and the stabilisation's add up to the run's current at every section, in the membrane and beyond
   it (VER-130).
3. Every control the registry offers has its mark in the equations, and no mark lacks a control (VER-131).
4. A term registered by a test package appears in the equations, the index and the drawn page with no change to the
   exporter or the viewer (VER-131, VER-132).
5. The second page is added with a study file, a Markdown page and its data alone; the diff shows no viewer or exporter
   code (review).
6. Every state without a solution shows why, and never the previous state's maps (VER-132).
7. The site builds strictly with and without the maps, and each page reads without JavaScript (VER-45; VER-132).
8. No push, tag or schedule starts a computation of the data, and each page names the version that computed it (VER-132;
   review).

**Why neither a chore nor a phase's work.** It has decisions for the author and more than one session of work, and no
phase plan or completion criterion names it. The documentation track of §8.1 is continuous and assigns each phase's
increment to that phase.

**Overlaps.** It builds on Phase 8's close (pull requests 1104, 1105, 1107 and 1108), the documentation overhaul (1109)
and this branch's four commits after it, the review's corrections and the figures. All of them merge first, because they
change `docs/scripts/`, `mkdocs.yml`, `.github/workflows/ci.yml` and `src/nanopnp/plot/`, and Phase 8 changed the term
lists and the *Equations* screen that part 1 edits.

**Amendments the plan's pull request would make** (none is made here; 129 is the highest `VER-` number in use at this
commit):

| Clause | Amendment |
|---|---|
| PHY-04, PHY-22 | A row, `physics.migration`, on by default. A NOTE: off is for teaching and compares with no published result |
| §5.3.1 | The key, left out of a case's hash while on; the schema's identifier moves to that of the release that ships it; an earlier document's `physics.terms` that names Nernst–Planck reads as naming Migration too |
| NUM-26 | With migration off and equal reservoirs both routes are round-off, and the check is not applied, as at zero bias |
| VER-46 | A computed number may stand inside an explainer whose index names its version, mesh, deviations and mesh check (ruling 1) |
| §8.1, documentation increments | An equation may be typeset where it is read from the registry with its clause's link (ruling 2) |
| NUM-24, NOTE on a section's band | A section may lie in the lumen beyond the membrane, with `ψ` ramped in the lumen alone; a new NOTE defines a term's current |
| §5.3.4 | A failed member's row records its gate, quantity, value and place |
| §8.4.1 | One public release, `explainer-data`, holds the maps under a tag that is no version, made by its workflow (ruling 5). It is computed by hand alone, and a phase's close confirms it (ruling 11) |
| §2.6, NOTE; CON-09 | The site's scripts take only what CON-09 allows the workbench's front end |
| §7.1; VER-130 to VER-133 | `web/tests/explainers/` among the component tests; new rows with the traceability matrix; VER-127 to VER-129 name the new term |

`.claude/rules/user-docs.md` follows VER-46 and §8.1 and gains `docs/explore/**`.

## Execution brief

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One declaration | Each explainer is one file, `docs/explainers/<name>.yaml`. It names a base case, the switches, the axes, what a state needs, the claims (D13), the fields and the page's parts. The library compiles it to `nanopnp/sweep/v0.5` documents. No Python or JavaScript names a term, correction, species or model | The request for "durable, extensible systems"; decided by the plan |
| D2. Equations from the registry | A new function writes the full equations once, with every switchable part and factor marked and named, and says of each other part why it is fixed. The page typesets that text once; a switch changes a mark's state and never the text, so a part that is off stays visible and can be switched on again | Ruled by the author (rulings 2 and 3) |
| D3. Currents by term, in the library | Each term's share is the NUM-24 indicator form of that term's own registered contribution. The page never integrates a flux over a cross-section, and no formula of the model is written a second time | NUM-23, NUM-24, QR-13; decided by the plan |
| D4. States without a solution are results | A state is `solved`, `refused` by a check or `not computed`. A switch combination that changes nothing points at the state it equals. The viewer draws each | QR-12; decided by the plan |
| D5. Index in the repository, maps in a release | `docs/explainers/<name>.json` is committed; the maps are files named by their own SHA-256 in the release `explainer-data`, fetched and checked before a site build. A refresh adds files and removes none, so an earlier version of the site still builds | Ruled by the author (ruling 5) |
| D6. Viewer parts with no build step | Plain ES modules in `docs/javascripts/explainers/`, type-checked and tested with `web/`'s tools, using the KaTeX already kept in `web/vendor/`. No other run-time dependency, and nothing fetched from another host | Read the Docs needs no Node; CON-09. Plotly alone is 4.7 MB. Decided by the plan |
| D7. Numbers under a label | The viewer writes the label from the index and refuses an index without its fields. Page prose holds no computed number | Ruled by the author (ruling 1) |
| D8. Code placement | Study, compiler and exporter in `src/nanopnp/validation/explainers.py`, beside `ledger.py` and `okf.py`, which the site's build already uses; a thin script in `docs/scripts/`. Not public | Gives strict types and Tier 1 tests, and needs no new import edge; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 5: the split and the trial), part 2 (6 to 9: currents and equations), part 3 (10 to 14: declaration, data, workflow), part 4 (15 to 18: the viewer), part 5 (19 to 23: the pages), bottom to top. The data need a workflow that is already on `main`, so part 3 merges before item 20 | Ruled by the author (rulings 4 and 10) |
| D10. Lanes | Serial | Each part reads the one below; the author was not asked |
| D11. The split | *Nernst–Planck* keeps the ion equation and its diffusion; its drift becomes a term, *Migration*, that joins it. The switch record `physics.migration` is true by default. False is a deviation in the manifest, and the NUM-18 ladder refuses it | Ruled by the author (rulings 8 and 10). Keeping the name and the essential part keeps a plugin's `joins="Nernst–Planck"` and `equations_of` as they are |
| D12. Diffusion is fixed | The page shows it as a part that is no button, with the registry's reason for an essential term under its name. The program gets no switch for it | The page: ruled by the author (ruling 9). The program: Q13 |
| D13. Claims | A study may state that a group of states depends on fewer switches than it has, and why. The run solves a fixed sample of each claim, and a sample that contradicts it stops the export | Two solves then stand for 1,024 combinations, without trusting the reasoning; decided by the plan |
| D14. Five fields, side by side | Every map file holds both ions, `φ` (inside the protein and the membrane too), `u_r` and `u_z`. The page draws ions, potential and water in one row. The colour scales are fixed for a page, so a switch's effect shows | The fields are the author's request of 27 December, the layout ruling 12; the encoding is the plan's |
| D15. One pinned set | The pages show one primary set of data, and its index names the version that computed it. Only a person starts a computation: at a phase's final release if its close finds a refresh worth it, or whenever the author wants one. No push, tag or schedule does, and age alone never fails a build | Ruled by the author (ruling 11); who judges and how is Q14 |

**What appears by itself at the next refresh, and what does not.**

| Added | Touched | Appears by itself |
|---|---|---|
| A flux term, in `nanopnp` or a plugin | One line under `switches:`, and the plugin in the workflow's install | Its part and name in the equation, its share of the current |
| A momentum or Poisson term | The same line | Its part and name; it carries no share of an ionic current |
| Another parameter set or steric form | The base case or an axis | The factors its fits give, their names |
| A registered physics model | The base case or an axis on `physics.model` | Its equations, controls and species |
| A sixth corrected property | `physics/terms.py` `CORRECTED`, as the workbench already requires | Its two factors |
| Another field on the maps | One line under `fields:` with its scale | Its map, legend and probe |
| A new kind of drawing | One module in the viewer | Nothing: this is the one case that needs code |

### Measured from the prototype

Two finished grids of the prototype's ten switches, density among them and advection not (0.15 M, `size_scale` 4, 6,059
triangles against 44,989 at the default sizes), read from their datasets for this plan. These numbers justify choices
and are not for a page.

| | −150 mV | +150 mV |
|---|---|---|
| States, solved, refused | 576, 397, 179 | 576, 414, 162 |
| Refused by positivity, packing, the two current routes | 120, 42, 17 | 136, 8, 18 |
| Full model; every correction off | −274.1 pA; −460.0 pA | 101.1 pA; 119.5 pA |
| Solver time in all; mean of a solved state; of a refused one | 12,217 s; 11 s; 44 s | 11,368 s; 12 s; 39 s |

- Four workers took about 50 minutes for each voltage. A refused state costs three to four times a solved one.
- The routes' disagreement is a resolution diagnostic (NUM-26), so it may vanish on a finer mesh.
- With the diffusivity's wall factor on and the mobility's off, all 144 states were refused at each voltage; with the
  two reversed, all 144 solved. Changing `D` without `μ` near the wall breaks the ratio between them, which is a likely
  cause and unproven.
- One solved state's five maps on a 41 × 124 grid (0.15 nm) take 4.8 kB as bytes grouped by field and compressed, and 13
  kB with its profiles as the prototype's Base64 inside JSON. Of the 4.8 kB, `u_r` and `u_z` take 2.9.

| Switch turned off | Change of the current at −150 mV: median, largest | At +150 mV |
|---|---|---|
| Mobility, salt | 38%, 41% | 7.6%, 9.2% |
| Diffusivity, wall | 8.3%, 9.4% | 3.6%, 4.9% |
| Steric flux | 7.9%, 9.6% | 2.8%, 4.7% |
| Mobility, wall | 4.1%, 7.3% | 8.9%, 10.9% |
| Diffusivity, salt | 0.96%, 1.4% | 2.7%, 3.3% |
| Flow | 0.74%, 1.7% | 0.32%, 0.67% |
| Permittivity, salt | 0.43%, 0.54% | 0.26%, 0.95% |
| Viscosity, wall | 0.34%, 0.59% | 0.10%, 0.22% |
| Viscosity, salt | 0.03%, 0.05% | under 0.01%, 0.01% |
| Density, salt | under 0.01%, 0.04% | under 0.01%, 0.08% |

Each figure is over the pairs of solved states that differ in that switch alone. The viscosity's switches stay for the
water's map, whose change was not measured.

### Eleven switches

Ten switches and migration's give 2,048 combinations for one voltage. Most of them repeat another: a factor changes
nothing where no part that is on reads its property. The distinct states, counted by enumeration, with times at the
measured rates:

| Group, one voltage | Combinations | Distinct states | Solver time |
|---|---|---|---|
| Migration on: ten switches | 1,024 | 576 | 3.3 h |
| Migration off | 1,024 | 2 | under a minute |

**Migration off.** With equal reservoirs the solution is exact: each ion stays at its bulk concentration, so the liquid
holds no net charge, no force acts on the water, and the current is zero whatever else is on. Only the permittivity's
salt factor still changes the potential.

**Why diffusion is fixed.** On a wall no ion passes and the water is at rest, so without diffusion the remaining fluxes
must cancel there: `D_i β_i·n = −z_i μ_i ∂_nφ` for each ion present. `β_i·n` is the same for Na⁺ and Cl⁻, whose
diameters are equal, and `z_i` is opposite, so `∂_nφ` would have to vanish, which it does not beside fixed charge or at
a step of permittivity. A smooth positive steady state is therefore not expected. This is reasoned from §4 and not
solved. A switch would also have added 360 states for each voltage, about 4 hours if each were refused at 40 s.

**The cost of a full computation.** Both voltages solve 1,156 states and 16 samples, the second page 52 states, and the
mesh check four on the default mesh. The first three take about seven hours of solver time, under two on four workers
here. The maps come to about 4 MB for the first page at 0.15 nm and under 1 MB for the second. The check at a close
solves about 30 states, some seven minutes of solver time.

### Grounding

- **D1:** `api/sweep.py` `plan_sweep` and `run_plan` plan, warm-start, resume and collect; `sweep/plan.py`
  `outline_plan` refuses the whole plan when one member is invalid, so a state with an unmet need is never planned.
  `WARM_START_BARRIERS` holds `physics.model` and `physics.flow` and not `physics.terms`. `physics/registry.py`
  `controls(model)` returns each term's `by` (`switch`, `correction`, `list`, `fixed`), `path`, `why` and `needs`. For
  `epnp-ns` it gives Advection and Body force `list`, and Poisson, Nernst–Planck, Momentum and Velocity continuity
  `fixed`. `pipeline/checks.py` `_check_strategy` takes a composed model with `numerics.continuation: none` alone.
- **D2:** `physics/terms.py` `written` leaves out a term not in force, `marked_part` marks only a part that joins a
  host, and `CORRECTED` holds each property's text and its `X⁰` form, so neither a term that is off nor a factor has a
  mark today. `Term.clause` names the clause; the rendered specification has anchors for sections, not clauses. §4.5
  writes `Dᵢᶜ`, `Dᵢʷ`, and §4.4 `ε_w = ε_r,f⁰ · ε_r,f^c(⟨c⟩)`. In KaTeX 0.19.1 `\htmlData` marks the HTML tree, which is
  hidden from assistive technology, and not the MathML.
- **D3:** `post/qoi.py` `_indicator_integrals` closes the kernel's `flux` slot with `ψ`, all terms together, and
  `stabilisation_currents` gives the stabilisation apart. `physics/kernel.py` `_parts` already gives each term's
  contributions and drift separately. `post/sections.py` `section_currents` gives conserved section currents, and only
  between the membrane's faces, 2.8 nm of a pore 14.2 nm long. `RunData.section_currents` restores the solved state from
  the store.
- **D4:** `sweep/run.py` `MemberResult` keeps a failure as text alone. `numerics/gates.py` `GateViolationError` holds
  `gate`, `quantity`, `value` and `location`, which `api/sweep.py` `_failed` drops. The row's `elements` key is the
  precedent for a key present only where it applies.
- **D5:** `.github/workflows/trial-fixture.yml` solves on a runner and publishes to a release, because a cloud session
  may not write one; it caps NumPy's SIMD, since a mesh built from a structure moves with the machine. Its release is a
  draft, which outsiders cannot read. `next_tag.sh` reads `v` tags alone, and the tag `copilot-host` shows that one with
  no digit leaves the package's version alone. A workflow runs by hand only from the default branch. `release.yml`
  starts on `v*` tags.
- **D6:** `docs/javascripts/import-graph.js` is an unbuilt script on the site today. MkDocs 1.6.1 and Zensical both take
  `extra_javascript` entries with `type: module`. `web/vitest.config.mjs` serves files from outside `web/`. `gate.sh`
  runs the component tests only where `web/`, `src/nanopnp/gui/` or the tokens change.
- **D7:** `docs/examples/index.md` already carries the note "Examples are for learning, not production predictions".
- **D8:** `modularity-layering.yaml` lists `validation` importing `api`, `io`, `physics`, `post` and `sweep`, and not
  `plot` or `gui`.
- **D11:** `physics/coupled.py` holds *Nernst–Planck* as one `KernelTerm`, `essential`, with the contribution
  `nernst_planck.diffusion` and the drift `migration_drift`. `equations_of` finds an equation through its essential
  term's slots, and the `flux` slot stays with diffusion. `registry._own_switch` gives no switch to a record that names
  an essential term. `io/switches.py` `SWITCHES` feeds the manifest's deviations (`io/defaults.py`), the ladder's
  refusal (`_check_ladder_can_honour`) and the *Equations* screen, where WB-157 puts each switch at its equation.
  `KEYED_WHEN_SET` leaves a key at its default out of a case's hash. §5.3.1 moves the schema's identifier when a key is
  added; the hash covers the identifier, so it moves once then, as at every such move. `io/case.py` `EARLIER_SCHEMAS`
  reads an earlier document as its upgrade. `post/qoi.py` `extract` skips the route check at zero bias, where both
  currents are round-off; `RouteAgreement` divides by the larger of the two, so a run without migration would fail on
  round-off.
- **D12:** `physics/registry.py` `_control` gives an essential term `fixed` and the reason quoted in Q13.
  `physics/stabilisation.py` reads `D_i` from the coefficients and not from the terms in force, which stays right only
  while diffusion is always assembled.
- **D15:** a `vX.Y.0` marks the end of a phase (`CONTRIBUTING.md`, *Versions and releases*), and step 3 of
  `.claude/skills/np-ship/phase.md` confirms a close on its tree before the review. A mesh built from a structure moves
  with the machine (D5), so a comparison needs the mesh that the pinned set used.

### Implementation details

**The split (items 1 to 3).** *Migration* takes the drift and stands right after *Nernst–Planck*, so the kernel sums the
same parts in the same order and no stored number should move. The mobility is then read by *Migration*, as the
viscosity is by *Momentum*, so the notes stop naming it where migration is off. With migration on, `written` returns
today's text, in both forms of the bracket. `Term` gains an optional `part`, the name of what a host writes itself:
*Diffusion* for *Nernst–Planck*, and the term's own name elsewhere. The page and the currents use it. A `physics.terms`
list that lacks *Migration* is refused with its switch's path, by the rule that every term with a switch already has; a
document under an earlier identifier gains the name as it is read. `equilibrium` in `extract` also covers equal
reservoirs without migration, and logs that the routes are not compared.

**Currents by term (items 6 and 7).** For each species and flux term, `post/qoi.py` assembles one vector, the term's
slot closed with the test function of `ψ`'s own space. A term's current through any section is then that vector times
`ψ`'s coefficients, so many heights cost one assembly. The stabilisation has a vector of its own.
`section_currents(..., by_term=True)` fills `SectionCurrents.terms_A`. A term's current is not conserved from height to
height; only the sum is. Its value is therefore the mean over the band of `ψ`, whose half-width the record and the index
hold.

**`ψ` in the lumen (item 7).** Take the fluid elements that meet the band, joined where they share a node. The group
that touches the axis is the lumen's slice. Remove it: the rest must fall into one side that reaches `cis`, where `ψ` is
1, and one that reaches `trans`, where it is 0. On the slice `ψ` is today's smoothstep. Where the two sides still
connect, as above the pore's mouth, refuse and name the lumen's span. Between the membrane's faces the result equals
today's.

**Switchable equations (item 8).** New `physics/equations.py`, `switchable(resolved, *, factors)`, returns records of
`{title, clause, latex, marks}`, a mark being `{id, name, kind, paths, on, off, needs, within, why, place}` with `kind`
one of `switch`, `factor`, `held` and `fixed`. `held` is a part the model can switch and this study does not. `within`
names the parts that hold a factor. The text is `written`'s with every term in force; each part is wrapped in
`\htmlData{part=<id>}` with its name set above or below as `\htmlData{name=<id>}{\text{…}}`. A factor is written only
where the parameter file has that fit. A test holds the text, marks removed and factors folded, equal to `written`'s.
The workbench keeps `marked`.

**The study file (item 10).** Schema `nanopnp/explainer/v0.1`, a strict Pydantic model:

```yaml
schema: nanopnp/explainer/v0.1
name: equations
base: clya.case.yaml
switches:
  
  - physics.migration
  - electrolyte.corrections.diffusivity.concentration
  - electrolyte.corrections.steric.model
  - physics.flow
  - {term: Advection}                 # controlled by physics.terms
axes:
  - {path: boundary_conditions.bias_V, values: [-0.15, 0.15]}
states:                               # laid over the base where a state needs it, and shown
  - {when: {physics.flow: false}, set: {numerics.log_variables: true}}
claims:                               # known without a solve; the sample is solved every time
  - when: {physics.migration: false}
    depends_on: [electrolyte.corrections.permittivity.concentration]
    sample: 8
    why: Both reservoirs hold the same salt, so without the field's pull nothing moves.
budget: 600                           # states solved at one point of the axes; more is refused
confirm: [presets, each switch off]   # solved again at a phase's close, at the ends of the axes
presets: {full: all, classical: {corrections: none}}
mesh_check: {numerics.mesh.size_scale: 1.0, of: presets}
fields: [concentrations, potential, velocity]
page: [equations, currents, shares, maps]
```

The base sets `numerics.continuation: none`, which every switch away from its default needs. The compiler drops a switch
whose need is off, folds a factor whose every part in `within` is off, applies the claims, checks each state left with
`io/switches.py` `conflicts`, puts all terms controlled by `physics.terms` on one axis, since they share one path, and
writes one sweep for each group that shares its barriers. A study over its budget is refused with its count.

**The index and the maps (item 11).** `docs/explainers/<name>.json` holds the schema, the version that computed it, the
solver's tree and the study file's digest (both below), the last confirmation, the base case, mesh and deviations, the
mesh check, the switchable equations, the axes, the colour scales, the claims with their samples' outcome, and each
distinct state's status, currents, map file and refusal `{gate, quantity, value, r_nm, z_nm, text}`. One array points
each combination of switches at its state, so the viewer holds no rule about physics. Full profiles of the presets are
in it too, so the static figure is drawn from it.

A map file holds the fields of eight to sixteen states, as raw bytes grouped by field and compressed with gzip, which
the browser opens with `DecompressionStream`. Fields are read on a regular (r, z) grid with `post/fields.py` `field_at`
by the cell's own basis, one byte a value, 0 marking no value. Each has a scale in the index: logarithmic for a
concentration over its bulk, linear for the potential, and a signed square root for a velocity component, which keeps
slow water visible beside fast and gives exact rest a code of its own. The index gives each scale's step, and a probe
shows no more digits than it supports. A state without flow has no velocity, and the index says that the water is at
rest.

**The data's life (items 12 and 13).** Each step names what starts it.

1. **A computation, by hand.** `explainers.yml` has `workflow_dispatch` as its only trigger. It runs the sweeps of a
   study in jobs, exports, uploads the maps and the mesh, and leaves the index as an artefact. Only its last job may
   write the release.
2. **Taking it in, by hand.** `uv run just explainer-data <run>` puts the index into the tree, as `just gui-seconds`
   does for test times, and prints each state whose current moved by more than 1% or whose status changed. It is
   committed in a pull request.
3. **The site's build.** `docs/scripts/explainers.py fetch` downloads the maps into `docs/_generated/explainers/` and
   refuses a wrong digest. Read the Docs runs it before `generate.py`'s build. `just docs` does not, and the page then
   says that its maps are not loaded.
4. **Every build of the documentation, in seconds.** `explainers.py check`, in `just docs` and CI, fails on an index
   that does not read strictly, or whose study file has changed since it was computed, since the page would then
   describe other data. It also compares the solver's tree: a digest over git's tree ids of `data/corrections/` and of
   every folder of `src/nanopnp/` except `gui`, `cli`, `plot` and `validation`. A tree id survives the regrouping of
   commits, which a commit id does not. A difference is a notice, "not confirmed since `vX.Y.0`", and never a failure.
5. **A phase's close, in minutes.** Where that notice stands, step 3 of `phase.md` runs `uv run just explainer-confirm`.
   On the pinned mesh it solves the states of `confirm:` again and compares them with the index. It also compares,
   without a solve, the equations, controls and correction parameters that the index records with the program's. A
   refresh is *worth it* where a status changed, an ion's current moved by more than 1% of the full model's at that
   voltage, or one of the recorded parts differs. The pinned states share one version, so comparisons among them stay
   right whatever the program does since; 1% is where the digits that a reader copies would change.
6. **The author decides.** The close's report gives what moved, the machine time and a recommendation. A yes starts step
   1 on the close's own branch, so the release carries the new index. Otherwise the index records the version it was
   confirmed against, and the page's label reads "Computed with `v0.10.0`, checked against `v0.11.0`". A refresh in
   between, after a correction to the physics for example, needs only the author's word.

**The viewer (items 15 to 17).** `host.mjs` finds each `figure.np-explainer`, reads the index through an ordinary
Markdown link, which MkDocs rewrites and the strict build proves, and mounts the parts that `page:` names. The parts are
`equations`, `currents`, `shares`, `maps`, `profile`, `curve`, `refusal`, `label` and `table`. They share one state,
kept in the address, so a page's prose can link to a state. Colours and sizes come from `nanopnp.plot.style` as CSS
variables that `generate.py` writes, and Inter from the figures' own font files. The flux terms need up to six hues that
the palette lacks; each share is also labelled where it stands, and a further term is drawn in ink with a pattern. The
hues go to the author with the design digest.

- **The name is the button.** Beneath or above each part stands a native `button` with `aria-pressed`, laid over the
  place the typeset name reserves, at least 24 px high. A press on the expression presses its button. A factor's button
  stands below the expression and its term's above, so none lies inside another. Keyboard and screen reader meet the
  buttons in reading order, and each equation's MathML as a whole.
- **Off is not colour alone:** the part is struck through and muted, at 4.5:1. A held part says that this page does not
  vary it, and one whose need is off names the need. A fixed part is no button. Its reason from the registry stands
  under its name for a flux, as for *Diffusion*, and beside the equation for the rest.
- **The maps** stand in one row: Na⁺ and Cl⁻ mirrored about the axis, the potential with contour lines, and the water's
  speed as colour with arrows from both components, whose radial one changes sign on the mirrored half. They share one
  height scale, and one probe reads all of them. The page hides the site's side columns, as `docs/index.md` does, to
  give them width. Below the width where each map would be under 220 px they become one, with a button for each.
- **A state without a solution** clears the maps and offers each solved state one switch away. It marks the place where
  the check failed and says it in the gate's words. Where a claim stands for a state, its `why` is shown beside the
  current.
- **Reduced motion** draws every change at once. Nothing starts by itself.
- **Without JavaScript or maps** the page shows its static figure, drawn from the index by `docs/scripts/figures.py`, a
  table of the presets and links to the equations' clauses. A live summary and a table give the same values as text.
- **Reproduce this state** copies the case file's lines that differ from the base.

### Work items

- [ ] 1. The split in `physics/coupled.py` and `terms.py`, and the record in `io/switches.py` (D11), with the amended
  PHY-04 and PHY-22; done when `tests/tier1/physics/test_migration_term.py`, `test_composition.py` and
  `test_switches.py` pass, and the stored walks of VER-62 and VER-80 pass with no number recorded again. **Executor:**
  main
- [ ] 2. The route check without migration (D11), with the amended NUM-26; done when
  `tests/tier2/physics/test_without_migration.py` passes. **Executor:** main
- [ ] 3. The key in `io/case.py`, the schema's identifier and the reading of an earlier list (§5.3.1), the *Equations*
  screen, `docs/guide/case-files.md`, `extensions.md` and `workbench/physics.md`; done when
  `tests/tier1/pipeline/test_case_terms.py`, `tests/tier1/gui/test_gui_physics_side.py` and
  `web/tests/suites/physics.test.ts` pass, and the screen is in part 1's design digest (`/np-gui`). **Executor:** main
- [ ] 4. The trial: 64 solves by ordinary sweeps on the mesh of the prototype, under half an hour on four workers, then
  five on the default mesh at −150 mV: the full model, the classical one, and the full model without the mobility's salt
  factor, the diffusivity's wall factor and the steric flux in turn. Record the times, and settle the switches, the
  claim and the `states:` block by the rules under *Open questions*; done when its numbers stand in this plan.
  **Executor:** main
- [ ] 5. Close part 1 (D9); done when it lands and its pull request is open. **Executor:** main
- [ ] 6. `post/qoi.py`: one vector for each species and flux term (D3); done when
  `tests/tier2/numerics/test_current_routes.py` passes. **Executor:** main
- [ ] 7. `post/indicator.py` and `post/sections.py`: `ψ` in the lumen, currents by term, `api/results.py` and
  `pipeline/run.py` passing them on, the NUM-24 NOTEs (D3); done when `test_current_routes.py` and
  `tests/tier1/post/test_results.py` pass. **Executor:** main
- [ ] 8. `physics/equations.py` (D2); done when `tests/tier1/physics/test_switchable_equations.py` passes. The equation
  is drawn at the page's width in both themes and shown to the author. **Executor:** main
- [ ] 9. Close part 2 (D9); done when it lands and its pull request is open. **Executor:** main
- [ ] 10. The study's schema and compiler in `validation/explainers.py`, with the claim and the budget (D1, D8, D13);
  done when `tests/tier1/validation/test_explainers.py` passes. **Executor:** main
- [ ] 11. The refusal in `MemberResult` and `_failed`, the exporter with its five fields and the index, the amended
  §5.3.4 and VER-46 (D4, D7, D14); done when `test_explainers.py` and `tests/tier1/sweep/` pass. **Executor:** main
- [ ] 12. `docs/scripts/explainers.py` (`plan`, `run`, `export`, `fetch`, `check`, `confirm`), the recipes,
  `.readthedocs.yaml` and the CI step (D5, D15); done when `test_explainers.py` and `uv run just docs` pass.
  **Executor:** main
- [ ] 13. `.github/workflows/explainers.yml` (D5, D15); done when the code and review say so. The author runs
  `gh actions-lock`. **Executor:** main
- [ ] 14. Close part 3 (D9), which merges before item 20; done when it lands and its pull request is open. **Executor:**
  main
- [ ] 15. The viewer's host, state, label, table and refusal parts, `tsc` and Biome over the folder, and `gate.sh`'s
  trigger (D4, D6, D7); done when `web/tests/explainers/host.test.ts` passes. **Executor:** main
- [ ] 16. The equations part (D2); done when `web/tests/explainers/equations.test.ts` passes. **Executor:** main
- [ ] 17. The maps, profile, shares, currents and curve parts (D3, D14); done when
  `web/tests/explainers/drawings.test.ts` passes. **Executor:** main
- [ ] 18. Close part 4 with its design digest (`/np-gui`), over a small index made in item 11's test; done when it lands
  and the author has marked the digest. **Executor:** main
- [ ] 19. `docs/explainers/{equations,voltage-and-salt}.yaml`, the two pages, the section's front page and their static
  figures (D1, D7); done when `uv run just docs` passes. **Executor:** main
- [ ] 20. Dispatch the workflow for both studies and commit their indexes (D5); done when `explainers.py check` passes
  and a site built after `fetch` shows both pages with their maps, and `confirm`, run once on another machine, finds
  nothing worth a refresh. **Executor:** main
- [ ] 21. British spelling, links and alt texts across the new pages, by the documentation audit's checklist; done when
  `.claude/scripts/user_docs_lint.py` passes. **Executor:** a sub-agent; mechanical
- [ ] 22. `docs/project/contributing.md` on adding an explainer, `docs/design/figures.md` on the interactive parts,
  `.claude/rules/user-docs.md`, the step of a phase's close in `phase.md`, the knowledge notes on currents by term, on
  why diffusion is fixed and on the data's life, and the changelog note, which names the list of terms that changed;
  done when `uv run just docs` passes. **Executor:** main
- [ ] 23. Close part 5; done when it lands and its pull request is open. **Executor:** main

### Verification

| Test | Tier | Identifiers | Object and oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/physics/test_migration_term.py` | 1 | VER-133 (new), PHY-04, PHY-22 | On a random state, with and without log variables, the assembled ion equations equal those of one term that holds both parts, as today's does, built in the test; without migration they equal that term's with its drift removed. With migration on, the solve's key and `written`'s text are today's, and the new key does not enter the case's hash. An earlier document's list that names Nernst–Planck reads with Migration too | 10⁻¹² of the largest entry, round-off; exact elsewhere |
| `tests/tier2/physics/test_without_migration.py` | 2 | VER-133 | An idealised charged pore under bias, migration off, equal reservoirs, solved: every concentration is its bulk's, the water is at rest and the current is zero | The case's nonlinear tolerance, 10⁻⁶ by default; the current is taken against the same pore's with migration on |
| VER-62's and VER-80's stored walks | 2 | VER-62, VER-80 | The numbers recorded before the split | As stored |
| `tests/tier2/numerics/test_current_routes.py` | 2 | VER-130 (new), NUM-23, NUM-24 | The module's solved charged pore: at each section and for each species, the terms and the stabilisation add up to `indicator_currents`, with stabilisation on and off; a registered test drift comes back under its own name | 10⁻¹⁰ of the largest term: round-off, taken against the largest because diffusion and migration nearly cancel |
| Same file | 2 | VER-130, NUM-26 | One small pore from a supplied profile that reaches beyond the membrane, solved in a module fixture: every lumen section gives the run's current; a section above the mouth is refused, naming the span | §5.3.1's nonlinear tolerance, as VER-114 (d) |
| `tests/tier1/physics/test_switchable_equations.py` | 1 | VER-131 (new), PHY-10, FR-40 | For each coupled model: each control that is not `fixed` has a mark; each mark has a control or a factor; `willems2020_nacl` marks no wall factor on permittivity or density; with marks removed and factors folded the text is `written`'s; a term registered by the test appears by name | exact |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 (new) | A small study of an idealised pore, solved in a module fixture: the planned states, and the state each combination points at, are the expected sets; no invalid state is planned; a study over its budget is refused; a sample that contradicts its claim stops the export; each of the five maps read back matches `field_at`, and rest reads as exactly zero; a forced gate failure comes back with its gate, value and place; a wrong digest is refused; an index without its label fields is refused; an edited study file fails `check` and an edited solver file gives its notice alone; `confirm` reports nothing on the same tree, and a moved current, a changed status and a changed parameter each by name; the workflow has no trigger but the manual one; a registered term is exported with no change of code | One step of each byte scale; exact elsewhere |
| `web/tests/explainers/*.test.ts` | component | VER-132 | The same small index, recorded: Tab reaches every name and Space switches it; a part that is off stays and is struck through; a fixed part is no button and shows its reason; a state without a solution shows its words and empty maps, never the last ones; an arrow's radial part is mirrored; an index with an unknown extra term draws it; missing maps say so | exact |
| `uv run just docs` | — | VER-45 | The strict build without the maps; the index's links and clauses resolve | — |

The exporter's tests are in scope as a core mechanism (N1): the silent failure each catches is a page that shows one
state's numbers under another's name.

### Out of scope

| Deferred | Owner |
|---|---|
| The later views of ruling 7 | `/np-plan project`, as documentation increments |
| The 3D view's drawing library, own WebGL or the vtk.js the workbench ships | The package that builds that view |
| Publishing a user's own sweep as a page | The author, at the next project plan; D8 keeps the exporter movable |
| Clicking parts of the equation in the workbench | The next workbench package; it can read `physics/equations.py` |
| The dielectric-gradient force and decrement as switches | A study of its own: they need the flow, exclude log variables, and failed positivity on this mesh |
| Why the advective share is 4 to 7% while switching the flow off moves the current by about 1% | Phase 12, as a review item; no page makes a claim on it |

### Open questions

**The author's:** Q13 and Q14, under [Still the author's](#still-the-authors), which says when each is needed. If Q13 is
answered otherwise, items 1, 2 and 4 and the budget grow as its options say.

**Settled in item 4, by rules fixed now.** All at −150 mV unless said, on `size_scale` 4.

- **Migration off,** eight states at each voltage that differ in every other switch. Each must return its bulk
  concentrations and zero current to the nonlinear tolerance, and the potential must depend on the permittivity's salt
  factor alone. The answer is exact, so a miss is a defect of the split: item 1 is reopened.
- **Advection off,** 16 states with their partners. It stays a switch if at least three quarters of those that solve
  with advection on also solve without it. Otherwise density returns.
- **Log variables** are used for every state if they turn at least half of 16 refused states into solved ones and move
  the current of the solved ones by less than the two-route tolerance of 10⁻³. Otherwise they stay where the flow is
  off.
- **The default mesh.** If it reverses the order of two of those three switches whose effects differ by more than 5% of
  the current, the plan stops and ruling 1 goes back to the author with the numbers.

**Not known yet:** the time of one solve on the default mesh of this pore (a mesh of about 110,000 triangles took 36
minutes on four cores), the workflow's time on a hosted runner, and how much a change of machine alone moves a current
on the pinned mesh, which item 20 measures before `confirm`'s 1% is relied on. The In brief's two to seven hours are an
estimate from the measured rates, the default-mesh solves and a runner that may be slower than this machine.
