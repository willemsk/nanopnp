# WP0.1127 — Interactive explainers in the documentation

**Status: delivered, 28 December 2026; merged as `v0.10.0-alpha.1`.**

The documentation gains *Explore*: *The equations at work*, whose reader switches eleven parts of the model at two
voltages, and *Voltage and salt*, with 52 states. Both read one pinned set of real solves of ClyA. It discharges VER-130
to VER-133, and FR-23 to FR-25, FR-40, QR-04, QR-12, QR-13 and QR-15 in part.

Live constraints for later packages: `physics.migration` is a switch and *Migration* a term of its own, under
`nanopnp/case/v0.10`. No equation, term or switch is named in the viewer or the exporter; a page is a study file, a
Markdown page and data. An edit of `docs/explainers/*.yaml` needs a new computation, which only a person starts. Every
phase's close runs `uv run just explainer-confirm`. A computed number stands only between a page's two marks.

Evidence: *Measured in the computation* below, the [reviews](../../code_reviews/wp0.1127-5.md) of each part, and the
[note on the data's life](../../../knowledge/07-software-stack/the-life-of-the-explainers-data.md). Open:
[REV-0.1127-1](../../project/review/REV-0.1127-1.md), [REV-0.1127-2](../../project/review/REV-0.1127-2.md) and
[REV-0.1127-3](../../project/review/REV-0.1127-3.md), a false flow of the water at 0 mV in the solver's older code.

Follow-up chores, each for the author to start: fold the explainers' axis rules into the general figure style, and merge
the two Python copies of the rule that opens an axis
(`/np-chore fold the explainers' axis rules into the figure style`); add to `.claude/rules/user-docs.md` that the
reference software is named only where a reader needs it, and that headings are plain
(`/np-chore fold round 3's two rules into the user-docs rules`); and move the membrane of panel a of
`axisymmetric-domain`, drawn 3 nm too high on the pore.

**Outcome of the cost.** Against the 17 to 32 agent hours planned, read from the branch's log before the last commit of the
records:
`Measured (claude/admiring-brown-mpzsds-part5): 3 sessions, 42 sub-agents, 12.7 agent hours, 18 touches;
claude-haiku-5-5 0.01 M out, 1 M cached, claude-opus-5-6 2.49 M out, 395 M cached, claude-sonnet-5-6 0.31 M out, 48 M cached`

**How it was planned.** Written by Opus 5.6 at `xhigh`, to save Fable's quota, the author's
choice against the recommended Fable. One helper checked the drafted and ruled plan against the code at `7c4298e`,
decided what was left open under the author's delegation, and finished it. A second, Opus 5.6 at high, chosen for the
same reason, applied the twelve findings of its [review](../../code_reviews/wp0.1127.md) against `a5df064`. Inherits
WP8.18's composed models, WP8.24's section currents and the figure style of [figures.md](../../../docs/design/figures.md).

This plan has no phase plan above it: the author's request and rulings set its scope
([RUL-0.1127-1 to RUL-0.1127-26](../../../specification/history/wp0.1127-interactive-explainers.md)). `SPECIFICATION.md`
governs; every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The documentation gains pages you can operate. The first shows the model's full equations. You click a
term or a correction factor to switch it off or on, and the current, each flux's share and the maps of ions, potential
and water follow from real solves of ClyA. The second moves the voltage and the salt. A new term or model needs no new
page code. Electric drift becomes a switch in the program, on by default. Diffusion is shown as fixed, with the reason.

**Cost.** About 12.7 agent hours in all, against the 17 to 32 planned. The
computation took 68 minutes on free machines, 2.9 hours of machine time, and gave 6.5 MB of maps. A check at each phase's
end, of some eight minutes, says whether a new one is needed.

**What could go wrong.** Readers may take coarse-mesh numbers as predictions; a fixed label and a mesh check guard
against that, and the finer mesh moves no checked current by as much as 0.1%. The pinned results may lag behind the
program; the label shows it. About one combination in fifty fails a check, and the page says so; no single click does.
Every case file's own identity moves once, and no stored number does.

**Your call.** Nothing is waiting. Your answers of 28 December are built. One fault was found in the older solver: at no
voltage it lets the water creep near the charged wall, where it should stand still. It is recorded, with a short experiment
recommended before anyone reads such speeds as results.

## The request

The author's words that start the package, unchanged:

> Interactive explainers in the documentation. Build on the drafted and ruled plan in
> `docs/plans/standalone/draft-interactive-explainers.md`: keep its fourteen rulings and check it against the code on
> `main`. Move that file into the package's plan; don't write this request over it.

The author's words that the draft was written from, unchanged:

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
house style and data rebuilt at each release, which RUL-0.1127-11 has since replaced. The figure style is settled in
[figures.md](../../../docs/design/figures.md).

## Rulings

Given on 27 December 2026, and 17 to 24 on 28 December; 15 and 16 are the two leaves quoted under the next heading. All
follow the recommendation but the eighth, the ninth, the nineteenth and the twenty-third, and the eleventh and the
seventeenth, which are in the author's own words. The check against the code found none that cannot be carried out as ruled.

| RUL-0.1127- | Question | The author chose | What follows |
|---|---|---|---|
| 1 | Do the pages show computed numbers? | "Yes, labelled" | Currents in pA and maps in M, mV and mm/s, always beside "Illustration, not a prediction", the version, the mesh and how far the default mesh moves the result. VER-46 is amended |
| 2 | May they typeset equations? | "Generated ones only" | An equation read from the program's registry may be typeset, with its clause's link. Hand-written Markdown keeps RUL-p925-1 and RUL-p925-2 |
| 3 | Where do the correction factors stand? | "In the flux equation" | The sketch below. A factor that occurs twice switches in both places |
| 4 | How much comes first? | "Two pages first" | The machinery, *The equations at work* and *Voltage and salt*. The other views go to the next `/np-plan project` |
| 5 | Where do the data live? | "Split" | The index in the repository, the maps in one public GitHub release. When they are computed is ruling 11 |
| 6 | Which corrections and fluxes switch? | "Swap density for advection" | Ten switches. Density stays in the equations, shown as held on |
| 7 | In what order do the views ship? | "As planned" | After the first two: correction curves; the 3D cut-away; ions and water in motion; the workbench tour; the stages each input runs |
| 8 | Do diffusion and electric drift switch too? | "Switchable now", *against the recommendation*, "Keep fixed" | Drift, called migration, becomes a term with its own switch and new tests (D11). Diffusion's half: rulings 9 and 13 |
| 9 | What does the page show for diffusion off, if it cannot be solved? | "Show it as fixed", *against the recommendation*, a switch that shows why | Diffusion is not clickable, and the reason stands under its name (D12) |
| 10 | Does the split travel in this package? | "Yes, as part 1 of 5" | D9 |
| 11 | What is solved again at each release? | "I think we should reserve such compute heavy updates for final releases of a phase only, or when manually triggered. Of course for the docs, we can have a primary set that is only updated when really needed." | One pinned set (D15). Replaces the rebuilding at each `vX.Y.0` that ruling 5 was asked with |
| 12 | How are the maps laid out? | "Side by side" | Ions, potential and water in one row on a wide screen, one at a time on a phone (D14) |
| 13 | Does the program still get a switch for diffusion? | "No, migration only" | Ruling 8 narrows to migration. Diffusion stays the fixed part of the ion equation, in the program as on the page (D12) |
| 14 | Who decides that the pinned set needs refreshing? | "Check at phase end" | Each phase's close solves about 30 pinned states again and reports what moved; the author decides, and starts a refresh by hand (D15) |
| 17 | Which decisions come to the author? | "Run all close calls past me know." (sic) | A close call goes to the author, a clear one stays delegated (*Decided under the author's delegation*) |
| 18 | What happens when a reader turns off the mobility's wall factor? | "It takes diffusion's with it" | Q11. Turning diffusion's back on turns the mobility's back on; diffusion's can be switched alone. The study file declares the pair |
| 19 | Which method solves the states without the flow? | "Same method everywhere", *against the recommendation*, log variables with a note | Q12. No state uses log variables, and the page needs no note |
| 20 | How hard does the run try before it calls a state refused? | "Nearest start, then retry" | Q14, as built |
| 21 | How strict is the check on the currents along the pore? | "0.1% of the largest cause" | Q16, as built: 10⁻³ of the largest term's current |
| 22 | Should a second click bring both factors back? | "yes, a second click should bring both factors back" | Q17, as built |
| 23 | May a study use a voltage such as 12.5 mV? | "2.B is the better option.", *against the recommendation*, to refuse it | A page writes each voltage with every digit that it has |
| 24 | Shall a study with switches have up to six points of its axes, or two? | "Six" | The static figure stacks its panels, two to a row |

```
Jᵢ = −[ Dᵢ⁰ Dᵢᶜ Dᵢʷ ∇cᵢ  +  zᵢ μᵢ⁰ μᵢᶜ μᵢʷ cᵢ ∇φ  +  Dᵢ⁰ Dᵢᶜ Dᵢʷ βᵢ cᵢ  −  u cᵢ ]
            salt wall              salt wall             salt wall
        └── Diffusion ──┘     └── Migration ──┘      └─ Steric flux ─┘   Advection
```

The permittivity's factor stands in the line under Poisson's equation, because it applies in the electrolyte alone. The
author also asked for the potential and the velocity on the maps, which is taken as ruled: every page's maps carry both
ions, the potential and both components of the velocity, so that its direction shows (D14).

## Decided under the author's delegation

The author's words, given in the main session while this plan was being checked (RUL-0.1127-15): "Run fully autonomously
from now on. You may merge the plan and start the implementation on your own. Make decisisions based on your best
judgement for the project, but record them. I will perform the final merge of the actual WP." On 28 December, while part
3 was built: "You may start the actions run for the data when ready." (RUL-0.1127-16)

Each row was the author's to decide. Each is **decided by the plan under the author's delegation of 27 December 2026**,
and is no ruling, except where its number is followed by one. The first option is the one chosen.

On 28 December 2026 the author also wrote: "Run all close calls past me know." (sic; RUL-0.1127-17). A close call is one
whose measured options lie near each other, or near the limit of the rule that decides between them. From then on such a
call goes to the author, and a clear one stays delegated. Q11, Q12, Q14 and Q16 were close, and the author has ruled
them, and Q17, which changes what Q11's ruling had left to this plan.

| | Question | Options | Why, and what would change it |
|---|---|---|---|
| Q1 | Is the drafted *Scope* the package's? | **As drafted**; without the currents beyond the membrane; without the second page | Rulings 4 and 10 already fix its two largest parts, and the rest is what they need. It would change if the trial (item 5) showed that no page can be trusted on a coarse mesh |
| Q2 | Where is the pinned set computed? | **As a second job of `.github/workflows/trial-fixture.yml`, chosen by an input**; in a workflow of its own; on the session's machine | The file is on `main`, starts by hand alone and has its actions locked, so the job runs from the package's branch and nothing merges early. A file of its own needs `gh actions-lock` from the author and part 3 on `main` first; its clearer name would be worth those two touches if a third kind of data came. The session's machine is ruled out by RUL-0.1127-11 |
| Q3 | What do the pages hold until that job has run? | **The trial's states, in an index marked `trial`, which no ready pull request can carry**; nothing, and part 5 waits | The pages, their figures and their checks are then built and reviewed before the computation, and VER-132 (i) keeps a trial out of `main`. It would change if the trial's states could not show a page's layout |
| Q4 | May a section's current be read in the lumen beyond the membrane, when RUL-8.24-2 offers it between the membrane's faces alone? | **Yes, inside the library for the exporter alone**: `post/sections.py` can do it, and no public function, command or screen offers it; everywhere, the workbench included; no | RUL-8.24-2 kept to the faces because only there was the number exact. An indicator that steps in the lumen alone is exact too, so the reason is met. What the ruling offers a user does not change: `RunResult`, `RunData` and `Project.results.section_currents` still refuse a section at or beyond a face. Offering it there is the author's (*Out of scope*). ClyA's lumen is 14.2 nm long and the membrane spans 2.8 nm of it. It would change if VER-130 (c) failed |
| Q5 | Which voltages and salts does the second page hold? | **13 voltages, −150 to +150 mV in steps of 25, at 0.05, 0.15, 0.5 and 1 M**; fewer voltages; up to 3 M | They are the draft's 52 states, inside the range of the corrections' fits. One mesh serves every salt: the base sets the wall's element itself (Q15), so it does not follow the salt, and the 0.1 nm it comes to is a third of the double layer's thickness at 1 M, 0.303 nm. On the default mesh the element is the smaller of 0.05 nm and λ_D/5, and 0.05 nm is the smaller up to about 1.4 M. 3 M needs 0.035 nm there, so a mesh of its own. A salt whose full model is refused at ±150 mV in item 5 is replaced by the next one inward |
| Q6 | What follows if the default mesh reverses the order of two switches (*Open questions*)? | **The pinned set moves to `size_scale` 2, checked once more by the same rule; if the order still reverses, the page ranks no switch and shows shares without comparing them**; stop until the author has decided | Ruling 1's intent is a number that does not mislead. Either way the report to the author opens with it |
| Q7 | Who judges the hues and the screens? | **The session, by the contrast and separation checks of `/np-gui` and the `gui-reviewer`, with one digest published for the author**; wait for the author's marks | A mark that the author makes before the final merge is taken in; none is waited for. It would change at the author's first word on a screen |
| Q8 | What does Read the Docs do when it cannot fetch the maps? | **It fails, and the last good site stays up**; it publishes pages that say the maps are missing | A reader of the published site then never meets a page without its maps. A build on a developer's machine still says that they are missing |
| Q9 | What does the second page's label say of the default mesh? | **How far it moves the full model at 0.15 M and ±150 mV, and the label names those two points**; the same at each of the four salts; nothing | Ruling 1 asks for the label on every page, and an index stands alone. Two solves on a mesh that is made anyway give it. The default mesh is the same at all four salts (Q10), but the double layer is thinnest at 1 M. It would change if the default mesh moved the current much more there, which item 5 solves at ±150 mV |
| Q10 | Does the second page have a base and a mesh of its own? | **No, both studies share `clya.case.yaml` and its mesh**; a second base that sets `numerics.mesh.wall_for_concentration_M` to 1 M | Found in item 5: that key gives the same mesh, file for file, because 0.05 nm bounds the wall's element at both salts (Q5). A second base would then be a second name for one case. Since Q15 the base sets the element itself, and the program refuses that key beside it, so the check's mesh alone is still sized by the salt. It would change with a salt above 1.4 M |
| Q11 (RUL-0.1127-18) | What does the page do about a switch that is refused alone, as the mobility's wall factor is? | **The mobility's wall factor takes the diffusivity's with it, and the page says why**; one switch for both; an independent switch whose refusal the page explains | Found in item 5 for two clicks, the mobility's salt factor and its wall factor. The author wants every click to show a result, and asked whether a lower voltage would help. It does not: both were refused at ±100, ±125 and ±150 mV (*Measured after the author's answers*). A finer wall cures the salt factor (Q15) and not the wall factor, which is refused on every wall tried. Turning both wall factors off solves, and so does turning off the diffusivity's alone. The mesh check still covers each switch turned off alone |
| Q12 (RUL-0.1127-19) | Which method solves a state without the flow? | **The same as every other state**; log variables, with a note beside the current | Found in item 5: with log variables 45 of those 64 states solved and without them 44, and they moved the current by up to 0.27%, so part of what a click on the flow showed would have been the method's. The state that they gained, the mobility's salt factor off beside the flow, solves without them on the wall of Q15 |
| Q13 | Does the page write a term that its base case has off and no switch of the study brings in, such as the dielectric force? | **No: it writes the terms in force in the base and those that a switch can bring in**; every term that the model could have | Found in item 9. The page would otherwise show the dielectric terms and the density's part of the continuity as crossed out for good, though no state on it ever has them. With every switch offered, the function writes them all, which VER-131 (a) holds. It would change if a study should also teach what a model leaves out |
| Q14 (RUL-0.1127-20) | From where is a state solved, when its refusal can depend on the start? | **From the nearest solved state, the first of each group being reached along the study's first axis from the point where the axis starts; a refused state is solved again from up to two other states beside it, one switch or one point of an axis away, and once more only where the refused value differs**; each state once, from its neighbour in the sweep; every state from a cold start | Found in item 13, by a rehearsal of the jobs' commands. From a cold start the full model at +150 mV is refused on both meshes, and from −150 mV both solve it, so a job of one voltage would have given a page without its full model. A rehearsal of 32 states refused 13. From one or two other starts 11 of them are refused again, one solves, and one has no solved state beside it. **Corrected in part 3's review:** the 11 were said to be refused "at the same value, so it is the solution on that mesh that fails". That does not follow. A solve that fails from a neighbour's state begins again from scratch, and the recorded value was the solve from scratch's each time, equal to the last bit. The values from the neighbours themselves were not kept; the two that a log holds differ from the solve from scratch's and lie at another place. Each start's value is kept now, and the rehearsal was measured again (*Measured after the author's answers*): 21 of the 32 solve, each at its first try, and the eight retries at −150 mV and five at +150 mV rescued none. The index names each state's start, and the confirmation takes the same one. In the first rehearsal the retries added 57% to the solver time, and in the second 82% and 29%. A third of the states were refused in each, so they add less in the run (*The job's time*). It would change if they took a job past its limit |
| Q15 | On which mesh are the pages computed? | **`size_scale` 4 with `wall_h_nm: 0.025`, 7,988 triangles, whose elements at the wall are 0.1 nm**; `size_scale` 4 as it was, 6,059 triangles and 0.2 nm; `size_scale` 2, 14,011 triangles; a finer wall still | The author accepts a coarse mesh and wants every click to show (Q11). A wall half as long solves the mobility's salt factor off alone at both voltages, for 10% more solver time over 40 sampled states, of which 29 solve in place of 26. `size_scale` 2 solves it too at two to four times the time. It was not close. Halving the wall again moves no current by more than 0.05% and takes 1.6 times as long. The mesh check sets `wall_h_nm` to `auto` beside `size_scale` 1.0, because the base's own value would give a wall that is not the default's |
| Q16 (RUL-0.1127-21) | Against what is a section's current in the lumen held to the run's? | **10⁻³ of the largest term's current, and each profile states its departure**; 10⁻³ of the largest species current, as the two routes are; 10⁻⁴ of the largest term's | The second was the first choice and failed in item 13, and the first replaced it, so the author was asked. On the wall of Q15 the departure is four to eight times smaller and still fails the second option in 12 of the second page's 52 states (*Measured after the author's answers*): at 0 mV, where the current itself is round-off, it cannot hold, and those 12 include 0.15 M at +25 mV, 1.1 × 10⁻³. Such a state would stop its salt's export. Against the largest term the departure is at most 4.7 × 10⁻⁵, so the third option would hold too, by a factor of two |

| Q17 (RUL-0.1127-22) | What does a second press on the mobility's wall factor do? | **It gives back what the first press took, so two presses lead back to the start; a switch that the reader set by hand in between stays as they set it**; it turns on that factor alone and the diffusivity's stays off, as this plan first had it; the same, with a sentence that says so | Judged on the rendered page in item 17. A reader who presses one name twice expects the page they began with. As first planned they got the diffusivity's factor struck out in two places and a current 8.3% off the full model's, while the box with the reason had gone. The page now remembers what a press took. The address does not hold that, so after a reload, or from a shared link, a press on the mobility's name turns on that one alone. |

## Scope

**Delivers.** (1) Migration as a term of its own with a switch, on by default. (2) The current each flux term carries,
as conservative integrals inside `nanopnp`, at any height of the pore. (3) The model's equations from the registry with
every switchable part marked. (4) A study file that declares an explainer, compiled into ordinary sweeps. (5) An
exporter to a versioned index and compressed maps. (6) A workflow job that computes them when started by hand, a fetch
at the site's build, and a short check at each phase's close. (7) Viewer parts in the house style. (8) Two pages, *The
equations at work* and *Voltage and salt*, and a page that says how to add one.

**Leaves out.** The later views (ruling 7); publishing a user's own sweep as a page; clicking parts in the workbench's
*Equations* screen, which gains the new switch in its own form.

**Completion criteria.** Each is checked by the row of *Verification* named.

1. With migration on, no stored number moves for an existing case, and no stage's key, so a state that an earlier
   version solved still opens. A case's own hash moves only with the schema's identifier. Migration off is a deviation
   in the manifest (VER-133, VER-62, VER-80).
2. The terms' currents and the stabilisation's add up to the run's current at every section, in the membrane and beyond
   it (VER-130).
3. Every control the registry offers has its mark in the equations, and no mark lacks a control (VER-131).
4. A term registered by a test package appears in the equations, the index and the drawn page with no change to the
   exporter or the viewer (VER-131, VER-132).
5. The second page is added with a study file, a Markdown page and its data alone; the diff shows no viewer or exporter
   code (review).
6. Every state without a solution shows why, and never the previous state's maps (VER-132).
7. The site builds strictly with and without the maps, and each page reads without JavaScript (VER-45; review).
8. No push, tag or schedule starts a computation of the data, and each page names the version that computed it
   (VER-132).

**Why neither a chore nor a phase's work.** It has decisions for the author and more than one session of work, and no
phase plan or completion criterion names it. The documentation track of §8.1 is continuous and assigns each phase's
increment to that phase.

**Overlaps.** None that orders a merge. Phase 8's close and the documentation overhaul (pull requests 1104, 1105 and
1107 to 1110) are on `main`, the base of this plan. The one other open pull request, 1097, adds session notes and a
knowledge note and touches no file named here. No stream is open.

**Amendments.** This plan's pull request defines VER-130 to VER-133 and their rows in the traceability matrix. Each
clause below changes with the item that builds what it says.

| Clause | Amendment | Item |
|---|---|---|
| PHY-04, PHY-22 | A row, `physics.migration`, on by default. A NOTE: off is for teaching and compares with no published result; `pb`, `pb-linear` and `poisson` admit it on alone | 1 |
| NUM-14 | A NOTE: where no term in force states a drift, the wind is zero | 1 |
| NUM-26, NUM-27 | With migration off, equal reservoirs and no other term in force that drives an ion or the water, both routes are round-off at every bias: the check is not applied, and no ratio or slope of the currents is reported, as at zero bias. Where another term does drive them, such as PHY-23's pair or a registered drift, the check is applied, relative to the largest species current, and a ratio needs a total that is resolved | 2 |
| §5.3.1 | The key, left out of a case's hash while on; the identifiers `nanopnp/case/v0.10` and `nanopnp/physics-model/v0.10`; an earlier document's `physics.terms` that names Nernst–Planck reads as naming Migration too. IF-03, §5.2, §5.3.2, the NOTE on PHY-21 in §4 and IF-03's row in Appendix A follow the identifier | 3 |
| VER-47 | Every case declares `nanopnp/case/v0.10`; one declaring `v0.6` or `v0.8` reads as its upgrade, and any other identifier is refused. Its title and Appendix A's IF-03 row follow | 3 |
| NUM-24 | A NOTE defines a term's current. The NOTE on a section's band gains the section in the lumen beyond the membrane, with `ψ` stepped in the lumen alone, for the explainers' exporter; no public function and no screen offers it (Q4) | 7, 8 |
| §5.3.4 | A failed member's row records its gate, quantity, value and place, where a gate refused it | 12 |
| VER-46 | A computed number may stand inside an explainer whose index names its version, mesh, deviations and mesh check (ruling 1) | 12 |
| §7.1, §7.6 | `web/tests/explainers/` among the component tests, over a study's recorded index; the push gate runs them where `docs/javascripts/explainers/` changes | 16 |
| §2.6, NOTE; CON-09 | The site's scripts take only what CON-09 allows the workbench's front end | 13 |
| §8.4.1 | One public release, `explainer-data`, holds the maps under a tag that is no version, written by a job that starts by hand alone, and a phase's close confirms the set (rulings 5, 11 and 14) | 14 |
| §8.1, documentation increments | An equation may be typeset where it is read from the registry with its clause's link (ruling 2). `.claude/rules/user-docs.md` follows it and VER-46, and gains `docs/explore/**` | 20 |

## Execution brief

It discharges VER-130 to VER-133, in part FR-23 to FR-25, FR-40, QR-04, QR-12, QR-13 and QR-15, and amends the clauses
above. It is constrained by NUM-23, NUM-24, NUM-26, PHY-22's switches, QR-13, CON-09, RUL-8.18-1, RUL-8.24-2 and
RUL-0.1015-1.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One declaration | Each explainer is one file, `docs/explainers/<name>.yaml`. It names a base case, the switches, those that take another with them (Q11), the axes, the claims (D13), the fields and the page's parts. The library compiles it to `nanopnp/sweep/v0.5` documents. No Python or JavaScript names a term, correction, species or model | The request for "durable, extensible systems"; decided by the plan |
| D2. Equations from the registry | A new function writes the full equations once, with every switchable part and factor marked and named, and says of each other part why it is fixed. The page typesets that text once; a switch changes a mark's state and never the text, so a part that is off stays visible and can be switched on again | Ruled by the author (RUL-0.1127-2, RUL-0.1127-3) |
| D3. Currents by term, in the library | Each term's share is the NUM-24 indicator form of that term's own registered contribution, at a section between the membrane's faces or, for the exporter, in the lumen beyond them (Q4). The page never integrates a flux over a cross-section, and no formula of the model is written a second time | NUM-23, NUM-24, QR-13; decided by the plan |
| D4. States without a solution are results | A state is `solved`, `refused` by a check, `not converged` or `not computed`. A switch combination that changes nothing points at the state it equals. The viewer draws each, and never calls a solve that did not converge a check's refusal. Any other failure, such as a full disk, stops the export | QR-12; decided by the plan |
| D5. Index in the repository, maps in a release | `docs/explainers/<name>.json` is committed. The maps travel as one archive for each job, named by its SHA-256, in the release `explainer-data`, and are fetched and checked after `generate.py` and before the site is built. A refresh adds files and removes none, so an earlier version of the site still builds | The split is ruled by the author (RUL-0.1127-5). The archives, because a release holds at most 1,000 files, are decided by the plan |
| D6. Viewer parts with no build step | Plain ES modules in `docs/javascripts/explainers/`, type-checked and tested with `web/`'s tools, using the KaTeX already kept in `web/vendor/`. Every page of the site loads the host alone; the rest loads where a figure asks for it. No other run-time dependency, and nothing fetched from another host | Read the Docs needs no Node; CON-09. Plotly alone is 4.7 MB. Decided by the plan |
| D7. Numbers under a label | The viewer writes the label from the index and refuses an index without its fields. Page prose holds no computed number | Ruled by the author (RUL-0.1127-1) |
| D8. Code placement | The study and its compiler in `src/nanopnp/validation/explainers.py`, the index with its maps and checks in `explainer_index.py`, and the preparation, the solves and the export in `explainer_export.py`, beside `ledger.py` and `okf.py`, which the site's build already uses; a thin script in `docs/scripts/`. Not public | Gives strict types and Tier 1 tests, and needs no new import edge; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 6: the split and the trial), part 2 (7 to 10: currents and equations), part 3 (11 to 15: declaration, data, the job), part 4 (16 to 19: the viewer), part 5 (20 to 24: the pages), bottom to top. No part merges early: the job runs from the package's branch (Q2), and the author merges once, at the end | Ruled by the author (RUL-0.1127-4, RUL-0.1127-10; RUL-p986-1) |
| D10. Lanes | Serial. Estimated 1,495 minutes serial. The best split, items 7 and 8 beside item 9, saves 75, and no other inside one part saves more | *Does it pay* fails: a split must save a quarter of the serial time, 374 minutes, and a stack's lanes stay inside one part. Ruled by the author (RUL-p722-1) and decided by the plan |
| D11. The split | *Nernst–Planck* keeps the ion equation and its diffusion; its drift becomes a term, *Migration*, that joins it. The switch record `physics.migration` is true by default. False is a deviation in the manifest, and the NUM-18 ladder refuses it. The electrostatic models admit true alone, so that their cases still read | Ruled by the author (RUL-0.1127-8, RUL-0.1127-10). Keeping the name and the essential part keeps a plugin's `joins="Nernst–Planck"` and `equations_of` as they are; the electrostatic models' value is decided by the plan |
| D12. Diffusion is fixed | The page shows it as a part that is no button, with the registry's reason for an essential term under its name. The reason reads "It is the main part of its equation, which cannot be solved without it." The program gets no switch for it | Ruled by the author (RUL-0.1127-9, RUL-0.1127-13) |
| D13. Claims | A study may state that a group of states depends on fewer switches than it has, and why. The run solves a fixed sample of each claim, and a sample that contradicts it stops the export | Two solves then stand for 1,024 combinations, without trusting the reasoning; decided by the plan |
| D14. Five fields, side by side | Every map file holds both ions, `φ` (inside the protein and the membrane too), `u_r` and `u_z`. The page draws ions, potential and water in one row. The colour scales are fixed for a page, so a switch's effect shows | The fields are the author's request of 27 December; ruled by the author (RUL-0.1127-12), the encoding decided by the plan |
| D15. One pinned set | The pages show one primary set of data, and its index names the version that computed it. Every phase's close solves about 30 of its states again. Only a person starts a computation: at a phase's final release if its close finds a refresh worth it, or whenever the author wants one. No push, tag or schedule does, and age alone never fails a build. The main session starts the first one, by the author's leave | Ruled by the author (RUL-0.1127-11, RUL-0.1127-14, RUL-0.1127-16) |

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
triangles against 44,989 at the default sizes), read from their datasets for the draft. The two meshes are those of
`docs/scripts/_figures/data/clya-2wcd.npz`, triangle for triangle. The datasets of the solves are not in the repository,
so the check could not repeat their numbers; the trial (item 5) measures again what a choice rests on. They justify
choices and are not for a page.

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

### Measured in the trial

Item 5, on 28 December 2026: 106 states of ClyA (2WCD, pH 7.5) in ten sweeps, two of them shared, so 104 solves, under
`epnp-ns` with the parameters `willems2020_nacl`, unstabilised, `continuation: none`, one thread a solve and at most
four solves at once on four cores, 3,301 s of solver time in all. The states are at 0.15 M and −150 mV unless said. The
meshes have 6,059 triangles at `size_scale` 4, 14,011 at 2 and 44,989 at the default. The rules added after the trial
took further solves: 16 states on `size_scale` 2, the 64 without the flow, each with log variables and without, and one
without migration. Those sweeps and their store are in `wp0.1127/followup/` beside the trial's folder.

| Sweep, `size_scale` 4 unless said | States | Solved | Time of a state |
|---|---|---|---|
| Migration off, ±150 mV, with the flow and without | 16 | 16 | 25 to 63 s from a cold start, 1 to 25 s from a neighbour |
| Advection on, and off | 16, 16 | 13, 13 | 5.5 to 8.0 s warm, 21 to 53 s cold, 22 to 35 s refused |
| Diffusivity's wall factor on, mobility's off, without log variables and with them | 16, 16 | 0, 0 | 5.7 to 9.9 s; 7.0 to 49 s |
| Log variables on | 8 | 6 | 7.7 to 36 s |
| Full model at 0.05, 0.15, 0.5 and 1 M, ±150 mV | 8 | 8 | 8 to 28 s |
| Default mesh, five states at −150 mV | 5 | 5 | 415 s cold, 74 to 87 s warm |
| Default mesh, full model at 0.15 and 1 M, ±150 mV | 4 | 4 | 337 to 529 s |
| `size_scale` 2, the mobility's salt and wall factors, the diffusivity's wall factor and the steric flux, each on and off | 16 | 10 | 80 to 103 s cold, 20 to 26 s warm, 18 to 78 s refused |

| Turned off, −150 mV | `size_scale` 4 | `size_scale` 2 | Default mesh |
|---|---|---|---|
| Nothing: the full model | −274.10 pA | −274.27 pA | −274.36 pA |
| Mobility, salt | refused; +38.80% with log variables, against the full model with them | +38.76% | +38.78% |
| Diffusivity, wall | +8.51% | +8.30% | +8.28% |
| Steric flux | +7.02% | +7.00% | +6.99% |
| Mobility, wall | refused | refused | not solved |
| Every correction | +67.77% | not solved | +67.95% |

| Full model | 0.05 M | 0.15 M | 0.5 M | 1 M |
|---|---|---|---|---|
| −150 mV, `size_scale` 4 | −116.06 pA | −274.10 pA | −718.32 pA | −1,262.66 pA |
| +150 mV, `size_scale` 4 | 19.27 pA | 101.08 pA | 529.49 pA | 1,128.76 pA |
| The default mesh moves it by, at −150 and +150 mV | — | 0.09%, 0.02% | — | 0.11%, 0.04% |

The two current routes agree to 6.2 × 10⁻⁴ or better on `size_scale` 4 wherever a state solved, and to 3.3 × 10⁻⁷ on the
default mesh.

### Measured after the author's answers

28 December 2026, on this machine with four solves at once, under the trial's settings.

**A lower voltage does not help (Q11).** The full model, and each of the nine switches other than migration and the flow
off alone, at ±100, ±125 and ±150 mV on the trial's mesh, before the coupling: 8 of the 10 solve at every voltage, and
the mobility's salt and wall factors are refused at all six.

**The wall's element alone (Q15).** `wall_h_nm` is multiplied by `size_scale`, 4 here:

| `wall_h_nm` | Full model, −150 and +150 mV | Mobility's salt factor off | Cold solve, full model |
|---|---|---|---|
| `auto` (0.05) | −274.10, 101.08 pA | refused, refused | — |
| 0.025 | −274.27, 101.13 pA | −380.58, 108.97 pA | 49, 35 s |
| 0.0125 | −274.36, 101.11 pA | −380.75, 108.93 pA | 78, 59 s |
| 0.00625 | −274.38, 101.11 pA | −380.78, 108.93 pA | 140, 109 s |
| The default mesh | −274.36 pA | −380.74 pA | 415 s |

The mobility's wall factor off alone is refused by the positivity gate on the three walls set by hand, at both voltages
and at the same places (r = 4.92 and z = 8.06 nm; r = 2.107 and z = 0.39 nm). So the element's size does not explain that
refusal, and the page's reason says only what is measured or in §4.3: both ions' wall factors are one function of the
distance, 0.06 at the wall, so the drift is left about 17 times too strong for the diffusion there. Logarithmic variables
solve it once in four trials, at −150 mV on 0.0125.

**The starts, measured again (Q14),** at `13cdbce` on the mesh of Q15, 7,988 triangles, unstabilised: the 16 settings of
both wall factors, the mobility's salt factor and the steric flux at ±150 mV, the wall factors not coupled, so that the
sample holds the states that fail. Four workers, one thread a solve.

| | −150 mV | +150 mV |
|---|---|---|
| Solved, of 16 | 10 | 11 |
| Refused with the mobility's wall factor off and the diffusivity's on | 4 | 4 |
| Refused otherwise, all without the steric flux and the mobility's salt factor | 2 | 1 |
| Rescued by a further start; tries | 0; 8 | 0; 5 |
| Wall time; solver time | 240 s; 486 s | 226 s; 458 s |

- **Every state that solves does so at its first try,** so what the earlier rehearsal's retry rescued needs none now. Of
  the eleven refused, eight are the pair that the page no longer reaches (RUL-0.1127-18).
- **Each start fails with a value of its own.** Without the steric flux and the mobility's salt factor, −150 mV stops at a
  packing fraction of 1.0482, 1.0584 and 1.0608 from three neighbours and at 1.0431 from scratch, each time at r = 2.107
  and z = 0.393 nm; the same with both wall factors off too gives 1.1165, 1.1110, 1.1132 and 1.0907 there. So near one
  value and at one place, the solution itself probably passes the limit. Where positivity fails, a neighbour's start
  always stops at another value and place than the solve from scratch, and often at another ion, as Na⁺ = −0.27 at r = 2.49 nm against
  Cl⁻ = −2.34 at r = 4.92 nm: those fail along their paths.
- One refused state had no solved state beside it, and one at +150 mV has a solution whose two current routes differ by
  0.32%, which no further start changes.

**A sample of the whole space.** 40 of the 512 states with the flow, at −150 mV: 26 solve on the old wall in 606 s of
solver time, and 29 on 0.025 in 665 s. The nine that the coupling removes are refused on both. Of the other 31, 26 and 29
solve. The two still refused have both the steric flux and the mobility's salt factor off, and fail the packing gate at
1.04.

**On the pinned mesh of Q15,** 7,988 triangles, by the code that the jobs run:

- **Every single click solves** at −150 and +150 mV, and so do the full model and the one without corrections: 28 states
  with the mobility's salt factor off beside the flow, in five minutes. The page's changes run from −380.6 pA (the
  mobility's salt factor) to −271.5 pA (the diffusivity's) about −274.3 pA.
- **Without the flow** 46 of the 48 states at −150 mV solve without logarithmic variables, in 240 s of solver time; the
  two refused have the steric flux and the mobility's salt factor off. The flow and advection give the same current,
  −271.81 pA, because the flow reaches the ions by advection alone; the maps of the water differ.
- **At 0.05 M the start decides.** From 0 mV and no neighbour 8 of the 13 voltages were refused, 0 mV and every positive
  one among them, and a study without switches had no other start to try. From 0.15 M all 13 solve. So an axis can name
  the value that it `start`s at, 0.15 M here, and a retry also takes the like of a state at the next point of an axis.
  Each job of the second page then solves all its 13 states.
- **The lumen's profile (Q16),** 52 states: the departure is 0.013 to 0.086 pA, at z = 1.92 nm. Relative to the largest
  term it is at most 4.7 × 10⁻⁵. Relative to the largest species current it is at most 2.6 × 10⁻⁴ at ±150 mV and 0.15 M or
  more, and 9.0 × 10⁻⁴ at 0.05 M; but 1.1 × 10⁻³ at 0.15 M and +25 mV, up to 3.3 × 10⁻³ at 0.05 M in seven of the voltages
  from −50 to +125 mV, and of the order of one at 0 mV.

### Measured in the computation

Run 52245171592 on `cca9f39`, 28 December 2026: the pinned mesh of 7,988 triangles, `epnp-ns` with `willems2020_nacl`,
unstabilised, `continuation: none`. The default mesh has 44,989 triangles.

| | −150 mV | +150 mV |
|---|---|---|
| *The equations at work*: distinct states, solved, refused, not converged | 434, 416, 18, 0 | 434, 416, 18, 0 |
| Full model; *Classical* | −274.267; −460.611 pA | 101.135; 119.523 pA |
| Combinations that a reader can reach, and those without a result | 1,536, 32 | 1,536, 32 |

| Turned off alone | −150 mV | Change; on the default mesh | +150 mV | Change; on the default mesh |
|---|---|---|---|---|
| Migration | 0 | −100%; −100% | 0 | −100%; −100% |
| Diffusivity, salt | −271.472 pA | −1.02%; −1.02% | 103.941 pA | +2.77%; +2.78% |
| Diffusivity, wall | −297.033 pA | +8.30%; +8.28% | 97.410 pA | −3.68%; −3.67% |
| Mobility, salt | −380.579 pA | +38.76%; +38.78% | 108.969 pA | +7.75%; +7.74% |
| Mobility, wall, with the diffusivity's | −306.537 pA | +11.77%; +11.76% | 106.165 pA | +4.97%; +4.96% |
| Permittivity, salt | −273.263 pA | −0.37%; −0.37% | 100.818 pA | −0.31%; −0.31% |
| Viscosity, salt | −274.350 pA | +0.03%; +0.03% | 101.133 pA | under 0.01%, both |
| Viscosity, wall | −275.625 pA | +0.50%; +0.50% | 101.044 pA | −0.09%; −0.09% |
| Steric flux | −293.454 pA | +7.00%; +6.99% | 103.756 pA | +2.59%; +2.59% |
| Momentum, and advection alike | −271.814 pA | −0.89%; −0.90% | 101.425 pA | +0.29%; +0.29% |

- **Every single click solves** at both voltages, and so do all 52 states of *Voltage and salt*. At each salt the current
  rises with every step of the voltage. At 0 mV it is 0.007 to 0.094 pA, where the page shows 0.0.
- **The mesh check (Q6).** The default mesh solves all 26 states of the first page and both of the second. It moves a
  state's own current by at most 0.054% (*Classical* at +150 mV) and a single click's by 0.045%, and keeps the order of
  the switches at both voltages. So Q6 is not called on.
- **What is refused.** Each refused state lacks the steric flux and the mobility's salt factor, but most states without
  both solve: 90 of 108 at each voltage. At −150 mV the 18 are those that keep the salt factors of the diffusivity and
  the permittivity, and have the two wall factors both on or both off. They fail the packing gate at one place, r = 2.107
  and z = 0.393 nm, at 1.043 to 1.091. At +150 mV the 18 have both wall factors off and keep the diffusivity's salt
  factor. Their two current routes differ by 0.12% without the permittivity's salt factor and by 0.32% with it, against
  the limit of 0.1%. That gate names no place.
- **The claim** holds in all 16 samples, to 3.5 × 10⁻¹⁵.
- **The two pages agree** on the full model at 0.15 M and ±150 mV in all six digits that an index keeps, for the
  current and each of its terms.
- **Another machine moves nothing.** The trial's 80 states that this run repeats, solved in the session's container, have
  the same six digits. `uv run just explainer-confirm`, whose notice stood because the exporter and the marked equations had
  changed since `cca9f39`, solved 30 states again there: the same digits, nothing worth a refresh, in under 8 minutes
  (1,113 s of solver time with the 36 states on the way).
- **Time on the hosted runner:** 33 and 26 minutes to solve a voltage and 10 to export it, 65 for the first page's mesh
  check, 13 for the second's, and 3 to 4 for each salt. The jobs come to 2.9 hours together.
- **Size:** 6.5 MB of maps in six archives, 6.9 MB of pinned files, and 0.84 MB for the two indexes.

### Eleven switches

Ten switches and migration's give 2,048 combinations for one voltage. Most of them repeat another: a factor changes
nothing where no part that is on reads its property. The distinct states, counted by enumeration and counted again for
this plan, with times at the measured rates:

| Group, one voltage | Combinations | Distinct states | Solver time |
|---|---|---|---|
| Migration on: ten switches | 1,024 | 576 (512 with the flow, 64 without) | 3.3 h |
| Migration off | 1,024 | 2 | under a minute |

Since the mobility's wall factor takes the diffusivity's with it (Q11), a quarter of the first row is never made: 432
states are left, 384 with the flow and 48 without. With the two without migration and the claim's eight samples a
voltage has 442.

**Migration off.** With equal reservoirs the solution is exact: each ion stays at its bulk concentration, so the liquid
holds no net charge, no force acts on the water, and the current is zero whatever else is on. Only the permittivity's
salt factor still changes the potential. Solved for this plan on a charged cylinder pore (`epnp-ns` with its drift taken
out, 0.15 M, −0.05 C/m², 150 mV), with the flow and without: every concentration is its bulk's to 3 × 10⁻¹⁵ in L², the
velocity is zero in every coefficient, and the two current routes give 1 × 10⁻²⁸ A and 1 × 10⁻²⁵ A. They differ by 0.999
relative, so today's extraction refuses the run.

**Why diffusion is fixed.** On a wall no ion passes and the water is at rest, so without diffusion the remaining fluxes
must cancel there: `D_i β_i·n = −z_i μ_i ∂_nφ` for each ion present. `β_i·n` is the same for Na⁺ and Cl⁻, whose
diameters are equal, and `z_i` is opposite, so `∂_nφ` would have to vanish, which it does not beside fixed charge or at
a step of permittivity. A smooth positive steady state is therefore not expected. This is reasoned from §4 and not
solved. A switch would also have added 360 states for each voltage, about 4 hours if each were refused at 40 s.

**The cost of a full computation.** Both voltages solve 868 states and 16 samples, the second page 52 states, and the
mesh checks 28 on the default mesh, 26 for the first page (Q11) and two for the second. *The job's time* below estimates
each. The maps come to about 7 MB for the first page at 0.15 nm and under 1 MB for the second. The check at a close solves about 30 states, some seven minutes of solver time; as built, 66,
because it also solves the states that those started from (Q14).

### Grounding

Checked at `7c4298e`. Lines marked ◆ correct or add to the draft.

- **D1:** `api/sweep.py` `plan_sweep` and `run_plan` plan, warm-start, resume and collect. ◆ `sweep/plan.py`
  `_resolve_every_point`, which `build_plan` calls and `outline_plan` does not, refuses the whole plan when one member
  is invalid, so a state with an unmet need is never planned. ◆ A sweep is a product of axes, and `_depth` runs a list
  of points on one axis one after another, so a group of states is written as a product of two-valued axes, whose waves
  four workers share. `WARM_START_BARRIERS` holds `physics.model` and `physics.flow` and neither `physics.terms` nor
  `numerics.log_variables`; a start across the latter is refused by `solve/state.py` `SPACE_KEYS` and falls back to a
  cold one. `physics/registry.py` `controls(model)` returns each term's `by` (`switch`, `correction`, `list`, `fixed`),
  `path`, `why` and `needs`. For `epnp-ns` it gives Advection and Body force `list`, and Poisson, Nernst–Planck,
  Momentum and Velocity continuity `fixed`. `pipeline/checks.py` `_check_strategy` takes a composed model with
  `numerics.continuation: none` alone, and `_check_ladder_can_honour` refuses the ladder beside any switch off its
  default.
- **D2:** `physics/terms.py` `written` leaves out a term not in force, `marked_part` marks only a part that joins a
  host, and `CORRECTED` holds each property's text and its `X⁰` form, so neither a term that is off nor a factor has a
  mark today. `Term.clause` names the clause; the rendered specification has anchors for sections, not clauses. §4.5
  writes `Dᵢᶜ`, `Dᵢʷ`, and §4.4 `ε_w = ε_r,f⁰ · ε_r,f^c(⟨c⟩)`. In KaTeX 0.19.1 `\htmlData` needs `trust` for that
  command, as `web/src/frame/Math.tsx` sets it, and marks the HTML tree, which is hidden from assistive technology, not
  the MathML.
- **D3:** `post/qoi.py` `_indicator_integrals` closes the kernel's `flux` slot with `ψ`, all terms together, and
  `stabilisation_currents` gives the stabilisation apart. `physics/kernel.py` `_parts` already gives each term's
  contributions and drift separately, and `integrand` takes any list of terms. `post/sections.py` `section_currents`
  gives conserved section currents, and only between the membrane's faces, 2.8 nm of a pore 14.2 nm long, by
  RUL-8.24-2 (Q4). `pipeline/run.py` `RunResult.section_currents` restores the solved state from the store and keeps
  results by solution and heights, ◆ so its key must gain `by_term`; `api/results.py` `RunData` and
  `api/project/results.py` pass it on. ◆ `validation` may already import `pipeline`, `post` and `solve`
  (`modularity-layering.yaml`), so the exporter restores a state with `post/export.py` `restored` and calls
  `post/sections.py` itself.
  - Found in item 8, on two states of ClyA from item 5's store: `lumen_currents` admits all 100 heights tried between
    the wall's ends, −1.79 and 12.37 nm. By term they take 1.3 s in all on `size_scale` 4 and 10 s on the default mesh,
    and without 28 s on the first, where each height is integrated again, so the exporter asks for them by term. A
    section's current departs from the run's by at most 4.3 × 10⁻⁴ of the largest species current on `size_scale` 4 (1.1
    × 10⁻⁴ between the membrane's faces) and 1.1 × 10⁻⁵ on the default mesh, below the two routes' tolerance.
    This is the wall corrections' quadrature, as in the routes' own difference: on VER-130 (c)'s pore, without
    corrections, it is 9 × 10⁻⁷ at `size_scale` 10 and 2 × 10⁻⁸ at 5.
  - Found in item 13, over 13 voltages at 0.15 M on `size_scale` 4: the largest departure, at z = 0.57 nm, is 0.07 to
    0.13 pA whatever the voltage. Relative to the largest species current it is 5.4 × 10⁻⁴ at −150 mV, 2.2 × 10⁻³ at +150
    mV and 6.2 × 10⁻³ at +25 mV, so the two routes' 10⁻³ of that current is the wrong measure. The current is what is
    left of terms of some 460 pA that nearly cancel, and the departure is at most 3 × 10⁻⁴ of the largest. The exporter
    takes 10⁻³ of the largest term, as VER-130 (a) does its tolerance, and each profile states its departure (Q16).
- **D4:** `sweep/run.py` `MemberResult` keeps a failure as text alone. `numerics/gates.py` `GateViolationError` holds
  `gate`, `quantity`, `value` and `location`, which `api/sweep.py` `_failed` drops. ◆ The two routes' refusal is another
  class, `post/qoi.py` `RouteDisagreementError`, which holds no number; `core/errors.py` gives every error the fields
  `criterion` and `numbers`, unset there. ◆ `NewtonDivergenceError` is no gate's and exits with its own code. The row's
  `elements` key is the precedent for a key present only where it applies.
- **D5:** `.github/workflows/trial-fixture.yml` solves on a runner and publishes to a release, because a cloud session
  may not write one; it caps NumPy's SIMD, since a mesh built from a structure moves with the machine. Its release is a
  draft, which outsiders cannot read. `next_tag.sh` reads `v` tags alone, and the tag `copilot-host` shows that one with
  no digit leaves the package's version alone. ◆ A workflow file must be on the default branch to be started by hand; it
  then runs from any branch, as that branch has it (`gh workflow run <file> --ref <branch>`). ◆ `actions.lock` lists
  each workflow file with its actions, CI's `lint` job verifies it, and `trial-fixture.yml`'s entry holds
  `actions/checkout` and `astral-sh/setup-uv`. `release.yml` starts on `v*` tags. ◆ A release holds up to 1,000 files. ◆
  `docs/scripts/generate.py` `main` deletes `docs/_generated/` first, so a fetch must follow it.
- **D6:** `docs/javascripts/import-graph.js` is an unbuilt script on the site today. MkDocs 1.6.1 and Zensical both take
  `extra_javascript` entries with `type: module`, and load them on every page. ◆ `web/vitest.config.mjs` serves the
  folders of its `FILES` list as they are, `/katex/` among them; whether Vite itself would import from outside `web/` is
  not known, and nothing here needs it. ◆ `web/tsconfig.json` checks no JavaScript, `web/biome.json` and `just web` name
  their folders, and `.gitignore` drops any folder named `lib`, `build`, `dist` or `var`. `gate.sh` runs the component
  tests only where `web/`, `src/nanopnp/gui/` or the tokens change. ◆ MkDocs serves `docs/` alone, so KaTeX and Inter
  must be copied into it.
- **D7:** `docs/examples/index.md` already carries the note "Examples are for learning, not production predictions".
- **D8:** `docs/project/modularity-layering.yaml` lists `validation` importing `api`, `io`, `physics`, `post` and
  `sweep`, and not `plot` or `gui`.
- **D11:** `physics/coupled.py` holds *Nernst–Planck* as one `KernelTerm`, `essential`, with the contribution
  `nernst_planck.diffusion` and the drift `migration_drift`. `equations_of` finds an equation through its essential
  term's slots, and the `flux` slot stays with diffusion. `registry._own_switch` gives no switch to a record that names
  an essential term. `io/switches.py` `SWITCHES` feeds the manifest's deviations (`io/defaults.py`), the ladder's
  refusal (`_check_ladder_can_honour`) and the *Equations* screen, where WB-157 puts each switch at its equation.
  `KEYED_WHEN_SET` leaves a key at its default out of a case's hash and, through `pipeline/case.py` `_model_options`,
  out of the solve's key. §5.3.1 moves the schema's identifier when a key is added; the hash covers the identifier, so
  it moves once then, as at every such move. `io/case.py` `EARLIER_SCHEMAS` reads an earlier document as its upgrade.
  `post/qoi.py` `extract` skips the route check at zero bias, where both currents are round-off.
- **D11, what the draft missed:**
  - ◆ `pipeline/checks.py` `_check_physics_switches` refuses a case whose switch has a value that its model does not
    admit, and `registry._ELECTROSTATIC_SWITCHES` admits false alone for every record. A switch that is true by default
    would refuse every `pb`, `pb-linear` and `poisson` case there is, so theirs is `(True,)`, as `pnp-ns` has
    `variable_density`.
  - ◆ `physics/stabilisation.py` `transport_state` raises where no term states a drift, and `solve/continuation.py`
    `_report_peclet` calls it after every solve, in every mode. Without migration, flow and steric flux no term does.
  - ◆ `pipeline/case.py` `_model_options` keys a composed model's solve by its terms' names. With *Migration* among
    them, a state solved from such a case would no longer open, since the key is part of what `_gate` compares. The key
    therefore leaves that name out while the switch is on, as it leaves out the switch. As built, `_model_options` keeps
    the whole list, since the solver's model is built from it, and `io/resolved.py` `provenance`, which the key is taken
    over, leaves the name out. `registry.composition` then reads such a record as holding the term, so that the manifest
    names no term left out.
  - ◆ `api/project/studies.py` and `api/project/models.py` write an edited earlier file under the current identifier by
    changing that line alone, so its list of terms must be upgraded there too.
  - ◆ `CoupledModel.provenance` writes its `switches` by hand and `solve/state.py` `OPERATOR_KEYS` reads them, so both
    gain the switch, and `test_model_interface.py` `RUNG_HASHES` is recorded again, each digest equal to the old one
    with that key taken out, as at WP7.09.
  - ◆ `solve/state.py` `_gate` compares a stored state's whole `model` record with the new one, and no key moves here,
    so without more every coupled state in a user's store would be found and then refused. `_load_descriptor` already
    reads an earlier record as today's writes it (`_named_by_identity`, for the materials); it does the same for a
    record of coupled switches that lacks `migration`, which reads as true.
  - ◆ Currents without migration are round-off only where nothing else drives an ion or the water. At bulk
    concentrations the steric drift, advection and the body force vanish. PHY-23's drift and force do not, nor need a
    registered term's. `sweep/collect.py` `_rectification` divides any two currents unless the reverse one is exactly
    zero, and `post/reversal.py` `slope_conductance` takes the slope of any; a sweep's crossing is refused at its plan
    between equal reservoirs (`sweep/plan.py` `_check_lines`). Stage 11 writes `routes_checked` in every record, false
    only where the currents are round-off.
  - Found in item 2: without migration no ion screens a fixed charge, so the potential is about 70 thermal voltages high,
    and NUM-17's cap of one thermal voltage a step makes the solve long, though it is linear. On the pore of
    `tests/tier2/physics/test_without_migration.py` (−0.05 C/m², 0.15 M, 150 mV, 708 elements, unstabilised) it takes
    127 iterations, past `numerics.nonlinear.max_iter`'s default of 100, and 22 at −0.01 C/m². ClyA takes 57 at −150 mV
    and 44 at +150 mV from a cold start (item 5), so its studies leave the key alone. A study of a more strongly
    charged pore sets it in its base case.
  - ◆ `physics/interface.py` `ModelDeclaration` refuses a declaration that does not state every switch, so an installed
    package that declares a whole model adds a line, which the changelog says. A variant is unaffected.
  - ◆ In `written`, a host whose text holds a constant property loses its note. With the drift gone from the host, `pnp`
    under a constant mobility alone would keep the note it loses today. The three models' equations were written by a
    throwaway version of the split in 48 settings: every equation equals today's, and that note was the one difference.
- **Q5, Q10, found in item 5:** `mesh/sizing.py` `debye_wall_nm` takes the smaller of 0.05 nm and λ_D/5. At 25 °C the
  program's λ_D is 1.357, 0.784, 0.429 and 0.303 nm at 0.05, 0.15, 0.5 and 1 M, so the wall's element is 0.05 nm at
  each, and 0.0496 nm at 1.5 M. The mesh with `wall_for_concentration_M: 1.0` has the content hash of the one without.
  An explicit `wall_h_nm` follows no salt and is multiplied by `size_scale` too (`resolve_wall_size`), and
  `pipeline/checks.py` refuses `wall_for_concentration_M` beside it. Both hold for the base since Q15.
- **D12:** `physics/registry.py` `_control` gives an essential term `fixed` and the reason quoted in D12.
  `physics/stabilisation.py` reads `D_i` from the coefficients and not from the terms in force, which stays right only
  while diffusion is always assembled.
- **D15:** a `vX.Y.0` marks the end of a phase (`CONTRIBUTING.md`, *Versions and releases*), and step 3 of
  `.claude/skills/np-ship/phase.md` confirms a close on its tree before the review. A mesh built from a structure moves
  with the machine (D5), so a comparison needs the mesh that the pinned set used. ◆ `inputs.mesh` may stand beside
  `inputs.pqr` with no `structure:`, so a mesh and a PQR file, both named by digest, pin the geometry and the charge.
  Tried on example 07's case: beside `inputs.mesh` the program refuses `structure:`, `geometry:` and each key of
  `numerics.mesh` that is off its default (`pipeline/checks.py` `require_runnable`; `io/case.py`), and beside
  `inputs.pqr` the protonation's keys off theirs. ◆ A key at its default passes and is read by nothing, and
  `size_scale: 1.0` is one, so a mesh check written on the pinned case would solve the coarse mesh again and report 0%.
  ◆ `boundary_conditions.wall_charge_C_m2` is refused without `geometry.pore`.

### Implementation details

**The split (items 1 to 4).** *Migration* takes the drift and stands right after *Nernst–Planck*, so the kernel sums the
same parts in the same order and no stored number should move. It is verified by VER-16, as *Nernst–Planck* is. The
mobility is then read by *Migration*, as the viscosity is by *Momentum* (`CORRECTED["mobility"].read_by`), so the notes
stop naming it where migration is off.

- **The text.** `Term` gains `inline: bool = False`, a part that stands on its host's own line before the others, and
  the host's bracket reads `D… ∇c_i<inline>` before `<parts>` or `<parts-below>`. `_filled` puts the inline parts there
  and counts the others alone when it chooses a new line. `CLASSICAL` gains *Migration* with `μ_i^0`. `varies` judges a
  host by its text with its inline parts in it. `written` then returns today's equations, definitions and notes with
  migration on.
- **The part's name.** `Term` gains an optional `part`, the name of what a host writes itself: *Diffusion* for
  *Nernst–Planck*, and the term's own name elsewhere. The page and the currents use it.
- **The switch.** `Switch("migration", "physics.migration", True, ("Migration",))` stands after `flow`. The field in
  `io/case.py` `Physics` carries `KEYED_WHEN_SET`. The name joins `CoupledModel`, its `provenance`, `_COUPLED_OPTIONS`,
  the `TransportModel` protocol, `solve/state.py` `OPERATOR_KEYS`, `validation/case_leaves.py` and `gui/web/fields.py`
  `FIELDS`, whose lookup fails on a path it lacks.
- **States already stored.** `solve/state.py` `_load_descriptor` gives `migration: true` to a record whose
  `model.switches` holds `flow` and no `migration`, before either gate reads it. `io/resolved.py` `provenance` leaves
  *Migration* out of the names in `terms` while the switch is on.
- **No drift in force.** `transport_state` takes the wind as `0.0 * gradient`, and `wind_text` returns `0`.
- **A list of terms.** One that lacks *Migration* is refused with its switch's path, by the rule that every term with a
  switch already has. `EARLIER_SCHEMAS` and `io/models.py` `EARLIER_MODEL_SCHEMAS` gain `v0.8` beside `v0.6`, and
  `io/case.py` gains `upgraded(body)`, which gives an earlier document the current identifier and puts *Migration* after
  *Nernst–Planck* in its list; `validate_mapping`, `io/models.py`, `api/project/studies.py` and `api/project/models.py`
  call it in place of changing the line alone. A sweep's axis over `physics.terms` is not upgraded, and its refusal
  names the switch.
- **The route check.** `physics/coupled.py` gains `UNDRIVING`, the names of the library's terms that vanish at bulk
  concentrations: every coupled term but *Migration*, *Dielectric decrement* and the dielectric force, *Sources* among
  them because no case sets one. `CoupledModel.undriven` is true where migration is off and every term in force is in
  it, so a registered term counts as driving. `equilibrium` in `extract` becomes equal reservoirs with zero bias or
  `undriven`, and logs that the routes are not compared; `pipeline/run.py` `section_currents` sets its flag by the same
  rule, and `gui/web/analysis.py` words the note for both cases. With migration off, equal reservoirs and a driving
  term, `scale_A` is the largest species current and the transport number is `resolved_transport_number`'s, as with
  unequal reservoirs, since a force on the water alone carries both ions and next to no net current. The conductance is
  reported where the total is above `TRANSPORT_NUMBER_FLOOR` of the summed species currents, and null below it.
- **What is made of currents.** `sweep/collect.py` `_rectification` writes a note in place of a ratio where either
  member's `routes_checked` is false: "nothing drives an ion there, so its currents are round-off"; and where either
  member's total is at most `TRANSPORT_NUMBER_FLOOR` of its summed `currents_A`, below which NUM-27's NOTE has the total
  unresolved. A member that records neither key is divided as today. `slope_conductance` gives null for
  `slope_conductance_S` where the model is `undriven` between equal reservoirs, and solves nothing.
- **The sweep of identifiers (item 4).** In every tracked file that
  `git grep -l 'nanopnp/case/v0.8\|nanopnp/physics-model/v0.8'` lists, `v0.8` becomes `v0.10` in those two names and
  nothing else, and each `terms:` list that names Nernst–Planck gains Migration after it. Skipped: `specification/`,
  `knowledge/`, `CHANGELOG.md`, `docs/plans/`, `docs/code_reviews/`, `docs/user-testing/`, `docs/validation/`,
  `docs/design/`, `web/tests/answers/`, and any test line that asserts an upgrade or a refusal, which the report lists.

**Currents by term (items 7 and 8).** For each species and flux term, `post/qoi.py` assembles one vector, the term's
slot closed with the test function of `ψ`'s own space. A term's current through any section is then that vector times
`ψ`'s coefficients, so many heights cost one assembly. The stabilisation has a vector of its own, assembled with every
term in force, because its wind sums their drifts. `section_currents(..., by_term=True)` fills
`SectionCurrents.terms_A`. A term's current is not conserved from height to height; only the sum is. Its value is
therefore the mean over the band of `ψ`, whose half-width the record and the index hold.

**`ψ` in the lumen (item 8).** `post/sections.py` `lumen_currents`, a function beside `section_currents` that takes the
same arguments and is not in the module's `__all__`, admits a height between the lowest and the highest point of the
boundary `wall`. Take the fluid elements that meet the band, joined where they share an edge: two that share a corner
alone can have the wall between them, as at a sharp rim. The group that touches the axis is the lumen's slice. Remove it:
the rest, joined where elements share a node, must fall into one side that reaches `cis`, where `ψ` is 1, and one that
reaches `trans`, where it is 0. A pocket of the wall that the slice cuts off reaches neither and takes the slice's value
where they meet. On the slice `ψ` is today's smoothstep. Where the two sides still connect, as above the pore's mouth,
refuse and name the wall's span. The band is a tenth of the membrane's span to each side, or less beside an end of the
wall, so that between the membrane's faces, a tenth of the span or more from each, the result equals today's. The
elements and their nodes are read from the NGSolve mesh itself, and `check_indicator` holds both ends. The exporter alone
calls it, on a state that `post/export.py` `restored` gives. With `by_term` the species' current is the sum of its
terms', so no height is integrated again.

**Switchable equations (item 9).** New `physics/equations.py`, `switchable(resolved, *, paths=None, terms=())`, returns
records of `{title, clause, equation, defines, notes, marks}` for the case paths and the terms that the caller switches;
None offers all that the model admits. A mark is `{id, name, label, kind, path, on, off, needs, within, why, place}` with
`kind` one of `switch`, `factor`, `held` and `fixed`. `held` is a part or a factor that the model can switch and this
study does not. `within` names the parts that hold a factor. The text is `written`'s with every shown term in force
(Q13): a term's own expression stands in `\htmlData{part=<id>}` under a brace with its name above it, and a factor with
its name below it, each name in `\htmlData{name=<id>}` with room for a button of 24 px at a type size of 18 px or more.
An equation that is a term as a whole, such as *Momentum*, is one part, `place` is `title`, and its title is the name.
*Momentum* and *Velocity continuity* both switch `physics.flow`, so they move together. A new field of `Term`, `own`,
says what of an equation is the term's own part, and `CORRECTED` says where each property's factors stand, the
permittivity's on a line of their own under Poisson's equation. A factor is written only where the parameter file has
that fit. A part's name is the one that its current has (`kernel.part_names`). A test holds the text, marks removed and
factors folded, equal to `written`'s. The workbench keeps `marked`.

**The study file (item 11).** Schema `nanopnp/explainer/v0.1`, a strict Pydantic model:

```yaml
schema: nanopnp/explainer/v0.1
name: equations
base: clya.case.yaml
switches:
  - physics.migration
  - electrolyte.corrections.diffusivity.concentration
  - electrolyte.corrections.diffusivity.wall
  - electrolyte.corrections.mobility.concentration
  - electrolyte.corrections.mobility.wall
  - electrolyte.corrections.permittivity.concentration
  - electrolyte.corrections.viscosity.concentration
  - electrolyte.corrections.viscosity.wall
  - electrolyte.corrections.steric.model
  - physics.flow
  - {term: Advection}                 # controlled by physics.terms
axes:
  - {path: boundary_conditions.bias_V, values: [-0.15, 0.15]}   # start: a value solved first
couplings:                            # a switch that takes others off with it, and the page's reason
  - switch: electrolyte.corrections.mobility.wall
    takes: [electrolyte.corrections.diffusivity.wall]
    why: Near the wall this factor slows the ions' drift by the share that its like slows their diffusion. …
claims:                               # known without a solve; the sample is solved every time
  - when: {physics.migration: false}
    depends_on: [electrolyte.corrections.permittivity.concentration]
    sample: 8
    why: Both reservoirs hold the same salt, so without the field's pull nothing moves.
budget: 600                           # states solved at one point of the axes; more is refused
confirm: [presets, each switch off]   # solved again at a phase's close, at the ends of the axes
presets: {full: all, classical: {corrections: none}}
mesh_check:                           # a second mesh, made from the base: the default one
  {set: {numerics.mesh.size_scale: 1.0, numerics.mesh.wall_h_nm: auto}, of: [presets, each switch off]}
fields: [concentrations, potential, velocity]
page: [equations, currents, shares, maps]
```

The base, `docs/explainers/clya.case.yaml`, is example 07's `2wcd.case.yaml` with `numerics.continuation: none`, which
every switch away from its default needs, and the wall of Q15. *Voltage and salt* has the same base, no switches, and the 13 voltages and
four salts of Q5 as its axes (Q10), the salts from 0.15 M outwards. Its `mesh_check` is the first page's, `of` the two points at 0.15 M and ±150 mV
(Q9). The compiler drops a switch whose need is off, folds a factor whose every part in `within` is off, applies the
claims, checks each state left with `io/switches.py` `conflicts`, puts all terms controlled by `physics.terms` on one
axis, since they share one path, puts coupled switches on one axis too, since no product holds their settings, and
writes one sweep for each setting of the switches that are barriers or that others need, over the product of the rest. A claim's sample is one list of points. A study over its
budget is refused with its count.

**Coupled switches (Q11).** An entry of `couplings:` says that turning `switch` off turns each of `takes` off, through
other entries too. It follows that turning one of `takes` back on turns `switch` back on, which is the one meaning that
a click has. A combination that breaks this has the state of the one that it is turned into, so no state is made with
`switch` off alone, and the presets, *each switch off*, the confirmation, a claim's samples and the mesh check follow by
the same table. The index carries each entry with its reason, by the switches' numbers, and its reader refuses a table
that disagrees; `Index.coupled` is the rule in Python. The keys are not named `off:`, which YAML reads as false; a
preset's list of switches was, and is `without:` now.

As built (item 11): `compiled(study, base)` gives the distinct states, and for each point of the axes a table that holds
the state of each combination, bit *k* of whose number is set where the *k*-th switch is off. A switch that changes
nothing is as the base has it, or off where the base's value would need one that is off. `Compiled.jobs` divides a study
at the points of its first axis, so *Voltage and salt* names the salt first and gives four jobs of 13 states. A claim's
samples are the states that differ most from the one it stands for and from each other, so that each switch left out is
tried. A refused state's further starts (Q14) are told apart by the start really used. `sweep/run.py` keeps what a gate
refused of the solve from the neighbour (`start_refusal`) beside what it refused of the solve from scratch that follows.
Two equal values settle a state only where they come from two starts, and the solve from scratch is one start however
often it is made. So a group's first state, solved from scratch again after its approach failed, still gets its further
starts. The index names a state's start only where the solve used it: a neighbour without a solution, or whose state
failed, gives none. A state that the two current routes refuse has a solution, which the store would give back, so it
gets no further start. A claim's sample that has no solution is solved again from the state that it should equal, and
stops the export only if that fails too. Those samples, and any group with a refused state in it, start cold and side by side. A mesh check and a
confirmation go from the full model outwards at each point of the axes, and from one point to the next (Q14).

**The pinned case (items 11, 13 and 14).** A base describes how the pore is built, and no published state is solved from
it directly. `validation/explainers.py` `pinned(base, mesh, pqr)` returns the case that is: the base without
`structure:`, `geometry:`, `numerics.mesh` and the protonation's keys of `charge:` (`PROTONATION_KEYS`), with
`inputs.mesh: {path, format: msh}` and `inputs.pqr: {path, format: pqr}`. A base with `geometry.pore`, as the tests'
small study has, gives no PQR file and sets no wall charge. Any other key that the program refuses beside the two inputs
stops `prepare`, which names it. A mesh check is a second mesh, never a key of the pinned case: `prepare` lays
`mesh_check.set` over the base, makes that mesh and exports it too, and the check's job solves the same pinned case on
it. That job runs two workers, because a solve on the default mesh holds up to 3.3 GB. Two meshes are pinned, the base's
and the default one, and both studies use both (Q10). `prepare` refuses a check whose mesh has the content hash of the
study's own, `export` refuses one whose runs' manifests name the mesh of the states they are compared with, and an index
holds both hashes and does not read where they are equal. The trial's index holds the points of a mesh check that item 5
solved, and says which. Each point of a check keeps its status and currents, so that the refusal of a state that the
default mesh solves can say so.

**The index and the maps (item 12).** `docs/explainers/<name>.json` holds the schema, how it was computed (`workflow`
with its run, or `trial`), the version, the solver's tree and the digest of the study file and its base case (both below), the last
confirmation, the base case, the digests of the pinned mesh and PQR file, the content hashes of that mesh and of the
check's, the deviations, the mesh check, the switchable equations, the coupled switches with their reasons, the axes, the colour scales, the claims with their
samples' outcome, the maps' archives and each distinct state's status, currents, map file and refusal
`{gate, quantity, value, r_nm, z_nm, text}`. One array points each combination of switches at its state, so the viewer
holds no rule about physics. Full profiles of the presets are in it too, so the static figure is drawn from it.

`MemberResult` gains `refusal`, a mapping that a row holds only where a gate refused the member. `_failed` fills it from
`GateViolationError`'s fields, or, for the routes, from the `criterion` and `numbers` that `RouteDisagreementError` now
sets, with no place. Any other failure leaves it out. After its further starts, a member whose solve did not converge
(exit class 5) becomes a state `not converged`, whose `why` holds the solver's words; the exporter stops on any other
failure, naming it. Settled in part 3's review, because one such state would otherwise have cost a job all its solves.

A map file holds the fields of eight to sixteen states, as raw bytes grouped by field and compressed with gzip, which
the browser opens with `DecompressionStream`. Fields are read on a regular (r, z) grid with `post/fields.py` `field_at`
by the cell's own basis, one byte a value, 0 marking no value. Each has a scale in the index: logarithmic for a
concentration over its bulk, linear for the potential, and a signed square root for a velocity component, which keeps
slow water visible beside fast and gives exact rest a code of its own. The index gives each scale's step, and a probe
shows no more digits than it supports. A state without flow has no velocity, and the index says that the water is at
rest.

As built (item 12), with what the draft left open:

- **Scales.** Each map file has its own scale for each quantity, the range of its states, because the potential without
  migration spans about 0.9 V and would blur the others. The page's colours have one range for each field, which the
  presets span, and `fields:` may set. A speed under 10⁻¹² of the velocity's scale is rest: without migration the solver
  leaves 10⁻³⁰ m/s, which a scale of its own would draw as a flow.
- **Shares.** A state's currents by term are taken over the run's own band, so that they add up to the current beside
  them. The presets' profiles have 41 heights of the lumen.
- **The grid** is a key of the study, `grid: {step_nm, r_max_nm, z_nm}`, because the pore's extent says nothing of how
  much of the reservoirs a page should show.
- **Dips between nodes.** The positivity gate reads the nodes, and between them a cell's quadratic can dip. A point where
  an ion's reading is under a tenth of its least nodal value has no value on the map.
- **Checked before a solve.** `compiled` reads `confirm:`, the mesh check's `of` and the names in `fields:`, so `prepare`
  and `plan` refuse a wrong one.
- **Samples** are compared and not published. A sample may differ by 10⁻⁴ of the full model's current and of its range
  of each field.
- **Sizes and times,** on 13 of item 5's states: 8.3 kB of maps a state on the page's 41 × 121 points, so about 10 MB
  for the first page, twice the draft's estimate; the index is about 1 kB a state. Reading and writing a state takes 1 to
  3 s, so a voltage's export about 20 minutes. Coding each state as its difference from the one before would save a
  fifth, and was left out for the viewer's sake.

**The data's life (items 13, 14 and 23).** Each step names what starts it.

1. **A computation, by hand.** `trial-fixture.yml` gains the choice input `what`, `trial-fixture` by default, which
   leaves today's job as it is, or `explainers`. `workflow_dispatch` stays its only trigger, and its concurrency group
   is the input's value. The job `explainers-prepare` prepares 2WCD as `docs/scripts/_figures/make_data.py` does,
   exports the base's mesh, the mesh checks' mesh and the PQR file, uploads both under their digests, and prints the
   jobs' list, `explainers.py plan --jobs`, as an output. The job `explainers` runs once for each entry of that list (a
   study at one point of its slow axis, or a mesh check), with a limit of 350 minutes and the SIMD cap: it fetches the
   pinned files by digest, writes the pinned case, sweeps with four workers, exports, and uploads its archive of maps
   and its part of the index. Only the upload steps hold the write token. The release is made with `--latest=false`, so
   that it never stands as the newest version.
2. **Taking it in, by hand.** `uv run just explainer-data <run>` joins the parts of the index, puts it into the tree, as
   `just gui-seconds` does for test times, and prints each state whose current moved by more than 1% or whose status
   changed. It is committed in a pull request.
3. **The site's build.** `docs/scripts/explainers.py fetch` downloads the archives and unpacks the maps into
   `docs/_generated/explainers/`, and refuses a wrong digest. Read the Docs runs it in `pre_build` after `generate.py`,
   and fails where it fails (Q8). `just docs` does not, and the page then says that its maps are not loaded.
   `generate.py` copies KaTeX and the figures' Inter there and writes the colours of `nanopnp.plot.style` as CSS
   variables.
4. **Every build of the documentation, in seconds.** `explainers.py check`, in `just docs-build` and CI's `docs` job,
   fails on an index that does not read strictly, or whose study file or base case has changed since it was computed, since the page
   would then describe other data. It also compares the solver's tree: a digest over the files of `data/corrections/`,
   of every folder of `src/nanopnp/` except `gui`, `cli`, `plot` and `validation`, and of
   `src/nanopnp/validation/explainer*.py`, and over the versions that `uv.lock` holds of `ngsolve`, `numpy`, `scipy` and
   every package that they require. A digest over bytes survives the regrouping of commits, which a commit id does not,
   and shows an edit that is not committed yet. A
   difference is a notice, "not confirmed since `vX.Y.0`", and never a failure, and so is a study that has no index yet.
   The notice only informs: no step waits for it, and its absence skips none. `.gitattributes` gives
   `docs/explainers/**` LF endings, because the study's digest is taken over its bytes.
5. **Every phase's close, in minutes.** Step 3 of `phase.md` runs `uv run just explainer-confirm`, whether or not that
   notice stands (RUL-0.1127-14). On the pinned mesh and PQR file it solves the states of `confirm:` again and compares
   them with the index. It also compares, without a solve, the equations, controls and correction parameters that the
   index records with the program's. Each time it solves into an empty store, because one of an earlier check would give its
   states back unsolved. A refresh is *worth it* where a status changed, an ion's current moved by more than
   1% of the full model's at that voltage, or one of the recorded parts differs. The pinned states share one version, so
   comparisons among them stay right whatever the program does since; 1% is where the digits that a reader copies would
   change.
6. **The author decides.** The close's report gives what moved, the machine time and a recommendation. A yes starts step
   1 on the close's own branch, so the release carries the new index. Otherwise the index records the version it was
   confirmed against, and the page's label reads "Computed with `v0.10.0`, checked against `v0.11.0`". A refresh in
   between, after a correction to the physics for example, needs only the author's word.

As built (items 13 and 14): the script's commands are `prepare`, `get`, `plan`, `run`, `export`, `take`, `fetch`, `check`
and `confirm`. A run's parts and the record of its pinned files stand in the release under the run's number, beside the
files that are named by their digests, and `.github/scripts/explainer-upload.sh` leaves alone a file of a digest that is
there. The release's tag stands on `main`, whose commits a workflow's token may tag. `generate.py` writes the colours
to `docs/_generated/explainers/palette.css` as `--np-<name>` under Material's two colour schemes, and KaTeX and the
fonts into `katex/` and `fonts/` beside it; `fetch` puts the maps into `maps/`. A trial's maps are in no release, so
`fetch` says so and goes on.

**How the first pinned set is computed**, by the author's leave of 28 December 2026 (RUL-0.1127-16). The leave is for this
set and for the main session: no helper, reviewer or test starts the job, and a later refresh needs the author's word.

1. Once part 3's review had closed and its fixes were on the branch, the main session ran
   `gh workflow run trial-fixture.yml --ref <part 3's branch> -f what=explainers` once.
   > **Outcome — started.** Run 52245171592, dispatched on 28 December 2026 on
   > `cca9f39bc958535094c702737f1329b77ddadeac`. Item 23 takes it in. Until then no file that the study's digest covers
   > (`docs/explainers/*.yaml`) may change, because `take` would refuse the run.
   >
   > **Outcome — taken in.** All eight jobs ended green after 68 minutes, and item 23 committed both indexes
   > (*Measured in the computation*). A change of a word in `docs/explainers/*.yaml` still needs a new computation.
2. Parts 4 and 5 are built meanwhile on the trial's index (Q3), and nothing waits before item 23.
3. The main session sees that the run has finished, with every job green. Item 23 takes it in. If a later fix changed what the solver's tree covers,
   the exporter included, `explainer-confirm` says whether the data still stand, and only if not is
   the job started again. That second start is of the same set, so the leave covers it, and the report says why.

**What only the author can do:** ask for a later refresh, and merge the stack once, from its top.

**The viewer (items 16 to 18).** `host.mjs` finds each `figure.np-explainer`, reads the index through an ordinary
Markdown link, which MkDocs rewrites and the strict build proves, and mounts the parts that `page:` names. The parts are
`equations`, `currents`, `shares`, `maps`, `profile`, `curve`, `refusal`, `label` and `table`. They share one state,
kept in the address, so a page's prose can link to a state. The flux terms need up to six hues that the palette lacks;
each share is also labelled where it stands, and a further term is drawn in ink with a pattern. The hues are checked by
`/np-gui`'s contrast and colour-vision checks and shown in the design digest (Q7).

- **The name is the button.** Beneath or above each part stands a native `button` with `aria-pressed`, laid over the
  place the typeset name reserves, at least 24 px high. A press on the expression presses its button. A factor's button
  stands below the expression and its term's above, so none lies inside another. Keyboard and screen reader meet the
  buttons in reading order, and each equation's MathML as a whole.
- **Off is not colour alone:** the part is struck through and muted, at 4.5:1. A held part says that this page does not
  vary it, and one whose need is off names the need. A fixed part is no button. Its reason from the registry stands
  under its name for a flux, as for *Diffusion*, and beside the equation for the rest.
- **A switch that takes another with it (Q11).** A press changes the switch pressed and what `couplings` in the index
  asks beside it, and nothing else. Turning the mobility's wall factor off turns the diffusivity's off, and the entry's
  `why` stands beside the current while both are off. Turning the diffusivity's back on turns the mobility's back on.
  Turning the mobility's back on gives back what its press took (Q17; RUL-0.1127-22). The page names no switch in its own code.
- **The maps** stand in one row: Na⁺ and Cl⁻ mirrored about the axis, the potential with contour lines, and the water's
  speed as colour with arrows from both components, whose radial one changes sign on the mirrored half. They share one
  height scale, and one probe reads all of them. The page hides the site's side columns, as `docs/index.md` does, to
  give them width. Below the width where each map would be under 220 px they become one, with a button for each.
- **A state without a solution** clears the maps and offers each solved state one press away. It marks the place where the
  check failed and says why in plain words, with the solver's own behind them. No single press from the full model leads to one, so the page meets them
  only beyond the first. Where the mesh check solved such a state, the page says that the default mesh does, and gives
  that current. Where a claim stands for a state, its `why` is shown beside the current.
- **Reduced motion** draws every change at once. Nothing starts by itself.
- **Without JavaScript or maps** the page shows its static figure, drawn from the index by `docs/scripts/figures.py`, a
  table of the presets and links to the equations' clauses. A live summary and a table give the same values as text.
- **Reproduce this state** copies the case file's lines that differ from the base.
- **The tools (item 16).** `web/tsconfig.explainers.json` checks the folder's `.mjs` files with `checkJs`, run by
  `npm run build`. `web/biome.json` and `just web` name the folder. `web/vitest.config.mjs` serves it at `/explainers/`
  through `FILES`, with `.mjs` among its `TYPES`, and a test imports it from there. `gate.sh`'s pattern gains
  `docs/javascripts/explainers/`. No subfolder is named `lib`, `build`, `dist` or `var`.

As built (items 16 to 18), with what the plan left open:

- **The address** holds the state in its query, such as `?equations.off=mobility-wall&equations.bias_V=0.15`, each name
  the study's own. A link of a page's prose is written as that query alone. It is not a fragment, because the strict
  build looks each fragment up among the page's headings. `data-state` on the figure gives the state that a page opens
  with.
- **What a page gives the figure:** a link to the index, and a link for each clause whose text is the clause's
  identifier, which the viewer puts beside that equation. So the strict build proves both.
- **The index** gained entries that are all made when its parts are joined, so a job's own output is as it was:
  `band_nm`, the heights between which each term's current is a mean, which NUM-24 asks a report to state; `without`,
  what a case holds with a switch off, from which the page writes the lines that reproduce a state; each equation's
  `symbols`, from `physics/terms.py` `SYMBOLS`; `factors`, what *salt* and *wall* stand for; `titles`, what a reader calls
  an axis; and a refusal's `said`, its reason in plain words with the limit read from the gate.
- **The label** names the second mesh by its size, "On 44,989 triangles the current moves by up to 0.09% in the 2 states
  checked, 0.15 M at −150 mV and 0.15 M at 150 mV", because the index does not say that a check's mesh is the default
  one. The page's prose says it. The points are named where the check leaves one of the page's out (Q9).
- **The maps' colours** turn at the bulk's concentration, blank there, with a scale of its own to each side: over the
  page's range, 0.4 mM to 7.7 M, one ramp from end to end drew the lumen and the reservoirs nearly alike. A state
  without a result keeps the pore's outline, which every state shares, with the place where the check failed.
  The presets alone set each range, and a single press can go past it: on the trial's data the water's speed reaches 126
  mm/s without the viscosity's wall factor, on a bar to 98. The bar then ends in a point, as those of the shares do.
- **On a narrow page** the current stays at the foot of the screen while the reader is at the equations, with a button
  that leads to the reason where two switches went off together, or to the maps. Each part of a flux has a line there.
- **A reading** keeps the digits that its byte holds: half a step to the next byte is at most one of the last digit. At
  the 3,444 points of water of the state that both pages have, their readings are the same or one apart in the last
  digit but for 3, 8, 19 and 2 points of Na⁺, Cl⁻ and the velocity's two parts, which are two apart. Under each reading
  stands the full model's, or *as in the full model* where the two bytes' margins meet.
- **No map of the change** (the review's M2 offered one). At −150 mV, for seven of
  the eleven clicks, at least 92% of the points of each ion and nearly all of the potential's move by one step of their
  byte or less, so such a map would mostly show the steps of the encoding. Finer maps need another computation.
- **The bars** span the full model and each state one press from it, −847 to 399 pA at −150 mV, and do not move with a
  switch. A bar that goes past ends in a point. On the second page they span every voltage of the salt.
- **The order.** The equations without a switch stand after the maps, as *Supporting equations*, which brings the maps
  336 px nearer. An equation that needs one which is off is grey and says so in place of its notes.
- **The reason of the coupled pair** stays as the study's file has it, though it reads heavily, because the file's digest
  guards the running computation (REV-0.1127-2).
- **The colours of the terms** are six new ones of `nanopnp.plot.style`, found by a search for contrast (4.6 or more on
  the page and on a box) and for their distance to a reader with red-green colour blindness. The first four differ by at
  least 0.10 in Oklab in each theme there, and 0.17 for other readers.

### Work items

- [x] 1. The split and its switch, with no drift in force handled:
  `physics/{coupled,terms,coupled_model,registry,interface,stabilisation,kernel}.py`, `io/{switches,case}.py`,
  `pipeline/case.py`, `solve/state.py`, `validation/case_leaves.py` and `gui/web/fields.py` (D11), with the amended
  PHY-04, PHY-22 and NUM-14; done when `tests/tier1/physics/test_migration_term.py` (new), `test_composition.py`,
  `test_switches.py`, `test_model_interface.py`, `test_kernel.py`, `test_nernst_planck.py` and `test_stabilisation.py`
  beside it, `tests/tier1/mesh/test_warm_start_descriptor.py`, `tests/tier1/solve/test_solution_state.py` and
  `tests/tier1/pipeline/{test_extensions,test_case_leaves,test_keying,test_case_terms}.py` pass, each list of flux terms
  in them naming Migration. The stored walks of VER-62 and VER-80 pass with no number recorded again, handed back as a
  `RUN`: `tests/tier2/solve/test_guard_numbers.py` and
  `tests/tier2/examples/test_examples_{01_quickstart,02_classical,02_epnpns,03_iv_sweep,07_pdb_to_charged_run}.py`.
  Items 1 to 4 land together, because the screen's tests and the lists of terms in the guide follow in items 3 and 4.
  **Executor:** main
- [x] 2. The route check without migration and what is made of its currents, in `physics/{coupled,coupled_model}.py`,
  `post/{qoi,reversal}.py`, `pipeline/run.py`, `sweep/collect.py` and `gui/web/analysis.py` (D11), with the amended
  NUM-26 and NUM-27; done when `tests/tier2/physics/test_without_migration.py` (new), `tests/tier1/physics/test_qoi.py`,
  `tests/tier1/sweep/test_sweep_cli.py` and `tests/tier1/gui/test_gui_analysis_side.py` pass. **Executor:** main
- [x] 3. The schema's identifiers and the reading and writing of an earlier list (`io/{artefact,case,models}.py`,
  `core/stages.py`, `validation/paper.py`, `cli/reference.py`, `api/project/{studies,models}.py`), the *Equations*
  screen with its answers recorded again folder by folder by `uv run just web-answers <suite>/<state>` (19 folders name
  the switches, and `gallery/solved` the terms), `docs/guide/case-files.md`, `extensions.md` and `workbench/physics.md`
  (D11), with the amended §5.3.1, VER-47, the NOTE on PHY-21 and Appendix A's IF-03 row; done when
  `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/pipeline/test_case_schema_v05.py`,
  `tests/tier1/post/test_names.py`, `tests/tier1/physics/test_switches.py`, `tests/tier1/geometry/test_pore_shapes.py`,
  `tests/tier1/charge/test_charge_forms.py`, `tests/tier1/api/test_project.py`,
  `tests/tier1/gui/{test_gui_physics_side,test_gui_answers}.py`, `tests/gui/suites/test_gui_physics.py` and
  `web/tests/suites/physics.test.ts` pass, the three files that pin a case's hash recorded again once. **Executor:**
  main
- [x] 4. The sweep of identifiers over the shipped cases, the guide and the tests, and
  `docs/assets/figures/entry-points-*` drawn again by `uv run docs/scripts/figures.py` (D11); done when each edited test
  file and `uv run just docs` pass. **Executor:** `general-purpose` on Sonnet at high effort
- [x] 5. The trial, handed back as a `RUN`: 97 solves by ordinary sweeps on the prototype's mesh, which are the 72 of
  *Open questions*, the 16 refused states again without log variables, since the prototype's record of them is not in
  the repository, the full model without the diffusivity's wall factor, and the full model at the four salts of Q5 at
  ±150 mV. Then nine on the default mesh: five at −150 mV (the full model, the classical one, and the full model without
  the mobility's salt factor, the diffusivity's wall factor and the steric flux in turn), and the full model at 0.15 and
  1 M at ±150 mV (Q9). A point that two sweeps share is solved once. Record the times, and settle the switches, the
  claim and the `states:` block by the rules under *Open questions*. Its sweeps and store stay in
  `$(git rev-parse --git-common-dir)/wp0.1127/`, for item 20; done when its numbers stand in this plan. **Executor:**
  main
- [x] 6. Close part 1 (D9), its *Equations* screen rendered for the design digest that item 19 publishes (Q7); done when
  it lands and its pull request is open. **Executor:** main
- [x] 7. `post/qoi.py`: one vector for each species and flux term (D3), with NUM-24's NOTE on a term's current, and the
  solved `epnp-ns` pore of VER-130 (a) as a fixture of its test; done when `tests/tier2/numerics/test_current_routes.py`
  passes. **Executor:** main
- [x] 8. `post/indicator.py` and `post/sections.py`: `ψ` in the lumen, for the exporter alone, and currents by term, off
  by default, which `pipeline/run.py`, `api/results.py` and `api/project/results.py` pass on, with NUM-24's NOTE on a
  section's band (D3, Q4); done when `tests/tier2/numerics/test_current_routes.py`, `tests/tier1/post/test_sections.py`
  and `tests/tier1/post/test_results.py` pass. **Executor:** main
- [x] 9. `physics/equations.py` (D2, D12); done when `tests/tier1/physics/test_switchable_equations.py` (new) passes.
  The equation is drawn at the page's width in both themes and joins the design digest. **Executor:** main
- [x] 10. Close part 2 (D9); done when it lands and its pull request is open. **Executor:** main
- [x] 11. The study's schema and compiler in `validation/explainers.py`, with the pinned case, the claim and the budget
  (D1, D8, D13); done when `tests/tier1/validation/test_explainers.py` (new) passes. **Executor:** main
- [x] 12. The refusal in `sweep/run.py` `MemberResult`, `api/sweep.py` `_failed` and `post/qoi.py`
  `RouteDisagreementError`, the exporter with its five fields and the index, the amended §5.3.4 and VER-46 (D4, D7,
  D14); done when `tests/tier1/validation/test_explainers.py`, `tests/tier1/sweep/test_sweep_cli.py` and
  `tests/tier1/sweep/test_study.py` pass. **Executor:** main
- [x] 13. `docs/scripts/explainers.py` (`prepare`, `get`, `plan`, `run`, `export`, `take`, `fetch`, `check`, `confirm`), what
  `generate.py` copies, the recipes `explainer-data` and `explainer-confirm`, `just docs-build`, `.readthedocs.yaml`,
  `.gitattributes`, the step in `ci.yml`'s `docs` job and the amended NOTE of §2.6 (D5, D6, D15); done when
  `tests/tier1/validation/test_explainers.py` and `uv run just docs` pass. **Executor:** main
- [x] 14. The input and the two jobs in `.github/workflows/trial-fixture.yml`, naming no action beyond the two that its
  entry in `actions.lock` holds, the two studies and their base in `docs/explainers/`, and the amended §8.4.1 (D1,
  D5, D15, Q2, Q5); done when `tests/tier1/validation/test_explainers.py` passes over the workflow's triggers and both
  studies' plans, and the code and review say so for the rest. The job keeps its trigger by hand alone, though the main
  session starts it for the first set (RUL-0.1127-16). **Executor:** main
- [x] 15. Close part 3 (D9); done when it lands and its pull request is open, and the hand-back gives the main session what
  it needs to start the computation once the part's review has closed (*How the first pinned set is computed*;
  RUL-0.1127-16).
  **Executor:** main
- [x] 16. The viewer's host, state, label, table and refusal parts, the tools over the folder and the amended §7.1 and
  §7.6 (D4, D6, D7); done when `web/tests/explainers/host.test.ts` (new) passes, over the index of item 12's small study
  recorded in `web/tests/explainers/data/`. **Executor:** main
- [x] 17. The equations part, with the coupled switches read from the index (D2, D12, Q11); done when
  `web/tests/explainers/equations.test.ts` (new) passes. **Executor:** main
- [x] 18. The maps, profile, shares, currents and curve parts (D3, D14); done when
  `web/tests/explainers/drawings.test.ts` (new) passes. **Executor:** main
- [x] 19. Close part 4 with its design digest (`/np-gui`; Q7); done when it lands, its pull request is open, the digest
  is published and the `gui-reviewer`'s findings are fixed. **Executor:** main
- [x] 20. The two pages, the section's front page and its place in `mkdocs.yml`, on indexes exported from the trial (Q3; *The trial's index* below; their maps stay in the session's `docs/_generated/explainers/`),
  their static figures, a prose that says on which side the voltage is applied, what *cis* and *trans* are, that the salt is
  NaCl and which way a negative current flows, `docs/explore/**` in `.claude/scripts/user_docs_lint.py` and `.claude/rules/user-docs.md`, and
  the amended §8.1 (D1, D7); done when `uv run just docs` passes. **Executor:** main
- [x] 21. British spelling, links and alt texts across `docs/explore/`, by the workflow of
  `.claude/skills/np-docs-audit/SKILL.md`; done when `.claude/scripts/user_docs_lint.py` and
  `uv run .claude/scripts/links.py --anchors` pass. **Executor:** `general-purpose` on Haiku
- [x] 22. `docs/project/contributing.md` on adding an explainer, `docs/design/figures.md` on the interactive parts, the
  step in `phase.md` that every phase's close takes, the ruling record's sidecar, whose `open: WP0.1127` lines name the
  clause that holds each ruling by then, the knowledge notes on currents by term, on why diffusion is fixed and on the
  data's life, and the changelog note, which names the list of terms that changed, the identifiers and the line that a
  package's own model adds; done when `uv run just docs` passes. **Executor:** main
- [x] 23. Take in the computation with `uv run just explainer-data <run>`, commit both indexes and draw the
  static figures again (D5, D15); done when `explainers.py check` passes, `tests/tier1/validation/test_explainers.py`
  passes with its `ci` test, a site built after `fetch` shows both pages with their maps, and
  `uv run just explainer-confirm`, run once in the session's container, finds nothing worth a refresh. **Executor:**
  main
- [x] 24. Close part 5, the top of the stack; done when it lands and its pull request is open. **Executor:** main
- [x] 25. `README.md` and `docs/index.md` brought in line with the pages and the program, and an animated figure on both,
  drawn from the solved states of *Voltage and salt* (RUL-0.1127-25); done when
  `tests/tier1/validation/test_explainer_figure.py` and `figures.py --check`, with and without the maps, pass. Added on
  28 December 2026. **Executor:** session

**The trial's index (item 20).** Item 5's stored states are on the old wall, and those without the flow use logarithmic
variables, so none of them fits the pinned mesh or the study, and `joined` refuses a part solved on another mesh. The
states that replace them are solved, by the code of part 3, in `wp0.1127/wall/` of the common git directory: `files/`, as
`prepare` leaves it; `salt0/` to `salt3/`, the four jobs of *Voltage and salt*, which `explainers.py export` reads as they
are once the study's file is final; and `clicks/`, the first page's 28 states of `clicks.py`, solved by `near_sweeps`,
which item 20 exports for each voltage with `exported` and joins as a trial. Those four jobs give the second page in
full. On the first, nearly every combination of two or more switches reads as *not computed* until item 23, and the two
mesh checks are absent, 28 solves on the default mesh in about an hour. Item 20 either solves them, or states in the
trial's label that no mesh check stands behind it. If the folder is gone, all but the mesh checks take ten minutes again.

As built (item 20), with what the plan left open:

- **The section** is *Explore*, between *Getting started* and the user guide, and the home page has a button to it. Its
  front page says what both pages share: the pore, the salt, the sides, the sign of a current and what the numbers are
  worth.
- **Without a script** a page shows its figure, the label, and a table: every single switch and the presets on the
  first page, every voltage and salt on the second. `docs/scripts/explainer_pages.py` reads label and table from the
  index. `explainers.py pages` writes them between two marks of the page, as `take` and `confirm --record` do too, and
  `explainers.py check` fails where they are not the index's. So no computed number is typed by hand.
- **The figures** are `explainer-equations` and `explainer-voltage-and-salt` of `docs/scripts/figures.py`. After a new
  index they are drawn again by hand, and CI's `figures.py --check` fails until they are.
- **A clause's identifier** may be the text of a link to it on these pages, which `user_docs_lint.py` allows there
  alone.
- **A link of the prose to a state** leads the reader to the top of the figure. It led to its foot, where nothing seen
  had changed, because the links stand below a figure of 2,400 px.
- **The mesh checks** are left out of the trial, and its label says that no other mesh has checked it yet.

As built (item 22): the static figures are drawn for each index that is there, so a further page needs no line of code,
only the study's file, the page and the data. A study that a page cannot show, such as one with an axis of words or with
switches at more than six points, is refused by every command of `explainers.py`, before anything is
solved. A phase's close confirms the data in step 3 of `phase.md`, and `--record`
writes the version into the indexes and the pages. `docs/design/kernel.md` gains the row of `density_continuity`, which
its table of switches had missed since WP7.09.

As built (item 23), with what the data showed:

- **The label's bound** is rounded up, and says "less than 0.1%" wherever the largest change is under that. Rounded to the
  nearest it read "up to 0.05%" for 0.054%, and used "less than 0.1%" on the second page for 0.033%.
- **The prose** says that the label names two meshes, the first a coarse one that every number comes from. It no longer
  promises a place in the pore for each failed check, because half of the refusals have none, and its example of a check
  is the packing limit, which is met here, in place of a negative concentration, which is not.
- **The static figures** did not change, because the trial's numbers are the run's.
- **The version against which the data were confirmed** is not written into the indexes. A phase's close does that with
  `--record`, and until then each build prints the notice.

As built after part 5's review, on the author's marks on round 2 of the digest
([review](../../design/reviews/2026-12-28-explainers.md)):

- **Axes.** `docs/javascripts/explainers/axes.mjs` places the ticks of the curve, the slider, the maps' scale and colour
  bars and the profile, and `regular` in `docs/scripts/_figures/explainers.py` those of the static figures. The bars of
  the ions' currents have no axis, because each states its value beside it.
- **Idle parts.** `study.mjs` tells which switch leaves which without effect (`causes`, `quiets`, `effect`), from the
  index alone. The reason names the water only where that switch is what brings it to rest.
- **Words.** The three pages and the viewer's own sentences are rewritten. The sentences that the index holds wait for
  the next computation ([REV-0.1127-2](../../project/review/REV-0.1127-2.md)).
- **The dark screens.** Two dark shots of round 2 showed the light theme, because a page could read the previous shot's
  theme from the storage. `shoot.cjs` now has the browser clear it, and fails a shot whose page paints the other theme.
- **Limits of a study.** Any voltage is written with the digits that it has, and a study with switches may have six
  points of its axes (RUL-0.1127-23, RUL-0.1127-24).

Decided under the author's delegation, all clear: the bulk's value stands above its bar, the unit of a swept axis stands
in its title because its labels fill the axis, and an idle part's frame is drawn in ink.

As built after the screen review of the real pages ([outcomes](../../design/explainers/round-3/findings.md)):

- **Names in sentences.** `phrased` in `words.mjs` names the parts of the equations as a text does, from each mark's name
  and place in the index: "the momentum equation", "the salt and wall factors of the viscosity". A button keeps the
  registry's own name.
- **The front page's figure** is `pore-in-membrane` of `docs/scripts/figures.py`. `axisymmetric-domain` stays in the
  guide to meshes.
- **A drawing for a phone.** Each study has a second static figure, `explainer-<study>-narrow`, and `brand.css` shows
  one of the two by the page's width. A new page embeds four pictures in place of two.
- **Water without a voltage** still moves at up to 2.7 mm/s beside the wall in the data at 0 mV. The arrows leave such
  speeds out, and the colours show them. Whether that is the solver's error or the model's own circulation, from salt
  factors that differ between diffusivity and mobility, was not looked into then. It has been since, in part: the classical
  model has such a flow too, where the water must be at rest
  ([REV-0.1127-3](../../project/review/REV-0.1127-3.md)).

Decided under the delegation, all clear: a sentence in place of a radial axis; a tick in the lower half of the speed's
bar; dashed zero lines; the share of the page's speed below which no arrow is drawn, from the data at 0 mV; and one
sentence in place of the unit in each cell of the static table.

As built (item 25; [figure style](../../../docs/design/figures.md)):

- **The figure** is `voltage-sweep` of `docs/scripts/_figures/sweep.py`: 13 solved voltages at 0.15 M, up and down, 1.2 s
  each. A state's maps, voltage, current and marker are one group of the SVG, and one group is shown at a time. Wide and
  narrow, light and dark, 426 to 440 kB each, with still drawings of 62 to 66 kB.
- **Measured.** The pictures in the drawing differ from the canvases of the page in the same state by 1.2 of 255 at most
  on average, in all 13 states and both themes, against 4 to 39 for the maps of another state. In Chromium, Firefox and
  WebKit, under the content policy that GitHub sends with a file, the drawing plays inside a picture in the order of the
  states, and no frame seen in 34 s was other than one of the 13.
- **Reduced motion** is a rule inside the SVG. Chromium and Firefox apply the system's setting there, and not the one
  that a test emulates for the page. WebKit was not tried with the system's setting.
- **A theme chosen on GitHub** makes its script take the first `<source>` that names the theme, so the wide drawing comes
  first, and such a reader on a phone sees the wide one.
- **What the README had wrong** is that a single run gives the rectification, which takes a voltage sweep, and that the
  switches were those of the corrections alone. The heading *Validated physics* went, because validation is scheduled for
  `v0.13`.
- **The links** lead to `/en/latest/`, which Read the Docs builds from `main` and which its front address leads to.
- **Mended before round 3 was published.** Four figures of the documentation drew the membrane up to a chord, which left
  about 0.6 nm² of the model's membrane in the water's colour, in the fold at ClyA's foot. They now follow the outline, and a
  test holds the area against the region that the solver meshes. The sweep's axis labels have room, and its axes, like the
  ticks of the viewer's slider and colour bars, fill whole pixels. In the viewer, 42 of the 52 such ticks of
  the two pages lay between two at 1440 px, and now none does.
- **Changed in its review** ([report](../../code_reviews/wp0.1127-7.md)). Each drawing also holds a digest of the colours,
  ranges and arrow spacing that it was drawn with, and one drawn with others is not reused. The viewer's curve measures
  its labels, so its margins hold in any font.

Decided under the delegation, all clear: SVG over an animated WebP, which takes 0.93 to 1.34 MB for twice the
pixels of the page and blurs beyond them; no fade between states; the contour lines left out at this size; one curve alone; and the same picture
on the documentation's front page.

As built after round 3's marks ([review](../../design/reviews/2026-12-28-explainers.md)):

- **The README's figure interpolates** (RUL-0.1127-26, which replaces "no fade between states" above). It rests 1 s at
  each voltage and 2 s at each end, and moves in 0.6 s, so a loop takes 40.4 s. The next state's maps fade in over the
  present ones, the marker moves along the drawn line, and the numbers and the values at the axes fade out and in. The
  test reads the keyframes: it holds each state's numbers at full strength to that state's maps and marker, and each
  blend to neighbours.
- **Axes.** Every axis ends on a tick at both ends, and the selected point has its value on both axes of the curve.
  `opened` of `axes.mjs` widens a range that the figure chooses to the next division of its labelled step; `_opened` of
  `explainers.py` does it for the static figures, and `sweep.py` imports its parts. `radial` in `maps.mjs` and `_radii` in
  `sweep.py` draw the maps' distance axis.
- **Words.** COMSOL is named only where a reader needs it, and the front page's section is *Where to start*.
- **Measured.** The moving drawings are 453 to 466 kB and the still ones 68 to 71 kB, about 25 kB and 5 kB more than
  before. Stills at five times of the loop differ from Chromium's by 0.33 of 255 at most on average in Firefox and
  WebKit, the drawing plays inside a picture in all three, and reduced motion shows the still picture in Chromium and
  Firefox.

Decided under the delegation, all clear: fading the numbers rather than counting them; easing in and out; the current
axis's end on a division, unlabelled where it would collide; a colour bar's end value giving way to a regular one; a
current of 1000 pA or more without a decimal beside the live curve; its voltage labels 28 px apart instead of 34; the
distance axis labelled every 2 nm.

### Verification

| Test | Tier | Identifiers | Object and oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/physics/test_migration_term.py` | 1 | VER-133 (a) to (e), PHY-04, PHY-22, NUM-14 | A random state on `mesh_cylinder_pore`, with and without log variables: the assembled ion equations equal those of one term that holds both parts, as today's does, built in the test; without migration they equal that term's with its drift removed. With migration on, the solve's key is that of `test_model_interface.py`'s `SOLVE_HASHES`, a composed list's is the one it had, held as a digest, the equations and notes as written are today's, held as text in the test for the three models, the key is absent from the case's hash and the manifest gains no deviation; off, one deviation, and the ladder is refused. The three electrostatic models read a case without the key and refuse it off. A `v0.8` case and a `v0.8` physics model that list Nernst–Planck read with Migration, and a study and a model edited through `Project` are written with it. With migration, flow and steric flux off, `cell_peclet` is zero and each stabilisation slot vanishes | 10⁻¹² of the largest entry, round-off; exact elsewhere |
| `tests/tier1/solve/test_solution_state.py`, `tests/tier1/mesh/test_warm_start_descriptor.py` | 1 | VER-133 (g), VER-37 | The first file's solved state with `migration` taken out of its descriptor (`_with_descriptor`), as an earlier version wrote it, restores through `restore` and warm-starts with no difference named; the same record against a case with migration off is refused. Each leaf of a descriptor, the new one included, is in one of `SPACE_KEYS` and `OPERATOR_KEYS` | exact |
| `tests/tier2/physics/test_without_migration.py` | 2 | VER-133 (f), NUM-26, NUM-27 | `test_current_routes.py`'s pore with its wall charge, as a case under 150 mV, migration off, equal reservoirs, solved with the flow and without: every concentration is its bulk's, the water is at rest and the current is zero; `extract` gives no agreement, conductance or transport number, and with unequal reservoirs it still checks the routes. `pnp` without migration, with the term *Extra migration alone* of `test_installed_package.py`'s package, whose `_run` gains the switch and whose drift is half of migration's: `routes_checked` is true and the conductance is half of the Maxwell–Hall form, a third of that file's `target_S`; `undriven` is false with PHY-23's pair on | The case's nonlinear tolerance, 10⁻⁶ by default; the current is taken against the same pore's with migration on; the conductance at that file's `TOLERANCE` |
| `tests/tier1/sweep/test_sweep_cli.py`, `tests/tier1/physics/test_qoi.py` | 1 | VER-133 (h), NUM-27 | Two members at ±0.15 V, made as the first file's test of a trans-grounded pair makes its own, whose `routes_checked` is false: the dataset holds no ratio and one note that says why, and so where the two species' currents cancel to 10⁻⁶; otherwise the ratio as today. `slope_conductance` over an `undriven` stand-in gives null and calls no solver | exact |
| VER-62's and VER-80's stored walks | 2 | VER-62, VER-80 | The numbers recorded before the split | As stored |
| `tests/tier2/numerics/test_current_routes.py` | 2 | VER-130 (a), (b), NUM-23, NUM-24 | Two pores. The module's solved charged one, which has diffusion and migration alone, its ladder ending at rung 5; and a charged `epnp-ns` one at the validated defaults, flow, corrections and steric flux on, solved by a module fixture as `test_composed_models.py`'s `solved` does. On the second, *Diffusion*, *Migration*, *Steric flux* and *Advection* are each present for each ion and above 10⁻⁶ of the largest. On both: at each section and for each species, the terms and the stabilisation add up to `indicator_currents`, with stabilisation on and off; a registered test drift comes back under its own name | 10⁻¹⁰ of the largest term: round-off, taken against the largest because diffusion and migration nearly cancel |
| Same file | 2 | VER-130 (c), NUM-26 | One small pore from a supplied profile that reaches beyond the membrane, solved in a module fixture: every lumen section gives the run's current; a section above the mouth is refused, naming the wall's span; between the faces `lumen_currents` gives `section_currents`' numbers, and `RunData.section_currents` still refuses a section beyond a face | §5.3.1's nonlinear tolerance, as VER-114 (d) |
| `tests/tier1/physics/test_switchable_equations.py` | 1 | VER-131, PHY-10, FR-40 | For each coupled model: each control that is not `fixed` has a mark; each mark has a control or a factor; `willems2020_nacl` marks no wall factor on permittivity or density; with marks removed and factors folded the text is `written`'s; a term registered by the test appears by name; each mark of kind `held` or `fixed` has its reason | exact |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 (a) to (i) | A small study of an idealised pore, solved in a module fixture on its pinned mesh, as the job solves: the pinned case resolves with no key of the mesher left in it, and so does the pinned case of `clya.case.yaml`; a mesh check on a mesh of the study's own hash is refused by `prepare`, by `export` and by the index's reader; the planned states, and the state each combination points at, are the expected sets, with one switch that takes another with it, and a sweep starts those states from a neighbour; an index whose table disagrees with its coupled switches is refused; an axis is solved from the value that it starts at, and a refused state without a switch is tried from the next points; no invalid state is planned; a study over its budget is refused; a sample that contradicts its claim stops the export, and so does a failure that is neither a gate's nor a divergence; each of the five maps read back matches `field_at`, and rest reads as exactly zero; a forced gate failure comes back with its gate, value and place, a forced route disagreement with its value, and a forced divergence as not converged; a solve from scratch made twice counts as one start; a job without a solved state gives its refusals; a sample is held to its claim where the full model is refused; a map leaves out what its run does not hold; a wrong digest is refused; an index without each of its label fields in turn is refused; an edited study file fails `check`, and an edited solver file, an edited exporter and another locked version of `ngsolve` each give the notice alone; `confirm` solves its states with no notice standing; `confirm` reports nothing on the same tree, and a moved current, a changed status and a changed parameter each by name; `trial-fixture.yml` has no trigger but the manual one, and no other workflow names the computation; a registered term is exported with no change of code; a page's table without its script gives each state's own current. Marked `ci`: both committed indexes were computed by the workflow, so a ready pull request cannot carry a trial | One step of each byte scale; exact elsewhere |
| `web/tests/explainers/*.test.ts` | component | VER-132 (j) to (n) | The same small index, recorded: Tab reaches every name and Space switches it; a part that is off stays and is struck through; the coupled switch turns both off with its reason, and the other turns both on; a fixed part is no button and shows its reason; a state without a solution shows its words and empty maps, never the last ones, from a solved and from a refused state alike; an arrow's radial part is mirrored; an index with an unknown extra term draws it; missing maps say so; a refused state that the mesh check solved says so, with its current | exact |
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
| A section's current beyond the membrane on a screen | The author, who ruled against it at WP8.24 (RUL-8.24-2); the next workbench package can offer it if asked |
| The dielectric-gradient force and decrement as switches | A study of its own: they need the flow, exclude log variables, and failed positivity on this mesh |
| Why the advective share is 4 to 7% while switching the flow off moves the current by about 1% | Phase 12, as a review item; no page makes a claim on it |

### Open questions

**The author's:** none. Q11, Q12, Q14 and Q16 were asked on 28 December 2026 because each was close, and Q17 after
them, and all are ruled (RUL-0.1127-18 to RUL-0.1127-22), as are two limits of a study (RUL-0.1127-23, RUL-0.1127-24). All fourteen questions of the draft are ruled, and the rest of what was left is decided
under the delegation.

**Settled in item 5, by rules fixed before the trial.** All at −150 mV unless said, on `size_scale` 4. The numbers stand
in *Measured in the trial*.

- **Migration off,** eight states at each voltage that differ in every other switch. Each must return its bulk
  concentrations and zero current to the nonlinear tolerance, and the potential must depend on the permittivity's salt
  factor alone. The answer is exact, so a miss is a defect of the split: item 1 is reopened.
  > **Outcome — the claim stands.** In all 16 states each concentration is its bulk's to 7.5 × 10⁻¹⁷, the currents are at
  > most 1.1 × 10⁻²⁶ A, and the water's speed is at most 3.5 × 10⁻²⁷ in the solver's units. The potential differs by at
  > most 4.6 × 10⁻¹⁶ among the states that share a voltage and the permittivity's salt factor, and by 1.2% (−150 mV) and
  > 1.3% (+150 mV) where that factor changes.
- **Advection off,** 16 states with their partners. It stays a switch if at least three quarters of those that solve
  with advection on also solve without it. Otherwise density returns, and the report to the author opens with it, since
  RUL-0.1127-6 chose advection.
  > **Outcome — advection stays a switch.** All 13 states that solve with it solve without it, and the same three are
  > refused both ways. It moves the current by 0.4 to 1.5%.
- **Log variables,** 16 states that the prototype refused (the diffusivity's wall factor on, the mobility's off) and
  eight that solve. They are used for every state if they turn at least half of the refused ones into solved ones and
  move the current of the solved ones by less than the two-route tolerance of 10⁻³. Otherwise they stay where the flow
  is off.
  > **Outcome — log variables stay where the flow is off.** They solve none of the 16 refused states, and move the
  > current of three of the five states that solve both ways by more than 10⁻³, by 2.7 × 10⁻³ at most. The other three of
  > the eight had no partner to compare, because they are refused without log variables. The trial solved no state that
  > has migration on and the flow off, which the next rule makes good.
- **Log variables where the flow is off,** added after the trial and before the solves that it asks for. The rule above
  leaves them there without having tested it. Two states show why it matters, each solved both ways: they move the full
  model's current by 2.7 × 10⁻⁴ and the uncorrected model's by 2.2 × 10⁻³, where the flow itself moves the latter by
  4.6 × 10⁻³. A click on the flow would then show a change of discretisation beside the flow's own. All 64 distinct
  states without the flow are solved both ways at −150 mV. The study drops log variables if at least as many solve
  without them as with them, and keeps them otherwise.
  > **Outcome — log variables stay, and the page says so (Q12).** 45 of the 64 states solve with them and 44 without, the
  > one more being the mobility's salt factor off alone. They move the current of the 44 that solve both ways by a median
  > of 2.6 × 10⁻⁴ and at most 2.7 × 10⁻³, and that of 14 of them by more than 10⁻³. All 64 took 93 s on four workers
  > without them and 92 s with them.
  >
  > **Replaced on 28 December.** The author chose one method for every state (Q12), so no state uses log variables.
- **The default mesh.** If it reverses the order of two of those three switches whose effects differ by more than 5% of
  the current, the number on the page would mislead. Q6 says what follows.
  > **Outcome — no order reverses, and Q6 is not called on.** The rule covers the mobility's salt factor against each of
  > the other two. `size_scale` 4 refuses the full model without that factor, so the rule cannot be read there directly.
  > With log variables that mesh gives 38.80%, `size_scale` 2 gives 38.76% and the default mesh 38.78%, against at most
  > 8.6% for either of the others. Those two also keep their order on every mesh.
- **A switch that is refused alone,** added once the trial had been read and before the solves that it asks for. No rule
  above covers it. At −150 mV the full model with the mobility's salt factor off, and the full model with the mobility's
  wall factor off, are refused on `size_scale` 4, so two of the first clicks a reader can make show no result. The
  default mesh solves the first, so that refusal comes from the mesh and not from the model. Both are solved again on
  `size_scale` 2, with the full model and with the mobility's salt factor and the steric flux off together. The pinned
  set moves to `size_scale` 2 if that mesh solves the state without the mobility's salt factor, and if the 576 states of
  one voltage, at the time per state measured there, stay under half of the job's limit of 350 minutes on four workers.
  Otherwise the set stays on `size_scale` 4, and the page says beside such a refusal that the default mesh solves it.
  > **Outcome — the set stays on `size_scale` 4 (Q11).** `size_scale` 2 solves the full model without the mobility's salt
  > factor, so the first condition holds. The second does not. Four cold solves gave 173 minutes for one voltage by
  > their solver time and 187 by their wall time, too close to the limit of 175 to decide. The wall time of a sweep of
  > 16 states on four workers, as the job runs, was therefore made the deciding measure before that sweep started. It
  > took 391 s, so 576 states would take 235 minutes. That figure is high rather
  > than low, because the first state of so short a sweep runs alone; its 621 s of solver time would give 93 minutes on
  > four busy workers. `size_scale` 2 refuses the mobility's wall factor off alone too, so it would gain one of the two
  > clicks.
  >
  > **Replaced on 28 December.** The wall's element alone is halved, which gains the same click for a tenth more time
  > (Q15), and the other is ruled (Q11).
- **The salts of Q5 and the second page's label (Q9).** All four salts solve at ±150 mV, so none is replaced. The default
  mesh moves the full model by at most 0.11% at 1 M and 0.09% at 0.15 M, so Q9 stands as it is.

**Rehearsed in items 13 and 14,** before the author's answers, on the wall of the trial and on this machine with two or three workers, all of it thrown away: `prepare` (71 s; the
base's mesh has the bytes of the trial's), the 13 states of *Voltage and salt* at 0.15 M (all solved, 146 s of solver
time) with their export (42 s), the first page's claim (all 20 of its states solve, in 57 iterations at −150 mV and 44
at +150 mV; the samples at −150 mV agree with the states they equal to 4.5 × 10⁻¹⁵ of the full model), and 32 states of
four switches with their retries. At +150 mV the first state of each group (with the flow, without it, without
migration) solves from its like at −150 mV, and so do all 10 states of those groups that were tried. The second page's mesh check solves both of its
states in 12 minutes; from a cold start the one at +150 mV was refused.

**The job's time, by estimate,** each against the job's limit of 350 minutes, with four workers but for the mesh checks'
two, on this machine and the mesh of Q15:

| Job | States | Solver time | Wall time |
|---|---|---|---|
| *The equations at work*, one voltage | 442 | 2.6 h: 18 s for each of 384 with the flow, 35 s for each of some 50 retries, and what was measured without it | 40 minutes on four busy workers, 80 if they stand idle half of the time; the export 20 to 25 minutes more |
| *Voltage and salt*, one salt | 13 | 3 to 4 minutes, measured | 2 minutes, and 1 for the export |
| The first page's mesh check | 26 | 55 minutes: three cold solves of 415 s and 23 of 85 s | 30 to 55 minutes |
| The second page's mesh check | 2 | 12 minutes, measured | 12 minutes |

The longest job takes one to one and three quarter hours, so a runner three times slower would still finish. The eight
jobs come to about three to five hours, and `prepare` to a minute. Before the coupling and with the old wall, a voltage's
586 states were estimated at 3.9 h of solver time, with 41% of a hard sample refused; now some 6% are.

**Measured since,** in item 23: the job's time on a hosted runner, and that a change of machine alone moves no current in
the digits that an index keeps, so `confirm`'s 1% can be relied on (*Measured in the computation*).
