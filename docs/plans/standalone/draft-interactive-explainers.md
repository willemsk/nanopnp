# Interactive explainers in the documentation

**Status: drafted and ruled, 27 December 2026; no number and no pull request yet.** Written at `232a981db`, which stands
on Phase 8's unmerged close. The author answered eight questions on that day ([Rulings](#rulings)); four new ones follow
from the answers ([Still the author's](#still-the-authors)). Next: those four, then `/np-plan new` opens the draft pull
request that names the package, and this file takes that name, the rulings' identifiers and the specification amendments
listed under *Scope*.

This plan has no phase plan above it. `SPECIFICATION.md` governs, and identifiers here are pointers into it. Nothing in
it is amended yet.

## In brief

**What changes.** The documentation gains pages you can operate. The first shows the model's full equations. You click a
term or a correction factor to switch it off or on, and the current, each flux's share and the maps of ions, potential
and water follow, from real solves of ClyA. The second moves the voltage and the salt. A short text file describes each
page, and the program supplies the equations and names, so a new term, plugin or model appears without new page code. As
you ruled, diffusion and electric drift also become switches in the program, on by default.

**Cost.** About four sessions, 19 to 35 agent hours and 13 of your touches. That is a third more than you were told,
because the program's flux term must be split first. Each release takes roughly two to seven hours of free machine time
and stores about 5 MB. No new dependency is added.

**What could go wrong.** Readers may take coarse-mesh numbers as predictions; a fixed label and a mesh check guard
against that. About a third of the combinations fail a check, and the page says so. Without diffusion there is probably
no steady state, and without drift the current is always zero; an early trial settles both.

**Your call.** What does the page show if diffusion cannot be switched off? *Recommendation:* the switch, with the
reason in words. Does the program's change travel in this package? *Recommendation:* yes, as its first part. May cases
known to fail be sampled at each release, not all tried again? *Recommendation:* yes. One map at a time, or all
together? *Recommendation:* together.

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
house style and data rebuilt at each release. The figure style is settled in [figures.md](../../design/figures.md).

## Rulings

Given on 27 December 2026. They become `RUL-0.<pr>-1` to `RUL-0.<pr>-8` in `specification/history/` once the pull
request gives the number. All but the eighth follow the recommendation.

| | Question | The author chose | What follows |
|---|---|---|---|
| 1 | Do the pages show computed numbers? | "Yes, labelled" | Currents in pA and maps in M, mV and mm/s, always beside "Illustration, not a prediction", the version, the mesh and how far the default mesh moves the result. VER-46 is amended |
| 2 | May they typeset equations? | "Generated ones only" | An equation read from the program's registry may be typeset, with its clause's link. Hand-written Markdown keeps RUL-p925-1 and RUL-p925-2 |
| 3 | Where do the correction factors stand? | "In the flux equation" | The sketch below. A factor that occurs twice switches in both places |
| 4 | How much comes first? | "Two pages first" | The machinery, *The equations at work* and *Voltage and salt*. The other views go to the next `/np-plan project` |
| 5 | Where do the data live? | "Split" | The index in the repository, the maps in one public GitHub release, both rebuilt at each `vX.Y.0` |
| 6 | Which corrections and fluxes switch? | "Swap density for advection" | Ten switches. Density stays in the equations, shown as held on |
| 7 | In what order do the views ship? | "As planned" | After the first two: correction curves; the 3D cut-away; ions and water in motion; the workbench tour; the stages each input runs |
| 8 | Do diffusion and electric drift switch too? | "Switchable now", *against the recommendation*, "Keep fixed" | The term is split in the solver, with two switches and new tests: twelve switches in all (D11 to D13) |

```
Jᵢ = −[ Dᵢ⁰ Dᵢᶜ Dᵢʷ ∇cᵢ  +  zᵢ μᵢ⁰ μᵢᶜ μᵢʷ cᵢ ∇φ  +  Dᵢ⁰ Dᵢᶜ Dᵢʷ βᵢ cᵢ  −  u cᵢ ]
            salt wall              salt wall             salt wall
        └── Diffusion ──┘     └── Migration ──┘      └─ Steric flux ─┘   Advection
```

The permittivity's factor stands in the line under Poisson's equation, because it applies in the electrolyte alone. The
author also asked for the potential and the velocity on the maps, which is taken as ruled: every page's maps carry both
ions, the potential and both components of the velocity, so that its direction shows (D14).

### Still the author's

Each recommendation is what the rest of this plan assumes. None blocks the pull request that names the package. Q10 is
needed before the build, Q9 and Q11 before item 10, and Q12 before item 17.

**Q9. What does the page show for "diffusion off" if it cannot be solved?** Next to a charged wall the model very likely
has no steady state without diffusion (D12's grounding): the field pushes ions onto the wall and nothing spreads them
out again. The trial in item 4 finds out. If it is so:

- **Keep the switch, and show the reason in words where the maps would be (Recommended).** The reader learns what
  diffusion does. It costs nothing further. Every combination without diffusion then shows words and no maps. Undo:
  easy.
- Turn diffusion down, to a tenth say, in place of off. It needs a new setting that has no place in the model, and ions
  would gather at the walls far more steeply, so it may fail for the same reason.
- Show diffusion as fixed, with the reason on its name. Tidier; it takes back half of ruling 8 on the page, though the
  program keeps the switch.

**Q10. Does the split travel in this package?** Ruling 4 was given for about three sessions, 14 to 26 agent hours and 10
touches. Ruling 8 adds a change to the solver, the case format and the workbench's *Equations* screen: about one
session, 5 to 9 hours and 3 touches.

- **Yes, as the first of five linked parts (Recommended).** It is still reviewed and merged by itself, and the trial
  that settles Q9 stands at its end.
- As a standalone package of its own, first. It gets its own version and changelog entry sooner, for a second plan to
  approve: about 2 to 4 more agent hours and 2 touches. Items 1 to 5 would move there unchanged.

**Q11. What is computed again at each release?** Trying every combination without diffusion again would take longer than
all the others together, to learn that each still fails ([Twelve switches](#twelve-switches)).

- **Every state that has a solution, and a sample of 24 of those known to have none (Recommended).** A sample that no
  longer behaves as claimed stops the export. *Risk:* a change that made only an untried state solvable goes unnoticed.
- Everything. About double the machine time, still free, and split into more jobs.

**Q12. How are the maps laid out?** The prototype shows one at a time, chosen by a button.

- **All three side by side on a wide screen: Na⁺ and Cl⁻, potential, water; one at a time on a phone (Recommended).** A
  click on a term changes all of them, and only side by side is that seen at once. The maps are smaller.
- One at a time everywhere, as in the prototype. Larger maps; the reader must remember the one before.

The water is drawn as in the prototype either way: speed as colour, and arrows for the direction.

## Scope

**Delivers.** (1) Diffusion and migration as separate terms with a switch each, on by default. (2) The current each flux
term carries, as conservative integrals inside `nanopnp`, at any height of the pore. (3) The model's equations from the
registry with every switchable part marked. (4) A study file that declares an explainer, compiled into ordinary sweeps.
(5) An exporter to a versioned index and compressed maps. (6) A workflow that computes them, a fetch at the site's build
and a check at each `vX.Y.0`. (7) Viewer parts in the house style. (8) Two pages, *The equations at work* and *Voltage
and salt*, and a page that says how to add one.

**Leaves out.** The later views (ruling 7); publishing a user's own sweep as a page; clicking parts in the workbench's
Equations screen, which gains the two new switches in its own form.

**Completion criteria.** Each is checked by the row of *Verification* named.

1. With both new switches on, no stored number and no stage's key moves for an existing case; its own hash moves only
   with the schema's identifier. Each switch off is a deviation in the manifest (VER-133, VER-62, VER-80).
2. The terms' currents and the stabilisation's add up to the run's current at every section, in the membrane and beyond
   it (VER-130).
3. Every control the registry offers has its mark in the equations, and no mark lacks a control (VER-131).
4. A term registered by a test package appears in the equations, the index and the drawn page with no change to the
   exporter or the viewer (VER-131, VER-132).
5. The second page is added with a study file, a Markdown page and its data alone; the diff shows no viewer or exporter
   code (review).
6. Every state without a solution shows why, and never the previous state's maps (VER-132).
7. The site builds strictly with and without the maps, and each page reads without JavaScript (VER-45; VER-132).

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
| PHY-04, PHY-22 | Two rows, `physics.diffusion` and `physics.migration`, on by default. A NOTE: either off is for teaching and compares with no published result; the steric flux keeps its `D_i`; both off is refused |
| §5.3.1 | The two keys, left out of a case's hash while on; the schema's identifier moves to that of the release that ships them; an earlier document's `physics.terms` that names Nernst–Planck reads as naming the two new terms too |
| §5.4.4, NOTE on an essential term | A term is essential because it states its field's equation, whether or not it adds a part of its own |
| NUM-11, NUM-14 | With diffusion off, the stabilisation takes its limit of pure drift, and the cell Péclet number is reported as undefined |
| NUM-26 | With migration off and equal reservoirs both routes are round-off, and the check is not applied, as at zero bias |
| VER-46 | A computed number may stand inside an explainer whose index names its version, mesh, deviations and mesh check (ruling 1) |
| §8.1, documentation increments | An equation may be typeset where it is read from the registry with its clause's link (ruling 2) |
| NUM-24, NOTE on a section's band | A section may lie in the lumen beyond the membrane, with `ψ` ramped in the lumen alone; a new NOTE defines a term's current |
| §5.3.4 | A failed member's row records its gate, quantity, value and place |
| §8.4.1 | One public release, `explainer-data`, holds the maps under a tag that is no version, made by its workflow (ruling 5) |
| §2.6, NOTE; CON-09 | The site's scripts take only what CON-09 allows the workbench's front end |
| §7.1; VER-130 to VER-133 | `web/tests/explainers/` among the component tests; new rows with the traceability matrix; VER-127 to VER-129 name the two new terms |

`.claude/rules/user-docs.md` follows VER-46 and §8.1 and gains `docs/explore/**`.

## Execution brief

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One declaration | Each explainer is one file, `docs/explainers/<name>.yaml`. It names a base case, the switches, the axes, what a state needs, the claims (D13), the fields and the page's parts. The library compiles it to `nanopnp/sweep/v0.5` documents. No Python or JavaScript names a term, correction, species or model | The request for "durable, extensible systems"; decided by the plan |
| D2. Equations from the registry | A new function writes the full equations once, with every switchable part and factor marked and named, and says of each other part why it is fixed. The page typesets that text once; a switch changes a mark's state and never the text, so a part that is off stays visible and can be switched on again | Ruled by the author (rulings 2 and 3) |
| D3. Currents by term, in the library | Each term's share is the NUM-24 indicator form of that term's own registered contribution. The page never integrates a flux over a cross-section, and no formula of the model is written a second time | NUM-23, NUM-24, QR-13; decided by the plan |
| D4. States without a solution are results | A state is `solved`, `refused` by a check, `none` (claimed to have no steady state, D13), `excluded` by the program's own rules or `not computed`. A switch combination that changes nothing points at the state it equals. The viewer draws each | QR-12; decided by the plan |
| D5. Index in the repository, maps in a release | `docs/explainers/<name>.json` is committed; the maps are files named by their own SHA-256 in the release `explainer-data`, fetched and checked before a site build | Ruled by the author (ruling 5) |
| D6. Viewer parts with no build step | Plain ES modules in `docs/javascripts/explainers/`, type-checked and tested with `web/`'s tools, using the KaTeX already kept in `web/vendor/`. No other run-time dependency, and nothing fetched from another host | Read the Docs needs no Node; CON-09. Plotly alone is 4.7 MB. Decided by the plan |
| D7. Numbers under a label | The viewer writes the label from the index and refuses an index without its fields. Page prose holds no computed number | Ruled by the author (ruling 1) |
| D8. Code placement | Study, compiler and exporter in `src/nanopnp/validation/explainers.py`, beside `ledger.py` and `okf.py`, which the site's build already uses; a thin script in `docs/scripts/`. Not public | Gives strict types and Tier 1 tests, and needs no new import edge; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 5: the split and the trial), part 2 (6 to 9: currents and equations), part 3 (10 to 14: declaration, data, workflow), part 4 (15 to 18: the viewer), part 5 (19 to 23: the pages), bottom to top | Two pages first: ruled by the author (ruling 4). The added first part: Q10. The data need a workflow that is already on `main`, so part 3 merges before item 20 |
| D10. Lanes | Serial | Each part reads the one below; the author was not asked |
| D11. The split | *Nernst–Planck* stays the record of the ion equation and adds nothing itself; two new terms, *Diffusion* and *Migration*, join it. Each has a switch record, `physics.diffusion` and `physics.migration`, default true. False is a deviation in the manifest, and the NUM-18 ladder refuses it | Ruled by the author (ruling 8). Keeping the name keeps a plugin's `joins="Nernst–Planck"` valid |
| D12. What a missing flux allows | Both off is refused before a solve. With diffusion off, the stabilisation and the cell Péclet number read the diffusion that is assembled, which is none. No page mixes stabilisation modes | §6.4, §7.4; decided by the plan |
| D13. Claims | A study may state what a group of states does without solving it, and why. The run solves a fixed sample of each claim, and a sample that contradicts it stops the export | Keeps twelve switches affordable without trusting the reasoning; decided by the plan; the release's sample is Q11 |
| D14. Five fields | Every map file holds both ions, `φ` (inside the protein and the membrane too), `u_r` and `u_z`. The colour scales are fixed for a page, so a switch's effect shows | The author's request of 27 December; the encoding is the plan's |

**What appears by itself, and what does not.**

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

### Twelve switches

Twelve switches give 4,096 combinations for one voltage. Most of them repeat another: a factor changes nothing where no
part that is on reads its property. The distinct states, counted by enumeration, with times at the measured rates:

| Group, one voltage | Distinct states | Solver time |
|---|---|---|
| Diffusion and migration on: ten switches | 576 | 3.3 h |
| Migration off | 2 | under a minute |
| Diffusion off | 360 | 4 h, if each is refused at 40 s |
| Both off | none | refused before a solve |
| All | 938 | 7.3 h |

**Migration off.** With equal reservoirs the solution is exact: each ion stays at its bulk concentration, so the liquid
holds no net charge, no force acts on the water, and the current is zero whatever else is on. Only the permittivity's
salt factor still changes the potential, so two states stand for all 1,024 combinations.

**Diffusion off.** On a wall no ion passes and the water is at rest, so the remaining fluxes must cancel there:
`D_i β_i·n = −z_i μ_i ∂_nφ` for each ion present. `β_i·n` is the same for Na⁺ and Cl⁻, whose diameters are equal, and
`z_i` is opposite, so `∂_nφ` would have to vanish, which it does not beside fixed charge or at a step of permittivity.
The equation also loses its second-order part, except what the steric flux gives the sum of the two ions, while both
reservoirs still set a value. A smooth positive steady state is therefore not expected, and a coarse mesh may still
return one that moves with the mesh. This is reasoned from §4 and not solved, so the trial decides it.

**The budget that follows.** With both voltages and Q11's recommendation, a release solves 1,156 states, 64 samples and
four to eight on the default mesh. That is about seven hours of solver time, near two hours on four workers here, before
those on the default mesh. Solving every state without diffusion again would add 8 hours, 2 on four workers. Rebuilding
everything therefore stays possible at a release and is poor value. The maps come to about 4 MB for the first page at
0.15 nm and under 1 MB for the second.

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
  `nernst_planck.diffusion` and the drift `migration_drift`. `equations_of` finds an equation's terms through the
  essential term's own slots, so a record that adds to none would lose its equation, and `registry._own_switch` gives no
  switch to a record that names an essential term. A display record may already have a `shell`, which `written` uses for
  a host that is out while its parts are in. `io/switches.py` `SWITCHES` feeds the manifest's deviations
  (`io/defaults.py`), the ladder's refusal (`_check_ladder_can_honour`) and the *Equations* screen, where WB-157 puts
  each switch at its equation. `KEYED_WHEN_SET` leaves a key at its default out of a case's hash. §5.3.1 moves the
  schema's identifier when a key is added; the hash covers the identifier, so it moves once then, as at every such move.
  `io/case.py` `EARLIER_SCHEMAS` reads an earlier document as its upgrade.
- **D12:** `physics/stabilisation.py` `cell_peclet`, `streamline_parameter` and `crosswind_viscosity` read `D_i` from
  the coefficients and not from the terms in force, so with diffusion off they would use one that nothing assembles.
  `numerics.stabilisation` is `none` by default (NUM-11). `post/qoi.py` `extract` skips the route check at zero bias,
  where both currents are round-off; `RouteAgreement` divides by the larger of the two, so a run without migration would
  fail on round-off.

### Implementation details

**The split (items 1 to 3).** `KernelTerm` gains `equation`, the slot family of the field whose equation the term
states, or nothing. `essential` is then read from it and no longer set, which is a change of the extension interface,
and `equations_of` reads it in place of the essential term's slots. *Nernst–Planck* keeps `∇·J_i = 0` and `J_i = −[…]`
and has no contribution. *Diffusion* takes the contribution and *Migration* the drift, in that order right after it, so
the kernel sums the same parts in the same order and no stored number moves. With both on, `written` returns today's
text. A `physics.terms` list that lacks one of the two is refused with its switch's path, by the rule that every term
with a switch already has; a document under an earlier identifier gains both names as it is read. In the solver's
checks, `physics.diffusion: false` beside `physics.migration: false` is refused: "Nothing would settle where the ions
go. Set one of the two to true."

**Without diffusion or without migration (item 2).** `TransportState.diffusivity` is `None` where *Diffusion* is not in
force. The streamline parameter is then `h / (2‖b̃_i‖)` with its floor, the crosswind term subtracts nothing, and the
Péclet record says "not defined without diffusion". `equilibrium` in `extract` also covers equal reservoirs without
migration, and logs that the routes are not compared.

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
  - physics.diffusion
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
  - when: {physics.diffusion: false}
    status: none
    sample: 24
    why: Nothing spreads the ions out again, so they pile up on the charged wall without end.
budget: 650                           # states solved at one point of the axes; more is refused
presets: {full: all, classical: {corrections: none}}
mesh_check: {numerics.mesh.size_scale: 1.0, of: presets}
fields: [concentrations, potential, velocity]
page: [equations, currents, shares, maps]
```

The base sets `numerics.continuation: none`, which every switch away from its default needs. The compiler drops a switch
whose need is off, folds a factor whose every part in `within` is off, applies the claims, checks each state left with
`io/switches.py` `conflicts`, puts all terms controlled by `physics.terms` on one axis, since they share one path, and
writes one sweep for each group that shares its barriers. A study over its budget is refused with its count.

**The index and the maps (item 11).** `docs/explainers/<name>.json` holds the schema, the version, the solver's tree
(below), the base case, mesh and deviations, the mesh check, the switchable equations, the axes, the colour scales, the
claims with their samples' outcome, and each distinct state's status, currents, map file and refusal
`{gate, quantity, value, r_nm, z_nm, text}`. One array points each combination of switches at its state, so the viewer
holds no rule about physics. Full profiles of the presets are in it too, so the static figure is drawn from it.

A map file holds the fields of eight to sixteen states, as raw bytes grouped by field and compressed with gzip, which
the browser opens with `DecompressionStream`. Fields are read on a regular (r, z) grid with `post/fields.py` `field_at`
by the cell's own basis, one byte a value, 0 marking no value. Each has a scale in the index: logarithmic for a
concentration over its bulk, linear for the potential, and a signed square root for a velocity component, which keeps
slow water visible beside fast and gives exact rest a code of its own. The index gives each scale's step, and a probe
shows no more digits than it supports. A state without flow has no velocity, and the index says that the water is at
rest.

**The data's life (items 12 and 13).**

1. `explainers.yml`, started by hand, runs the sweeps of a study in jobs, exports, uploads the maps and leaves the index
   as an artefact. Only its last job may write the release.
2. `uv run just explainer-data <run>` puts the index into the tree, as `just gui-seconds` does for test times, and
   prints each state whose current moved by more than 1% or whose status changed.
3. `docs/scripts/explainers.py fetch` downloads the maps into `docs/_generated/explainers/` and refuses a wrong digest.
   Read the Docs runs it before `generate.py`'s build. `just docs` does not, and the page then says that its maps are
   not loaded.
4. `explainers.py check`, in `just docs` and CI, reads each index strictly and holds its switches to the live registry.
   Where `CITATION.cff` names an unreleased `vX.Y.0`, it also compares the solver's tree: a digest over git's tree ids
   of `data/corrections/` and of every folder of `src/nanopnp/` except `gui`, `cli`, `plot` and `validation`. A tree id
   survives the regrouping of commits, which a commit id does not. The close of a phase gains this step in
   `.claude/skills/np-ship/phase.md`. "Each release" is each `vX.Y.0`: every package also gets an alpha, 30 in the last
   phase, and the page always names the version that computed its data.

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
- **Off is not colour alone:** the part is struck through and muted, at 4.5:1. A fixed part gives the registry's reason,
  a held one says that this page does not vary it, one whose need is off names the need. While diffusion or migration is
  off, the other's button says why it must stay.
- **The maps** show Na⁺ and Cl⁻ mirrored about the axis, the potential with contour lines, and the water's speed as
  colour with arrows from both components, whose radial one changes sign on the mirrored half. One probe reads all of
  them.
- **A state without a solution** clears the maps and offers each solved state one switch away. A refusal marks the place
  where the check failed and says it in the gate's words. A state of status `none` shows the claim's `why` and says how
  many of its sample were tried.
- **Reduced motion** draws every change at once. Nothing starts by itself.
- **Without JavaScript or maps** the page shows its static figure, drawn from the index by `docs/scripts/figures.py`, a
  table of the presets and links to the equations' clauses. A live summary and a table give the same values as text.
- **Reproduce this state** copies the case file's lines that differ from the base.

### Work items

- [ ] 1. The split in `physics/kernel.py`, `coupled.py`, `terms.py` and `registry.py`, and the two records in
  `io/switches.py` (D11), with the amended PHY-04, PHY-22 and §5.4.4 and `docs/design/kernel.md`; done when
  `tests/tier1/physics/test_flux_parts.py`, `test_composition.py` and `test_switches.py` pass, and the stored walks of
  VER-62 and VER-80 pass with no number recorded again. **Executor:** main
- [ ] 2. The stabilisation, the Péclet record and the route check without one of the two, and the refusal of both off
  (D12), with the amended NUM-11, NUM-14 and NUM-26; done when `test_stabilisation.py` and
  `tests/tier2/physics/test_flux_switches.py` pass. **Executor:** main
- [ ] 3. The two keys in `io/case.py`, the schema's identifier and the reading of an earlier list (§5.3.1), the
  *Equations* screen, `docs/guide/case-files.md`, `extensions.md` and `workbench/physics.md`; done when
  `tests/tier1/pipeline/test_case_terms.py`, `tests/tier1/gui/test_gui_physics_side.py` and
  `web/tests/suites/physics.test.ts` pass, and the screen is in part 1's design digest (`/np-gui`). **Executor:** main
- [ ] 4. The trial: about 110 solves by ordinary sweeps on the mesh of the prototype, one to two hours on four workers,
  then five on the default mesh at −150 mV: the full model, the classical one, and the full model without the mobility's
  salt factor, the diffusivity's wall factor and the steric flux in turn. Record the times, and settle the switches, the
  claims and the `states:` block by the rules under *Open questions*; done when its numbers stand in this plan.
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
- [ ] 10. The study's schema and compiler in `validation/explainers.py`, with the claims and the budget (D1, D8, D13);
  done when `tests/tier1/validation/test_explainers.py` passes. **Executor:** main
- [ ] 11. The refusal in `MemberResult` and `_failed`, the exporter with its five fields and the index, the amended
  §5.3.4 and VER-46 (D4, D7, D14); done when `test_explainers.py` and `tests/tier1/sweep/` pass. **Executor:** main
- [ ] 12. `docs/scripts/explainers.py` (`plan`, `run`, `export`, `fetch`, `check`), the recipes, `.readthedocs.yaml` and
  the CI step (D5); done when `test_explainers.py` and `uv run just docs` pass. **Executor:** main
- [ ] 13. `.github/workflows/explainers.yml` (D5); done when the code and review say so. The author runs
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
  and a site built after `fetch` shows both pages with their maps. **Executor:** main
- [ ] 21. British spelling, links and alt texts across the new pages, by the documentation audit's checklist; done when
  `.claude/scripts/user_docs_lint.py` passes. **Executor:** a sub-agent; mechanical
- [ ] 22. `docs/project/contributing.md` on adding an explainer, `docs/design/figures.md` on the interactive parts,
  `.claude/rules/user-docs.md`, the phase close's step, the knowledge notes on currents by term, on what the model does
  without diffusion or migration and on the data's life, and the changelog note, which names the record field and the
  list of terms that changed; done when `uv run just docs` passes. **Executor:** main
- [ ] 23. Close part 5; done when it lands and its pull request is open. **Executor:** main

### Verification

| Test | Tier | Identifiers | Object and oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/physics/test_flux_parts.py` | 1 | VER-133 (new), PHY-04, PHY-22 | On a random state, the assembled ion equations with both parts equal the sum of those with each part alone less those with neither, with and without log variables. Both off is refused, naming both keys. With both on, the solve's key and `written`'s text are today's, and neither new key enters the case's hash. An earlier document's list that names Nernst–Planck reads with both new names. With diffusion off the streamline parameter is finite and the Péclet record says "not defined" | 10⁻¹² of the largest entry, round-off; exact elsewhere |
| `tests/tier2/physics/test_flux_switches.py` | 2 | VER-133 | An idealised charged pore under bias, migration off, equal reservoirs, solved: every concentration is its bulk's, the water is at rest and the current is zero | The case's nonlinear tolerance, 10⁻⁶ by default; the current against the same pore's with migration on |
| VER-62's and VER-80's stored walks | 2 | VER-62, VER-80 | The numbers recorded before the split | As stored |
| `tests/tier2/numerics/test_current_routes.py` | 2 | VER-130 (new), NUM-23, NUM-24 | The module's solved charged pore: at each section and for each species, the terms and the stabilisation add up to `indicator_currents`, with stabilisation on and off; a registered test drift comes back under its own name | 10⁻¹⁰ of the largest term: round-off, taken against the largest because diffusion and migration nearly cancel |
| Same file | 2 | VER-130, NUM-26 | One small pore from a supplied profile that reaches beyond the membrane, solved in a module fixture: every lumen section gives the run's current; a section above the mouth is refused, naming the span | §5.3.1's nonlinear tolerance, as VER-114 (d) |
| `tests/tier1/physics/test_switchable_equations.py` | 1 | VER-131 (new), PHY-10, FR-40 | For each coupled model: each control that is not `fixed` has a mark; each mark has a control or a factor; `willems2020_nacl` marks no wall factor on permittivity or density; with marks removed and factors folded the text is `written`'s; a term registered by the test appears by name | exact |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 (new) | A small study of an idealised pore, solved in a module fixture: the planned states, and the state each combination points at, are the expected sets; no invalid state is planned; a study over its budget is refused; a sample that contradicts its claim stops the export; each of the five maps read back matches `field_at`, and rest reads as exactly zero; a forced gate failure comes back with its gate, value and place; a wrong digest is refused; an index without its label fields is refused; an edited solver file changes the solver's tree; a registered term is exported with no change of code | One step of each byte scale; exact elsewhere |
| `web/tests/explainers/*.test.ts` | component | VER-132 | The same small index, recorded: Tab reaches every name and Space switches it; a part that is off stays and is struck through; a fixed part gives its reason; a state without a solution shows its words and empty maps, never the last ones; an arrow's radial part is mirrored; an index with an unknown extra term draws it; missing maps say so | exact |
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

**The author's:** Q9 to Q12, under [Still the author's](#still-the-authors), which says when each is needed.

**Settled in item 4, by rules fixed now.** All at −150 mV unless said, on `size_scale` 4.

- **Migration off,** eight states at each voltage that differ in every other switch. Each must return its bulk
  concentrations and zero current to the nonlinear tolerance, and the potential must depend on the permittivity's salt
  factor alone. The answer is exact, so a miss is a defect of the split: item 1 is reopened.
- **Diffusion off,** 24 states: steric flux on and off; flow and advection on, flow alone, no flow; every correction on,
  every one off, the salt factors alone, the wall factors alone. Each starts from the solved state with diffusion on,
  and with log variables too where that fails. A state passes when every check passes on `size_scale` 4 and 2 and the
  two currents agree within 5%.
  - 18 or more pass: all 360 states are solved like any other, the claim is dropped and the budget becomes 1,000.
  - None passes: the claim stands and Q9's answer applies.
  - Between: only the groups, by steric flux and flow, whose four states all pass are solved; the claim covers the rest.
  - The same 24 run once more with `numerics.stabilisation: supg`, for information. If only those pass, the author is
    asked, since no page mixes stabilisation modes (D12).
- **Advection off,** 16 states with their partners. It stays a switch if at least three quarters of those that solve
  with advection on also solve without it. Otherwise density returns.
- **Log variables** are used for every state if they turn at least half of 16 refused states into solved ones and move
  the current of the solved ones by less than the two-route tolerance of 10⁻³. Otherwise they stay where the flow is
  off.
- **The default mesh.** If it reverses the order of two of those three switches whose effects differ by more than 5% of
  the current, the plan stops and ruling 1 goes back to the author with the numbers.

**Not known yet:** the time of one solve on the default mesh of this pore (a mesh of about 110,000 triangles took 36
minutes on four cores), the workflow's time on a hosted runner, and how fast a state without diffusion fails. The In
brief's two to seven hours are an estimate from the measured rates, the default-mesh solves and a runner that may be
slower than this machine.
