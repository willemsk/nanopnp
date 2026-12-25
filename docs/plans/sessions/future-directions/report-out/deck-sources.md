# Report-out of the future-directions spikes — the sources of the deck's storyboard

**Status:** written on 23 December 2026 with [deck.md](deck.md), under `brief-storyboard.md` at
`d27f25b` and `ruling-5.md`, and revised the same day under `ruling-7.md` at `d42eb19`,
`ruling-9.md` at `16b4263`, `ruling-10.md` at `58270f7`, `ruling-11.md` at `bed88d1`, `ruling-12.md`
at `fde31c3`, `ruling-13.md` at `28ba859` and `ruling-14.md` at `8f41432`, all on
`claude/festive-allen-gqh2w1`. Spike 4's rows were brought up to its result on 25 December 2026,
under `ruling-15.md` at `aa7bff5` on that branch. It traces the storyboard of the whole deck to
committed files. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## How to read the tables

- **One table for each slide,** under the slide's identifier. A row is one item of the slide's
  entry: its title, one numbered item of its words, a ruling, a depicted fact of its diagram, its
  text alternative, *What the viewer must grasp*, one passage of its notes, or a number.
- **What the deck says** gives a title, a fact or a number in full, and the first words of a longer
  item.
- **The source** names the sentence that the item retells. `report.md` is the report in this folder,
  approved at `ed83736`, since corrected in five statements and filled in for Spike 4, as its status
  says, and `figures.md` is the file in this folder, after the three corrections of ruling 6, the
  two of ruling 12, the two of the last check and Spike 4's three figures; their lines are given as
  `l.` or `ll.`. Where the item holds a number or a depicted fact, the row also names the committed
  file behind the report's sentence, with its commit and place, as [sources.md](sources.md) traces
  it. The data of a built figure, under `pages/data/`, are read on `claude/report-out-figures` at
  `ee4b99b`.
- **The files.** A path that starts with `spikes/` or names a note is relative to
  `docs/plans/sessions/future-directions/`, and a path under `knowledge/` or `README.md` is relative
  to the repository's root. A spike's `report.md` is read on the spike's branch at the commit given.
  Briefs, the overview and the notes are read on this branch at `7c190b1`. Spike 2b's `check.md` and
  the report-out's `ruling-1.md` are read on `claude/festive-allen-gqh2w1` at `3c4d132`, and
  `brief-storyboard.md` at `d27f25b`, by `git show`; nothing is merged.
- **A number row** lists the numbers of one source that the slide or its notes show. A number is a
  measured or computed quantity, a count or a limit. A date, an identifier, the number of a spike, a
  wave or a level, and the dimension in "1D" and "2D" are not numbers here, as in rule 5 of
  `brief.md`.
- **A count written as a word** ("three resistors", "two faults") has a number row where it is a
  count of the sources. Where it only counts what the slide itself lists, the row of its sentence
  covers it.
- **Rounding.** Where the deck shows fewer figures than its source, the note gives both.
- **Derived** marks a number that the writer computed from traced numbers. There are six: "more than
  forty times" on 5a-03, from 0.32 over 0.007; the bar of 78.1 % on 5b-04, from 100 less 21.9; the
  0.7 to 0.8 of a step on 5c-03, from two differences; the eleven of 12 on 2b-07, from the limit of
  0.90; the ends of the thin lines on 4-04, 0.77 and 1.35 times each cost; and the mouth at +3 nm on
  2b-01, from half the membrane's 6 nm.
- **Spike 4** is traced to the report's section on it, its brief and four rulings on this branch,
  its `report.md` and `results/analysis/` at `9d404b2`, and its `check.md` at `5c3efe9` on
  `claude/festive-allen-gqh2w1`. The report is the one corrected after the check, and the two agree.
  The spike's `notes.md` and its session's messages are not used.

## The opening

### 0-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | nanopnp computes how ions and water cross a nanopore | `README.md` at `7c190b1`, ll. 22–23 | — |
| Words 1 | From a pore, a salt and a … | `README.md` at `7c190b1`, ll. 28–32; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 47–49 | — |
| Words 2 | Its validated model is called v1, or … | `report.md`, l. 13; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 16–17 | "The full model" is the deck's name for v1 in Spikes 2, 2b and 3, where a cheaper model stands beside it |
| Fact F1 | A voltage across the membrane drives an ion current through the pore, and the conductance is that current over the voltage. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 47–49; `knowledge/02-electrokinetics-background/09-quantities-the-software-must-compute.md` at `7c190b1`, l. 24 | — |
| Fact F2 | The cation's share of the current, which is its transport number, and the water's flow rate are computed with the conductance. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 47–49 | — |
| Fact F3 | A charged wall holds more counter-ions than co-ions near it. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 86–87 | The Boltzmann factor of the double layer at a charged wall |
| Fact F4 | Cations and anions move in opposite directions under the field, and their electric currents add. | `knowledge/02-electrokinetics-background/09-quantities-the-software-must-compute.md` at `7c190b1`, ll. 24–25; `knowledge/01-physics-epnpns/derivations-of-the-epnpns-equations.md` at `7c190b1`, l. 69; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 95–97 | The drift in the flux has the sign of the ion's charge, so the two ions drift opposite ways, and the two conductances add |
| Fact F5 | With a negatively charged wall the water flows with the field, the way the cations move. | `knowledge/02-electrokinetics-background/04-electro-osmosis.md` at `7c190b1`, l. 42 | — |
| Fact F6 | The model is solved on a 2D cut that stands for a round pore by symmetry about its axis. | `README.md` at `7c190b1`, ll. 28–30 | — |
| Text alternative | A cut through a membrane with a … | Facts F1 to F6 of this slide | — |
| Grasp | nanopnp takes a pore, a salt and … | `README.md` at `7c190b1`, ll. 28–32 | — |
| Notes 1 | The model is called ePNP-NS: extended Poisson–Nernst–Planck … | `README.md` at `7c190b1`, ll. 23–24; ll. 28–30; `knowledge/02-electrokinetics-background/09-quantities-the-software-must-compute.md` at `7c190b1`, l. 29; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 48 | — |

### 0-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Eight spikes tested ideas before the plan is rewritten | `01-project-replan-input.md` at `7c190b1`, l. 36; `report.md`, ll. 35–46 | — |
| Words 1 | A spike is a short study that … | `01-project-replan-input.md` at `7c190b1`, l. 36; `00-overview.md` at `7c190b1`, ll. 97–101 | — |
| Words 2 | An independent checker then tried to break … | `report.md`, ll. 1357–1358 | — |
| Fact F1 | Each spike ran from a brief whose marks were registered before any solve, in a session of its own. | `report.md`, ll. 1347–1348 | — |
| Fact F2 | A fresh agent then checked each result, told to try to break it, and the overview lists an outcome only after that check. | `report.md`, ll. 1357–1361 | — |
| Fact F3 | A ruling of the author stands beside a verdict and changes none. | `report.md`, ll. 51–52; `brief.md`, ll. 164–165 | — |
| Fact F4 | The spikes deliver their measurements before the waves of the plan are planned. | `01-project-replan-input.md` at `7c190b1`, l. 36 | — |
| Text alternative | A chain of six steps from left … | Facts F1 to F4 of this slide | — |
| Grasp | Each spike is judged against marks fixed … | `report.md`, ll. 1347–1348; ll. 1357–1358 | — |
| Notes 1 | "Registered" means fixed in writing before any … | `report.md`, ll. 1347–1349; `00-overview.md` at `7c190b1`, ll. 5–6; `brief-storyboard.md` at `d27f25b`, ll. 119–125 | "The scientist who writes nanopnp" is the writer's plain explanation of "the author" |
| Number 1 | Eight spikes | `report.md`, ll. 37–46 | 0-02, title; 0-03. The front table's rows name Spikes 5a, 5b, 5c, 3, 2, 2b, 1 and 4; `brief-storyboard.md` at `d27f25b`, l. 61 has "the eight spikes" |

### 0-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Each spike serves a part of the plan | `report.md`, ll. 35–46 | The front table's first two columns |
| Words 1 | The deck takes the spikes in number … | `brief-storyboard.md` at `d27f25b`, l. 62 | — |
| Words 2 | Each part tells a problem, a proposal, … | `brief-storyboard.md` at `d27f25b`, ll. 62–71 | — |
| Fact F1 | Spike 3 bears on BD-1, the open pore's fields, in Wave 1, and Spikes 5a, 5b and 5c on Wave 1's free-energy model, coupled flux, further species, buffer and assembly. | `report.md`, ll. 37–42 | — |
| Fact F2 | Spikes 2 and 2b bear on the 1D pre-filter of Level 1 in Wave 2, and Spike 1 on Level 2, the adjoint gradient, in Wave 2b. | `report.md`, ll. 43–45 | — |
| Fact F3 | Spike 4 bears on MD-2, bulk electrolyte MD, in Wave 3. | `report.md`, l. 46 | — |
| Fact F4 | The cards' labels retell what each spike is about: the adjoint gradient for shape and charge; the 1D reduced model's ranking, at a cost of 0.46 ms; two repaired mouth terms; the force on an analyte; bulk electrolyte MD; v1's closures in one free-energy structure, so that the ions are in balance at rest; the ions' mutual friction; further species and the buffer. | `report.md`, l. 1050; l. 701; l. 748; l. 825; l. 514; l. 1153; ll. 14–16; ll. 118–120; ll. 311–314 | — |
| Fact F5 | The three boxes are the plan's waves: the first extends the electrolyte's physics and follows an analyte's motion, the second designs pores, and the third brings in molecular dynamics. | `01-project-replan-input.md` at `7c190b1`, ll. 37–39 | — |
| Text alternative | Three boxes stand for three parts of … | Facts F1 to F5 of this slide | — |
| Grasp | The eight spikes feed three parts of … | `report.md`, ll. 37–46 | Counted from the front table: Spikes 5a, 5b, 5c and 3 are Wave 1's |
| Notes 1 | The three boxes are the plan's Waves … | `01-project-replan-input.md` at `7c190b1`, l. 38; `report.md`, l. 47; `00-overview.md` at `7c190b1`, ll. 97–103; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 11–13; `brief-storyboard.md` at `d27f25b`, ll. 60–61 | — |
| Number 1 | 0.46 ms, shown as "fast" | `report.md`, l. 748; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49 | 0-03, the label of card 2. `spikes/spike-2-1d-rom/report.md`, *The marks*, the whole set |
| Number 2 | Eight spikes; three parts of the plan; four of them in the first | `report.md`, ll. 37–46 | 0-03, grasp, text alternative. Counts of the front table's rows |

## Spike 1 — gradients for design

### 1-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Sculpting a pore needs the slope in every parameter | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 12–14; `reverse-design-tier-b.md` at `7c190b1`, ll. 64–66 | — |
| Words 1 | A later design tool sculpts the wall … | `reverse-design-tier-b.md` at `7c190b1`, l. 64 | — |
| Words 2 | It needs a result's slope in every … | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 20–21; ll. 14–15 | — |
| Fact F1 | Level 2 sculpts a wall and its charge by gradients. | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 12–14 | — |
| Fact F2 | Level 2 has 20 to 200 or more parameters. | `reverse-design-tier-b.md` at `7c190b1`, l. 64 | — |
| Fact F3 | The model's wall-distance field is handed to the equations as a fixed field, so the shape derivative sees none of its dependence on the shape. | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 46–47 | — |
| Text alternative | A pore whose wall carries many small … | Facts F1 to F3 of this slide | — |
| Grasp | A gradient-based design tool needs a result's … | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 12–15 | — |
| Notes 1 | The tool is Level 2 of the … | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 11–15; ll. 23–28; ll. 46–47 | — |
| Number 1 | 20 to 200 or more parameters | `reverse-design-tier-b.md` at `7c190b1`, l. 64 | 1-01, words, diagram. |

### 1-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | One backward solve gives a result's slope in all parameters | `report.md`, ll. 1062–1063; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 78–80 | — |
| Words 1 | An adjoint is one extra solve, run … | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 37–38; ll. 78–80 | — |
| Words 2 | For the wall's shape it also runs … | `report.md`, ll. 1062–1063; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 41–42 | — |
| Fact F1 | A gradient is one transposed solve of the state and one transposed pass through the wall-distance chain for each quantity, whatever the number of parameters. | `report.md`, ll. 1062–1063; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 78–80 | — |
| Fact F2 | Five shape parameters, the radius and the membrane's thickness among them, and six charge parameters of the wall and of a ring were differentiated. | `report.md`, ll. 1060–1062; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 153–176 | — |
| Fact F3 | The base is a cylinder with a ring of fixed charge added in the membrane: −4 e, its centre 3.0 nm from the axis and 1.5 nm from the membrane's middle. | `report.md`, ll. 1058–1059; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 136–137 | — |
| Fact F4 | A shape parameter moves the mesh, and the wall-distance field depends on the shape. | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 41–47 | — |
| Fact F5 | A charge parameter enters the equations by the wall's charge or the ring's, and moves no mesh. | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 41–62 | — |
| Text alternative | A chain of five boxes: the shape … | Facts F1 to F5 of this slide | — |
| Grasp | One extra solve, run backwards, gives one … | `report.md`, ll. 1062–1063 | — |
| Notes 1 | The test compares the slopes with brute … | `report.md`, ll. 1058–1073; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 180–181 | — |
| Number 1 | 5 shape parameters; 6 charge parameters | `report.md`, ll. 1060–1062; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 153–176 | 1-02, diagram. |
| Number 2 | −4 e; 3.0 nm; 1.5 nm | `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 136–137 | 1-02, depicted fact. |
| Number 3 | Nine pores; one solve; three results; three states: 0.1 M at +100 and −100 mV, 1 M at +100 mV | `report.md`, ll. 1058–1060; l. 1072; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 129–134; ll. 263–264 | 1-02, notes. |

### 1-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Every slope matches a brute-force check | `report.md`, ll. 1082–1083; `figures.md`, l. 602 | — |
| Words 1 | Each slope was checked by nudging its … | `report.md`, ll. 1082–1083 | — |
| Words 2 | The worst error is 1.0 × 10⁻⁷; … | `report.md`, ll. 1067–1068; l. 1083 | — |
| Words 3 | A control without the distance step must … | `report.md`, ll. 1087–1088 | — |
| Grasp | The adjoint's slopes agree with brute-force differences … | `figures.md`, ll. 609–610 | — |
| Notes 1 | The 117 are 13 changes of the … | `report.md`, ll. 1082–1083; ll. 1117–1118; ll. 1103–1105; ll. 1087–1088; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 257–258 | — |
| Number 1 | 117 cases; 13 changes of the pore; three results; three states; 1.0 × 10⁻⁷ | `report.md`, ll. 1082–1083; `spikes/spike-1-adjoint/report.md` at `3dbeea8`, ll. 16–18 | 1-03, words, setting, notes. |
| Number 2 | The bound of 10⁻⁶ | `report.md`, l. 1068; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 257–258 | 1-03, words, setting. |
| Number 3 | 2.1 × 10⁻² at 0.1 M | `report.md`, ll. 1087–1088; `spikes/spike-1-adjoint/report.md` at `3dbeea8`, l. 41 | 1-03, words, notes. |
| Number 4 | 2.2 × 10⁻⁷ | `report.md`, l. 1118; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 88–90 | 1-03, notes. |
| Number 5 | 11 parameters, six of charge and five of shape; two states; 1.4 × 10⁻¹² | `report.md`, ll. 1104–1105; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 10–12 | 1-03, notes. |

### 1-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The slope follows pores that are meshed afresh | `report.md`, ll. 1055–1056; `figures.md`, ll. 621–622 | — |
| Words 1 | Nine radii and nine thicknesses, 17 pores … | `report.md`, ll. 1094–1096; `spikes/spike-1-adjoint/check.md` at `7c190b1`, l. 26 | — |
| Words 2 | Along the radius the adjoint's slope lies … | `report.md`, ll. 1084–1085; l. 1072 | — |
| Words 3 | Along the thickness the test can tell … | `report.md`, ll. 1111–1114 | — |
| Grasp | The adjoint's slope agrees with the slope … | `figures.md`, ll. 621–622 | — |
| Notes 1 | The unchanged pore is one of the … | `report.md`, ll. 1094–1096; ll. 1111–1114; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, l. 263 | — |
| Number 1 | Nine radii and nine thicknesses; 17 pores; 2 %; 0.1 M and +100 mV | `report.md`, l. 1072; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, l. 263; `spikes/spike-1-adjoint/check.md` at `7c190b1`, l. 26 | 1-04, words, setting, notes. |
| Number 2 | 0.019 %; 0.16 % | `report.md`, ll. 1084–1085; `spikes/spike-1-adjoint/report.md` at `3dbeea8`, ll. 57–59 | 1-04, words, notes. |
| Number 3 | 0.57 %; 0.96 %; about 1 % | `report.md`, ll. 1113–1114; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 82–83 | 1-04, words, notes. |

### 1-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The wall's shape matters most near the pore's two rims | `figures.md`, ll. 687–689; `report.md`, ll. 1142–1144 | — |
| Words 1 | One adjoint solve gives the current's slope … | `figures.md`, ll. 664–665 | — |
| Words 2 | At 0.1 M about half the shape's … | `report.md`, ll. 1142–1144 | — |
| Words 3 | where the values are the mesh's as … | `report.md`, ll. 1100–1101 | — |
| Text alternative | Two curves along the pore's wall change … | `figures.md`, ll. 687–691 | — |
| Grasp | The current responds most to moving the … | `figures.md`, ll. 681–682; ll. 689–690 | — |
| Notes 1 | An illustration solved for the report, not … | `figures.md`, l. 675; l. 683; ll. 690–691; `report.md`, ll. 1133–1134; ll. 1142–1144 | "A rule that smooths the computed displacement" is the writer's plain words for the smoothing metric |
| Number 1 | −100, −50, 0, +50 and +100 mV at 0.1 M; 1 M and +100 mV | `figures.md`, l. 672; `spikes/spike-1-adjoint/brief.md` at `7c190b1`, ll. 132–134 | 1-05, setting, notes. |
| Number 2 | 0.5 nm; about half at 0.1 M; 17 %; 31 % and 67 % at 1 M | `report.md`, ll. 1133–1134; ll. 1142–1143; `spikes/spike-1-adjoint/report.md` at `3dbeea8`, ll. 243–250; l. 405 | 1-05, words, notes. |
| Number 3 | The wall from −3 to +3 nm; 0.2 nm, where the upper scale ends | `report.md`, ll. 1058–1059 | 1-05, setting. The scale's end is the drawing's own |

### 1-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Gradients for design are feasible | `report.md`, l. 1052 | — |
| Words 1 | The gradient is feasible, and Level 2, … | `report.md`, l. 1052; l. 1140 | — |
| Words 2 | The independent check upheld it, at about … | `report.md`, ll. 1103–1104; ll. 1115–1116 | — |
| Words 3 | Main limit: one straight pore; no curved … | `report.md`, l. 45 | — |
| Grasp | An exact gradient can be had for … | `report.md`, l. 45; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 66–70 | — |
| Notes 1 | The 0.67 is against an undamped solve, … | `report.md`, ll. 1115–1116; ll. 1126–1127; ll. 1141–1144; ll. 1149–1151; ll. 1104–1108 | — |
| Registered words | "feasible. Level 2 may be planned". | `brief.md`, l. 153; `report.md`, l. 1052 | — |
| Number 1 | 0.67 of a solve | `report.md`, l. 1116; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 84–87 | 1-06, words. It corrects 0.40 as an optimiser's budget |
| Number 2 | Three questions | `report.md`, l. 1141 | 1-06, notes. |
| Number 3 | 1.02 × 10⁻¹⁰; 10⁻¹⁰ | `report.md`, ll. 1104–1105; `spikes/spike-1-adjoint/check.md` at `7c190b1`, ll. 49–53 | 1-06, notes. |

## Spike 2 — a fast 1D model as a first sieve

### 2-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | A design search could use a cheap first sieve | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 9–10; ll. 17–18 | — |
| Words 1 | A design tool in nanopnp's next plan … | `reverse-design-tier-b.md` at `7c190b1`, ll. 58–60 | — |
| Words 2 | A cheap model could discard candidates before … | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 16–18 | — |
| Fact F1 | An optimiser may discard candidates on the 1D model alone, before the full model is solved for them. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 17–18 | — |
| Fact F2 | A full solve takes seconds for a coarse cylinder and tens of minutes for a ClyA reference case. | `reverse-design-tier-b.md` at `7c190b1`, ll. 71–72 | — |
| Text alternative | A row of candidate pores falls through … | Facts F1 and F2 of this slide | — |
| Grasp | A cheap model can serve as a … | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 16–18 | — |
| Notes 1 | The plan is nanopnp's plan for the … | `reverse-design-tier-b.md` at `7c190b1`, ll. 58–59; ll. 71–72; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 9–10; ll. 18–20 | — |
| Number 1 | 3 to 15 parameters | `reverse-design-tier-b.md` at `7c190b1`, l. 58 | 2-01, notes. |

### 2-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The 1D model gives each ion three resistors | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 95–97; ll. 16–17; `knowledge/02-electrokinetics-background/08-access-resistance-and-conductance.md` at `7c190b1`, l. 19 | — |
| Words 1 | Each mouth adds an access resistance: the … | `knowledge/02-electrokinetics-background/08-access-resistance-and-conductance.md` at `7c190b1`, ll. 19–20 | — |
| Words 2 | Each ion gets a chain of its … | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 95–96; `report.md`, ll. 717–718 | — |
| Fact F1 | Each ion's conductance in the pore's interior stands in series with that ion's own mouth resistance, and the two ions' conductances add. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 95–97; `report.md`, ll. 717–718 | — |
| Fact F2 | A mouth's resistance is the access resistance at that ion's bulk conductivity. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 95–96 | — |
| Fact F3 | Inside the pore the ions follow the radial Poisson–Boltzmann profile of a charged cylinder, which gives each ion's conductance per length. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 86–87; ll. 93–94 | — |
| Fact F4 | A pore's total resistance is its interior's and two access resistances in series. | `knowledge/02-electrokinetics-background/08-access-resistance-and-conductance.md` at `7c190b1`, l. 19 | — |
| Text alternative | The pore with two chains of resistors … | Facts F1 to F4 of this slide | — |
| Grasp | The 1D model treats the pore's interior … | `report.md`, ll. 717–718 | — |
| Notes 1 | Nothing in the model is fitted. Three … | `report.md`, ll. 714–717; l. 739; ll. 705–706 | — |
| Number 1 | Three resistors in a chain; three versions | `knowledge/02-electrokinetics-background/08-access-resistance-and-conductance.md` at `7c190b1`, l. 19; `report.md`, ll. 714–715; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 86–107 | 2-02, title, notes. One resistor for the interior and one for each of the two mouths |

### 2-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Test one: both models must rank 450 pores alike | `report.md`, ll. 711–713; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 18–19 | — |
| Words 1 | The full model is the reference; its … | `report.md`, l. 711; l. 735; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 67–70 | — |
| Words 2 | Ranked: the conductance over its bulk value, … | `report.md`, ll. 713–714; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 81–82; ll. 125–126 | The formula holds the pore's length and radius and the salt's bulk conductivity, and no wall charge |
| Words 3 | Rank agreement: 1 is the same order, … | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 126–127 | The plain reading of Spearman's ρ, the brief's measure of rank agreement, which runs from −1 to 1 |
| Fact F1 | The set is a full factorial of 450 pores: five concentrations of NaCl from 0.01 to 1 M, six radii from 0.5 to 5 nm, five wall charges and three thicknesses. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 38–41; `report.md`, ll. 711–713 | — |
| Fact F2 | A group is one concentration and one radius, 15 pores, so the grid has 30 groups. | `report.md`, l. 718; `figures.md`, l. 442 | — |
| Fact F3 | A group is scored where the reference's values span at least five reference errors, and the marks were registered before any reference solve. | `report.md`, ll. 718–720; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 123–125 | — |
| Fact F4 | The ranking test asks a rank agreement of the conductance over its bulk value of at least 0.90 over all pores, 0.80 in the median scored group and 0.50 in every scored group. | `report.md`, ll. 723–724; ll. 875–876; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 146 | — |
| Fact F5 | The measure compares the order of the pores in the two models. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 18–19 | — |
| Text alternative | A grid of 30 groups of pores, … | Facts F1 to F5 of this slide | — |
| Grasp | The first test asks whether the 1D … | `report.md`, ll. 723–724; ll. 875–876 | — |
| Notes 1 | The full model is v1, every correction … | `report.md`, ll. 711–714; ll. 718–720; l. 735; ll. 873–874; l. 703; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 30–31; ll. 81–82; ll. 67–69 | — |
| Number 1 | 450; +50 mV | `report.md`, ll. 711–712; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 33–34 | 2-03, title, notes. |
| Number 2 | 0.01 to 1 M; 0.5 to 5 nm; five, six, five and three levels | `report.md`, ll. 712–713; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 38–41 | 2-03, fact F1. |
| Number 3 | 15 pores in a group; 30 groups; five pores drawn in a column | `report.md`, l. 718; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 123; `figures.md`, l. 442 | 2-03, diagram. The five pores of the two columns are only drawn |
| Number 4 | 0.90; 0.80; 0.50 | `report.md`, ll. 723–724; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 146 | 2-03, diagram. |
| Number 5 | 5 reference errors; 1 %; 1 nm | `report.md`, l. 719; l. 735; l. 703; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 123–125; ll. 64–70; l. 158 | 2-03, diagram, notes. |
| Number 6 | The scale from −1 through 0 to 1 | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 126–127 | 2-03, words, diagram. The range of Spearman's ρ; the lowest group of the spike's own result is 0.093, and of Spike 2b's control −0.146 |

### 2-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Test two: a filter must keep the best designs | `report.md`, ll. 727–728 | — |
| Words 1 | Recall is the number of kept pores … | `report.md`, ll. 727–728; ll. 888–889; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 139–140 | — |
| Words 2 | Near-best: at most one reference error below … | `report.md`, ll. 889–890; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 137–138 | — |
| Words 3 | The test asks a recall of 0.90 … | `report.md`, ll. 727–728 | — |
| Fact F1 | The filter keeps three tenths of the designs and must recall the best tenth, with a mean recall of at least 0.90 and a regret of at most 0.05. | `report.md`, ll. 727–728; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 136–140 | — |
| Fact F2 | Three goals count: the largest conductance over its bulk value, the largest transport number, and the largest transport number among the designs whose conductance is at least the median. | `report.md`, ll. 728–730; ll. 878–880 | — |
| Fact F3 | Recall counts the kept designs that are best or near-best, over the number of the best, and is capped at 1; a near-best design lies no more than one reference error below the last of the best. | `report.md`, ll. 888–890; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 137–140 | — |
| Fact F4 | The transport number is the cation's share of the current. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 48 | — |
| Text alternative | Twenty pores are listed twice: in the … | Facts F1 to F4 of this slide | — |
| Grasp | The second test asks whether a filter … | `report.md`, ll. 727–728; ll. 888–890 | — |
| Notes 1 | Recall is capped at 1. For the … | `report.md`, ll. 888–890; ll. 727–735; l. 878; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 140–142 | — |
| Number 1 | Three tenths; the best tenth; 0.90; a regret of at most 0.05 | `report.md`, ll. 727–728; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 136–140; l. 149 | 2-04, words, diagram, fact F1. |
| Number 2 | 20 pores drawn, two marked best and six kept; the drawn recall of 1 best and 1 near-best over 2 best | `report.md`, l. 727 | 2-04, diagram. The 20 pores are only drawn; two and six of them are a tenth and three tenths, and one best and one near-best pore kept, over two best, give a recall of 1 |
| Number 3 | 0.005 | `report.md`, ll. 889–890; l. 894 | 2-04, notes. |
| Number 4 | Three goals that count, and a fourth that does not; three further marks | `report.md`, ll. 728–735; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 134–136 | 2-04, diagram, notes. |

### 2-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The 1D model misranks the conductance of wide pores | `figures.md`, l. 422; `report.md`, l. 749 | — |
| Words 1 | The conductance over its bulk value misses … | `report.md`, l. 749; ll. 747–748; `figures.md`, ll. 432–433 | "Overall" is over all pores together, as in the limits of 2-03 |
| Words 2 | Recall is 0.76, short of 0.90, for … | `report.md`, ll. 743–744; ll. 728–730 | — |
| Text alternative | A grid of 30 groups, by salt … | `figures.md`, ll. 442–443; ll. 434–435; `report.md`, ll. 744–749 | — |
| Grasp | Over all pores together the 1D model … | `report.md`, ll. 747–749; `figures.md`, ll. 432–433 | — |
| Notes 1 | Overall, the cation's share ranks at 0.996 … | `report.md`, ll. 738–745; ll. 747–748; ll. 728–730; ll. 789–790 | — |
| Number 1 | 5 of 28 scored groups; 3.5 and 5 nm; the floor of 0.50; 30 groups, two not scored | `report.md`, l. 749; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 16–17; `figures.md`, ll. 434–435; l. 442 | 2-05, words, setting, text alternative. |
| Number 2 | 0.996; 0.997, pooled over all pores; 0.46 ms | `report.md`, ll. 747–748; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49 | 2-05, notes. |
| Number 3 | 0.76 and the limit of 0.90, for the fourth objective on all pores | `report.md`, ll. 743–744; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49 | 2-05, words. |
| Number 4 | 0.938, 0.864, 0.093; the limits 0.90, 0.80, 0.50 | `report.md`, ll. 743–744; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 146 | 2-05, text alternative, notes. |
| Number 5 | 0.874, 0.705, 0.093; 0.80 | `report.md`, l. 745; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 61 | 2-05, notes. |
| Number 6 | 1 nm; 5 reference errors | `report.md`, l. 703; l. 719; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 123–125 | 2-05, setting, text alternative. |

### 2-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Charged pores at low salt conduct too little in 1D | `figures.md`, ll. 447–448; `report.md`, ll. 750–751 | — |
| Words 1 | Ringed points, of strongest wall charge, fall … | `figures.md`, l. 453; `report.md`, ll. 758–759 | — |
| Words 2 | An exploratory diagnosis, made after the scores … | `report.md`, ll. 750–751; ll. 804–805 | — |
| Grasp | For strongly charged pores at low salt … | `figures.md`, ll. 447–448; `report.md`, ll. 750–751 | — |
| Notes 1 | The diagnosis splits each pore's resistance into … | `report.md`, ll. 750–751; ll. 804–806 | — |
| Number 1 | 2.7 times | `report.md`, l. 751; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 22–23; l. 117 | 2-06, words, notes. A diagnosis written after the scores were seen: `spikes/spike-2-1d-rom/report.md`, *Departures*, 6, ll. 271–272 |
| Number 2 | −0.1 C/m²; three thicknesses | `report.md`, ll. 712–713; l. 804; `figures.md`, l. 452; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 40–41 | 2-06, setting, notes. |

### 2-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The independent check traced the failure to the mouths | `report.md`, l. 770 | — |
| Words 1 | The check reproduced every score; no reference … | `report.md`, ll. 767–768 | — |
| Words 2 | The fault is in the mouths: part … | `report.md`, ll. 770–777 | — |
| Fact F1 | The model gives each ion a series of its own with bulk electrolyte at the mouths, so a pore that carries Na⁺ alone gets 2.55 times the uncharged mouth resistance. | `report.md`, ll. 771–773; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 51–52 | — |
| Fact F2 | That the term lacks the double layer's conduction near the mouths is the session's reading and the wording the parent session takes; the check says that the counter-ion's cloud at the mouths supports that reading and does not prove it. | `report.md`, ll. 773–777 | — |
| Fact F3 | The counter-ion's cloud spills out of the pore at the mouths. | `report.md`, ll. 792–793; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 89–90 | — |
| Text alternative | The pore with its two chains of … | Facts F1 to F3 of this slide | — |
| Grasp | The check confirmed the failure and placed … | `report.md`, ll. 766–770 | — |
| Notes 1 | The 2.55 follows from the chain for … | `report.md`, ll. 770–777; ll. 750–751 | — |
| Number 1 | 2.55 times | `report.md`, l. 772; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 51–52 | 2-07, diagram, notes. |
| Number 2 | 2.7 times, measured | `report.md`, l. 751; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 117 | 2-07, would mislead, notes. |

### 2-08

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | One chain for both ions would have passed, afterwards | `report.md`, ll. 780–781 | — |
| Words 1 | Exploratory: the check tried one chain for … | `report.md`, ll. 780–781; `figures.md`, ll. 466–468 | — |
| Words 2 | It meets every mark and cannot carry … | `report.md`, l. 780 | — |
| Words 3 | Its conductance is too high for 98 … | `report.md`, ll. 782–783 | — |
| Words 4 | The tables show rank agreement. | `report.md`, ll. 723–724; ll. 781–782 | — |
| Fact F1 | On the whole set the third version's ranking test gives 0.938, 0.864 and 0.093. | `report.md`, l. 744; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49 | — |
| Fact F2 | With one series for the total current it gives 0.975, 0.907 and 0.629 on the whole set. | `report.md`, ll. 781–782; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, l. 60 | — |
| Fact F3 | The limits are 0.90 for all pores together, 0.80 for the median group and 0.50 for the lowest. | `report.md`, l. 743; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 146 | — |
| Fact F4 | The variant lies outside the brief and was tried after the reference was seen. | `report.md`, ll. 780–781 | — |
| Text alternative | Two circuits side by side. The left … | Facts F1 to F4 of this slide | — |
| Grasp | One chain for the total current would … | `report.md`, ll. 780–781 | — |
| Notes 1 | The numbers are the rank agreement of … | `report.md`, ll. 781–784 | — |
| Number 1 | 0.938, 0.864, 0.093; limits 0.90, 0.80, 0.50; 450 pores | `report.md`, ll. 743–744; l. 711; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 49; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 146 | 2-08, diagram, text alternative. |
| Number 2 | 0.975, 0.907, 0.629 | `report.md`, ll. 781–782; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, l. 60 | 2-08, diagram, text alternative. The session confirms: `spikes/spike-2-1d-rom/report.md` at `9e12d25`, l. 355 |
| Number 3 | 98 % | `report.md`, ll. 782–783; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 366–368 | 2-08, words. |

### 2-09

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The 1D model failed its registered test | `report.md`, l. 703; l. 738 | — |
| Words 1 | It failed on the whole set of … | `report.md`, l. 703 | — |
| Words 2 | This alone gives no 1D sieve; the … | `report.md`, ll. 815–817; ll. 1044–1045 | — |
| Words 3 | Main limit: its mouths are at fault, … | `report.md`, l. 43 | — |
| Grasp | The 1D model as the brief defined … | `report.md`, l. 43; ll. 783–784 | — |
| Notes 1 | Nanopnp's author gave no ruling on this … | `report.md`, l. 43; ll. 801–802; ll. 820–823 | — |
| Registered words | "fail" on both ranges, "the whole set … | `brief.md`, l. 154; `report.md`, l. 703 | — |
| Number 1 | 450; 1 nm; +50 mV | `report.md`, l. 711; l. 703; l. 801; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 33–34; l. 158 | 2-09, words, notes, registered words. |
| Number 2 | 0.98; 0.97 | `report.md`, ll. 821–822; `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 30–31; ll. 160–161 | 2-09, notes. |

## Spike 2b — the 1D model with repaired mouths

### 2b-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The counter-ions spill out of the pore's mouth | `report.md`, ll. 837–838; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 45 | — |
| Words 1 | Spike 2's model assumes bulk electrolyte outside … | `report.md`, ll. 761–763 | — |
| Words 2 | At low salt, the ion cloud of … | `figures.md`, ll. 510–511; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 45–48; `report.md`, ll. 761–762 | — |
| Text alternative | As the wall charge rises from zero … | `figures.md`, ll. 516–518; ll. 491–492 | — |
| Grasp | Counter-ions crowd the mouths of a charged … | `figures.md`, ll. 484–485 | — |
| Notes 1 | An illustration solved for the report, not … | `figures.md`, ll. 488–490; ll. 507–510; `report.md`, ll. 763–764 | — |
| Number 1 | +3 nm, where the mouth lies | `figures.md`, ll. 488–489 | 2b-01, setting. Half of the membrane's 6 nm from the pore's middle |
| Number 2 | About 3.9 nm; 9 nm either way | `build.md` at `89e5d1b`, ll. 181–185 | 2b-01, setting. |
| Number 3 | Nine wall charges, from zero to −0.1 C/m² | `figures.md`, ll. 491–493 | 2b-01, setting, text alternative. |
| Number 4 | 1 nm; 6 nm; 0.01 M; +50 mV | `figures.md`, ll. 488–490; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 38–41 | 2b-01, notes. |
| Number 5 | 360 new pores | `report.md`, l. 853; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 124–126 | 2b-01, notes. |
| Number 6 | 20 to 29 times | `report.md`, l. 793; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 89–90 | 2b-01, notes. |

### 2b-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Salt carried by the water was counted as conduction | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 49; `report.md`, ll. 838–839 | — |
| Words 1 | In a wide pore the water carries … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 50–51 | — |
| Words 2 | Spike 2's model counts each as conduction … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 51–53 | — |
| Words 3 | It wrongly ranks a strongly charged wide … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 52–53 | — |
| Fact F1 | In a wide pore at 0.1 M and above, the electro-osmotic flow moves bulk salt. | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 50 | — |
| Fact F2 | The cation's conductance per length rises and the anion's falls by the same amount, and the two cancel in the current. | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 50–51 | — |
| Fact F3 | A series for each ion puts each half against that ion's mouths, where they no longer cancel. | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 51–53; `report.md`, ll. 838–839 | — |
| Text alternative | A wide pore with water flowing through … | Facts F1 to F3 of this slide | — |
| Grasp | The 1D model counts the salt that … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 49–54 | — |
| Notes 1 | The 1D model counts the charge that … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 49–54; `report.md`, ll. 777–778 | — |
| Number 1 | 0.1 M and above | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 50 | 2b-02, diagram. |

### 2b-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Repair W1: one chain for the total current | `report.md`, l. 843 | — |
| Words 1 | W1 is the chain Spike 2's check … | `report.md`, ll. 843–846 | — |
| Words 2 | No ion then meets the mouths alone: … | `report.md`, ll. 771–773; ll. 843–844; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 50–51; ll. 77–78; l. 70 | The mouths of W1 are the uncharged pore's, with both ions together, which is what the 2.55 is measured against. W1's one series takes the sum of the two ions' conductances in the lumen, in which the carried salt's two halves cancel |
| Fact F1 | W1 is one series for the total current: the pore's interior with mouths that conduct as bulk electrolyte does, with both ions together. | `report.md`, ll. 843–844; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 77–78 | — |
| Text alternative | The pore with one chain of three … | Fact F1 of this slide | — |
| Grasp | W1 treats the total current as one … | `report.md`, ll. 843–844 | — |
| Notes 1 | W1 and W2 are the names that … | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 50–51; l. 77; `report.md`, ll. 20–22; ll. 843–846 | — |
| Number 1 | 2.55 | `report.md`, l. 772; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 51–52 | 2b-03, words. |

### 2b-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Repair W2: mouths that follow each ion's concentration | `report.md`, ll. 847–849 | — |
| Words 1 | W2 keeps a chain for each ion. | `report.md`, l. 847 | — |
| Words 2 | For the ion cloud, each mouth takes … | `report.md`, ll. 847–850 | — |
| Words 3 | This pore is one that W2 was … | `figures.md`, l. 507 | — |
| Grasp | W2 lets each mouth conduct at a … | `report.md`, ll. 847–850 | — |
| Notes 1 | W2 repairs the two faults of the … | `report.md`, ll. 836–839; ll. 848–850; `figures.md`, ll. 499–501; ll. 507–511 | — |
| Number 1 | About 3.7 nm; 9 nm either way | `build.md` at `89e5d1b`, ll. 181–185 | 2b-04, setting. |
| Number 2 | 360 | `report.md`, l. 853; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 124–126 | 2b-04, notes. |
| Number 3 | 20 to 29 times | `report.md`, l. 793; `spikes/spike-2-1d-rom/check.md` at `7c190b1`, ll. 89–90 | 2b-04, notes. |
| Number 4 | Two faults | `report.md`, l. 836; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 42–43 | 2b-04, notes. |

### 2b-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The repairs were tested on pores not seen before | `report.md`, ll. 832–833 | — |
| Words 1 | Both repairs were chosen with Spike 2's … | `report.md`, ll. 852–853 | — |
| Words 2 | The test is 360 new cylinders at … | `report.md`, ll. 853–855; l. 866 | — |
| Fact F1 | Spike 2's levels of concentration and radius. | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 38–39 | — |
| Fact F2 | Spike 2b's levels of concentration and radius. | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 130–131 | — |
| Fact F3 | No concentration is one of Spike 2's, and every level lies at or between levels that Spike 2 solved. | `report.md`, ll. 855–857 | — |
| Fact F4 | The block has 48 pores with a membrane of 20 nm or a wall charge of −0.15 C/m², beyond Spike 2's ranges, and is scored apart. | `report.md`, ll. 861–862; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 139–142 | — |
| Fact F5 | The two ranges are all pores and radii of 1 nm and above. | `report.md`, l. 866; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 158 | — |
| Text alternative | A chart of salt concentration against pore … | Facts F1 to F5 of this slide | — |
| Grasp | The repairs are scored on new pores, … | `report.md`, ll. 852–857 | — |
| Notes 1 | Every new level lies at or between … | `report.md`, ll. 855–864; ll. 925–926 | — |
| Number 1 | 450; 360; four concentrations; 48; 20 nm; −0.15 C/m² | `report.md`, ll. 852–862; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 126–133; ll. 139–142 | 2b-05, words, diagram. |
| Number 2 | The levels 0.01, 0.03, 0.1, 0.3 and 1 M; 0.5, 0.75, 1, 2, 3.5 and 5 nm | `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 38–39 | 2b-05, diagram. |
| Number 3 | The levels 0.02, 0.06, 0.2 and 0.6 M; 0.6, 0.85, 1.5, 2.5, 4 and 5 nm | `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 130–131; `report.md`, ll. 854–855 | 2b-05, diagram. |
| Number 4 | 1 nm; two tests; two ranges | `report.md`, l. 828; l. 866; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 158 | 2b-05, words, diagram. |

### 2b-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Both repairs rank the pores; Spike 2's model fails again | `report.md`, ll. 914–915; `figures.md`, ll. 527–528 | — |
| Words 1 | Ranking conductance over its bulk value, both … | `figures.md`, ll. 540–541; `report.md`, ll. 875–876; ll. 906–908 | — |
| Words 2 | Where charging a pore raises the full … | `report.md`, ll. 915–916 | — |
| Grasp | The two repairs rank the conductance in … | `report.md`, ll. 914–915; `figures.md`, ll. 540–541 | — |
| Notes 1 | The floor is a rank agreement of … | `report.md`, ll. 906–917; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 129–133 | 72 is 4 concentrations by 6 radii by 3 thicknesses, the pores of the new set at one wall charge |
| Number 1 | The floor of 0.50; −0.146 | `report.md`, ll. 905–910; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 218; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, l. 49 | 2b-06, setting, notes. |
| Number 2 | 0 to −0.1 C/m²; 71 of 72; 28, one and none | `report.md`, ll. 915–916; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 196–197 | 2b-06, words, notes. |
| Number 3 | 0.718; 0.854 | `report.md`, ll. 906–908; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 47–48 | 2b-06, notes. |

### 2b-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | With a hard threshold, W2 loses some best designs | `report.md`, ll. 918–922 | — |
| Words 1 | Goal: the largest cation's share among pores … | `report.md`, ll. 878–887; ll. 921–922 | — |
| Words 2 | On all pores W2 just meets the … | `report.md`, ll. 918–919; l. 908 | — |
| Words 3 | From 1 nm up it keeps 9 … | `report.md`, l. 919; l. 909 | — |
| Ruling 1 | 23 December 2026, nanopnp's author, at the … | `report.md`, ll. 1038–1039 | — |
| Fact F1 | On all pores W2 keeps 17 of the 20 best designs and one near-best design, a recall of 0.90. | `report.md`, ll. 918–919; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 69–72 | — |
| Fact F2 | At 1 nm and above it keeps 9 of 12, a recall of 0.75. | `report.md`, l. 919; l. 909; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 21–22 | — |
| Fact F3 | The limit on the mean recall is 0.90, which is 18 of 20 on all pores; of 12, eleven are needed. | `report.md`, ll. 891–892; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 221 | — |
| Fact F4 | W1's recall is 1.00 on both ranges. | `report.md`, ll. 906–907; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, l. 47 | — |
| Fact F5 | With the model admitting at 0.8 of its own median, a level the brief fixed outside the verdict, W1 and W2 keep every best design on both ranges. | `report.md`, ll. 896–897; ll. 923–924; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 83–89 | — |
| Text alternative | Two rows of dots stand for the … | Facts F1 to F5 of this slide | — |
| Grasp | W2 loses a few of the best … | `report.md`, ll. 918–924 | — |
| Notes 1 | The 20 best are five at each … | `report.md`, ll. 883–890; ll. 920–922; ll. 989–990 | — |
| Number 1 | 17 of 20; one near-best; 0.90; 9 of 12 | `report.md`, ll. 918–919; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 69–73; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, l. 22 | 2b-07, words, diagram. The report's first "18 of the 20 best designs" is withdrawn: `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 424–426 |
| Number 2 | 20 best and 12 best designs; five at each of four concentrations; the limit at 18 of 20 and at 11 of 12 | `report.md`, ll. 884–885; ll. 891–892; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, l. 22 | 2b-07, diagram, notes. Ten of 12 is 0.83 and misses 0.90, and eleven of 12 is 0.92 |
| Number 3 | 0.75; the limit of 0.90; 1.00 for W1 | `report.md`, ll. 905–909; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 59–60 | 2b-07, diagram. |
| Number 4 | 0.8 of the median | `report.md`, ll. 896–897; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 245–248 | 2b-07, diagram, notes. |
| Number 5 | −0.1 C/m²; 0.02 or 0.06 M; 1 nm | `report.md`, l. 919; ll. 920–921; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 166–168 | 2b-07, notes, words. |

### 2b-08

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | W2 also predicts the conductance; W1 only ranks it | `report.md`, l. 927 | — |
| Words 1 | No test judges these errors. | `report.md`, l. 927 | — |
| Words 2 | W1's conductance is too high for all … | `report.md`, ll. 931–932 | — |
| Words 3 | W2's is more than 20 % off … | `report.md`, ll. 927–928 | — |
| Text alternative | A scatter of each pore's conductance in … | `figures.md`, ll. 586–589; `report.md`, ll. 927–932 | — |
| Grasp | W2's conductance is within 20 % of … | `report.md`, ll. 927–932 | — |
| Notes 1 | W1's conductance is too high by a … | `report.md`, ll. 928–932; ll. 986–987 | — |
| Number 1 | 360; 15 %; a factor of 2.1 | `report.md`, ll. 931–932; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 23–24 | 2b-08, words, notes. |
| Number 2 | 20 %; 9 %; a factor of 1.68; 0.6 nm; 2 %; none in the block; 0.051; the 95th percentile | `report.md`, ll. 927–931; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 153–158 | 2b-08, words, notes. |
| Number 3 | 1 nm; −0.1 C/m²; 0.8 of the median | `report.md`, l. 929; ll. 896–897; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 158; `figures.md`, l. 452 | 2b-08, setting, notes. |

### 2b-09

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | At the measured reference error, neither repair passes | `report.md`, l. 957; ll. 829–830 | — |
| Words 1 | A smaller reference error makes both tests … | `report.md`, ll. 873–874; ll. 889–890 | — |
| Words 2 | Two more groups are then scored; in … | `report.md`, ll. 971–973 | — |
| Words 3 | The near-best design that W2 kept no … | `report.md`, ll. 977–979; l. 956 | — |
| Grasp | The passes depend on the reference error … | `report.md`, ll. 942–943; ll. 829–830 | — |
| Notes 1 | The spike measured the error by solving … | `report.md`, ll. 945–950; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 103–106; ll. 288–294; `report.md`, ll. 872–874; l. 917; ll. 977–979; ll. 962–963 | — |
| Number 1 | 0.454; 0.85 | `report.md`, ll. 955–957; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 172–180; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 386–390 | 2b-09, words. |
| Number 2 | 1 %; 0.005 | `report.md`, l. 894; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 169–170 | 2b-09, setting, notes. |
| Number 3 | At most 0.16 %; 0.00005 or less, taken as 0.0002 | `report.md`, ll. 948–949; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 381–383 | 2b-09, setting, notes. |
| Number 4 | Five reference errors; two groups | `report.md`, ll. 873–874; l. 917; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 193–195; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 56–57 | 2b-09, words, notes. |
| Number 5 | 0.0031, in the cation's share; the eighteenth design | `report.md`, ll. 977–979; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 69–73 | 2b-09, notes. |
| Number 6 | 1 nm | `report.md`, l. 952; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, l. 158 | 2b-09, setting. |

### 2b-10

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The passes rest on the reference error the brief assumed | `report.md`, ll. 829–830; ll. 942–943 | — |
| Words 1 | The passes also held in the block … | `report.md`, ll. 27–28; ll. 925–926 | — |
| Words 2 | The author's ruling takes W2 with a … | `report.md`, ll. 57–59; ll. 896–897; ll. 1044–1046 | — |
| Words 3 | Neither repair's pass is unqualified. | `report.md`, ll. 966–967 | — |
| Ruling 1 | 23 December 2026, the author: "W2, tolerant … | `report.md`, ll. 1040–1041; `ruling-1.md` at `3c4d132`, ll. 46–48 | — |
| Fact F1 | W1 is classed "pass" on both ranges. | `report.md`, l. 827; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 9–12 | — |
| Fact F2 | W2 is classed "pass" on the whole set and "fail", "on M4's fourth objective", on radii of 1 nm and above. | `report.md`, ll. 827–828 | — |
| Fact F3 | Spike 2's model, the control, is classed "fail" on both ranges. | `report.md`, ll. 828–829 | — |
| Fact F4 | The passes hold at the registered nominal reference error; at the measured error W1 misses the ranking test's floor and W2 misses the filter test. | `report.md`, ll. 829–830 | — |
| Fact F5 | With both errors as measured, in a row computed after the independent check, W1 fails the ranking test and W2 the filter test on both ranges. | `report.md`, ll. 952–957; `figures.md`, ll. 558–559 | — |
| Text alternative | A table of three models by two … | Facts F1 to F5 of this slide | — |
| Grasp | Both repairs pass as registered where Spike … | `report.md`, ll. 827–830 | — |
| Notes 1 | V3 is the brief's name for Spike … | `report.md`, ll. 20–28; l. 1043 | — |
| Registered words | W1: "pass", "and outside the ranges", on … | `ruling-1.md` at `3c4d132`, ll. 36–44; `report.md`, ll. 827–830 | — |
| Number 1 | 1 nm; the floor of 0.50 | `report.md`, l. 828; l. 24; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 9–12; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, l. 218 | 2b-10, diagram, notes. |
| Number 2 | 0.8 of the median | `report.md`, ll. 896–897; `spikes/spike-2b-mouth-terms/brief.md` at `7c190b1`, ll. 245–248 | 2b-10, words. |
| Number 3 | Three models; two ranges | `report.md`, ll. 827–829; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 9–12 | 2b-10, diagram. |

### 2b-11

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The plan filters with W2, at a lowered conductance threshold | `report.md`, ll. 1044–1046 | The lowered threshold is the tolerant one of the ruling, 0.8 of the model's median |
| Words 1 | On both ranges W2's three ranking scores … | `report.md`, ll. 1018–1020; ll. 906–909 | The three scores are the rank agreement on all scored pores together, in the median group and in the lowest |
| Words 2 | At a hard threshold W1 recalls 1.00; … | `report.md`, ll. 906–909; ll. 1020–1021 | W2's 0.90 is on all pores and its 0.75 at radii of 1 nm and above. A recall of 1.00 is not every best design kept: on all pores W1 loses one of the 20, and a near-best design covers it (`spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 427–428) |
| Words 3 | Main limit: uniformly charged cylinders to 0.6 … | `report.md`, ll. 1047–1048 | — |
| Ruling 1 | 23 December 2026, the author: "W2, tolerant … | `report.md`, ll. 1040–1041; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 201–215 | — |
| Ruling 2 | The author's reason: W2's one failed mark … | `ruling-13.md` at `28ba859`, ll. 16–21; `report.md`, ll. 923–924; l. 957; ll. 971–973; `figures.md`, ll. 558–559 | — |
| Grasp | W2 ranks the conductance over its bulk … | `report.md`, ll. 1018–1021; l. 927; ll. 1042–1048 | — |
| Notes 1 | On all pores, W2 against W1: 0.991 … | `report.md`, l. 906; ll. 908–909; ll. 1021–1023; ll. 1044–1046 | — |
| Number 1 | 0.991, 0.952, 0.854; 0.980, 0.898, 0.718, on the whole set | `report.md`, ll. 906–908; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 47–48 | 2b-11, notes. |
| Number 2 | 1.00; 0.90 and 0.75; 1 nm | `report.md`, ll. 906–909; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 47–48; ll. 59–60 | 2b-11, words, notes. |
| Number 3 | 0.454; the floor of 0.50 | `report.md`, ll. 971–973; l. 905; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 172–180 | 2b-11, the author's reason. |
| Number 4 | 0.001 to 0.004; 0.74 and 0.80 ms | `report.md`, ll. 1021–1023; `spikes/spike-2b-mouth-terms/report.md` at `271764f`, ll. 47–48 | 2b-11, notes. 0.998 less 0.997, 0.996 less 0.993, 0.993 less 0.989; the same on both ranges, ll. 59–60 |
| Number 5 | 0.6 M; 0.8 of the median | `report.md`, ll. 1046–1048; `spikes/spike-2b-mouth-terms/check.md` at `3c4d132`, ll. 211–215 | 2b-11, words, notes. |

## Spike 3 — the force on an analyte from the empty pore

### 3-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Each analyte position costs one full solve | `report.md`, ll. 515–516 | — |
| Words 1 | A planned tool follows an analyte, the … | `report.md`, ll. 514–515 | — |
| Words 2 | One full solve gives one position, one … | `report.md`, ll. 515–516 | — |
| Fact F1 | BD-1 needs the force on an analyte at each axial position, and the current with the analyte there, for every bias and analyte charge. | `report.md`, ll. 514–515; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 15–16 | — |
| Fact F2 | One solve with the analyte embedded gives one position at one bias and one charge. | `report.md`, ll. 515–516; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 16–17 | — |
| Text alternative | A pore with a sphere, the analyte, … | Facts F1 and F2 of this slide | — |
| Grasp | Mapping the force on an analyte by … | `report.md`, ll. 514–516 | — |
| Notes 1 | The tool is BD-1, in Wave 1 … | `01-project-replan-input.md` at `7c190b1`, l. 37; `report.md`, ll. 517–519 | — |
| Number 1 | 0.3, the note's guess | `report.md`, l. 518; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 18–19 | 3-01, notes. |

### 3-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Proposal: read the force off the empty pore | `report.md`, ll. 516–518 | — |
| Words 1 | Solve the empty pore once, then one … | `report.md`, ll. 516–518 | — |
| Words 2 | One force route averages flow and field … | `report.md`, ll. 532–536 | — |
| Words 3 | Current comes from the volume blocked. | `report.md`, ll. 537–539 | — |
| Fact F1 | The first force route is the sphere's drag times the sum of two averages over the volume that the sphere would occupy: the open pore's axial velocity, and the sphere's free mobility times the open pore's axial field. | `report.md`, ll. 532–534; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 97–98 | — |
| Fact F2 | Each route uses the open pore's solution and a unit Stokes solve that gives the sphere's drag at each position. With a voltage of +50 mV and a negative wall the flow's part points along the field and the charge's part of a negative sphere against it. | `report.md`, ll. 528–529; ll. 595–597; `pages/data/I3-1.json` at `ee4b99b` | The signs are those of the forces at +50 mV with −4 e in the figure's data: at the centre, at a ratio of 0.2, the flow's part is positive and the charge's negative |
| Fact F3 | The current's routes raise the pore's resistance by the volume that the sphere excludes, as it is or multiplied by 3/2, the factor by which a small insulating sphere distorts a uniform field. | `report.md`, ll. 537–539; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 102–107 | — |
| Text alternative | The empty pore with its water flow … | Facts F1 to F3 of this slide | — |
| Grasp | The cheap route solves the empty pore … | `report.md`, ll. 516–518 | — |
| Notes 1 | Each position needs the sphere's drag, from … | `report.md`, ll. 528–539 | — |
| Number 1 | The factor of 3/2 | `report.md`, l. 538; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 106–107 | 3-02, diagram, notes. |
| Number 2 | A voltage of +50 mV; a ratio near 0.3, where the two parts nearly cancel | `report.md`, ll. 595–597; ll. 524–525 | 3-02, depicted fact, *What carries meaning*. |

### 3-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The test: 360 full solves, five analyte sizes | `report.md`, l. 521; ll. 523–524 | — |
| Words 1 | A sphere's size is its ratio: its … | `report.md`, l. 17 | — |
| Words 2 | Force summed along the axis is an … | `report.md`, ll. 541–542; ll. 545–547 | — |
| Words 3 | The estimated drop in current must agree … | `report.md`, ll. 553–554 | — |
| Fact F1 | The pore is a cylinder of radius 4.5 nm through a 13 nm membrane, with a wall charge of −0.02 C/m², in 0.3 M NaCl. | `report.md`, ll. 522–523; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 36–37 | — |
| Fact F2 | Five ratios were run: 0.1, 0.2, 0.3, 0.5 and 0.7, which are radii of 0.45 to 3.15 nm. | `report.md`, ll. 523–524; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 45 | — |
| Fact F3 | The sphere's centre sat at fifteen positions on the axis, from −14 to +14 nm. | `report.md`, ll. 521–522; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 46 | — |
| Fact F4 | The five conditions are +50 mV with 0, −4 and −8 e, and −4 e at +25 and at +100 mV. | `report.md`, ll. 524–525; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 47 | — |
| Fact F5 | The reference is 360 blocked-pore solves. | `report.md`, l. 521; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 49–50 | — |
| Text alternative | The pore drawn to scale, 4.5 nm … | Facts F1 to F5 of this slide | — |
| Grasp | The empty-pore route is judged against 360 … | `report.md`, ll. 545–546 | — |
| Notes 1 | In each condition the landscape's limit is … | `report.md`, ll. 545–547; ll. 553–556; ll. 560–565; ll. 524–525 | — |
| Number 1 | 360; fifteen positions, 0, ±2, ±4, ±5.5, ±6.5, ±7.5, ±10 and ±14 nm; −14 to +14 nm | `report.md`, ll. 521–522; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 46–50 | 3-03, title, diagram. |
| Number 2 | 4.5 nm; 13 nm; −0.02 C/m²; 0.3 M | `report.md`, ll. 522–523; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 36–37 | 3-03, diagram, depicted fact. |
| Number 3 | 0.1, 0.2, 0.3, 0.5 and 0.7; radii of 0.45 to 3.15 nm | `report.md`, ll. 523–524; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 45 | 3-03, diagram, depicted fact. |
| Number 4 | +50 mV with 0, −4 and −8 e; −4 e at +25 and +100 mV; −8 e left out at 0.1 | `report.md`, ll. 524–525; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 47–49 | 3-03, diagram, notes. |
| Number 5 | 0.5 kT; 1 kT; 0.1 kT; half the largest size | `report.md`, ll. 546–547; l. 560; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 135; ll. 141–145 | 3-03, words, notes. |
| Number 6 | A fifth; 2 %; 0.4 % | `report.md`, ll. 553–555 | 3-03, words, notes. |

### 3-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | On this pore the force routes hold up to 0.2 | `report.md`, ll. 575–578; ll. 683–684 | — |
| Words 1 | At ratios of 0.1 and 0.2 every … | `report.md`, ll. 587–588; `figures.md`, ll. 366–367 | — |
| Words 2 | At 0.3 one case lies above its … | `report.md`, ll. 595–597 | — |
| Words 3 | At 0.5 and 0.7 cases fail. | `report.md`, ll. 590–591 | — |
| Grasp | On this pore the force from the … | `figures.md`, ll. 350–351 | — |
| Notes 1 | The error grows with the voltage and … | `report.md`, ll. 631–638; ll. 595–597; l. 560; ll. 601–602 | — |
| Number 1 | 0.2 and 0.3 as the force routes' crossover | `report.md`, ll. 577–578; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 11–16 | 3-04, title, words. |
| Number 2 | 0.011 kT; the floor of 0.5 kT; the band of 0.1 kT | `report.md`, ll. 595–597; l. 560; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 146–150 | 3-04, words, notes, setting. |
| Number 3 | 0.76 kT at 0.1, at +100 mV with −4 e | `report.md`, ll. 636–637; l. 587; `spikes/spike-3-open-pore-route/check.md` at `7c190b1`, ll. 48–53 | 3-04, notes. |
| Number 4 | The ratios 0.1, 0.5 and 0.7 | `report.md`, ll. 587–591; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, l. 45 | 3-04, words. |

### 3-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The flow's part is right, the charge's part too large | `report.md`, ll. 598–600; `figures.md`, ll. 406–407 | — |
| Words 1 | The first route's flow part is right … | `report.md`, ll. 598–599 | — |
| Words 2 | The charge's part, summed right through the … | `report.md`, ll. 599–600; l. 542 | — |
| Text alternative | Two pairs of curves along the pore … | `report.md`, ll. 598–600; ll. 535–536; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 288–301 | — |
| Grasp | The empty pore gives the water's drag … | `report.md`, ll. 598–600 | — |
| Notes 1 | The flow's part is the force on … | `report.md`, ll. 535–536; ll. 598–605; ll. 645–647 | — |
| Number 1 | 0.034 kT; 6 to 10 %; 40 % at 0.7 | `report.md`, ll. 599–600; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 23–25 | 3-05, words. |
| Number 2 | The status of the two parts | `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 150–152; `report.md`, ll. 545–546 | 3-05, visual, setting. |
| Number 3 | 20 % at 0.5 | `report.md`, l. 600; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 296–297 | 3-05, text alternative. |
| Number 4 | +16 % at 0.3; +45 % at 0.5; +190 % at 0.7 | `report.md`, ll. 645–646; `spikes/spike-3-open-pore-route/check.md` at `7c190b1`, ll. 59–62 | 3-05, notes. |
| Number 5 | 6 to 14 % up to 0.3 | `report.md`, ll. 603–605; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 27–29 | 3-05, notes. |
| Number 6 | The settings: 0.1 to 0.7; +50 mV; no charge, −4 and −8 e; not solved in parts, +25 and +100 mV | `report.md`, ll. 523–525; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 45–47 | 3-05, setting, left out. |

### 3-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | A charged analyte changes the current beyond its volume | `report.md`, ll. 612–613 | — |
| Words 1 | For an uncharged sphere, blocked volume times … | `report.md`, ll. 609–611; ll. 538–539 | — |
| Words 2 | A small charged sphere raises the current … | `report.md`, ll. 613–614 | — |
| Words 3 | Outside the mouths neither estimate sees the … | `report.md`, ll. 620–621 | — |
| Text alternative | Curves of the drop in current along … | `figures.md`, ll. 391–393; `report.md`, ll. 610–611 | — |
| Grasp | Inside the pore the blocked volume times … | `figures.md`, ll. 372–373; `report.md`, ll. 607–612 | — |
| Notes 1 | At the centre, up to 0.5, the … | `report.md`, ll. 609–611; ll. 614–616; ll. 621–622; ll. 698–699; l. 672 | — |
| Number 1 | The factor of 3/2 | `report.md`, l. 538; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 106–107 | 3-06, words, setting, notes. |
| Number 2 | 0.60 to 0.68 up to 0.5, the blocked volume alone | `report.md`, ll. 610–611 | 3-06, text alternative, notes. |
| Number 3 | 0.21 to 0.33 %; −4 e at +50 mV; five ratios; 0.1 and 0.3, the panels | `report.md`, ll. 613–616; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 541–543 | 3-06, notes. |
| Number 4 | 10 nm; 2.7 % at 0.7 | `report.md`, ll. 621–622; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 269–270 | 3-06, notes. |

### 3-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Force from the empty pore up to 0.2; current not | `report.md`, l. 512 | — |
| Words 1 | The force can be had from the … | `report.md`, l. 512 | — |
| Words 2 | The independent check upheld this. | `report.md`, l. 632 | — |
| Words 3 | Main limit: this 0.2 belongs to one … | `report.md`, l. 42 | — |
| Grasp | The empty pore gives the force for … | `report.md`, l. 512 | — |
| Notes 1 | The verdict takes every voltage and charge … | `report.md`, ll. 545–553; ll. 610–612; l. 672; l. 42; ll. 617–620; ll. 572–574 | — |
| Registered words | "Force: up to a ratio of 0.2, … | `brief.md`, l. 152; `00-overview.md` at `7c190b1`, l. 114 | — |
| Number 1 | 0.2; 0.3 | `report.md`, l. 512; `00-overview.md` at `7c190b1`, l. 114 | 3-07, title, words, registered words. The spike's report gives ranges: `spikes/spike-3-open-pore-route/report.md` at `87110b6`, *In brief*, ll. 11–16 |
| Number 2 | The factor of 3/2 | `report.md`, l. 538; `spikes/spike-3-open-pore-route/brief.md` at `7c190b1`, ll. 106–107 | 3-07, notes. |
| Number 3 | None to 0.1; 0.1; 0.49 %; +50 mV | `report.md`, ll. 617–619; ll. 579–580; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 224–226 | 3-07, notes. |

### 3-08

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The plan may use the empty pore within limits | `report.md`, l. 42 | — |
| Words 1 | Up to 0.2 the force may come … | `report.md`, l. 42; ll. 679–680 | — |
| Words 2 | Beyond that, and for a charged analyte's … | `report.md`, l. 42 | — |
| Words 3 | Provisional until the model's forces are validated. | `report.md`, l. 42; ll. 663–664 | — |
| Grasp | The plan may take the force from … | `report.md`, ll. 679–686 | — |
| Notes 1 | How far the route reaches in voltage, … | `report.md`, ll. 87–88; ll. 680–691; l. 671; ll. 684–685; l. 47 | — |
| Number 1 | 0.2; 0.7 | `report.md`, l. 42; l. 690; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 382–384 | 3-08, words, notes. |
| Number 2 | −8 e; 1 kT; +70 mV | `report.md`, l. 88; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 377–379 | 3-08, notes. |

## Spike 4 — a salt solution by molecular dynamics

### 4-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Molecular dynamics could supply the salt's bulk properties | `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 10–15; `report.md`, ll. 1167–1168 | — |
| Words 1 | A later part of nanopnp's next plan … | `report.md`, l. 46; `01-project-replan-input.md` at `7c190b1`, l. 39 | — |
| Words 2 | Not known: its cost in GPU time, … | `report.md`, ll. 1166–1168 | — |
| Fact F1 | The spike is the calibration of MD-2, bulk electrolyte molecular dynamics, which gates Wave 3. | `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 10–12; `report.md`, l. 46 | — |
| Fact F2 | The bulk properties compared with v1's corrections file are the density, each ion's diffusivity, the conductivity, the transport number and the permittivity. | `report.md`, ll. 1186–1189 | — |
| Fact F3 | The spike asks how long a trajectory each bulk property needs for a stated standard error, and which of two force fields returns the properties that v1's corrections file was fitted to. | `report.md`, ll. 1166–1168; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 23–25 | — |
| Text alternative | A box of water molecules and ions, … | Facts F1 to F3 of this slide | — |
| Grasp | Molecular dynamics could compute the salt properties … | `report.md`, ll. 1165–1169 | — |
| Notes 1 | A force field is the set of … | `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 29–30; `report.md`, ll. 1166–1167 | The two definitions are the writer's plain explanations of the report's terms |

### 4-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | A pilot on rented GPUs, run unattended | `report.md`, ll. 1165–1166 | — |
| Words 1 | NaCl at 0.1 and 1 mol/kg is … | `report.md`, ll. 1165–1167 | — |
| Words 2 | One scales its ions' charges down. A … | `report.md`, ll. 1168–1169; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 93–94 | — |
| Fact F1 | The pilot runs NaCl at 0.1 and 1 mol/kg. | `report.md`, l. 1165; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 16–17 | — |
| Fact F2 | Two force fields are compared: one with scaled-charge ions, which the author ruled to be Madrid-Transport, and one with unscaled ions. | `report.md`, ll. 1167–1168; ll. 1319–1320; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 108–111 | — |
| Fact F3 | A charged wall tests how far a double layer changes when scaled-charge ions meet unscaled wall charges. The wall's charge is negative. | `report.md`, ll. 1168–1169; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 26–27; l. 297 | — |
| Fact F4 | The runs are made unattended by a cloud session on rented GPUs, for hours at a time. | `report.md`, ll. 1165–1166 | — |
| Text alternative | Two boxes of salt solution, at 0.1 … | Facts F1 to F4 of this slide | — |
| Grasp | The pilot simulates NaCl at two concentrations … | `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 15–17 | — |
| Notes 1 | The pilot is smaller than what the … | `report.md`, ll. 105–106 | — |
| Number 1 | 0.1 and 1 mol/kg; 2 M | `report.md`, l. 1165; l. 105; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 16–17; l. 359 | 4-02, words, diagram, notes. |

### 4-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Four questions, each with a mark fixed beforehand | `report.md`, ll. 1165–1176 | — |
| Words 1 | Plumbing: a 2-hour run survives, restarts and … | `report.md`, ll. 1178–1179 | — |
| Words 2 | Cost: GPU hours for each property. | `report.md`, ll. 1182–1183 | — |
| Words 3 | Calibration: each property within a band of … | `report.md`, l. 1186 | — |
| Words 4 | Wall: does the share of its charge … | `report.md`, ll. 1191–1192; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 308–316 | — |
| Fact F1 | The plumbing's mark: a run of 2 hours survives, restarts and is retrieved, and a watchdog releases a silent runtime. | `report.md`, ll. 1178–1179; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 57–58 | — |
| Fact F2 | The cost is classed as cheap at 50 T4-hours or less, rentable up to 500 and cluster above. | `report.md`, ll. 1182–1183 | — |
| Fact F3 | The calibration's bands are 0.5 % for the density, 10 % for each ion's diffusivity, and 10 % at 1 mol/kg and 15 % at 0.1 mol/kg for the conductivity. | `report.md`, ll. 1186–1188 | — |
| Fact F4 | The wall is classed as *distorts*, *does not distort at this charge* or *undecided*, on a threshold of 0.15 for the relative change in the share of the wall's charge that the ions near it cancel, between whole and scaled wall charges. | `report.md`, ll. 1191–1192; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 308–316 | — |
| Text alternative | Four cards, one for each question. The … | Facts F1 to F4 of this slide | — |
| Grasp | The pilot answers four questions, on plumbing, … | `report.md`, ll. 1171–1316 | — |
| Notes 1 | Two more marks test the set-up: each … | `report.md`, ll. 1178–1189; l. 1374; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, l. 215; l. 309 | — |
| Number 1 | 2 hours | `report.md`, l. 1178; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, l. 77 | 4-03, words. |
| Number 2 | 50 and 500 T4-hours | `report.md`, ll. 1182–1183; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 249–252 | 4-03, diagram. |
| Number 3 | 0.5 %; 10 %; 10 % and 15 %; 0.04 and 0.05; 1 and 0.1 mol/kg | `report.md`, ll. 1186–1191; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 264–268 | 4-03, diagram, notes. |
| Number 4 | The threshold of 0.15 | `report.md`, l. 1192; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 314–315 | 4-03, words. |

### 4-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Colab held, and each cost measured is cheap or rentable | `report.md`, ll. 1197–1198; l. 46; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 9–10 | — |
| Words 1 | Without a line of code run at … | `report.md`, ll. 1197–1198; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 13–15; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 45–46 | The line of code is the source's kernel call: `spikes/spike-4-md-calibration/ruling-1.md` at `7c190b1`, ll. 34–35 |
| Words 2 | Bulk properties and friction: cheap at 1 … | `report.md`, l. 46 | — |
| Words 3 | The viscosity has no class. | `report.md`, l. 46 | — |
| Text alternative | Four rows of two points on a … | `report.md`, ll. 1206–1207; `figures.md`, l. 762 | — |
| Grasp | Molecular dynamics can run unattended on Colab's … | `report.md`, l. 46; l. 1206 | — |
| Notes 1 | A poll is a regular look at … | `report.md`, ll. 1183–1185; ll. 1210–1211; ll. 1200–1201; l. 1175; ll. 1270–1271 | — |
| Number 1 | 50.6 hours | `report.md`, l. 1198; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, l. 14; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 45–46 | 4-04, words. |
| Number 2 | 10.5 and 10.0; 60 and 72; 42 and 25; 178 and 192 T4-hours | `report.md`, ll. 1206–1207; `spikes/spike-4-md-calibration/results/analysis/cost-M.json` at `9d404b2`, ll. 4–15; `spikes/spike-4-md-calibration/results/analysis/cost-O.json` at `9d404b2`, ll. 4–15 | 4-04, figure, text alternative, notes. |
| Number 3 | 50 and 500 T4-hours; 1 and 0.1 mol/kg | `report.md`, l. 1183; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 249–252 | 4-04, figure, text alternative. |
| Number 4 | 32 to 57 hours, two more for each other point | `report.md`, ll. 1210–1211; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 118–120; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 237–238 | 4-04, figure, notes. |
| Number 5 | 19 % | `report.md`, l. 1200; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 242–245 | 4-04, notes. |

### 4-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Neither force field passes the calibration | `report.md`, l. 46 | — |
| Words 1 | Scaled-charge ions: the conductivity is right to … | `report.md`, ll. 1214–1215 | — |
| Words 2 | Whole-charge ions: too slow, with a conductivity … | `report.md`, l. 1216; l. 1224 | — |
| Words 3 | The first failure is narrow, the second … | `report.md`, l. 1310; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 163–164 | — |
| Text alternative | Two panels of points around a shaded … | `report.md`, ll. 1222–1226; `figures.md`, l. 729 | — |
| Grasp | Neither force field returns all of the … | `report.md`, ll. 1309–1310 | — |
| Notes 1 | The conductivity is scored with whole charges, … | `report.md`, ll. 1222–1225; ll. 1248–1255; ll. 1215–1216; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 54–66 | — |
| Number 1 | 3 %; 32 % | `report.md`, l. 1214; l. 1224; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, l. 51 | 4-05, words. |
| Number 2 | 7 to 13 %; 10 %; 0.432 for 0.366 | `report.md`, ll. 1222–1225; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 49–57 | 4-05, notes. |
| Number 3 | 4.62 for 8.41 S/m | `report.md`, l. 1216; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, l. 78; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, l. 51 | 4-05, notes. |
| Number 4 | 2 ns | `report.md`, l. 1248; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 54–58 | 4-05, notes. |
| Number 5 | The figure's 21 points with their errors, targets and bands; 1 and 0.1 mol/kg | `spikes/spike-4-md-calibration/results/analysis/calibration-M.json` at `9d404b2`, ll. 2–80; `spikes/spike-4-md-calibration/results/analysis/calibration-O.json` at `9d404b2`, ll. 2–80 | 4-05, figure. |

### 4-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | A wall of whole charges distorts the ion layer | `report.md`, l. 1163; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, l. 11 | — |
| Words 1 | Two walls carry the same charge, in … | `report.md`, ll. 1173–1174 | — |
| Words 2 | Within 0.575 nm, scaled ions cancel a … | `report.md`, ll. 1228–1229 | — |
| Words 3 | Counted beyond about 0.8 nm, the test … | `report.md`, l. 1257; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 13–14 | — |
| Text alternative | Three bars show the share of a … | `figures.md`, ll. 801–803; `report.md`, ll. 1228–1229 | — |
| Grasp | Close to the wall, scaled ions cancel … | `report.md`, l. 1263; l. 1229 | — |
| Notes 1 | The distance is where the layer of … | `report.md`, ll. 1229–1230; ll. 1191–1192; ll. 1263–1264; ll. 1298–1299 | — |
| Number 1 | 18 and 24 sites | `report.md`, ll. 1173–1174; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 303–306 | 4-06, words, figure, text alternative. |
| Number 2 | 0.575 nm; a third; 0.326 ± 0.012; 0.15 | `report.md`, ll. 1228–1229; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 163–175; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 29–31 | 4-06, words, figure, notes. |
| Number 3 | The class at 0.45, 0.50, 0.575, 0.70, 0.80, 0.85, 1.0 and 1.5 nm | `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 189–192; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, ll. 314–315 | 4-06, figure. |
| Number 4 | Standard errors of 0.004, 0.005 and 0.009 | `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 170–172 | 4-06, figure. |
| Number 5 | 0.8 nm; 0.85 nm; 1.0 nm | `report.md`, ll. 1257–1258; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 69–74 | 4-06, words, figure. |
| Number 6 | 0.85, 0.64 and 0.59; from 0.45 to 0.05; from 0.45 to 1.5 nm | `report.md`, ll. 1228–1229; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 170–191 | 4-06, figure, text alternative. The text alternative rounds 0.846, 0.638 and 0.587 |

### 4-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Colab works unattended, but neither force field is calibrated | `report.md`, l. 46 | — |
| Words 1 | Colab runs unattended if each poll runs … | `report.md`, l. 46 | — |
| Words 2 | Cost: cheap at 1 mol/kg, rentable at … | `report.md`, l. 46 | — |
| Words 3 | Neither force field is calibrated. | `report.md`, l. 46 | — |
| Words 4 | Whole wall charges distort the ion layer. | `report.md`, l. 1163; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, l. 11 | — |
| Words 5 | Main limit: "narrow" classes turn with another … | `report.md`, l. 46; `ruling-15.md` at `aa7bff5`, ll. 69–70 | — |
| Fact F1 | The four statements of the verdict: the executor usable unattended, held by a kernel call at each poll; the cost cheap at 1 mol/kg and rentable at 0.1 mol/kg, for the bulk properties and the friction, with no class for the viscosity; both models not calibrated; and the wall distorts. | `report.md`, ll. 1157–1163; `ruling-15.md` at `aa7bff5`, ll. 36–41 | — |
| Fact F2 | Two classes are narrow: model M's, on its transport number at 1 mol/kg, and the wall's, on the distance to which the ions are counted. | `report.md`, l. 46; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 12–14 | — |
| Text alternative | The four cards of the spike's questions, … | Facts F1 and F2 of this slide | — |
| Grasp | Bulk simulations come at a cost that … | `report.md`, l. 46; l. 1309 | — |
| Notes 1 | Narrow means that another choice turns the … | `report.md`, ll. 1251–1252; l. 1256; l. 46; ll. 1319–1330 | — |
| Registered words | Executor: "Colab is usable unattended (G0 passes), … | `ruling-15.md` at `aa7bff5`, ll. 32–41; `report.md`, l. 1155 | — |
| Number 1 | 1 and 0.1 mol/kg | `report.md`, l. 46 | 4-07, words, diagram, registered words. |
| Number 2 | 240 and 132 compute units | `report.md`, ll. 1329–1330; `spikes/spike-4-md-calibration/ruling-4.md` at `7c190b1`, ll. 14–16 | 4-07, notes. |

## Spike 5a — one consistent energy model

### 5a-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | At zero voltage, v1's ions are not in balance | `report.md`, ll. 138–139; `figures.md`, l. 82 | — |
| Words 1 | With no voltage a pore should be … | `report.md`, ll. 118–119; ll. 128–130 | — |
| Words 2 | In v1, nanopnp's validated model, the laws … | `report.md`, ll. 118–119 | — |
| Fact F1 | A consistent model rests at zero bias, with each ion's electrochemical potential constant. | `report.md`, ll. 118–119; `figures.md`, l. 82 | — |
| Fact F2 | In v1 the spread of the Na⁺ potential at rest is 0.32, in units of RT, on the spike's first case at 0.1 M. v1 has less Na⁺ at the wall than the consistent model. | `report.md`, ll. 138–139; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 66–67; ll. 105–107 | The two contents at the wall are at +50 mV; the side of the line follows from them and is not a value the source prints |
| Fact F3 | The spread is the root mean square over the lumen's core of an ion's electrochemical potential less its reservoir value. | `report.md`, ll. 128–130 | — |
| Text alternative | The pore at zero voltage, with nothing … | Facts F1 to F3 of this slide | — |
| Grasp | At rest a consistent model keeps each … | `figures.md`, l. 82 | — |
| Notes 1 | An ion's electrochemical potential is its energy … | `report.md`, ll. 118–119; ll. 123–130; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 81–83; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 22–24 | — |
| Number 1 | 0.32 RT; 0.1 M; 0 V, the voltage at rest | `report.md`, l. 138; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 66–67 | 5a-01, diagram, depicted fact. |

### 5a-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Proposal: place v1's laws in one free-energy structure | `report.md`, ll. 118–119 | — |
| Words 1 | The prototype is v1 with three changes, … | `report.md`, ll. 118–119; l. 123 | — |
| Words 2 | Tests at rest: potentials flat within 0.01 … | `report.md`, ll. 131–133 | — |
| Words 3 | Test under voltage: at most 1.5 times … | `report.md`, ll. 133–134; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 112 | — |
| Fact F1 | The prototype is v1 with three changes: the Einstein relation exact on the mobility, the permittivity's decrement in each ion's chemical potential, and a body force taken from the composition alone. | `report.md`, ll. 123–125; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 33–41 | — |
| Fact F2 | The structure promises that the model rests at zero bias. | `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 19–21 | — |
| Text alternative | Three blocks stand on one base, the … | Facts F1 and F2 of this slide | — |
| Grasp | The prototype changes three of v1's laws … | `report.md`, ll. 118–125 | — |
| Notes 1 | The tie between diffusion and mobility is … | `report.md`, ll. 123–134; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 33–41 | — |
| Number 1 | Three changes | `report.md`, l. 123; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 33–41 | 5a-02, words. |
| Number 2 | 0.01; a tenth; 3 times; 1.5 times; zero, the flow at rest | `report.md`, ll. 131–133; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 107–112 | 5a-02, words, notes. |

### 5a-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The prototype's ions are in balance at rest | `figures.md`, l. 82; `report.md`, ll. 138–139 | — |
| Words 1 | At 0.1 M the spread of Na⁺ … | `report.md`, ll. 138–139; l. 131; `figures.md`, ll. 86–90 | — |
| Words 2 | Tying diffusion to mobility alone brings it … | `report.md`, ll. 138–139 | — |
| Grasp | In the prototype the potential of Na⁺ … | `report.md`, ll. 138–139 | "More than forty times" is derived: 0.32 over 0.007 is 46 |
| Notes 1 | These values are for Na⁺ on the … | `report.md`, ll. 138–139; ll. 169–171; `figures.md`, ll. 90–91; `pages/data/I5a-1.json` at `ee4b99b` | At 1 M: v1 0.1339 to 0.1341, the prototype 0.0027 to 0.0033, on the meshes that the test reads |
| Number 1 | 0.32; 0.022; 0.005 and 0.007 | `report.md`, ll. 138–139; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 66–67 | 5a-03, words. |
| Number 2 | The ceiling of 0.01 | `report.md`, l. 131; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 107 | 5a-03, words, setting. |
| Number 3 | More than forty times: 0.32 / 0.007 = 46, derived | `report.md`, ll. 138–139 | 5a-03, grasp. Derived as a ratio of two traced numbers |
| Number 4 | 20 to 30 %; 0.1 M | `report.md`, ll. 169–170; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 57–60 | 5a-03, notes. The spike's report has 22 to 30 % |
| Number 5 | 0.13; about 0.003, at 1 M | `pages/data/I5a-1.json` at `ee4b99b` | 5a-03, notes. 0.1339 to 0.1341 and 0.0027 to 0.0033, rounded; the rows are of `results/runs.csv` of the spike at `b7869d9` |

### 5a-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Sharp rims drive a small flow at rest | `report.md`, ll. 158–163 | — |
| Words 1 | The prototype's flow at rest is at … | `report.md`, l. 140; l. 132 | — |
| Words 2 | A finer, exploratory mesh gives 2.63 times … | `report.md`, ll. 159–160; ll. 148–149 | — |
| Words 3 | Cause: a force at sharp rims, from … | `report.md`, ll. 162–165 | — |
| Grasp | The prototype's small flow at rest shrinks … | `report.md`, ll. 158–163; `pages/data/I5a-1.json` at `ee4b99b` | The ratios with the blended wall are 0.84 to 1.08 in the figure's data |
| Notes 1 | The four registered meshes refine the wall … | `report.md`, ll. 158–163; l. 182; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 40–44; ll. 84–86 | — |
| Number 1 | 1.79; four mesh levels; the limit of 3 | `report.md`, l. 140; l. 132; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 25; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 109 | 5a-04, words. |
| Number 2 | 2.63; 1.34; the fifth level | `report.md`, ll. 159–160; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 40–44 | 5a-04, words, notes. |
| Number 3 | 99.7 %; 0.05 nm | `report.md`, ll. 162–163; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 46–49 | 5a-04, notes. |
| Number 4 | 8 × 10⁻⁴; +50 mV | `report.md`, ll. 189–190; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 280–282 | 5a-04, setting. |
| Number 5 | 0.1 M and 1 M; mesh sizes of 0.2, 0.1, 0.05, 0.025 and 0.0125 nm; the limit of 0.01; the axis to 3.5 | `report.md`, l. 126; l. 131; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 72; `pages/data/I5a-1.json` at `ee4b99b` | 5a-04, setting. The axis's end is the drawing's own |

### 5a-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Current and cation's share hold; water and salt flows drop | `report.md`, ll. 142–145 | — |
| Words 1 | On the charged cylinder v1's current, and … | `report.md`, l. 142; ll. 166–168 | — |
| Words 2 | Its water flow falls, by 12 % … | `report.md`, ll. 142–143 | — |
| Words 3 | Between unequal reservoirs, an uncharged pore passes … | `report.md`, l. 144; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 74 | — |
| Fact F1 | On the charged cylinder the prototype keeps v1's current within 0.8 % and moves the transport number by about 0.01. | `report.md`, l. 142; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 118 | — |
| Fact F2 | There it lowers the flow by 4 to 6 % at 0.1 M and by 12 % at 1 M. | `report.md`, ll. 142–143; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 120 | — |
| Fact F3 | On the uncharged pore between unequal reservoirs, at zero applied bias, the diagonal law carries 24 % less salt flux than v1. | `report.md`, l. 144; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 135–136 | — |
| Text alternative | Bars show how far the prototype moves … | Facts F1 to F3 of this slide | — |
| Grasp | On the charged cylinder the prototype leaves … | `report.md`, ll. 142–143 | — |
| Notes 1 | Shifts are against v1, not against a … | `report.md`, ll. 164–167; ll. 183–184; l. 141; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 163–165; `report.md`, ll. 197–199 | — |
| Number 1 | The status of the shifts | `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 129–134; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 126–127 | 5a-05, visual. |
| Number 2 | 0.8 %; about 0.01 | `report.md`, l. 142; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 118; ll. 121–122 | 5a-05, words, diagram. |
| Number 3 | 4 to 6 % at 0.1 M; 12 % at 1 M | `report.md`, l. 143; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 120 | 5a-05, words, diagram. |
| Number 4 | 24 %; 4.4 % | `report.md`, l. 144; l. 167; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 135–136; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 54–56 | 5a-05, diagram, notes. |
| Number 5 | 45; 42; 3.2 to 6.3 times | `report.md`, l. 141; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 29; ll. 163–165 | 5a-05, notes. |
| Number 6 | The axis from −25 to +5 % | `report.md`, ll. 142–144 | 5a-05, diagram. The axis's range is the drawing's, chosen to hold the bars |

### 5a-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The consistent model is sound | `report.md`, l. 116 | — |
| Words 1 | The prototype, v1 with three changes, is … | `report.md`, l. 116; ll. 118–123 | — |
| Words 2 | The plan may build on it. | `report.md`, l. 37 | — |
| Words 3 | Main limit: at sharp rims the bound … | `report.md`, l. 37 | — |
| Grasp | With three changes v1 becomes consistent, for … | `report.md`, l. 37; l. 141; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 163–165 | — |
| Notes 1 | The bound, 3 times v1's flow, would … | `report.md`, l. 37; ll. 155–159; ll. 180–181; ll. 193–196 | — |
| Registered words | "sound". | `brief.md`, l. 147; `report.md`, l. 116 | — |
| Number 1 | The limit of 3; one or two levels; three to six times | `report.md`, l. 37; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, l. 109; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 41–45; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 163–165 | 5a-06, grasp, notes. |
| Number 2 | 150 mV | `report.md`, ll. 180–181; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, l. 307 | 5a-06, notes. |

## Spike 5b — friction between the ions

### 5b-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | v1 and the consistent model leave out the ions' friction | `report.md`, ll. 15–16 | — |
| Words 1 | v1 drives each ion by its own … | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 31–32 | — |
| Words 2 | Spike 5a's consistent model drives it by … | `report.md`, ll. 14–16 | — |
| Words 3 | Neither has friction between the ions; the … | `report.md`, ll. 15–16; ll. 207–208 | — |
| Fact F1 | v1 drives each ion by its own fitted diffusivity and mobility, and the diagonal law of the consistent model drives each ion by its own electrochemical potential. | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 31–32; `report.md`, ll. 15–16 | — |
| Fact F2 | The coupled flux adds the ions' mutual friction, which both laws leave out. | `report.md`, ll. 15–16 | — |
| Text alternative | A cation moves to the right through … | Facts F1 and F2 of this slide | — |
| Grasp | Both laws so far drive each ion … | `report.md`, ll. 15–16 | — |
| Notes 1 | The two laws differ. v1 fits an … | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 31–32; `report.md`, ll. 14–16; `00-overview.md` at `7c190b1`, l. 85 | — |

### 5b-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Proposal: a flux in which each ion drags the other | `report.md`, ll. 210–212 | — |
| Words 1 | The coupled law takes Spike 5a's consistent … | `report.md`, ll. 210–211 | — |
| Words 2 | Each ion's drag on the water is … | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 34–37; ll. 66–67 | — |
| Words 3 | The friction's size is a stand-in from … | `report.md`, ll. 211–212; l. 277 | — |
| Fact F1 | The coupled model is the diagonal model with the coupled law, which adds the ions' mutual friction and sets each ion's friction with the water anew. | `report.md`, ll. 211–212; ll. 15–16; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 34–37 | — |
| Fact F2 | The friction between the ions is a stand-in taken from v1's own fits. | `report.md`, ll. 211–212; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 23–25 | — |
| Text alternative | The same two ions, now joined by … | Facts F1 and F2 of this slide | — |
| Grasp | The coupled law adds friction between the … | `report.md`, ll. 210–212 | — |
| Notes 1 | Three models ran: v1, the diagonal law … | `report.md`, ll. 210–217; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 47–49; ll. 64–68 | — |
| Number 1 | Three models; 1.5 times; 14 to 34 % | `report.md`, l. 210; l. 218; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 75–81; l. 174; l. 67 | 5b-02, notes. |

### 5b-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Can v1's stabilisers carry the coupled law on coarse meshes? | `report.md`, ll. 206–208 | — |
| Words 1 | A mesh too coarse for a wall's … | `report.md`, l. 219; ll. 207–208; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 156–160 | — |
| Words 2 | A stabiliser adds artificial diffusion, which smooths … | `knowledge/06-numerics-fem/04-stabilisation.md` at `7c190b1`, l. 82; `report.md`, ll. 206–207 | — |
| Words 3 | v1 has two per ion, fed here … | `report.md`, ll. 226–227; ll. 212–213 | — |
| Fact F1 | The spike asks whether the coupled law can take a stabilised mode that vanishes with the mesh and rescues an under-resolved double layer. | `report.md`, ll. 206–208 | — |
| Fact F2 | v1's stabilised mode has two terms: the streamline term and the crosswind term. | `report.md`, ll. 212–213 | — |
| Fact F3 | The wall's charge is raised from zero at zero voltage, and the voltage follows. | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 139–140 | — |
| Text alternative | Two close views of the wall. In … | Facts F1 to F3 of this slide | — |
| Grasp | v1's stabilising terms might let the coupled … | `report.md`, ll. 205–207 | — |
| Notes 1 | "Artificial" means that the term is the … | `knowledge/06-numerics-fem/04-stabilisation.md` at `7c190b1`, l. 82; `report.md`, ll. 214–220 | — |
| Number 1 | 2 nm; 13 nm; 0.5 M | `report.md`, l. 214; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, l. 133 | 5b-03, notes. |
| Number 2 | 1.2 times | `report.md`, l. 220 | 5b-03, notes. |
| Number 3 | 1.5 times | `report.md`, ll. 218–219; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 175–176 | 5b-03, notes. |

### 5b-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The coupled law keeps balance and recovers v1's salt flux | `report.md`, ll. 229–230 | — |
| Words 1 | It is in balance at zero voltage … | `report.md`, l. 229 | — |
| Words 2 | Away from charged walls it returns v1's … | `report.md`, ll. 230–231; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 123–124 | — |
| Words 3 | The diagonal law passes 21.9 % less … | `report.md`, l. 231 | — |
| Fact F1 | In an uncharged pore between unequal reservoirs, at the voltage where no current flows, the coupled law returns v1's salt flux within 1 × 10⁻⁴, where the diagonal law loses 21.9 %. | `report.md`, ll. 231–232; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 117–121 | — |
| Text alternative | Three bars show the salt flux through … | Fact F1 of this slide | — |
| Grasp | The coupled law gives back the salt … | `report.md`, ll. 230–232; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 123–124 | — |
| Notes 1 | The match shows that the law is … | `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 123–125; `report.md`, ll. 229–236 | — |
| Number 1 | 21.9 %; 1 × 10⁻⁴ | `report.md`, ll. 230–231; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, l. 61; l. 33 | 5b-04, words, diagram. |
| Number 2 | 7 × 10⁻⁵ | `report.md`, l. 230; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, l. 31 | 5b-04, notes. |
| Number 3 | 78.1 %, derived: 100 − 21.9 | `report.md`, l. 231 | 5b-04, diagram. Derived as a difference from the whole |
| Number 4 | 45; 42; 24 %; 6.4 %; 0.1 M; +50 mV | `report.md`, ll. 229–235; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, l. 34; l. 89 | 5b-04, notes. |
| Number 5 | The axis from 0 to 100 %, and the bars at 100 | `report.md`, ll. 231–232 | 5b-04, diagram. v1 is the reference, at 100 by definition; the coupled law's 100.01 is drawn at 100 |

### 5b-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The streamline term carries the solve past the abort | `report.md`, ll. 233–234 | — |
| Words 1 | As the wall charge rises on a … | `figures.md`, ll. 227–229 | — |
| Words 2 | The ions' distance to the wall was … | `report.md`, ll. 249–250 | — |
| Text alternative | Two panels step through a rising wall … | `figures.md`, ll. 227–229 | — |
| Grasp | With the streamline term the coupled law … | `report.md`, ll. 250–251 | — |
| Notes 1 | An illustration solved for the report, not … | `report.md`, l. 249; `figures.md`, ll. 202–221; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, l. 62; `report.md`, l. 282 | — |
| Number 1 | −0.12 C/m²; +25 and +50 mV; −0.08 C/m² | `figures.md`, ll. 205–213; `report.md`, l. 233; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 154–155 | 5b-05, setting, notes. |
| Number 2 | The axes, from −6.5 to 6.5 nm and from −0.05 to 0.55 mol/L | `pages/data/A5b-1.json` at `ee4b99b`, l. 10; l. 331 | 5b-05, setting. The horizontal axis spans the 13 nm membrane; the vertical one is chosen to hold the data, from −0.020 to 0.500 mol/L |
| Number 3 | 1.0 nm; 13 nm; 0.5 M | `figures.md`, ll. 202–204; `report.md`, l. 214 | 5b-05, notes. |
| Number 4 | 23 % | `report.md`, l. 282; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 166–168 | 5b-05, notes. |

### 5b-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | One rescue is registered; the streamline term alone looks sturdier | `report.md`, l. 256; ll. 263–264 | — |
| Words 1 | Registered: every plain solve aborts; the coupled … | `report.md`, ll. 233–234 | — |
| Words 2 | Exploratory: on a coarser mesh v1 and … | `report.md`, ll. 260–262 | — |
| Grasp | The registered rescue is one case, and … | `report.md`, ll. 256–263 | — |
| Notes 1 | In the registered case, 1.0 nm at … | `report.md`, ll. 234–235; ll. 258–262; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 523–524 | — |
| Number 1 | 121; 86; 122; 92; 1.0 nm; −0.12 C/m² | `report.md`, ll. 233–234; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 159–161 | 5b-06, notes. |
| Number 2 | +50 mV, in the note under the drawing; 100 steps | `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, l. 154; l. 523 | 5b-06, setting, notes. |
| Number 3 | 67; 41; −0.16 C/m²; 1.2 nm | `report.md`, ll. 258–262; `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 48–53 | 5b-06, notes. |

### 5b-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Without stabilisation a step costs two to four times v1's | `report.md`, ll. 299–300 | — |
| Words 1 | Without stabilisation the coupled law's solver step … | `report.md`, l. 266 | — |
| Words 2 | About two thirds of the extra is … | `report.md`, ll. 267–268; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 558–560 | — |
| Words 3 | The streamline term alone was not timed. | `report.md`, l. 110 | — |
| Grasp | Without stabilisation the coupled law's solver step … | `report.md`, ll. 266–268 | — |
| Notes 1 | The coupled law's step takes about 1.2 … | `report.md`, ll. 221–222; ll. 264–265; ll. 272–273; l. 227; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 163–165; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 46–48; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, ll. 74–77; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 168–172; `report.md`, ll. 394–396; ll. 69–71 | The report says it of two of the ratios, the coupled law's and the consistent model's; the third is against v1's step too |
| Number 1 | 2.1 to 3.7 times; 5.6 to 6.4 times; about two thirds | `report.md`, ll. 266–267; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 555–560 | 5b-07, words, setting. |
| Number 2 | 2.3 to 3.7 and 6.4, the check's own | `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 61–62 | 5b-07, setting. |
| Number 3 | Two to four times, the range the author was asked about | `report.md`, l. 299; `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 117–120 | 5b-07, title. |
| Number 4 | 1.2 to 1.4; 1.66 and 1.92, withdrawn | `report.md`, ll. 264–265; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 552–554 | 5b-07, setting, notes. The first two numbers are given only beside their correction |
| Number 5 | 3.2 to 6.3; 1.70 and 1.96; 2.70 | `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 163–165; `pages/data/I5b-1.json` at `89e5d1b`, l. 35; l. 155; `report.md`, ll. 394–396; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 188–190 | 5b-07, notes. 1.70 is the first run's and 1.96 the second's, for the charged cylinder without stabilisation |
| Number 6 | 6 nm; 13 nm | `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, l. 130; l. 133 | 5b-07, setting. |
| Number 7 | 2.5 times; 3 times | `report.md`, ll. 221–222; `spikes/spike-5b-coupled-flux/brief.md` at `7c190b1`, l. 177 | 5b-07, notes. |

### 5b-08

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The coupled flux can be stabilised with v1's tools | `report.md`, ll. 226–227 | — |
| Words 1 | Fed the coupled law's own diffusivity and … | `report.md`, l. 203; ll. 226–227 | — |
| Words 2 | The plan may add the friction, relying … | `report.md`, ll. 290–291 | — |
| Words 3 | Main limit: one registered rescue, which a … | `report.md`, l. 38; ll. 280–281 | — |
| Ruling 1 | 23 December 2026, the author, on a … | `report.md`, ll. 299–300; `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 117–120 | — |
| Grasp | The plan may add the friction between … | `report.md`, l. 38 | — |
| Notes 1 | On 22 December 2026 the author chose … | `report.md`, ll. 296–301; `spikes/spike-5b-coupled-flux/ruling-1.md` at `7c190b1`, l. 31; `report.md`, l. 253; ll. 278–281; l. 292 | — |
| Registered words | "stabilised per species". | `brief.md`, l. 148; `report.md`, l. 203 | — |
| Number 1 | 2 to 4 times; about 6 times | `report.md`, ll. 299–300; `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 117–120 | 5b-08, ruling. |
| Number 2 | 150 mV | `report.md`, l. 278; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 455–456 | 5b-08, notes. |
| Number 3 | 13 nm | `report.md`, l. 214 | 5b-08, notes. |

## Spike 5c — more species, a buffer and the cost of the model

### 5c-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The plan adds more salts and a pH buffer | `report.md`, ll. 311–314; `01-project-replan-input.md` at `7c190b1`, l. 37 | — |
| Words 1 | nanopnp's next plan wants more salts, and … | `01-project-replan-input.md` at `7c190b1`, l. 37 | "A weak acid and its base that hold the pH" is the writer's plain explanation of the term |
| Words 2 | Each further species is one more field … | `report.md`, ll. 492–493; l. 366 | — |
| Words 3 | The spike asks three questions, one in … | `report.md`, l. 309 | — |
| Fact F1 | The next plan adds further salts and buffers to the one salt that v1 solves. | `01-project-replan-input.md` at `7c190b1`, l. 37; `report.md`, ll. 323–326 | — |
| Fact F2 | Part I asks what a solver step costs with a third and a fourth species, for step 1 of the plan's Phase A. | `report.md`, ll. 311–312 | — |
| Fact F3 | Part II asks whether the buffer's reduction to total buffer and pH is formulated soundly, and whether the reaction is fast enough in a pore of this length. | `report.md`, ll. 313–314 | — |
| Fact F4 | Part III asks what the consistent model costs to assemble once it builds its own terms. | `report.md`, ll. 315–316 | — |
| Text alternative | A pore that holds four kinds of … | Facts F1 to F4 of this slide | — |
| Grasp | A richer electrolyte means more species to … | `report.md`, ll. 309–316 | — |
| Notes 1 | The spike has three parts, each with … | `report.md`, ll. 305–309; ll. 318–319 | The sentence on what a buffer does is the writer's plain explanation of the term; the consistent model is told as on 5a-02 |

### 5c-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part I: add a species, time one solver step | `report.md`, ll. 355–356; l. 321 | — |
| Words 1 | A solve proceeds in steps; the spike … | `report.md`, ll. 355–356 | "A solve proceeds in steps" is the writer's plain explanation of the Newton step |
| Words 2 | It adds dilute tracers, or a second … | `report.md`, ll. 323–326 | — |
| Words 3 | v1's corrections, its fitted laws for what … | `report.md`, ll. 323–328 | — |
| Fact F1 | A tracer is a dilute species that no correction reads, and buffer species are of this kind. | `report.md`, ll. 323–324 | — |
| Fact F2 | An ion of a mixture takes the main salt's fits and enters the corrections with it, and step 1's further salts are of this kind. | `report.md`, ll. 325–326 | — |
| Fact F3 | The registered test bounds the step under the direct solver at 1.4 times the two-ion step's for one tracer and 1.8 for two, and at 1.8 and 2.6 times for one and two ions of a mixture. | `report.md`, ll. 332–333 | — |
| Text alternative | Three pores in a row: one with … | Facts F1 to F3 of this slide | — |
| Grasp | The spike adds species of two kinds … | `report.md`, ll. 355–356; ll. 332–333 | — |
| Notes 1 | Each step corrects the last guess. v1's … | `report.md`, ll. 323–328; ll. 333–334 | "Each step corrects the last guess" and "Each step solves a linear system" are the writer's plain explanations |
| Number 1 | 1.4; 1.8; 1.8; 2.6 | `report.md`, ll. 332–333; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, l. 68 | 5c-02, diagram, text alternative. |

### 5c-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | One further species adds a quarter to half a step | `report.md`, ll. 365–366 | — |
| Words 1 | One tracer adds about a quarter of … | `report.md`, ll. 365–366 | — |
| Words 2 | A cation and an anion together make … | `report.md`, ll. 471–472 | — |
| Words 3 | All stay within limits; closest is one … | `report.md`, ll. 355–360; `figures.md`, ll. 263–264 | — |
| Text alternative | Bars of the time of one solver … | `figures.md`, ll. 263–264; `report.md`, ll. 355–356 | — |
| Grasp | One tracer adds about a quarter of … | `report.md`, l. 355; ll. 365–366; ll. 471–472 | — |
| Notes 1 | Direct solver, working and finest mesh: one … | `report.md`, ll. 355–367 | — |
| Number 1 | A quarter; half | `report.md`, ll. 365–366; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 84–88 | 5c-03, title, words. |
| Number 2 | 1.26; the limit of 1.4 | `report.md`, l. 360; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 78–81; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, l. 68 | 5c-03, words, text alternative. |
| Number 3 | 2.2 to 2.3 times | `report.md`, ll. 471–472 | 5c-03, words. |
| Number 4 | 0.7 to 0.8, derived: 2.33 − 1.51 and 2.24 − 1.55 | `report.md`, ll. 362–363 | 5c-03, notes. Derived as differences: 0.82 on the working mesh and 0.69 on the finest |
| Number 5 | The iterative solver's eight ratios, 1.25 to 2.27, which the figure prints | `pages/data/S5c-1.json` at `ee4b99b`, ll. 8–19 | 5c-03, figure. They stand in the built panel and in no sentence of the slide |
| Number 6 | 1.24 and 1.26; 1.49 and 1.56; 1.51 and 1.55; 2.33 and 2.24 | `report.md`, ll. 360–363; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 78–81 | 5c-03, notes. |
| Number 7 | 42 to 43 | `report.md`, l. 367; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 89–91 | 5c-03, notes. |

### 5c-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part I: further species scale | `report.md`, l. 355 | — |
| Words 1 | Adding species scales: every limit holds. | `report.md`, l. 355 | — |
| Words 2 | Plan a quarter of a step for … | `report.md`, ll. 470–472 | — |
| Words 3 | Main limit: the input files cannot yet … | `report.md`, l. 39 | — |
| Grasp | Further species scale, and the plan can … | `report.md`, ll. 470–472 | — |
| Notes 1 | The author gave no ruling on this … | `report.md`, l. 39; ll. 332–334; l. 420; ll. 84–86; ll. 473–474 | — |
| Number 1 | 2.2 to 2.3 | `report.md`, ll. 471–472 | 5c-04, words. |
| Registered words | "Scales". | `brief.md`, l. 149; `report.md`, l. 305 | — |

### 5c-05

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part II: two equations stand in for the buffer | `report.md`, ll. 16–17 | — |
| Words 1 | In full, the buffer is four reacting … | `report.md`, ll. 337–338 | — |
| Words 2 | The shortcut assumes equilibrium and solves two … | `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, l. 76; `report.md`, l. 313; l. 380 | — |
| Words 3 | It is the limit of a reaction … | `report.md`, ll. 481–482; ll. 485–486 | — |
| Fact F1 | Part II solved four reacting species, HB, B, H⁺ and OH⁻, whose two reactions, the buffer's and water's, carry one factor: 0 is no reaction, 1 the published rate, and a large factor approaches the reduction. | `report.md`, ll. 337–339; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 108–110 | — |
| Fact F2 | The reduction is the buffer's two equations, for the total buffer and the pH, and the limit of its kinetic model. | `report.md`, ll. 16–17; l. 313 | — |
| Fact F3 | By the electrolyte note's correction, the reduction is the limit of a reaction that is fast against transit. | `report.md`, ll. 481–482; `first-principles-electrolyte-models.md` at `7c190b1`, ll. 240–255 | — |
| Fact F4 | The part has six registered tests: equilibrium at rest, a path in voltage, a path in the total buffer, the regulated wall, the cost, and agreement of the reacting species with the reduction. | `report.md`, ll. 339–345 | — |
| Text alternative | Four reacting species, HB, B, H⁺ and … | Facts F1 to F4 of this slide | — |
| Grasp | The buffer can be solved as two … | `report.md`, ll. 481–482; l. 339 | — |
| Notes 1 | The tests ask for equilibrium at rest, … | `report.md`, ll. 336–347 | — |
| Number 1 | 10⁵; 10, 1, 0.1 and 0 mM | `report.md`, ll. 342–345; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 134–136 | 5c-05, notes. |
| Number 2 | pH 7.5; pH 4 | `report.md`, l. 336 | 5c-05, notes. |
| Number 3 | Four reacting species; two equations; six tests | `report.md`, ll. 337–339; ll. 16–17; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 108–114 | 5c-05, words, diagram. |

### 5c-06

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Every test passes but the step to no buffer | `report.md`, ll. 370–371 | — |
| Words 1 | Five of six tests pass. | `report.md`, l. 371 | — |
| Words 2 | A gate stops a solve whose buffer … | `report.md`, ll. 342–344 | — |
| Words 3 | The step from 0.1 mM to none … | `report.md`, ll. 373–375 | — |
| Words 4 | Exploratory: where the gate only takes note, … | `report.md`, ll. 375–376 | — |
| Fact F1 | Totals of 10, 1 and 0.1 mM converge. | `report.md`, l. 373; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 118–120 | — |
| Fact F2 | On the step from 0.1 mM to a reservoir with no buffer, one iterate takes the total to −2.5 × 10⁻⁹ of the salt, and the solve aborts on the gate. | `report.md`, ll. 373–375; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 10–12 | — |
| Fact F3 | The gate stops a solve where the total falls below −10⁻¹² of the salt's concentration. | `report.md`, l. 343; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 101–102 | — |
| Text alternative | A vertical axis of the total buffer. … | Facts F1 to F3 of this slide | — |
| Grasp | The buffer's equations pass every test of … | `report.md`, ll. 476–477 | — |
| Notes 1 | By the independent check, the failure lies … | `report.md`, ll. 422–431; ll. 375–376 | — |
| Number 1 | 10, 1 and 0.1 mM; +50 mV | `report.md`, l. 373; l. 430; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 118–120 | 5c-06, diagram, words, notes. |
| Number 2 | −2.5 × 10⁻⁹; −10⁻¹² | `report.md`, l. 374; l. 343; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 10–12; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 101–102 | 5c-06, diagram. The check gives −2.498 × 10⁻⁹ |
| Number 3 | −1.58 × 10⁻⁹ | `report.md`, l. 429; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, ll. 43–49 | 5c-06, notes. |
| Number 4 | Five of six tests | `report.md`, l. 371 | 5c-06, words. A count of the marks Q1 to Q6 |

### 5c-07

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | In the case run, the buffer does not reach equilibrium | `report.md`, l. 383 | — |
| Words 1 | Case: acetate-like buffer, pH 4, membrane 6 … | `report.md`, ll. 383–384; `figures.md`, l. 318 | — |
| Words 2 | The four reacting species stay beside the … | `figures.md`, ll. 340–342; `report.md`, ll. 383–386 | — |
| Words 3 | One buffer, one pH, one pore. | `figures.md`, l. 335 | — |
| Grasp | For this buffer and pore the reaction … | `report.md`, ll. 383–386 | — |
| Notes 1 | An illustration solved for the report, not … | `report.md`, ll. 414–415; `figures.md`, ll. 320–328; ll. 335–336; `report.md`, ll. 380–388; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 82–83 | — |
| Number 1 | pH 4; 6 nm; 0.152; ±100 mV | `report.md`, ll. 383–386; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 158–159; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, ll. 105–106 | 5c-07, words. |
| Number 2 | Nine voltages, from −100 to +100 mV; six, four and two of them run by the spike | `figures.md`, ll. 323–328 | 5c-07, setting, notes. The counts are of the entry's list of points: six for the reduction, four for the reacting species, two for no reaction |
| Number 3 | 0.15 M; 10 mM | `figures.md`, l. 320; `report.md`, l. 383 | 5c-07, notes. |
| Number 4 | +19.0 %; −15.9 %; 1.4 % | `report.md`, ll. 384–385; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, l. 66; ll. 15–17 | 5c-07, notes. |
| Number 5 | A million times faster; 3 × 10⁻⁵ | `report.md`, ll. 380–381; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 98–100 | 5c-07, notes. "A million" is 10⁶ |

### 5c-08

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part II: not sound as registered, on one test | `report.md`, ll. 370–371 | — |
| Words 1 | Not sound as registered: the shortcut fails … | `report.md`, ll. 305–306; l. 342 | — |
| Words 2 | Its physics passes; the plan may use … | `report.md`, ll. 476–477; ll. 507–508 | — |
| Words 3 | Main limit: the case run's buffer does … | `report.md`, l. 40 | — |
| Ruling 1 | 23 December 2026, nanopnp's author, asked how … | `report.md`, ll. 506–507; `brief.md`, ll. 156–157 | "Wave 1" is told as "nanopnp's next plan", as on 5c-01 |
| Grasp | The shortcut failed one registered test by … | `report.md`, ll. 476–480; ll. 506–508 | — |
| Notes 1 | The ruling leaves the registered verdict unchanged; … | `report.md`, l. 342; l. 507; ll. 480–487; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, l. 106 | — |
| Registered words | "Not sound, by the brief's rule"; after … | `brief.md`, l. 150; `report.md`, ll. 305–306 | — |
| Number 1 | 1 ns; 8 ns; 15 to 1,280 ns; 7 to 9 nm; 6 nm | `report.md`, ll. 485–487; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, ll. 105–108 | 5c-08, notes. |

### 5c-09

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part III: time the consistent model's solver step | `report.md`, ll. 349–350; l. 392 | — |
| Words 1 | The consistent model is Spike 5a's, built … | `report.md`, ll. 349–350 | — |
| Words 2 | Its step has two limits: one against … | `report.md`, ll. 349–351 | — |
| Words 3 | Those pull water where the permittivity changes, … | `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 31–32; ll. 38–39 | The plain words are the writer's, for the two terms that `PHY-23` switches on together |
| Fact F1 | Part III timed the consistent model, built to assemble each term once, against v1 and against v1 with its own dielectric pair, on the cylinder and on ClyA's mesh. | `report.md`, ll. 349–350 | — |
| Fact F2 | The registered tests bound its step at 1.25 times that of v1 with its own dielectric pair, and at 3 times v1's. | `report.md`, ll. 350–351 | — |
| Fact F3 | Each ratio is of the time of one solver step. | `report.md`, l. 392 | — |
| Text alternative | Three blocks in a row: v1, v1 … | Facts F1 to F3 of this slide | — |
| Grasp | The spike times one solver step of … | `report.md`, ll. 349–351 | — |
| Notes 1 | The question is what the consistent model … | `report.md`, ll. 315–316; l. 97; ll. 394–398; `spikes/spike-5a-consistent-pair/brief.md` at `7c190b1`, ll. 29–32; l. 38 | The explanation of assembling is the writer's plain words |
| Number 1 | 3 times; 1.25 times | `report.md`, ll. 350–351; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 185–186 | 5c-09, diagram, text alternative. |
| Number 2 | Two limits | `report.md`, ll. 350–351 | 5c-09, words. A count of the marks Y1 and Y2 |

### 5c-10

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The consistent model's step: 2.70 times v1's on the cylinder | `report.md`, ll. 396–397; l. 392 | — |
| Words 1 | The limit, 3, judges the median; the … | `report.md`, l. 394; l. 448; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, l. 101 | "By fastest times" is the check's ratio of minima |
| Words 2 | On the protein pore ClyA the step … | `report.md`, ll. 394–398 | — |
| Words 3 | Against v1 with its dielectric forces switched … | `report.md`, l. 400 | — |
| Text alternative | Bars of the consistent model's step time … | `report.md`, ll. 394–398; l. 448; `figures.md`, ll. 255–258 | — |
| Grasp | The consistent model costs somewhat under three … | `report.md`, l. 448 | — |
| Notes 1 | Each value is a ratio of median … | `figures.md`, ll. 242–243; `report.md`, ll. 394–403; ll. 451–452 | "The salt's lowering of the permittivity" is the decrement, told as on 5a-02 |
| Number 1 | 2.70; 2.24; the limit of 3 | `report.md`, ll. 394–398; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 188–190; `spikes/spike-5c-species-buffer-cost/brief.md` at `7c190b1`, ll. 185–186 | 5c-10, title, words, text alternative. |
| Number 2 | 2.83; 3.04 | `report.md`, l. 448; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, ll. 101–104 | 5c-10, words, setting. |
| Number 3 | 1.015, which the figure prints | `pages/data/S5c-1.json` at `ee4b99b`, l. 29; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, l. 90 | 5c-10, setting. |
| Number 4 | 1.01, 0.99 and 1.02; the limit of 1.25 | `report.md`, ll. 394–398; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 188–190 | 5c-10, notes, setting. |

### 5c-11

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Part III: the cost of assembly is bounded | `report.md`, l. 392 | — |
| Words 1 | Building the consistent model's equations, its assembly, … | `report.md`, l. 392 | — |
| Words 2 | The plan counts it at about three … | `report.md`, l. 41 | — |
| Words 3 | Main limit: the margin is thin, 2.70 … | `report.md`, l. 41 | — |
| Grasp | One whole step of the consistent model, … | `report.md`, l. 41; ll. 495–496 | — |
| Notes 1 | Nanopnp's author gave no ruling on this … | `report.md`, l. 41; ll. 69–71; ll. 449–450 | — |
| Registered words | "Bounded". | `brief.md`, l. 151; `report.md`, l. 306 | — |
| Number 1 | 2.70; 2.83; the limit of 3; about three times | `report.md`, l. 41; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 188–190; `spikes/spike-5c-species-buffer-cost/check.md` at `7c190b1`, ll. 101–104 | 5c-11, words. |
| Number 2 | 1.2 to 1.4 times; 1.25 times; two to four times | `report.md`, ll. 69–71; l. 450; `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, ll. 552–554; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 551–553 | 5c-11, notes. |

## The closing

### C-01

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The verdicts, spike by spike: 1 to 3 | `brief-storyboard.md` at `d27f25b`, ll. 72–73 | — |
| Words 1 | Each verdict is told as on its … | `brief-storyboard.md` at `d27f25b`, ll. 173–175; `ruling-12.md` at `fde31c3`, ll. 46–51 | — |
| List 1 | Spike 1, gradients for design. The gradient … | `report.md`, l. 1052 | As on 1-06 |
| List 2 | Spike 2, a fast 1D model. It … | `report.md`, l. 703 | As on 2-09 |
| List 3 | Spike 2b, the repaired 1D model, on … | `report.md`, ll. 827–830; l. 853; ll. 1040–1041; ll. 1038–1039; l. 957; `figures.md`, ll. 558–559 | As on 2b-07 and 2b-10 |
| List 4 | Spike 3, forces on analytes. The force … | `report.md`, l. 512; l. 17 | As on 3-07 |
| Fact F1 | The verdict of each of Spikes 1, 2, 2b and 3, as its conclusion slide tells it, and each ruling of the author that bears on it. | `report.md`, l. 1052; l. 703; ll. 827–830; l. 512 | The four list entries of this slide give the sentences and their sources |
| Text alternative | The map of the opening again, with … | The four list entries of this slide | — |
| Grasp | Gradients are feasible. The 1D model failed; … | `report.md`, l. 1052; l. 703; ll. 827–830; l. 957; l. 512 | — |
| Notes 1 | W1 is one chain for the total … | `report.md`, ll. 20–22; l. 42; ll. 1149–1151 | — |
| Registered words 1 | Spike 1: "feasible. Level 2 may be … | `brief.md`, l. 153 | — |
| Registered words 2 | Spike 2: "fail" on both ranges, "the … | `brief.md`, l. 154 | — |
| Registered words 3 | Spike 2b: W1, "pass", "and outside the … | `ruling-1.md` at `3c4d132`, ll. 36–44; `report.md`, ll. 827–830 | — |
| Registered words 4 | Spike 3: "Force: up to a ratio … | `brief.md`, l. 152 | — |
| Number 1 | 450; 1 nm | `report.md`, l. 711; l. 703; `spikes/spike-2-1d-rom/brief.md` at `7c190b1`, ll. 33–34; l. 158 | C-01, list, registered words. |
| Number 2 | 360 | `report.md`, l. 853 | C-01, list. |
| Number 3 | 0.2; 0.3; none to 0.1 | `report.md`, l. 512; l. 42; `00-overview.md` at `7c190b1`, l. 114 | C-01, list, notes, registered words. |

### C-02

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | The verdicts, spike by spike: 4 to 5c | `brief-storyboard.md` at `d27f25b`, ll. 72–73 | — |
| Words 1 | Spike 4 has four statements, and Spike … | `report.md`, l. 1155; ll. 305–306 | — |
| List 1 | Spike 4, simulated salt. Colab's rented GPUs … | `report.md`, ll. 1157–1163; l. 46 | As on 4-07 |
| List 2 | Spike 5a, ions in balance at rest. … | `report.md`, l. 116; ll. 118–123 | As on 5a-06 |
| List 3 | Spike 5b, friction between ions. Fed the … | `report.md`, l. 203; ll. 226–227; ll. 299–300 | As on 5b-08 |
| List 4 | Spike 5c, more species and a buffer. … | `report.md`, ll. 305–307; l. 342 | As on 5c-04, 5c-08 and 5c-11 |
| Fact F1 | The verdict of each of Spikes 4, 5a, 5b and 5c, for Spike 5c of each part, as its conclusion slide tells it, and each ruling of the author that bears on it. | `report.md`, l. 116; l. 203; ll. 305–307; ll. 1157–1163 | The four list entries of this slide give the sentences and their sources |
| Text alternative | The map of the opening again, with … | The four list entries of this slide | — |
| Grasp | Simulated salt can be rented, but neither … | `report.md`, l. 46; `report.md`, l. 116; l. 203; ll. 305–307 | — |
| Notes 1 | The ruling on Part II of Spike … | `report.md`, l. 507; l. 342; ll. 15–16; ll. 300–301; `ruling-12.md` at `fde31c3`, l. 48 | — |
| Registered words 1 | Spike 4: "Colab is usable unattended (G0 … | `ruling-15.md` at `aa7bff5`, ll. 32–41 | — |
| Registered words 2 | Spike 5a: "sound". | `brief.md`, l. 147 | — |
| Registered words 3 | Spike 5b: "stabilised per species". | `brief.md`, l. 148 | — |
| Registered words 4 | Spike 5c: Part I, "Scales". Part II, … | `brief.md`, ll. 149–151; `report.md`, ll. 305–306 | — |
| Number 1 | 2 to 4 times; about 6 times | `report.md`, ll. 299–300; `spikes/spike-5b-coupled-flux/check.md` at `7c190b1`, ll. 117–120 | C-02, list. |
| Number 2 | 1 and 0.1 mol/kg | `report.md`, l. 46 | C-02, list, text alternative, registered words. |

### C-03

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | Eleven decisions are still open | `report.md`, ll. 73–75 | — |
| Words 1 | nanopnp's next plan decides 1 to 5. | `report.md`, l. 75 | "Wave 1" is told as "nanopnp's next plan", as on 5c-01 |
| Words 2 | The plan for gradient-based design decides 6. | `report.md`, l. 75; l. 45 | — |
| Words 3 | No one is named yet for 7 … | `report.md`, l. 75 | — |
| Words 4 | The plan for simulated pores decides 11. | `report.md`, l. 75; `multiscale-bd-md-qc.md` at `7c190b1`, ll. 86–87 | Mode B is told as "the plan for simulated pores" |
| List 1 | How should the solver's gate treat a … | `report.md`, ll. 77–78 | — |
| List 2 | What keeps the consistent model at rest … | `report.md`, ll. 79–81 | — |
| List 3 | For which buffer and pore will the … | `report.md`, ll. 82–83 | — |
| List 4 | Which concentration do v1's corrections read when … | `report.md`, ll. 84–86 | — |
| List 5 | Up to what voltage, charge and pore … | `report.md`, ll. 87–88 | — |
| List 6 | How do the membrane, the mesh and … | `report.md`, ll. 89–91 | — |
| List 7 | Does a measured water flow join the … | `report.md`, ll. 92–93 | — |
| List 8 | What limit does the plan set on … | `report.md`, ll. 96–97 | — |
| List 9 | Should v1's distance to the wall also … | `report.md`, l. 98; ll. 1337–1338 | A "coarser wall" is a coarser mesh at the wall |
| List 10 | Where do a viscosity and the friction's … | `report.md`, l. 99 | — |
| List 11 | Which charges should a simulated wall carry … | `report.md`, ll. 100–101 | — |
| Grasp | Eleven decisions remain: five for nanopnp's next … | `report.md`, l. 75 | — |
| Notes 1 | 1: The step to no buffer aborts … | `report.md`, ll. 77–98; ll. 157–161; ll. 350–351; ll. 375–376; ll. 296–298; `spikes/spike-5b-coupled-flux/ruling-1.md` at `7c190b1`, ll. 11–18; `report.md`, l. 1200; ll. 1314–1315; ll. 1263–1264 | — |
| Number 1 | Eleven decisions; 1 to 5, 6, 7 to 10, and 11 | `report.md`, ll. 75–101 | C-03, title, words, notes. A count of the report's numbered list |
| Number 2 | −2.5 × 10⁻⁹ | `report.md`, l. 78; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 10–12 | C-03, notes. |
| Number 3 | 2.63 times; 0.1 M | `report.md`, ll. 157–161; `spikes/spike-5a-consistent-pair/check.md` at `7c190b1`, ll. 41–45 | C-03, notes. |
| Number 4 | 16 and 19 % | `report.md`, l. 83; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, l. 66 | C-03, notes. The report-out rounds −15.9 and +19.0 % |
| Number 5 | 0.2; −8 e; 1 kT; +70 mV | `report.md`, l. 88; `spikes/spike-3-open-pore-route/report.md` at `87110b6`, ll. 377–379 | C-03, notes. |
| Number 6 | 19 %; a third | `report.md`, l. 1200; `spikes/spike-4-md-calibration/report.md` at `9d404b2`, ll. 242–245; `report.md`, l. 1229 | C-03, notes. |
| Number 7 | 4 to 12 %; less than 1 %; about 0.01 | `report.md`, ll. 92–95; `spikes/spike-5a-consistent-pair/report.md` at `b7869d9`, ll. 297–299 | C-03, notes. |
| Number 8 | 3 times; 1.25 times | `report.md`, ll. 96–97; `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 551–553 | C-03, notes. |

### C-04

| Item | What the deck says | The source | Note |
|---|---|---|---|
| Title | What no spike tested | `report.md`, l. 103 | — |
| Words 1 | The verdicts hold for what was run. … | `report.md`, ll. 105–111 | — |
| List 1 | Asked for and not run. Spike 4's … | `report.md`, ll. 105–107 | — |
| List 2 | Never run together. Further species, the buffer … | `report.md`, ll. 108–110 | — |
| List 3 | What rests on what. Spike 5b, and … | `report.md`, ll. 111–112; ll. 1184–1185; ll. 1314–1315; ll. 349–350 | — |
| Grasp | Further species, the buffer and the gradients … | `report.md`, ll. 105–110 | — |
| Notes 1 | The second scaled-charge model is Madrid-2019; by … | `report.md`, ll. 105–106; ll. 1319–1320; l. 127; `brief-storyboard.md` at `d27f25b`, ll. 27–28 | — |
| Number 1 | 1 mol/kg | `report.md`, l. 1314; `spikes/spike-4-md-calibration/check.md` at `5c3efe9`, ll. 169–170 | C-04, list. |
| Number 2 | 2 M | `report.md`, l. 105; `spikes/spike-4-md-calibration/brief.md` at `7c190b1`, l. 359 | C-04, list. |

## The figures of `figures.md` in the deck

| Figure | Where it stands |
|---|---|
| A1-1 | 1-05 |
| A2-1 | 2b-01, without the 1D picture of W2, and 2b-04, in full |
| A5b-1 | 5b-05, without the cell Péclet number |
| A5c-1 | 5c-07 |
| I2-1 | 2-05, the grid alone, without the control of the model |
| I2b-1 | 2b-08, the scatter alone, without the block and two of the controls |
| I3-1 | 3-05, twice side by side, for the flow's part and the charge's part, without the whole force and two voltages |
| I5a-1 | 5a-04, twice side by side, for the two walls, without two of the controls |
| I5b-1 | 5b-07 |
| S1-1, S1-2 | 1-03, 1-04 |
| S2-2 | 2-06 |
| S2b-1, S2b-2 | 2b-06, 2b-09 |
| S3-1, S3-2 | 3-04, 3-06 |
| S4-1, S4-2, S4-3 | 4-05, 4-04, 4-06 |
| S5a-2 | 5a-03 |
| S5b-2 | 5b-06 |
| S5c-1 | 5c-03, its left panel, and 5c-10, its right panel |

**Interactive figures left out,** with the reason for each.

- **I0-1,** the waves of the replan with their verdicts. Its cards give each verdict in its
  registered words, by wave. The brief asks the closing map to return to the opening's map and to
  give each verdict in the plain sentence of its conclusion slide, so C-01 and C-02 are new
  diagrams.
- **I1-1,** the sensitivity along the wall. It draws the curves that the animation A1-1 draws, and
  the animation has to be used. Of the shares that I1-1 prints, those of the shape at 1 M are in the
  notes of 1-05, and the others are left out.
- **I5c-1,** the reacting species against the reduction as the rate rises. The brief's limit of 70
  slides left Part II of Spike 5c two result slides, for the test that failed and for the animation
  A5c-1, which shows the same three models at the published rate.

**Static figures not shown as such.** S2-1 is the grid on which I2-1 opens, on 2-05. S5a-1 is drawn
by I5a-1 as it opens, on 5a-04. S5c-2 shows the curves of the animation A5c-1 at its two end frames.
S5b-1 is left out for room: that what a stabilised mode adds to the current falls with the mesh is a
test that holds, and the notes of 5b-03 give the test.

## Departures from the brief

1. **The animation A2-1 stands on two slides.** The brief lets it stand in either part of Spikes 2
and 2b. It is on 2b-01 without the 1D picture of W2, as the problem, and on 2b-04 in full, as the
solution, so that the two slides differ by what was repaired.
2. **The closing map's verdicts are entries of a list.** A new diagram may carry at most 40 words of
labels, which eight verdicts with their rulings exceed. C-01 and C-02 draw the opening's map again
and set each verdict, in the plain words of its conclusion slide, as an entry of the slide's list
beside it.
3. **A ruling that sets a spike up stands in the notes.** The brief asks for each ruling on its
slide. By the author's answer of 23 December 2026, "In the notes (Recommended)", which ruling 12
records, a ruling that bears on no verdict leaves the slide. "Confirm both" for Spike 1, "Exact wall
distance (Recommended)" for Spike 5b and the rulings on Spike 4 are quoted, with their dates and
what they decided, in the notes of 1-06, 5b-08 and 4-07. The closing's lists follow the same rule.
4. **The opening is traced to `README.md` and `knowledge/`.** The brief's list of sources names them
for no part. What nanopnp computes is no result of a spike, and 0-01 retells it from those two.
5. **The deck holds 73 slides,** where the brief allows 70. By the author's answer of 25 December
2026, "Up to 73 slides", which ruling 15 records, Spike 4 has three slides of results and one
conclusion in place of its slot.
