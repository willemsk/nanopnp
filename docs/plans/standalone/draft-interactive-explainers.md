# Interactive explainers in the documentation

**Status: drafted, 27 December 2026; no number, no pull request and no ruling yet.** Written at `232a981db`, which stands
on Phase 8's unmerged close. Next: the author answers [the seven questions](#decisions-for-the-author); then
`/np-plan new` opens the draft pull request that names the package, and this file takes that name, the rulings and the
specification amendments listed under *Scope*.

This plan has no phase plan above it. A standalone package's scope is the author's, so *Scope* below is a proposal
until ruled. `SPECIFICATION.md` governs, and identifiers here are pointers into it. Nothing in it is amended yet.

## In brief

**What changes.** The documentation gains pages you can operate. The first shows the model's full equations, and you
click a term or a correction factor to switch it off or on. The current, the maps of ions and water, and the share each
flux carries all follow, from real solves of ClyA. The second lets you move the voltage and the salt. Both are described
by a short text file each, and both draw their equations and names from the program itself, so a new term, plugin or
model appears without new page code. The data are computed again for each release.

**Cost.** The first package takes about three sessions, 14 to 26 agent hours and 10 of your touches. Each release adds
roughly two to seven hours of free machine time on the build servers. Readers download nothing until they open such a
page. No new dependency is added.

**What could go wrong.** Readers may take coarse-mesh numbers as predictions; a fixed label and a measured mesh check
guard against that. About a third of the combinations fail a check in the solver; the page says so instead of showing an
empty plot. One proposed switch has never been solved on this pore; a trial comes before the full run.

**Your call.** May these pages show computed numbers? *Recommendation:* yes, always under the label. Where do the
correction factors stand? *Recommendation:* inside the flux equation, as you asked. Does this ship as one package?
*Recommendation:* the first two pages do; the other views go to the next project plan, because all of them together
outgrow one package. Four smaller questions follow.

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

The author then approved a plan for building this into the repository properly, with a tested exporter, reusable viewer
parts in the house style and data rebuilt at each release. Of the prototypes they said that they "look stunning and are
very informative". They have not chosen which views ship first. The figure style is settled in
[figures.md](../../design/figures.md).

## Decisions for the author

In order of importance. Each recommendation is what the rest of this plan assumes.

**Q1. May an explainer show computed numbers?** Today the specification forbids any number in the user documentation as a
result unless an example asserts it (VER-46), and the documentation rule repeats it. Every explainer would break that.

| Option | You get | It costs | You lose or risk | Undo |
|---|---|---|---|---|
| **Yes, inside an explainer, under a fixed label (Recommended)** | Currents in pA and maps in M, always beside "Illustration, not a prediction", the version, the mesh, and how far the default mesh moves the result | One amendment; a few long solves per release for the mesh check | A reader may still quote a number; the copied data carry the label too | easy |
| Relative values only | "38% more current than the full model", no pA | The same amendment, narrower | The current–voltage curve loses its axis | easy |
| Wait for the validated release (`v0.13`) | Numbers that validation backs | Four phases of delay | The pages' use until then | easy |

*Why:* the comparison between two states is the lesson, and it needs a scale. *It would change if* the mesh check shows
that the coarse mesh reorders the effects.

**Q2. Where do the correction factors stand in the equations?** You asked that the toggles be the parts of the full
equations. The terms already are. The program writes a corrected property as one symbol, `Dᵢ(⟨c⟩, d)`, and states once
that any property is `X⁰ · fᶜ · fʷ`, so the two factors have no place of their own today.

```
In place (Recommended)
  Jᵢ = −[ Dᵢ⁰ Dᵢᶜ Dᵢʷ ∇cᵢ  +  zᵢ μᵢ⁰ μᵢᶜ μᵢʷ cᵢ ∇φ  +  Dᵢ⁰ Dᵢᶜ Dᵢʷ βᵢ cᵢ  −  u cᵢ ]
              salt wall              salt wall          └─ Steric flux ─┘   Advection

A line for each property
  Jᵢ = −[ Dᵢ(⟨c⟩,d) ∇cᵢ + zᵢ μᵢ(⟨c⟩,d) cᵢ ∇φ + Dᵢ(⟨c⟩,d) βᵢ cᵢ − u cᵢ ]
  Dᵢ(⟨c⟩,d) = Dᵢ⁰ · Dᵢᶜ · Dᵢʷ          μᵢ(⟨c⟩,d) = μᵢ⁰ · μᵢᶜ · μᵢʷ
                   salt  wall                          salt  wall
```

*In place* follows your words, and `Dᵢᶜ` and `Dᵢʷ` are the specification's own symbols (§4.5). It costs a longer flux
equation, which scrolls sideways on a phone. A factor that occurs twice switches in both places. *A line for each
property* keeps the flux equation as §4.2 prints it and puts the factors one step away. In both, the permittivity's factor
stands in the line under Poisson's equation, because it applies in the electrolyte alone. Undo: easy, one function. *It
would change if* the first drawing at the page's width reads as crowded; you see that drawing before the page is built.

**Q3. May the page typeset its equations?** Your rulings of 20 December allow an equation on a user page when it comes
from a clause with the same symbols, links to that clause, and is written in Unicode or a code span (RUL-p925-1,
RUL-p925-2); correction formulas are never copied. An explainer meets the first two by itself: it reads the equation and
its clause from the program's registry, and the link is made from the clause. It shows the factors' names and never the
formula inside `Dᵢᶜ`. Only the third condition stands in the way. Writing the factors in place also puts one clause's law
(PHY-10) into another's equation (PHY-04), which the rule on rearranging does not mention.

- **Widen the rule for equations read from the registry (Recommended).** Hand-written Markdown keeps the rule as it is.
  *Why:* nobody copies anything, so nothing can drift, which is what the rule protects. Undo: easy.
- Draw the equations as pictures with buttons over them. No rule changes, but a screen reader gets no mathematics and a
  phone no reflow.
- Allow typeset mathematics on every page. More general; it reopens hand-copied equations across the site.

**Q4. One package, or a phase?** Everything seen in the prototypes outgrows a standalone package. The machinery and the
first two pages fit in one, at the top of what one holds. `/np-plan amend` cannot take the rest, because no phase is in
flight.

- **The machinery and two pages now, as a standalone package in four linked parts; the other views at the next
  `/np-plan project` (Recommended).** About three sessions, 14 to 26 agent hours and 10 touches. Parts are needed: the
  data can only be computed by a workflow that is already on `main`, so part 2 merges before part 4 can carry data.
- A phase for all of it. The whole programme is committed at once, at roughly three times the cost, and it waits for a
  phase plan and moves the structural mutator.
- One page alone. Cheaper by about a third, but nothing then shows that a second page needs no new code.

**Q5. Where do the data live, and when are they computed?** Read the Docs runs no solves, and the maps are too large to
keep adding to the repository's history: about 2.5 MB compressed for one bias of the toggles.

| Option | You get | It costs | You lose or risk | Undo |
|---|---|---|---|---|
| **The index in the repository, the maps in one public GitHub release, both rebuilt at each `vX.Y.0` (Recommended)** | Every current and refusal is reviewable as text in the pull request; the maps are fetched and checked when the site is built | One release named `explainer-data` in the list, with a tag that is no version (§8.4.1 would say so) | A site build fails while GitHub is down; the published site should stay as it was | easy |
| Everything in the repository | No download | 5 MB or more added to the history per release, for good | Every clone grows | one-way |
| A repository of its own for the data | A clean releases list | Credentials and a second place to look after | Two repositories must agree | costly |

"Each release" is read as each `vX.Y.0`. Every package also gets an alpha, 19 and 30 in the last two phases, and
rebuilding at each would cost hours for changes that rarely move a result. The page always names the version that
computed its data.

**Q6. Which parts does the first page solve both ways?** Each extra switch doubles the work. The prototype solved ten.
Two of them hardly move the current (see [Measured](#measured-from-the-prototype)), while `− u cᵢ`, the water carrying
ions, is a flux of its own that the prototype could only switch off together with the whole flow.

- **Swap the density correction for the advection term (Recommended).** Still ten switches and 576 states for each bias.
  The density factor stays in the equation, shown as held on. *Risk:* no run has left advection out on this pore, so a
  trial of about 40 states runs first; if they fail, density comes back. Undo: easy, one line of the study file.
- Keep the prototype's ten. Known to work; it answers less.
- A short experiment first (`/np-spike`), before this plan is approved. Safer; it adds a session and a merge.

**Q7. In what order do the views ship?** Proposed: 1, the equations with their switches, and 2, the voltage and salt
explorer, in this package. Then 3, correction curves under a slider, which needs no solves; 4, the 3D cut-away from atoms
to continuum; 5, ions and water in motion; 6, the workbench tour, recorded again at each release; 7, the stages each input
runs. *Why this start:* the first is your request and exercises every part of the system; the second proves that another
page needs only a study file.

## Scope

**Delivers.** (1) The current each flux term carries, as conservative integrals inside `nanopnp`, at any height of the
pore. (2) The model's equations from the registry with every switchable part marked. (3) A study file that declares an
explainer, compiled into ordinary sweeps. (4) An exporter to a versioned index and compressed maps. (5) A workflow that
computes them, a fetch at the site's build and a check at each `vX.Y.0`. (6) Viewer parts in the house style. (7) Two
pages, *The equations at work* and *Voltage and salt*, and a page that says how to add one.

**Leaves out.** Views 3 to 7 (Q7); publishing a user's own sweep as a page; a clickable Equations screen in the workbench.

**Completion criteria.** Each is checked by the row of *Verification* named.

1. The parts and the stabilisation add up to the run's current at every section, in the membrane and beyond it (VER-130).
2. Every control the registry offers has its mark in the equations, and no mark lacks a control (VER-131).
3. A term registered by a test package appears in the equations, the index and the drawn page with no change to the
   exporter or the viewer (VER-131, VER-132).
4. The second page is added with a study file, a Markdown page and its data alone; the diff shows no viewer or exporter
   code (review).
5. Every refused state shows its check, its value and its place, and never the previous state's map (VER-132).
6. The site builds strictly with and without the maps, and each page reads without JavaScript (VER-45; VER-132).

**Why neither a chore nor a phase's work.** It has decisions for the author and more than one session of work, and no
phase plan or completion criterion names it. The documentation track of §8.1 is continuous and assigns each phase's
increment to that phase.

**Overlaps.** It builds on Phase 8's close (pull requests 1104, 1105, 1107 and 1108), the documentation overhaul (1109)
and this branch's four commits after it, the review's corrections and the figures. All of them merge first, because they
change `docs/scripts/`, `mkdocs.yml`, `.github/workflows/ci.yml` and `src/nanopnp/plot/`.

**Amendments the plan's pull request would make** (none is made here; 129 is the highest `VER-` number in use at this
commit):

| Clause | Amendment |
|---|---|
| VER-46 | A computed number may stand inside an explainer whose index names its version, mesh, deviations and mesh check (Q1) |
| §8.1, documentation increments | An equation may be typeset where it is read from the registry with its clause's link (Q3) |
| NUM-24, NOTE on a section's band | A section may lie in the lumen beyond the membrane, with `ψ` ramped in the lumen alone; a new NOTE defines a part's current |
| §5.3.4 | A failed member's row records its gate, quantity, value and place |
| §8.4.1 | One public release, `explainer-data`, holds the maps under a tag that is no version, made by its workflow (Q5) |
| §2.6, NOTE; CON-09 | The site's scripts take only what CON-09 allows the workbench's front end |
| §7.1; VER-130, VER-131, VER-132 | `web/tests/explainers/` among the component tests; new rows in Tiers 2, 1 and 1, with the traceability matrix |

`.claude/rules/user-docs.md` follows the first two and gains `docs/explore/**`.

## Execution brief

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One declaration | Each explainer is one file, `docs/explainers/<name>.yaml`. It names a base case, the switches, the axes, what a state needs, the fields and the page's parts. The library compiles it to `nanopnp/sweep/v0.5` documents. No Python or JavaScript names a term, correction, species or model | The request for "durable, extensible systems"; decided by the plan |
| D2. Equations from the registry | A new function writes the full equations once, with every switchable part and factor marked and named, and says of each other part why it is fixed. The page typesets that text once; a switch changes a mark's state and never the text, so a part that is off stays visible and can be switched on again | The author's requirement; the layout is the author's, Q2 and Q3 |
| D3. Currents by part, in the library | Each term's share is the NUM-24 indicator form of that term's own registered contribution. The page never integrates a flux over a cross-section, and no formula of the model is written a second time | NUM-23, NUM-24, QR-13; decided by the plan |
| D4. Refusals are results | A state is `solved`, `refused`, `same as` another (a switch that needs one that is off) or `not computed`. The index holds all four, and the viewer draws each | QR-12; decided by the plan |
| D5. Index in the repository, maps in a release | `docs/explainers/<name>.json` is committed; the maps are files named by their own SHA-256 in the release `explainer-data`, fetched and checked before a site build | The author's, Q5 |
| D6. Viewer parts with no build step | Plain ES modules in `docs/javascripts/explainers/`, type-checked and tested with `web/`'s tools, using the KaTeX already kept in `web/vendor/`. No other run-time dependency, and nothing fetched from another host | Read the Docs needs no Node; CON-09. Plotly alone is 4.7 MB. Decided by the plan |
| D7. Numbers under a label | The viewer writes the label from the index and refuses an index without its fields. Page prose holds no computed number | The author's, Q1 |
| D8. Code placement | Study, compiler and exporter in `src/nanopnp/validation/explainers.py`, beside `ledger.py` and `okf.py`, which the site's build already uses; a thin script in `docs/scripts/`. Not public | Gives strict types and Tier 1 tests, and needs no new import edge; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 4: the library), part 2 (5 to 9: declaration, data, workflow), part 3 (10 to 13: the viewer), part 4 (14 to 18: the pages), bottom to top | The author's, Q4 |
| D10. Lanes | Serial | Each part reads the one below; the author was not asked |

**What appears by itself, and what does not.**

| Added | Touched | Appears by itself |
|---|---|---|
| A flux term, in `nanopnp` or a plugin | One line under `switches:`, and the plugin in the workflow's install | Its part and name in the equation, its share of the current |
| A momentum or Poisson term | The same line | Its part and name; it carries no share of an ionic current |
| Another parameter set or steric form | The base case or an axis | The factors its fits give, their names |
| A registered physics model | The base case or an axis on `physics.model` | Its equations, controls and species |
| A sixth corrected property | `physics/terms.py` `CORRECTED`, as the workbench already requires | Its two factors |
| A new kind of drawing | One module in the viewer | Nothing: this is the one case that needs code |

### Measured from the prototype

The finished grid at −150 mV (0.15 M, `size_scale` 4, 6,059 triangles against 44,989 at the default sizes), read from its
two datasets for this plan. These numbers justify choices and are not for a page.

- 576 states: 397 solved and 179 refused, by positivity (120), packing (42) and the disagreement of the two current
  routes (17). The third kind is a resolution diagnostic (NUM-26), so it may vanish on a finer mesh.
- With the diffusivity's wall factor on and the mobility's off, all 144 states were refused; with the two reversed, all
  144 solved. Changing `D` without `μ` near the wall breaks the ratio between them, which is a likely cause and unproven.
- The solves took 12,216 s in all, 51 minutes on four workers.

| Switch turned off | Median change of the current | Largest |
|---|---|---|
| Mobility, salt | 38% | 41% |
| Diffusivity, wall | 8.3% | 9.4% |
| Steric flux | 7.9% | 9.6% |
| Mobility, wall | 4.1% | 7.3% |
| Diffusivity, salt | 0.96% | 1.4% |
| Permittivity, salt | 0.42% | 0.54% |
| Viscosity, wall | 0.34% | 0.59% |
| Viscosity, salt | 0.03% | 0.05% |
| Density, salt | under 0.01% | 0.04% |

The medians are over pairs of solved states that differ in that switch alone. The viscosity's switches stay for the water's
map, whose change was not measured.

### Grounding

- **D1:** `api/sweep.py` `plan_sweep` and `run_plan` plan, warm-start, resume and collect; `sweep/plan.py`
  `outline_plan` refuses the whole plan when one member is invalid, so a state with an unmet need is never planned.
  `WARM_START_BARRIERS` holds `physics.model` and `physics.flow` and not `physics.terms`. `physics/registry.py`
  `controls(model)` returns each term's `by` (`switch`, `correction`, `list`, `fixed`), `path`, `why` and `needs`. For
  `epnp-ns` it gives Advection and Body force `list`, and Poisson, Nernst–Planck, Momentum and Velocity continuity
  `fixed`. `registry.with_term` writes the list; `pipeline/checks.py` `_check_strategy` takes a composed model with
  `numerics.continuation: none` alone.
- **D2:** `physics/terms.py` `written` leaves out a term not in force, `marked_part` marks only a part that joins a host,
  and `CORRECTED` holds each property's text and its `X⁰` form, so neither a term that is off nor a factor has a mark
  today. `Term.clause` names the clause; the rendered specification has anchors for sections, not clauses. §4.5 writes
  `Dᵢᶜ`, `Dᵢʷ`, and §4.4 `ε_w = ε_r,f⁰ · ε_r,f^c(⟨c⟩)`. In KaTeX 0.19.1 `\htmlData` marks the HTML tree, which is hidden
  from assistive technology, and not the MathML.
- **D3:** `post/qoi.py` `_indicator_integrals` closes the kernel's `flux` slot with `ψ`, all terms together, and
  `stabilisation_currents` gives the stabilisation apart. `physics/kernel.py` `_parts` already lists each contribution
  and drift separately; Nernst–Planck holds two, `nernst_planck.diffusion` and `migration_drift`. `post/sections.py`
  `section_currents` gives conserved section currents, and only between the membrane's faces, 2.8 nm of a pore
  14.2 nm long. `RunData.section_currents` restores the solved state from the store.
- **D4:** `sweep/run.py` `MemberResult` keeps a failure as text alone. `numerics/gates.py` `GateViolationError` holds
  `gate`, `quantity`, `value` and `location`, which `api/sweep.py` `_failed` drops. The row's `elements` key is the
  precedent for a key present only where it applies.
- **D5:** `.github/workflows/trial-fixture.yml` solves on a runner and publishes to a release, because a cloud session may
  not write one; it caps NumPy's SIMD, since a mesh built from a structure moves with the machine. Its release is a draft,
  which outsiders cannot read. `next_tag.sh` reads `v` tags alone, and the tag `copilot-host` shows that
  one with no digit leaves the package's version alone. A workflow runs by hand only from the default branch.
  `release.yml` starts on `v*` tags.
- **D6:** `docs/javascripts/import-graph.js` is an unbuilt script on the site today. MkDocs 1.6.1 and Zensical both take
  `extra_javascript` entries with `type: module`. `web/vitest.config.mjs` serves files from outside `web/`. `gate.sh` runs
  the component tests only where `web/`, `src/nanopnp/gui/` or the tokens change.
- **D7:** `docs/examples/index.md` already carries the note "Examples are for learning, not production predictions".
- **D8:** `modularity-layering.yaml` lists `validation` importing `api`, `io`, `physics`, `post` and `sweep`, and not
  `plot` or `gui`.

### Implementation details

**Parts of a current (items 1 and 2).** `kernel.parts(terms, slot, context)` returns `(name, expression)` pairs with every
term bound, and `contributions` sums them. A contribution or drift takes its term's name; Nernst–Planck names its two
*Diffusion* and *Migration* through a new optional `part` on `Contribution` and `KernelTerm`. For each species and part,
`post/qoi.py` assembles one vector, the part's slot closed with the test function of `ψ`'s own space. A part's current
through any section is then that vector times `ψ`'s coefficients, so many heights cost one assembly. The stabilisation is a
part of its own. `section_currents(..., parts=True)` fills `SectionCurrents.parts_A`.

A part is not conserved from height to height; only the sum is. Its value is therefore the mean over the band of `ψ`, whose
half-width the record and the index hold.

**`ψ` in the lumen (item 2).** Take the fluid elements that meet the band, joined where they share a node. The group that
touches the axis is the lumen's slice. Remove it: the rest must fall into one side that reaches `cis`, where `ψ` is 1, and
one that reaches `trans`, where it is 0. On the slice `ψ` is today's smoothstep. Where the two sides still connect, as
above the pore's mouth, refuse and name the lumen's span. Between the membrane's faces the result equals today's.

**Switchable equations (item 3).** New `physics/equations.py`, `switchable(resolved, *, factors)`, returns records of
`{title, clause, latex, marks}`, a mark being `{id, name, kind, paths, on, off, needs, why, place}` with `kind` one of
`switch`, `factor`, `held` and `fixed`. `held` is a part the model can switch and this study does not. The text is
`written`'s with every term in force; each part is wrapped in `\htmlData{part=<id>}` with its name set above or below as
`\htmlData{name=<id>}{\text{…}}`. A factor is written only where the parameter file has that fit. A test holds the text,
marks removed and factors folded, equal to `written`'s. The workbench keeps `marked`.

**The study file (item 5).** Schema `nanopnp/explainer/v0.1`, a strict Pydantic model:

```yaml
schema: nanopnp/explainer/v0.1
name: equations
base: clya.case.yaml
switches:
  - electrolyte.corrections.diffusivity.concentration
  - electrolyte.corrections.steric.model
  - physics.flow
  - {term: Advection}                 # controlled by physics.terms
axes:
  - {path: boundary_conditions.bias_V, values: [-0.15, 0.15]}
states:                               # laid over the base where a state needs it, and shown
  - {when: {physics.flow: false}, set: {numerics.continuation: none, numerics.log_variables: true}}
  - {when: {term: Advection, in: false}, set: {numerics.continuation: none}}
presets: {full: all, classical: {corrections: none}}
mesh_check: {numerics.mesh.size_scale: 1.0, of: presets}
page: [equations, currents, shares, maps]
```

The compiler drops a switch whose need is off, checks each state with `io/switches.py` `conflicts`, puts all terms
controlled by `physics.terms` on one axis, since they share one path, and writes one sweep for each group that shares its
barriers. A study over the declared state budget is refused with its count.

**The index and the maps (item 6).** `docs/explainers/<name>.json` holds the schema, the version, the solver's tree (below),
the base case, mesh and deviations, the mesh check, the switchable equations, the axes, the colour scales, and for each
state its status, its currents, its map file and its refusal `{gate, quantity, value, r_nm, z_nm, text}`. Full profiles of
the presets are in it too, so the static figure is drawn from it. A map file holds the fields of eight to sixteen states,
one byte a value on a regular (r, z) grid read with `post/fields.py` `field_at` by the cell's own basis, 0 marking no
value, gzip-compressed and opened in the browser by `DecompressionStream`. The index gives each scale's step, and a probe
shows no more digits than it supports.

**The data's life (items 7 and 8).**

1. `explainers.yml`, started by hand, runs the sweeps of a study in jobs, exports, uploads the maps and leaves the index
   as an artefact. Only its last job may write the release.
2. `uv run just explainer-data <run>` puts the index into the tree, as `just gui-seconds` does for test times, and prints
   each state whose current moved by more than 1% or whose status changed.
3. `docs/scripts/explainers.py fetch` downloads the maps into `docs/_generated/explainers/` and refuses a wrong digest.
   Read the Docs runs it before `generate.py`'s build. `just docs` does not, and the page then says that its maps are not
   loaded.
4. `explainers.py check`, in `just docs` and CI, reads each index strictly and holds its switches to the live registry.
   Where `CITATION.cff` names an unreleased `vX.Y.0`, it also compares the solver's tree: a digest over git's tree ids of
   `data/corrections/` and of every folder of `src/nanopnp/` except `gui`, `cli`, `plot` and `validation`. A tree id
   survives the regrouping of commits, which a commit id does not. The close of a phase gains this step in
   `.claude/skills/np-ship/phase.md`.

**The viewer (items 10 to 12).** `host.mjs` finds each `figure.np-explainer`, reads the index through an ordinary Markdown
link, which MkDocs rewrites and the strict build proves, and mounts the parts that `page:` names. The parts are
`equations`, `currents`, `shares`, `maps`, `profile`, `curve`, `refusal`, `label` and `table`. They share one state, kept in
the address, so a page's prose can link to a state. Colours and sizes come from `nanopnp.plot.style` as CSS variables that
`generate.py` writes, and Inter from the figures' own font files. The flux parts need up to six hues that the palette lacks;
each share is also labelled where it stands, and a further part is drawn in ink with a pattern. The hues go to the author
with the design digest.

- **The name is the button.** Beneath or above each part stands a native `button` with `aria-pressed`, laid over the place
  the typeset name reserves, at least 24 px high. A press on the expression presses its button. Keyboard and screen reader
  meet the buttons in reading order, and each equation's MathML as a whole.
- **Off is not colour alone:** the part is struck through and muted, at 4.5:1. A fixed part gives the registry's reason,
  a held one says that this page does not vary it, and one whose need is off names the need.
- **A refused state** clears the maps, marks the place where the check failed, says it in the gate's words, and offers
  each solved state one switch away.
- **Reduced motion** draws every change at once. Nothing starts by itself.
- **Without JavaScript or maps** the page shows its static figure, drawn from the index by `docs/scripts/figures.py`, a
  table of the presets and links to the equations' clauses. A live summary and a table give the same values as text.
- **Reproduce this state** copies the case file's lines that differ from the base.

### Work items

- [ ] 1. `physics/kernel.py` `parts`, and the part names of `physics/coupled.py` (D3); done when
  `tests/tier1/physics/test_composition.py` and `tests/tier2/numerics/test_current_routes.py` pass. **Executor:** main
- [ ] 2. `post/indicator.py` and `post/sections.py`: `ψ` in the lumen, currents by part, `api/results.py` and
  `pipeline/run.py` passing them on, the NUM-24 NOTEs (D3); done when `test_current_routes.py` and
  `tests/tier1/post/test_results.py` pass. **Executor:** main
- [ ] 3. `physics/equations.py` (D2); done when `tests/tier1/physics/test_switchable_equations.py` passes. The equation is
  drawn at the page's width in both themes and shown to the author. **Executor:** main
- [ ] 4. Close part 1 (D9); done when it lands and its pull request is open. **Executor:** main
- [ ] 5. The study's schema and compiler in `validation/explainers.py` (D1, D8); done when
  `tests/tier1/validation/test_explainers.py` passes. **Executor:** main
- [ ] 6. The refusal in `MemberResult` and `_failed`, the exporter and the index, the amended §5.3.4 and VER-46 (D4, D7);
  done when `test_explainers.py` and `tests/tier1/sweep/` pass. **Executor:** main
- [ ] 7. `docs/scripts/explainers.py` (`plan`, `run`, `export`, `fetch`, `check`), the recipes, `.readthedocs.yaml` and the
  CI step (D5); done when `test_explainers.py` and `uv run just docs` pass. **Executor:** main
- [ ] 8. `.github/workflows/explainers.yml` (D5); done when the code and review say so. The author runs `gh actions-lock`.
  **Executor:** main
- [ ] 9. The trial, about 40 states: advection off with each preset, the refused states again with
  `numerics.log_variables: true`, and the presets on the default mesh. Record the times, settle the switches and the
  `states:` block by the rule under *Open questions*, and close part 2; done when its numbers stand in this plan. The part
  merges before item 15. **Executor:** main
- [ ] 10. The viewer's host, state, label, table and refusal parts, `tsc` and Biome over the folder, and `gate.sh`'s
  trigger (D6, D7); done when `web/tests/explainers/host.test.ts` passes. **Executor:** main
- [ ] 11. The equations part (D2); done when `web/tests/explainers/equations.test.ts` passes. **Executor:** main
- [ ] 12. The maps, profile, shares, currents and curve parts (D3, D4); done when `web/tests/explainers/drawings.test.ts`
  passes. **Executor:** main
- [ ] 13. Close part 3 with its design digest (`/np-gui`), over a small index made in item 6's test; done when it lands and
  the author has marked the digest. **Executor:** main
- [ ] 14. `docs/explainers/{equations,voltage-and-salt}.yaml`, the two pages, the section's front page and their static
  figures (D1, D7); done when `uv run just docs` passes. **Executor:** main
- [ ] 15. Dispatch the workflow for both studies and commit their indexes (D5); done when `explainers.py check` passes and a
  site built after `fetch` shows both pages with their maps. **Executor:** main
- [ ] 16. British spelling, links and alt texts across the new pages, by the documentation audit's checklist; done when
  `.claude/scripts/user_docs_lint.py` passes. **Executor:** a sub-agent; mechanical
- [ ] 17. `docs/project/contributing.md` on adding an explainer, `docs/design/figures.md` on the interactive parts,
  `.claude/rules/user-docs.md`, the phase close's step, the knowledge notes on currents by part and on the data's life, and
  the changelog note; done when `uv run just docs` passes. **Executor:** main
- [ ] 18. Close part 4; done when it lands and its pull request is open. **Executor:** main

### Verification

| Test | Tier | Identifiers | Object and oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier2/numerics/test_current_routes.py` | 2 | VER-130 (new), NUM-23, NUM-24 | The module's solved charged pore: at each section and for each species, the parts and the stabilisation add up to `indicator_currents`, with stabilisation on and off; a registered test drift comes back as a part of its own name | 10⁻¹⁰ of the largest part: round-off, taken against the largest because diffusion and migration nearly cancel |
| Same file | 2 | VER-130, NUM-26 | One small pore from a supplied profile that reaches beyond the membrane, solved in a module fixture: every lumen section gives the run's current; a section above the mouth is refused, naming the span | §5.3.1's nonlinear tolerance, as VER-114 (d) |
| `tests/tier1/physics/test_switchable_equations.py` | 1 | VER-131 (new), PHY-10, FR-40 | For each coupled model: each control that is not `fixed` has a mark; each mark has a control or a factor; `willems2020_nacl` marks no wall factor on permittivity or density; with marks removed and factors folded the text is `written`'s; a term registered by the test appears by name | exact |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 (new) | A two-switch study of an idealised pore, solved in a module fixture: the planned states and `same as` states are the expected sets; no invalid state is planned; a map read back matches `field_at`; a forced gate failure comes back with its gate, value and place; a wrong digest is refused; an index without its label fields is refused; an edited solver file changes the solver's tree; a registered term is exported with no change of code | One step of the byte scale; exact elsewhere |
| `web/tests/explainers/*.test.ts` | component | VER-132 | The same small index, recorded: Tab reaches every name and Space switches it; a part that is off stays and is struck through; a fixed part gives its reason; a refused state shows its words and an empty map, never the last one; an index with an unknown extra term draws it; missing maps say so | exact |
| `uv run just docs` | — | VER-45 | The strict build without the maps; the index's links and clauses resolve | — |

The exporter's tests are in scope as a core mechanism (N1): the silent failure each catches is a page that shows one state's
numbers under another's name.

### Out of scope

| Deferred | Owner |
|---|---|
| Views 3 to 7 of Q7 | `/np-plan project`, as documentation increments |
| The 3D view's drawing library, own WebGL or the vtk.js the workbench ships | The package that builds view 4 |
| Publishing a user's own sweep as a page | The author, at the next project plan; D8 keeps the exporter movable |
| Clicking parts in the workbench's Equations screen | The next workbench package; it can read `physics/equations.py` |
| The dielectric-gradient force and decrement as switches | A study of its own: they need the flow, exclude log variables, and failed positivity on this mesh |
| Why the advective share is 4 to 7% while switching the flow off moves the current by under 1% | Phase 12, as a review item; no page makes a claim on it |

### Open questions

**Blocking:** Q1 to Q7. Q2, Q3 and Q6 change work items 3, 9 and 11; the rest change records.

**Settled in item 9, by a rule fixed now:**

- Advection stays a switch if at least three quarters of its trial states that solve with advection on also solve without
  it. Otherwise density returns.
- Log variables are used for every state if they turn at least half the refused trial states into solved ones and move the
  current of the solved ones by less than the two-route tolerance of 10⁻³. Otherwise they stay where the flow is off.
- If the default mesh reverses the order of two switches whose effects differ by more than 5% of the current, the plan
  stops and Q1 goes back to the author with the numbers.

**Not known yet:** the time of one solve on the default mesh of this pore (a mesh of about 110,000 triangles took 36
minutes on four cores), the workflow's time on a hosted runner, and the cost of one part's assembly. The In brief's two to
seven hours are an estimate: 1.7 hours for both biases at the measured rate, and four to eight default-mesh solves.
