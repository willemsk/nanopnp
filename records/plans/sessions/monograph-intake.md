# Intake of the Monograph bundle (branch `future-directions`)

**Status: intake written 1 January 2027, and the vision and the features discussed with the author on 2 January 2027
(§5 and §6). Decided: violet as the accent, with amber as a choice, in a branding package of its own (WP0.1299), which
is built; the vision of §5; a package of its own for comparing variants, without the split view (§6); and the spike on
quick answers (§5). Every other item that was taken is placed where its planner reads it
(§2, §6). §7 gathers what makes a change quick.**

Planning, not requirements: `SPECIFICATION.md` governs.

The bundle is one commit, `c810e9a57`, on the branch `future-directions`, which is not to be merged. It stands on
`af286a2ff`, which was 198 commits behind `main` at this intake. Its folder `future-directions/` holds a vision report
and a design specification for the *Monograph* (a second perspective inside the workbench), a proposal amending the
specification and the roadmap, a branding guide, a survey of neural surrogates, seven screenshots and a prototype.
Keep the branch until each item below is taken up or declined.

## In brief

- **Branding:** take its direction, but not its light theme as written. The amber accent there becomes nearly the same
  colour as warning and error for a red-green colour-blind reader.
- **The vision:** agreed with the author (§5). nanopnp connects a molecule's structure to the signal that a device
  measures, for people who are not simulation experts, and stays a complete simulation package.
- **The Monograph:** not as a separate mode. Most of what makes a comparison of variants useful needs no new physics
  and fits the present suites (§6). The rest waits for Phases 9, 11, 13 and 14.
- **The roadmap proposal:** cannot be applied as written. Its identifiers and phase slots are taken, and its order
  reverses a ruling.
- **Quick answers:** on ClyA, a coarse mesh already gives the current within 0.1 % in 5 to 8 seconds from a neighbouring
  state. A spike tests changes of charge, and the water flow.

## 1. Branding and design

Source: `future-directions/branding-and-workbench-unification.md`.

### What holds

- All 60 contrast ratios of its two palettes recompute as stated (WCAG 2.2 relative luminance).
- Its principles are sound and mostly ours already: quiet neutral chrome, colour carried by the physics, never colour
  alone (WB-20).
- Its warm neutral surfaces pass with today's accent and status colours too (lowest text ratio 5.06:1 light,
  6.06:1 dark).

### What has to change before it is taken

1. **The light theme's accent runs into warning and error.** Distances are in OKLab, times 100, where about 2 is barely
   visible. Colour blindness is simulated after Machado et al. (2009) at full severity.

   | Light theme, pair | Today: normal, protan, deutan | Guide: normal, protan, deutan |
   |---|---|---|
   | accent and warning | 31.2, 30.0, 30.4 | 7.3, 0.3, 3.4 |
   | accent and error | 31.9, 29.4, 30.3 | 6.7, 3.8, 2.0 |
   | warning and error | 11.5, 5.8, 1.5 | 13.7, 4.0, 4.8 |

   A status carries a glyph and a word as well. Focus, selection, the primary button and links carry neither. Tuning
   helps little: a sampled search of legible amber, ochre and red reached 7.3 at best, with a dull rose for error. In
   the dark theme the amber accent stays apart (7.7 at worst, against 13.7 today). Violet stays far from warning and
   error; it already sits close to the information blue for a red-green colour-blind reader.
2. The amber of the accent (`#e2a04f`) is also the analyte's and the preview's colour, against the guide's own rule
   that chrome and data never compete.
3. Its file list misses the nine workbench pictures of the guide (`docs/guide/img/workbench-*.png`) and
   `.claude/scripts/gui/digest.tpl.html`. The README's voltage sweep takes colours from `explainers.css`: a change to
   the map ramps, the water or the solid colour there needs the explainers' maps computed again. `plot/style.py` also
   holds six term colours (`term_1` to `term_6`) that its table leaves out.
4. Its second and third pull requests are features, not branding: the perspective switch, `np://` links, a trust badge
   (FR-49's class belongs to WP12.06), the Monograph plugin and the *Lab Card*.
5. Its serif display face, for the Monograph's masthead and the documentation's hero, amends WB-21 (one sans-serif
   interface font). That is a matter of taste for the author.

### Found on `main` along the way

- WB-21 says that Inter ships with the application. No shipped front end loads it; only the figure style reads it, from
  `docs/scripts/_figures/fonts/`.
- Today's light warning and error are nearly alike under deuteranopia (1.5). The glyph and word cover it.

### Route

Asked on 1 January 2027, the author chose one standalone package (`/np-plan new`), planned before `/np-plan phase 16`,
so that Phase 16's figure settings and exports start from the final palette, and well before Phase 17's screenshots and
paper.

On the colours, after comparing both on the real screens, the author wrote: "Violet, with amber under a switch. Accent
color should be a setting under appearance."

- **The default** is what the comparison showed as *Violet*: the guide's warm surfaces with today's accent, selection
  and status colours. The logo, the banner and the documentation stay violet; this intake reads the switch as the
  workbench's alone.
- **The switch** is a setting, violet or amber, in Settings' *Appearance and accessibility*.
- **Amber needs more than the accent in the light theme.** Beside today's warning colour it reads 4.4 even with normal
  vision, and 7.3 beside the guide's ochre warning, so the amber choice should move warning too. For a red-green
  colour-blind reader the light theme's amber stays alike with warning or error either way. In the dark theme it holds
  (4.7 at worst).
- **Left to the package's plan:** amber's warning colour, and whether a colour that a user's own theme sets wins over
  the switch.
- **In:** both themes' tokens, the accent setting, `DESIGN.md`, WB-27, logo and banners, the documentation theme, the
  explainers' style sheet, the figure palette, the colours written into the renderers, the review digest's template,
  the guide's pictures, and Inter shipped.
- **Decided in its design round:** the overlays' radius and shadow, and the separator's hairline.
- **Out:** everything in point 4.
- **Pass mark:** WCAG 2.2 AA on every shipped pair, both accents included, and the default accent apart from warning and
  error under simulated colour blindness, held by a test. QR-16 has none of its own today.

## 2. The rest of the bundle

| Item | Verdict | Where it would go |
|---|---|---|
| The Monograph perspective (vision report, design specification) | Not as a perspective of its own, which would add a second way of working against RSK-15 and RSK-16. Its features are sorted one by one in §6 | §6 |
| Labels for preview, open-pore and blocked results | Take the idea | Placed: WP12.06's entry in [Phase 12's plan](../phase-12/phase-12-validation-of-the-published-model.md) |
| Factual structural descriptions, never a "safe" verdict on a mutation | Take | Placed: Phase 9's row in [the phases' input](phases-6-to-11.md) |
| `.solve_transpose()` and stored charge sensitivities | Take to planning | Placed: Phase 13's first row there (FR-47) |
| Clampfit import (its `FR-62`) | Mostly built: WP8.24 reads a CSV with units, error bars and residuals. New are the confirmations of ground convention, leak subtraction and junction offset | Placed: *After v1.0, and outside the phases* there, for a later screen package |
| Split-wipe comparison of two variants, clipped in world space | Keep the idea | With the comparison of variants (§6) |
| The assistant behind `⌘K` | Built already, as a column (FR-56, FR-57) | None |
| Scope-amendment proposal | Cannot apply as written. `FR-61` and `VER-147` to `VER-155` are taken. Phase 15 is closed, and Phase 16 is figures, in a lane that changes no solver code. Its order (3D, then time, then companions, no reverse design) reverses RUL-p1150-10 | Only a `/np-plan project` round can re-rule the order |
| Adaptive initial damping and coarse-to-fine continuation | In the spike of §5. `initial_damping` is 0.2 (`numerics/newton.py`), and QR-07's whole solve is past its bound (REV-15.06-4). The bundle's speed-up is a projection, not a measurement | Spike `2027-01-qa-1` |
| Neural surrogate and its spike | Backlog. Its own first advice is the two non-ML items above | After v1.0, in `nanopnp-spikes` |
| Prototype and screenshots | Reference only, left on the branch. Its 24 solves are real (0.10.0a6) but carry no run hashes (FR-25). Forces, dwell times, the transient trace and the Clampfit points are estimates or invented. The protein view prints a net charge under the current's label and a Debye length under the reversal potential's | Nowhere |

## 3. What was checked, and what was not

- **Checked:** the contrast ratios and colour distances; the guide's main code references; identifiers, phases and
  rulings against `main`; that the prototype requests no outside address; and that four of the survey's citations exist
  (arXiv 2401.17513, 2511.08811, 2606.21828, 2612.14467).
- **Stale in the bundle:** its solver timings. It quotes 1,468.5 s for the large solve; `docs/project/speed-up.json`
  now records 2,169 s.
- **Not checked:** the other citations, the survey's accuracy and latency figures, the licences and wheels of the
  libraries proposed for after v1.0, and the prototype in a browser.

## 4. Notes for the branding package

Found at the intake, on `main` of 1 January 2027. The plan checks each before it relies on it.

**The two colour sets, as compared.** Token values for both are in the branding guide's §2.1
(`git show c810e9a57:future-directions/branding-and-workbench-unification.md`).

- *Amber* is every value in that table.
- *Violet* takes the table's values for `bg`, `panel`, `line`, `control-edge`, `ink`, `muted`, `canvas-plot`,
  `canvas-plot-ink`, `canvas-3d` and `canvas-3d-ink` alone. Every other token keeps today's value.
- In *violet*, the logo takes the warm `ink`, `muted` and membrane colours, and its header mark stays white on violet.
  The documentation takes the warm page, text, code and surface colours, and keeps its violet header.

**Where colours are set.**

- `docs/design/tokens.css` is the source. `gui/web/theme.py` reads only its `:root {` and
  `:root[data-theme="dark"]` blocks, and only `#rrggbb` values. `.claude/scripts/gui/design_md.py` reads those and the
  compact block. An accent block of its own needs both to learn it.
- The Settings page's section `appearance` (`gui/web/settings.py`) holds theme, density and spacing; the accent
  setting goes beside them. Plots read the tokens when they draw, so check that a switch redraws them.
- Written outside the tokens: `SAVED_COLOURS` and fallbacks in `web/plugins/views/plot/axes.ts`; `GREY` in
  `web/plugins/views/revolved/view.ts`; `_DIVERGING` and `_DIVERGING_DARK` in `gui/geometry.py`; `BACKGROUNDS` in
  `gui/workbench/suites/molecular/read.py`; `AXIS_COLOUR` in `gui/web/molview/drawing.py`; `CHANGED` in
  `gui/web/molview/tables.py`.
- Documentation and figures: `docs/stylesheets/brand.css`, `docs/javascripts/explainers/explainers.css`,
  `docs/scripts/brand.py` and `plot/style.py`.
- The README's voltage sweep reuses its committed map pictures while the explainers' ramps, limits, water and solid
  colours are unchanged (`_look` in `docs/scripts/_figures/sweep.py`).

**Drawing a comparison again.** The project's route is `/np-gui render` and `publish`. For a quick one:
`nanopnp gui --state solved` and `--state refused` boot demo projects; token values can be laid over the page with a
Playwright init script; `build_assets()` in `brand.py` returns every logo file without writing it. In a cloud session
the project's Playwright needs `executable_path="/opt/pw-browsers/chromium"`.

## 5. The vision, as agreed on 2 January 2027

**In one sentence.** nanopnp connects a molecule's structure to the signal that a device measures, in one tool that a
person who is not a simulation expert can use and that an expert does not outgrow.

The author's words:

> I want to build a tool that is intuitive and useful to use for people that are not simulation experts, but with the
> flexibility, validity, and completeness of a true simulation package. I work at the interface between biological
> macromolecules and nanotechnology, and the toolings for both fields are typically completely separate. Hence my
> reasoning to build something that natively bridges this gap.

Three answers came with it:

- **Who it is for first:** the experimentalist who chooses a mutant, and the modeller second ("Correct").
- **After v1.0:** "Deeper first", which is the design of nanopores before free proteins and biosensors. This agrees with
  RUL-p1150-10, which puts reverse design first.
- **Instant estimates:** "for rapid exploration, be it visual by an Experimentalist, or computationally using sweeps, so
  determine the impact of certain changes is valuable only if it is sufficiently quick. What that timescale means in
  practice, we need to determine of course."

**What follows from it.** The session drew these, and the author accepted them as the yardstick for the next steps.

1. **The chain is the core:** residue, charge, field, flow of ions and water, measured current. A user can follow it in
   both directions, and the protein and the solved field belong in one picture.
2. **One model, two depths.** The non-expert gets sound defaults and plain answers, and the expert opens the same run
   and changes anything. No simplified twin can disagree with the real model.
3. **3D and time** come when a question about a pore needs them.

**How quick is quick.** The middle column is a proposal to test, not a requirement.

| The user is | Should take | Measured |
|---|---|---|
| Looking and comparing | Under 1 s | Needs results already solved |
| Ranking residues | Under 1 s, after one calculation | Three maps cost 0.83 of a solve ([spike `fd-10`](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-10-charge-sensitivity)); Phase 13 builds them |
| Trying a change of charge, salt or voltage | 10 s, at most 30 s | 74 to 87 s on ClyA's default mesh from a neighbouring state; 5.5 to 8.0 s on a mesh of 6,059 triangles |
| Changing the structure | About 1 min | About 100 s of preparation before the solve, for 2WCD (`docs/project/speed-up.json`, `walks`) |
| Getting the result to publish | Minutes, in the background | 337 to 529 s for a cold ClyA point on the default mesh |

**What a coarse mesh already gives.** The explainers solved ClyA (2WCD, pH 7.5, 0.15 M, ±150 mV) on 7,988 and on 44,989
triangles (`docs/explainers/voltage-and-salt.json`, `mesh_check`). The current agrees within 0.03 %, the cation's
transport number within 0.00015, and each ion's migration, diffusion, steric flux and advection within 0.25 % of the
current. At 1 M the current agrees within 0.11 % (the WP0.1127 plan, *Measured in the trial*). Two things are not
measured on ClyA: a change of charge, and the water flow, which on a simple tube moved by 10 % between a coarse and a
fine mesh while the conductance moved by 0.06 %. The spike `2027-01-qa-1` asks for both
([its pull request](https://github.com/willemsk/nanopnp-spikes/pull/12)). The author approved its brief on 2 January 2027.

## 6. The features, sorted

Checked against `main` at `b6ad2ff7d` by reading the code, not by running the workbench.

**The comparison of variants,** the first group to build. None of it needs new physics. Asked on 2 January 2027 where it
should be built, over the first part of Phase 16 (*the recommendation*) and over a phase of its own, the author chose "A
package of its own now": the first three rows as one standalone package, built after the new colours have merged. The
split view waits for Phase 16, whose round chooses the library for 3D drawing that it needs.

| Feature | Today | Missing |
|---|---|---|
| Why the current differs | `post/sections.py:section_currents(by_term=True)` splits it by species and effect | The workbench draws the total alone |
| A map of variants, one dot a run | A global group plots a quantity against the swept setting (`io/results.py:GlobalGroup`) | One quantity against another |
| A strip of runs | Study's table of runs, and signed differences of two runs | Stepping through runs, and differences under the pointer |
| A split view of two variants | Mirrored, side by side and difference maps, with linked cameras | The sliding divider, and any comparison in 3D |

**The picture,** which needs no new physics either and is near Phase 16's work. Its round takes or declines these, with
the split view above ([its section](phases-6-to-11.md)).

| Feature | Today | Missing |
|---|---|---|
| The 3D view | The solved field with a quarter cut away (WB-56) | Moving ions and water, and the protein in the same picture |
| A full-window picture | `app:focus` folds the side panes | The title bar and the tabs hidden |
| A one-page summary (*Lab Card*) | Figures and data export apart | One page with picture, numbers and origin |
| Links to a saved view | Nothing | All of it; last |

**Waits for its phase.** The ranking of residues (FR-47, Phase 13); forces and dwell times (Phases 11 and 14); a residue
replaced in 3D (Phase 9); contacts between residues, which nothing computes today (placed in Phase 9's row).

**Left out, as the session proposed.** A separate Monograph mode, and any estimate from a simpler model than the one
that is validated, unless the spike shows that the validated one cannot answer quickly enough.

## 7. Making a change quick

The spike `2027-01-qa-1` scored *Not live*, and its pull request waits for the author's confirmation. The author then said
(2 January 2027): "I think these speed-up trials are quite informative, and likely we will have to combine many
techniques/tricks to obtain the required latency. So even a smaller gain can be worth it, given that it doesn't have any
serieus side-effects." So each technique is judged by its gain and its side effects, and not by the brief's bar of
halving the time.

**The step rule is the first technique, tried by this session.** NUM-16 cuts a Newton step that changes the potential by
more than `V_T` anywhere. Its NOTE argues the cap from the ions' Boltzmann factor, but `physics/coupled_model.py:gates`
samples it on the whole mesh, so inside the protein too, where there are no ions and a changed charge moves the potential
most (9.7 `V_T` against 4.4 in the fluid, for Glu11 to neutral at −150 mV). A cut also divides the step by five, and the
next step only doubles it. The trial checks the cap in the fluid alone and takes the largest step that it allows. It
patched nanopnp `v0.11.0-alpha.1` in memory, on the spike's quick mesh, one run each, with four runs at once:

| Change from the base state, at −150 / +150 mV | Newton steps, today | In the trial | Time, today (s) | In the trial (s) |
|---|---|---|---|---|
| Voltage to ±100 mV | 6 / 6 | 5 / 5 | 15 / 15 | 12 / 12 |
| Salt to 0.05 M | 6 / 7 | 7 / 6 | 15 / 17 | 16 / 14 |
| Salt to 0.5 M | 8 / 8 | 7 / 7 | 20 / 19 | 16 / 16 |
| Salt to 1 M, which starts again from nothing | 27 / 38 | 10 / 12 | 60 / 78 | 22 / 26 |
| Glu11 to neutral | 20 / 22 | 8 / 8 | 48 / 54 | 23 / 22 |
| Glu18 to neutral | 24 / 25 | 8 / 10 | 57 / 61 | 23 / 27 |
| Lys8 to neutral | 24 / 24 | 7 / 7 | 60 / 61 | 21 / 21 |
| Glu18 to +1 | 46 / 52 | 13 / 17 | 104 / 115 | 36 / 42 |

Current and flow equal the spike's within 10⁻¹² relative. For Glu11 to neutral at −150 mV, the longest allowed step alone
gives 13 steps, the fluid alone 11, and both 8. A cap of 3 `V_T` in the fluid gives 10 steps in place of 13 for Glu18 to +1
at −150 mV, and the same 17 at +150 mV.

**Not tried:** the other meshes, the ladder of NUM-18 and its corners (FR-17), other pores, and a solve of a case that is
close to refusal, where a longer step could break what today's short one reaches. The change amends NUM-16, and its
package measures these first.

**What else costs time,** in the spike's records for a change of charge on the quick mesh: about 2 s for each Newton step,
3.7 to 5.2 s to place the charges on the mesh again, 1.4 to 1.6 s for the quantities and about 1 s to repeat the
protonation, which a charge edit does not change.

**Where it stands, 2 January 2027.** The author had this trial added to the spike's report, "so we can get a more holistic
view of which speed-ups are possible and can be combined". The spike's rulings 2 and 3 hold what it measures, on its
branch ([pull request 12](https://github.com/willemsk/nanopnp-spikes/pull/12)), and its report will supersede this
section's numbers. The session proposed a standalone package for the speed-ups, the step rule first, before the package
that compares variants. The author has not answered that; it waits for the report.
