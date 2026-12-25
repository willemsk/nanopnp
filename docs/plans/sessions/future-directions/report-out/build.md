# Report-out, stage 2 — how the figures and the deck are built

**Status:** the builder's record under the [brief](brief-stage-2.md) and its rulings 4 to 15
(`ruling-4.md` to `ruling-15.md`, on `claude/festive-allen-gqh2w1`). Ruling 5, approved by
the author on 23 December 2026 at `641b6f3`, drops the explorable page and has the deck built from
the writer's storyboard, `deck.md`. Planning only, not normative requirements: `SPECIFICATION.md`
always governs.

- **The deck** holds all 73 slides of the storyboard at `fd6a59d` on `claude/report-out`, which the
  parent session named under ruling 15, once Spike 4's slot was filled. The storyboard and the other
  four files of the writer stand here as copies of that commit, byte for byte.
- **The illustrated report** is made from `report.md` at the same commit. It holds all 17 static figures
  and the strips of the four animations, A1-1, A2-1, A5b-1 and A5c-1.
- **The specification** is `figures.md` at the same commit.
- **The interactive figures** I0-1, I2-1, I2b-1, I3-1, I5a-1 and I5b-1 have their modules and their
  exports. All but I0-1 stand on a slide; I0-1 is the report's own.
- **Not built:** I1-1 and I5c-1. The storyboard places neither, and ruling 5 drops the page that
  would have held them. Their tables are extracted and checked.
- **The tables** of all 29 figures are extracted and checked, and all four showcases are solved.

## How to rebuild

Every command runs from the repository's root. The spikes' branches and `claude/report-out` have to
be fetched first, because the scripts read them with `git show`.

```bash
git fetch origin claude/spike-5a-consistent-pair claude/spike-5b-coupled-flux \
    claude/spike-5c-species-buffer-cost claude/spike-3-open-pore-route claude/spike-2-1d-rom \
    claude/spike-2b-mouth-terms claude/spike-1-adjoint claude/spike-4-md-calibration \
    claude/report-out
S=docs/plans/sessions/future-directions/report-out/scripts
uv run --frozen python $S/extract.py          # the tables and pages/data/manifest.json
uv run --frozen python $S/build.py            # report-illustrated.md and pages/slides.html
uv run --frozen python $S/reading.py          # pages/report.html
uv run --frozen python $S/check.py --write    # B2, B5 and B7, into this file
```

The exports and the tests need a browser. The scripts take the one at `$CHROMIUM`, by default
`/opt/pw-browsers/chromium`, and Playwright's own where there is none. The exports were made with
**Chromium 159.0.8154.112**.

```bash
uv run --frozen python $S/export.py           # figures/*.svg and figures/*.png
uv run --frozen python $S/browser.py          # the exports, every control, and B6's words and B9 of a deck
```

The showcases are no part of either run. Each runs in a worktree of its spike's branch, at the
commit that its script names, after `uv sync --frozen --all-extras` there. The solver's log and the
hours are in `scripts/showcase/logs/`.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
git worktree add --detach <worktree> 542fe70  # Spike 5c, for A5c-1
cd <worktree> && uv run --frozen python <report-out>/scripts/showcase/a5c1.py --work <scratch>
git worktree add --detach <worktree> 271764f  # Spike 2b, for A2-1
cd <worktree> && uv run --frozen python <report-out>/scripts/showcase/a21.py --work <scratch> solve
cd <worktree> && uv run --frozen python <report-out>/scripts/showcase/a21.py --work <scratch> frames
git worktree add --detach <worktree> 3dbeea8  # Spike 1, for A1-1
cd <worktree> && uv run --frozen python <report-out>/scripts/showcase/a11.py --work <scratch>
```

A5b-1 needs the two spikes' extensions beside the project. The head of `scripts/showcase/a5b1.py`
gives its commands, in a worktree at `08427d0`.

After a showcase, `extract.py` has to run again, so that the manifest holds the new table's digest.

## The report as a page

`pages/report.html` is the report to read in a browser. The author asked for it on 25 December 2026,
to review the text on a private artifact beside the deck's. `scripts/reading.py` makes it from
`report.md` and `figures.md` at the commits of the other surfaces, and types no sentence of the
report.

- **The figures** are drawn by the deck's modules in the report's own words and states, so that the
  four animations play. Under each stand its text alternative and the rows of its table.
- **The front table** is set as one record for each row, with each cell under its column's name,
  because seven columns of sentences fit no window. A number of a spike or of an open decision leads
  to its place.
- **A link to a file** leads to that file on GitHub, at the commit that the script names.
- **What is not the report's:** the page's title and its search tag, and the words *In words and
  numbers* over each text alternative.

## The showcases

| Animation | Frames | Its test | Core-hours |
|---|---|---|---|
| A5c-1 | 9 biases of 3 models, 27 states | Passes | 0.061 |
| A2-1 | 9 wall charges | Passes | 0.045 |
| A1-1 | 5 biases at 0.1 M, and one at 1 M | Passes | 0.052 |
| A5b-1 | 5 steps without stabilisation and 9 with the streamline term | Passes | 0.021 |

Together they took 0.179 of the 6 core-hours, on one core each. Their rows under *The checks* give
both values of each comparison.

- **A5c-1.** The new profiles differ from the committed ones by at most 5 × 10⁻⁸ in pH, which is the
  rounding of the table. The largest gap at the published rate is 0.1525, at +100 mV. The mesh's
  hash is the spike's.
- **A2-1.** All nine conductances equal the committed ones to every digit, and V3's differ by at
  most 2 × 10⁻¹². W2 has no committed value on this design. The sweep leaves out the factorial's one
  positive charge, which lies on the other side of its origin.
- **A1-1.** The curves differ from the committed ones by at most 5 × 10⁻⁹ of their median size.
- **A5b-1.** The run without stabilisation stops where the spike's did, at a Cl⁻ of −7.25171, and
  every step takes the spike's number of iterations. Its last frame holds the iterate itself, which
  a watcher on the gate reads with no change under `src/`. A first try stopped before any solve,
  because the extensions were missing.
- **A guide and not a test:** in A2-1's last frame Na⁺ on the axis is 29.2 times its bulk value at
  the upper mouth and 20.3 times at the lower. Spike 2's check gives 20 to 29.
- **The solver's status.** Every state converged, and each frame of the tables records its
  iterations. For A2-1 the frame also records what nanopnp's gates measured. For A5c-1 the table
  records the wall-distance gate once, because its mesh is one; the positivity and packing gates act
  inside every solve.

## The size of the working mesh's wall

S5a-2 marks Spike 5a's working mesh at a wall size of 0.05 nm. The spike's files give that size as
`auto`, which `NUM-30` sets at the smaller of 0.05 nm and a fifth of the Debye length. At 0.1 and
1 M that is 0.05 nm, the size of the third level, on a coarser mesh elsewhere.

## The opening states, and how to reach what must be read off

The storyboard gives each interactive figure its setting on a slide, and that setting governs there:
3-05 and 5a-04 show their figure twice under one set of controls, and 5b-07 opens on v1 as the
reference. These are the modules' own.

| Figure | It opens on | Settings that show what must be read off |
|---|---|---|
| I0-1 | Every card closed | As it opens: each verdict and each ruling. Open a card for what may be planned and the open decision |
| I2-1 | V3, the conductance, the whole set | V3's misses: as it opens, and on *radii of 1 nm and above*. The simpler models and the index: V2, V1 and *the index* in turn. The exploratory variant: *one series for the total current*, which has its marks alone |
| I2b-1 | W2, the conductance, the whole set, the corrected reference | The table of marks: W1, W2 and V3 in turn, on *the whole set* and on *radii of 1 nm and above*. W1's conductance above the reference's: W1, *conductance*, on *the whole set* and on *the block outside*, where every point lies above the line of equality |
| I3-1 | The ratio 0.2, +50 mV with −4 e, the whole force | The flow's part follows the reference: *the flow's part* at any ratio at +50 mV. The charge's part is too large, the more so near `cis`: *the charge's part* at the ratios 0.2, 0.5 and 0.7 in turn, at +50 mV with −4 e or −8 e |
| I5a-1 | 0.1 M, K1, the rest norm over v1's, v1 and C | On K2 the blend keeps C at or near v1's, and C_S lies far above both: K2, *the rest norm* or *the rest norm over v1's*, with C_S turned on |
| I5b-1 | K1, `none`, both runs, the ratio over C⁺ | S over C⁺ in the second run, and the withdrawn 1.66: as it opens, and the withdrawn 1.92 on `slcw`. S over v1: *Ratio over* v1, on both cases and both modes, with the check's own range under it |
| A1-1 | −100 mV at 0.1 M, at rest until *Play* is pressed | The still frame at 1 M is the last |
| A5b-1 | A wall charge of 0, at rest until *Play* is pressed | The frame on which the run without stabilisation stops: the step to −0.08 C/m² |
| A5c-1 | −100 mV, at rest until *Play* is pressed | — |
| A2-1 | A wall charge of 0, at rest until *Play* is pressed | — |

A static figure has one state. No animation plays by itself in any setting, so *reduce motion* needs
no case of its own there.

## The deck

- **The words** are read from the storyboard's commit by `scripts/storyboard.py`, and none is typed
  here. `scripts/browser.py` compares each slide's title, words and notes with the entry, and
  `scripts/check.py` counts them by the storyboard's rule.
- **A slide** holds a title, its words, its visual and its notes. The words stand above a wide visual
  and beside a tall one. A slide of text alone sets its sentences larger, with a rule above each.
  Every size is a share of a slide of 1280 by 720 px, and no text is under 16 px there.
- **The notes and the text alternative** open in a panel over the slide. Each has a button at the
  slide's lower left and a key, `N` and `T`. `Escape` closes the panel, and one is open at a time.
- **The navigation** names the part of the deck and the kind of slide, and gives the slide's number
  among the slides that are built. The arrow keys, `Page Up` and `Page Down` page the deck.
- **The labels of a figure** are a parameter of its module. A slide gives those that its *Setting*
  names, and the report's image keeps the ones of `figures.md`. The figure's identifier is left out
  on a slide.
  The same setting names the controls that a slide keeps, with the words of their options, and the
  state that the slide opens on.
- **A part of a figure.** I2-1 has its grid alone on 2-05, I2b-1 its scatter alone on 2b-08, and
  S5c-1 its left panel on 5c-03 and its right panel on 5c-10, as their settings ask. Each module
  draws that part when the slide's state names it.
- **What a slide shows** beside its words, with its size, its labels and its opening state, is one
  entry of `scripts/visuals.py`.
- **The tables of the diagrams.** D2-03 and D2b-05 are drawn from a design set's levels, D2-08 and
  D2b-07 print numbers and D2b-10 states registered classes, so each has a table with its sources in
  the manifest. D4-07 states registered classes too, and its table comes from Spike 4's result
  files. D3-03, D5a-05 and D5b-04 are drawn to scale from tables of their own. The other
  diagrams are schematic and have none. The limits that D5c-02 and D5c-09 name are checked against
  S5c-1's table.
- **D2b-07's counts** come from Spike 2b's own scorer, run on its committed tables. The checks
  compare them with the words of the spike's report and with I2b-1's marks.
- **A number and its unit** stay on one line of a slide's words, by a space that does not break.
- **A ruling** stands under the words, with a rule at its left and the word *Ruling* before it. On
  2b-11 the author's reason stands under it, in a smaller size.
- **A list** of a closing slide stands beside its map on C-01 and C-02, under each sentence of the
  words in four groups on C-03, and alone on C-04. Every entry of a list has one size and weight.
- **An axis** with one number alone has no scale. `shared/draw.js` reports it on the console, which
  `scripts/browser.py` reads in every state.
- **A trial deck** can be served from another folder with `PAGES=<folder>`.

The search tag of the deck, the one sentence that the builder writes:

> Slides on nanopnp's future-directions spikes: for each one the problem, the proposed solution, the
> results and the conclusion, with drawings and figures. Page sideways with the arrow keys or the two
> buttons, press N for a slide's notes and T for its text alternative.

### How the conventions are drawn

| Convention | How it is drawn |
|---|---|
| A fixed charge | A bare sign just inside the wall's line. It has no circle, so that it is not taken for an anion |
| The two ions | Na⁺ is a filled purple circle with a white plus, Cl⁻ an open orange circle with a minus. Their chains of resistors and their curves take the same colours |
| An ion's motion | A thin black arrow that starts at the ion |
| An electric current | A thick solid black arrow |
| The water flow | A hollow arrow with a teal outline |
| The order of steps | A grey line with an open head |
| A resistor | A zigzag line |
| The electric field | A dashed black arrow |
| A force | A heavy black arrow from a dot at the body's centre |
| An analyte | A large grey sphere, or a dashed outline where none is in the solve |
| A further ion | Drawn as the salt's own ions are, with a second outline |
| A tracer, a buffer's species or a proton | A small teal dot without a sign |
| The status | At the drawing's lower right corner, for a figure as for a diagram |

### What each diagram avoids, and what it had to settle

| Slide | What would mislead, and how the drawing avoids it | What the entry left open |
|---|---|---|
| 0-01 | The cylinder as the only shape, the ions as data and the pore to scale: the word *Schematic*. Two currents that cancel: each thin arrow starts at an ion, and one thick arrow carries the label *electric current* | The numbers of ions are 12 cations and 1 anion in the pore, and 4 of each in each reservoir. The source has a plus and a minus sign, and the reservoirs an electrode each. The panel's heading is lighter than what it lists |
| 0-02 | The ruling as a step of every spike: its box is dashed, and a second arrow runs past it. The ruling as a part of the verdict: it has a box of its own | The boxes' widths follow their words |
| 0-03 | A card's place in its box as a result, or a mark on it as a verdict: every card has one size, one ground and no mark | The spike's number is set in bold, apart from its words. The card of Spike 5a takes two lines, and every card has the same height |
| 2-01 | The share discarded as a number: the word *Schematic*. The sieve as a part that exists: the slide's words say *could* | Six candidates, of which three pass and three leave. The same six are drawn again below, so that the picture is consistent |
| 2-02 | A chain for each ion as established physics: the line *the model as proposed*. The resistors' sizes as values: the word *Schematic*, and the two mouths alike | The shared mark of the mouth resistors is a tinted ground, with its entry under the chains. The inset runs from the axis at its left to the charged wall at its right, and two thin lines join it to its place in the pore |
| 2-03 | The crossing lines as a result, and the pointer as a score: the word *Schematic*, and the pointer has no number. The limits as a pass: their line starts with *asked* | The grid's columns and rows carry their levels, which the entry does not list as labels. A group's stack is 5 by 3 small cuts, one for each wall charge and thickness. The outlined group and the group under the tag are only examples |
| 2-04 | The example as a result: the word *Schematic*. The near-best pore as one of the best: it has a diamond of another colour and a dashed line, and the bracket of the best stops before it. The three goals as one: a rule stands between them | The kept six stand on one ground with their bracket below the row, so that no line crosses the bracket. The words *best by* stand before the first goal alone, as the entry has them |
| 2-05 | The grid as the only number: the three numbers stand beside it, each with its limit | The label *all pores together* stays when the range is *radius of 1 nm and above*, because the setting gives one label for both. The word *limit* is left out where the brief sets none |
| 2-06 | The figure as the verdict: the note that the marks judge ranks and not values | The words *registered: the error that the brief orders to be reported* are the figure's own, and stand at its lower right on the slide. The legend keeps its entry for the smaller markers |
| 2-07 | The cloud as a computed field: the word *Schematic*. The two labels as one cause: one stands over the pore and the other under the chains, each with its own line. The 2.55 as every pore's error: its label starts with *by arithmetic* | The mouths have no name, because the entry gives none. The tinted ground of 2-02 stands under the cation's mouth resistors alone. The struck-through arrow stands above the axis at the right mouth, where fewer cations are drawn to leave it clear |
| 2-08 | The right half as a pass: its frame is dashed and its label starts with *exploratory* | The ions' signs stand at the chains in place of names, because the entry's labels have none. The first row of each table has no name, because the entry gives none |
| 2-09 | A slide of text alone | — |
| 2b-01, 2b-04 | An illustration as the spike's data: the words *Illustration solved for the report*, and each frame's own status | *The turned A2-1*, below |
| 2b-02 | Currents of different size: the two thick arrows are of one length, in the pore and at the chains. The direction of the flow as a result: the word *Schematic* | The added arrow stands beside its resistor, over the upper chain and under the lower one, so that it hides no part of it. Each bracket runs from the arrow to that chain's two mouths. The mouths have no tinted ground here, because the ground of D2-02 joins the two chains' mouths and the entry has no label for it |
| 2b-03 | The chain as a new model of each ion: its label reads *both ions together*, and it takes neither ion's colour | The pore is that of 2-02 at the same width. The mark of the mouths is that of 2-02 |
| 2b-05 | The chart as the whole design: the entry's notes say what it leaves out, and neither the wall charge nor the thickness is drawn. A wide extrapolation: every new mark lies between or on seen ones. The block as a test that separates the models: its box says *scored apart* | The radius has a linear axis, because the entry asks for a logarithmic one for the concentration alone. The second range has a light ground as well as its line |
| 2b-06 | *S2b-1*, below | The name of the rows stands on a line of its own, above *W1*, because it is wider than their numbers |
| 2b-07 | The looser threshold as a part of the verdict: its option says so, and the status changes from *registered* to *outside the verdict*. The near-best design as one of the best: it is a teal diamond, as on 2-04 | The control has the name *threshold*. The key keeps its three entries at the second setting. The status there takes the option's own words |
| 2b-08 | The scatter as the verdict: the slide's first sentence says that no test judges these errors | The legend keeps the smaller markers of 2-06, with their entry. The status takes the words of the two controls |
| 2b-09 | *S2b-2*, below | The status stays above the table, as the setting says |
| 2b-10 | A mark that ranks a class: every word in and under the table has one size, weight and colour. The line on the measured error as the verdict: it stands outside the table and starts with *exploratory* | The classes are read from the first table of Spike 2b's report, and the line from the last row of its table of errors. The drawing puts the storyboard's words for *pass*, *fail*, M1 and M4 |
| 1-01, 1-02 | The word *Schematic*, and no number at any handle or arrow | The number of the handles and of the solves drawn |
| 1-03 | *S1-1*, below | The two groups of parameters stand side by side, each over an axis of its own, to fit the slide's height |
| 1-04 | *S1-2*, below | The values stand beside each plot and not in it |
| 1-05 | The rim's peaks as the pore's own: the words and the notes say that they are partly the mesh's | One label names both rims, with a line to each. On the still frame at 1 M the words *off the scale* and *another scale* stand in the empty half of the panel |
| 1-06, 3-07, 3-08, 5a-06, 5b-08, 5c-04, 5c-08, 5c-11 | Slides of text alone | — |
| 3-01, 3-02 | The word *Schematic*. The hatching as a slice of the channel: it fills the dashed outline of the analyte alone | — |
| 3-03 | The five circles as analytes present together: they share one centre and are outlines | One scale serves the axis and the radius. Each ratio's number stands at the end of a line from its rim |
| 3-04 | *S3-1*, below | Both routes share one scale, and every value stands over its limit |
| 3-05 | The parts as the verdict: the status says that the registered test judges the whole force | One scale and one key serve both copies, and every axis has two numbers or more in every setting |
| 3-06 | *S3-2*, below | The four panels stand in one row. The two values at the mouths stand in one label, and *inside the pore* is written once |
| 4-01, 4-02, 4-03 | A picture as a result of the pilot: the first two carry the word *Schematic*, and 4-03 shows the marks that the brief registers and no value found | The ions of a box are only examples. On 4-02 one bracket spans both boxes and holds both force fields, because each runs at both concentrations |
| 4-04 | *S4-2*, below | The friction's range across the limit of 50 is seen on the line and told in the slide's notes |
| 4-05 | *S4-1*, below. The permittivity's failure as the one that decides: the status takes the entry's words, *the verdict rests on the transport properties* | Each panel's column of bands has the heading *band*. The permittivity's empty row at 1 mol/kg reads *at 0.1 mol/kg alone* |
| 4-06 | *S4-3*, below | The three classes have one mark each, told by its shape, with its word in a key over the marks, because a word at each distance would not fit. The status names what is registered, and the curve reads *exploratory* |
| 4-07 | A tag as a doubt about the class: it is the word *narrow* in the class's own type, in a thin grey outline | The diagram draws the cards of 4-03 itself. A line of the calibration breaks where the card ends |
| 5a-01, 5a-02 | The word *Schematic*. The state at rest as a state under a voltage: the source reads 0 V and no ion has an arrow | — |
| 5a-03 | *S5a-2*, below | The limit stands in the legend, because its label would lie on a curve |
| 5a-04 | The fifth level as registered: a grey band and the status of its copy | The prototype's values are printed where it is alone on the drawing, so that none is read as another model's. Every model's are in the text alternative |
| 5a-05 | The bars as part of the verdict: the status is *reported, outside the verdict* | A range is hatched, from its smaller end to its larger |
| 5b-01, 5b-02 | The dashed link as a force that v1 computes: a question mark breaks it, and the label says *left out*. The friction's size as measured: the tag *stand-in, from v1's fits* | One label serves both ions' forces, with a line to each |
| 5b-03 | The right-hand view as an accurate solution: the word *Schematic*, and the notes | — |
| 5b-04 | The bars as measurements of a salt: the axis reads *% of v1's* | The dashed line at 100 % carries v1's level across |
| 5b-05 | An illustration as the spike's data, and the last frame of the first run as a solution: its curve is dashed, and its label says *Not a solution* | The words *below zero: impossible* stand over each chart as the key of the hatched strip, because a curve would cross them in it |
| 5b-06 | *S5b-2*, below | Each model's name takes two lines beside its two bars |
| 5b-07 | *I5b-1*, below | Over v1, the coupled law over the diagonal law follows in the same table, so that the first run's ratio on the charged cylinder reads *withdrawn* in every view. The longer pore has no such line, because the report withdraws none of its ratios |
| 5c-01 | The further ions as a particular salt: their label names none | The three tags hold the questions of Parts I, II and III from left to right |
| 5c-02 | The stopwatch as the time of a whole solve: its label says *one solver step*. The limits as measured values: each starts with *limit* | — |
| 5c-03, 5c-10 | *S5c-1*, below | On 5c-03 the panel's four groups stand in two columns on one scale. On 5c-10 a limit's words stand at the right of its line |
| 5c-05 | The chevron as a motion, and the four species as a circle: it is pale and has no outline, and one ring holds both dots of H⁺ | Water's dot is grey and has no ring |
| 5c-06 | The dip as a wrong answer: its points are open and end in a cross at the first guess under the gate. The axis as to scale: the word *Schematic*, and no tick | — |
| 5c-07 | *A5c-1*, below | — |
| 5c-09 | The brackets as measured values: each label starts with *limit* | — |
| C-01, C-02 | A colour or a size that ranks a verdict: every entry and every full card is alike | The faint cards keep their words in grey |
| C-03, C-04 | One entry as more important than another: every entry has one size | C-03's eleven entries keep one count. C-04's list has no numbers, because nothing refers to them |

2b-11 is a slide of text alone, and its ruling stands under its sentences.

### The turned A2-1

- **The table is the report's.** The deck's drawing and the upright one of the illustrated report take
  the same bands and the same curves, and `pages/modules/shared/cloud.js` holds what both share. The
  export has not changed.
- **One mouth, not mirrored.** The map shows the solved field from z = 0 to z = +9 nm, so its mouth is
  the upper one, at +3 nm. On the axis Na⁺ is 29.2 times its bulk value there and 20.3 times at the
  lower mouth, so a mirrored copy of either would be false.
- **What the slide cuts off.** The maps keep the table's window along the axis and show less of it
  across: about 3.9 nm on 2b-01 and 3.7 nm on 2b-04 on either side of the axis, for 6 nm in the
  report. As the charge rises, the outermost band,
  up to twice the bulk value, reaches that edge. The curves
  run from −9 to +9 nm, as far as the maps do, for ±12 nm in the report.
- **The words.** The *membrane* of each map stands beside the slab with a line to it, because the slab
  is narrower than the word.

## What would mislead, and how each figure avoids it

| Figure | What would mislead | How the figure avoids it |
|---|---|---|
| I0-1 | A colour or a mark that ranks a verdict | No verdict has a colour or a mark; the one accent is on the word that opens a card |
| I0-1 | A ruling shown in place of a verdict | Each has its own line under the name of its column, the ruling below the verdict and indented |
| I0-1 | A failure drawn smaller than a pass | Every verdict takes the bold and the size that the report's own Markdown gives it |
| S4-1 | The permittivity's failure drawn as one that decides the class | A note says that *not calibrated* rests on the transport properties |
| S4-1 | The near miss at 1 mol/kg without the check's finding, and the conductivity without its charges | A note gives each: *undecided* with longer blocks, and 4.62 ± 0.14 S/m with the charges as simulated |
| S4-2 | The friction's class at 1 mol/kg read as certain | Its line crosses the limit of 50, and a note gives its ends |
| S4-2 | A line read as all of the uncertainty | The legend says that it is from the averaging blocks alone, and a note gives the 120 and 320 hours of the check's finding 7 |
| S4-2 | The viscosity left out without a word | A note says that it has no class, and why |
| S4-3 | The registered distance unmarked, or the curve drawn as registered | An upright line marks 0.575 nm, where alone the curve has a point and a bar, and the curve reads *exploratory* |
| S4-3 | W2 read as the partner of the distortion | The panel's title names W1 and W2′, and W2′'s bar says that it has the same face charge |
| S5a-1 | The fifth level drawn as the other four | Its markers are open and stand on a shaded band, and the status line calls it exploratory |
| S5a-1 | A fitted slope | None is drawn, and lines join the points alone |
| S5a-1 | The curve at 1 M left out | It has its own two panels, on the same scales |
| S5a-2 | The first and the second level drawn without the note that S1 leaves them out | The levels that S1 leaves out are open, and the legend and the note say so |
| S5a-2 | The figure read as a test of the decrement | The note says that S1 tests it less sharply than the Einstein relation |
| S5b-1 | `slcw` drawn as a second set of curves | Only `sl` is in the table and in the figure |
| S5b-1 | Wording that these are the program's own runs | The status line says that every solve took the exact wall distance |
| S5b-2 | The three groups drawn alike | The registered group alone has the dark frame and the word *registered*, with the mode that T2 judges; the others read *exploratory* |
| S5b-2 | A ratio to v1 drawn across the groups | No ratio is drawn, and the note says that the totals hide the harder steps |
| S5c-1 | Y2's margin drawn without the check's own 2.83 | The check's median has a line of its own under that bar, with its value, and the note gives both numbers |
| S5c-1 | A void set drawn beside its retake | The extraction reads no file with `void` in its name, and takes Y1 on ClyA from the file that supersedes it |
| S5c-2 | A title that equilibrium is not reached in a pore of this length | The note limits it to this buffer, total, pH and pore |
| S5c-2 | The Tris-like buffer drawn beside it | It is not drawn |
| S3-1 | One line of marks at 1 kT | Every point has its condition's own mark, with its band |
| S3-1 | The ratio drawn as the only variable | The note says what else the ratio moves, in the entry's words |
| S3-2 | The panels on one vertical scale | Each has its own scale, and the note says so |
| S3-2 | The positions outside the lumen drawn as if L3 judged them | Every position that L3 does not judge is open, and the status line says that it is reported beside the mark |
| S2-1 | The two unscored cells drawn with a value | They are hatched and print none |
| S2-1 | A colour scale that makes 0.6 and 0.9 look alike | They lie two steps or more apart, and every scored cell prints its number |
| S2-2 | The figure read as the verdict | It says that the marks judge ranks and not values |
| S1-1 | The worst point shown without the note on its size | The point is ringed, and the note says that it is taken against a floor on the gradient's size, and gives the check's 2.2 × 10⁻⁷ |
| S1-2 | The thickness's 0.16 % shown alone | The check's 0.57 % by a cubic fit stands under it, and the note gives the resolution of about 1 % |
| S2b-1 | The hatched cells drawn as scored | They are hatched, carry no colour of the scale and no outline, and the status line says that they enter no class |
| S2b-1 | The hatched cells left blank | Each prints its value on a plain patch |
| S2b-2 | The fourth row drawn as the verdict | The registered row stands first, alone in a frame, and reads *registered, gives the classes*; the other three read *exploratory* |
| I2-1 | The exploratory variant shown as passing | It has no grid and no mark of a pass or a fail. Its numbers stand under the word *exploratory*, with the reason why it carries no verdict |
| I2b-1 | The block read as a wider test than it is | With the block chosen, the report's own sentence on what it extends stands beside its ρ |
| I3-1 | A landscape integrated by another rule than the brief's | The extraction integrates by the brief's trapezoidal rule on its fifteen positions, and the checks compare every step with `results/marks-landscape.csv` |
| I5a-1 | K2 drawn on K1's four levels | The levels that K2 did not run read *not run* in the plot and in the values, and no curve reaches them |
| I5b-1 | The first run's ratios shown without the second's | The table of ratios holds both runs, whichever run's points are shown, and 1.66 and 1.92 read *withdrawn* |
| I5b-1 | The seconds of `results/profile.csv` | The extraction does not read that file |
| A5c-1 | — | The entry lists nothing; what must be said stands beside it |
| A2-1 | — | The entry lists nothing; what must be said stands beside it |

## The notes under the drawings

By ruling 6 a note stands under a drawing where an item of *What would mislead* needs words, and it
retells a sentence of the entry or of `report.md`.

| Figure | The note | The sentence it retells |
|---|---|---|
| S5a-2 | S1 reads the working mesh and the two finest levels | The entry: "the brief registers S1 on the working mesh and the two finest levels" |
| S5a-2 | It tests the decrement less sharply than the Einstein relation, by the independent check | The entry: "the check says S1 tests less sharply than the Einstein relation" |
| S5b-2 | A path is the raising of the wall charge and then of the bias to +50 mV | The entry of A5b-1, which gives the path: the wall's charge, "then the bias […]: +25 and +50 mV" |
| S5b-2 | The totals hide the harder steps, by the independent check | The report, Spike 5b, the check's first caveat: "the total hides the harder steps" |
| S5c-1 | B is v1 with its own dielectric pair | The report, Spike 5c: "B, which is v1 with its own dielectric pair" |
| S5c-1 | C⁺ over v1 on K1's working mesh is 2.70 here and 2.83 by the independent check, against the bound of 3: the margin is thin | The report, Spike 5c: "Y2's margin is thin: the checker's median is 2.83 against 3" |
| S5c-2 | For this buffer, total, pH and pore alone: 10 mM of the acetate-like buffer at pH 4 in the 6 nm pore | The entry: "the statement holds for this buffer, total, pH and pore alone" |
| S3-1 | The ratio also moves the sphere's surface potential and its screening | The entry: "it moves the sphere's surface potential and screening with it" |
| S3-2 | Each panel has its own vertical scale | The entry: "The panels on one vertical scale, which hides the ratio 0.1" |
| S3-2 | A negative blockade is a current above the open pore's | The report, Spike 3: "The *blockade* is one less the current over the open pore's" |
| S3-2 | The routes count only the part of the sphere inside the lumen | The report, Spike 3: "They count only the part of the sphere inside the lumen" |
| S2-2 | The marks judge ranks and not values | The entry: "the marks judge ranks and not values" |
| S4-1 | *Not calibrated* rests on the transport properties, and the permittivity divides the calibrated classes alone | The entry: "*not calibrated* rests on the transport properties, and the permittivity divides the calibrated classes alone" |
| S4-1 | Model M's transport number at 1 mol/kg reads undecided with blocks longer than 2 ns, by the independent check | The entry: "the mark reads *undecided* with blocks longer than the registered 2 ns, by the check's finding 1" |
| S4-1 | The conductivity is scored with whole charges; with those simulated it is 4.62 ± 0.14 S/m, for 8.41 | The entry's own sentence on model M's conductivity |
| S4-2 | The worse model gives each class; the friction's line at 1 mol/kg runs from 32 to 57 hours | The entry: "The worse model gives each class", and "its line runs from 32 to 57 hours, across the limit of 50" |
| S4-2 | With the scatter between replicas the two costs at 0.1 mol/kg are 120 and 320 hours, still rentable | The entry, on the check's finding 7 |
| S4-2 | The viscosity has no class | The entry: "it has no class, because its set-up mark failed" |
| S4-3 | The three standard errors, and that a class counts two either way | The entry, which gives both notes |
| S1-1 | The worst error's place and size; it is taken against a floor on the gradient's size, used where the central difference is smaller; against the derivative itself it is 2.2 × 10⁻⁷, by the independent check | The report, Spike 1, the check's third caveat |
| S1-2 | The gap by a cubic fit is the independent check's, which finds that the mark resolves the thickness to about 1 %, inside its bound of 2 %. The two vertical scales differ | The report, Spike 1, the check's first caveat, and the mark M1 |

## What a reader could read two ways

Ruling 6 names five places. No new sentence was written for them.

- **S5b-2, a stalled path's charge.** The figure printed the last charge that converged, under the
  word *stalled*. It now prints both: v1 stalled at −0.12 and solved to −0.10 C/m², and S stalled at
  −0.10 and solved to −0.08 C/m². The spike's report gives the charges at which they stall.
- **S3-2, the two printed values.** Each now reads *at the mouth*.
- **S1-2, the thickness.** The axis measures the outward move of each face, so the membrane's
  thickness changes by twice that. The slopes now stand under the words *slope by each face's move*,
  in pA/nm, and the rows in per cent stand apart from them under a rule.
- **S2-2, "G/V0".** Both axes now read *conductance over its bulk value*, as the caption does.
- **S5a-1's grey band and S5b-1's bars.** Each has its entry in the legend.

## Choices of the drawing

- **Labels and lines.** `scripts/browser.py` measures that no line, curve or marker crosses a label.
  A label over a grid line has a halo of the ground's colour.
- **Points that hide each other.** S1-1's and S2-2's markers are outlines. In S5b-1 S's line is solid
  and C⁺'s is dashed over it, so that S shows in the gaps, and S's marker stands inside C⁺'s open
  diamond. In S3-2 C1 is a solid line with a larger square, and C2 is dotted over it.
- **S2-2's crowded points.** Where both conductances lie below their bulk value, a point without a
  ring takes a smaller marker with a thinner stroke, and the legend says so. Some still coincide: of
  these 261 points, 129 lie within one pixel of another of the same concentration or of any other, at
  the export's width of 960 px. They are 11 of 29 at 0.01 M, 19 of 35 at 0.03 M, 20 of 55 at 0.1 M,
  32 of 70 at 0.3 M and 47 of 72 at 1 M, by this session's count and by the independent check's. At
  1 M the rings of the strongest charge also cover some of them.
- **The numbers in a figure's words** come from its table. The bounds of S5a-1, S5a-2, S1-1 and S1-2,
  the factor of S5b-1's bound, the band of S3-1, the floor of S2-1 and S2b-1 and the case of S5c-2
  are read from the spikes' briefs, or tested against them, and the manifest names the briefs. The
  other limits of I2-1's and I2b-1's marks are tested against the briefs too.
- **The scale of ρ** has seven steps, with bounds at 0, 0.25, 0.5, 0.65, 0.8 and 0.9, so that 0.6
  and 0.9 lie two steps or more apart. Every cell prints ρ to three decimals. A scored cell under
  M1's floor is outlined.
- **The outline** is drawn for the conductance of W1, W2 and V3 alone. M1 is the one mark with a
  floor, and the marks do not judge the index.
- **S5c-2's two gaps** are widest within 0.03 nm of one another, so their brackets stand on either
  side of that place, each in its curve's colour. The end of each cap marks the point measured. The
  mask behind each label takes the colour of the ground on either side of the membrane's face.
- **S5c-1's check** has a line of its own under each working mesh, so that its diamond hides neither
  the bar nor its whiskers. The line prints the check's own digits, 2.83 and 1.015.
- **S2b-1's numbers** take one size in its three panels, at which the widest clears its outline.
- **S5b-1 prints its values** under the plot, because S's and C⁺'s curves lie closer than a line's
  width. Its uncertainties are too small to be seen as bars at 0.4 and 0.2 nm.
- **S5c-1's quartiles** are those of the step's time over the reference's median.
- **S3-2's judged positions** are those at which the whole sphere lies inside the lumen. At a ratio
  of 0.3 that leaves out ±5.5 nm, as the spike's own list of L3's measures does.
- **S1-1 runs its directions down the page** and its error across, so that each direction has its
  name in words.
- **The values taken from a `check.md`** are S5c-1's medians of 2.83 and 1.015, S1-1's 2.2 × 10⁻⁷
  and S1-2's 0.57 % and 1 %. The entries ask for them, and no table of a spike holds them. The
  manifest names each file.
- **The width of the drawings.** The exports are 960 px wide. The static figures also stack their
  panels on a narrow screen, but for S4-1 and S4-2, which no page shows at such a width.
- **S4-1's marks** stand on the outer side of their points, and on the other side where the panel
  ends. Some bars are shorter than their points and lie under them.
- **S4-3's curve** joins the profile's rows, whose distances are the middles of steps of 0.01 nm, so
  it begins at 0.455 and ends at 1.495 nm. The sum up to 0.45 nm takes the row at 0.445 nm, as the
  entry's rule asks. The replicas of a bar stand at five heights, because they nearly coincide.
- **S4-3's class marks** are read from the table of the spike's report, as the entry says, and the
  checks compare the values printed there with the curve.
- **C-02 and C-03** have their lists on closer lines than C-01, because their text grew.
- **I2-1's exploratory variant** has no committed predictions, so the figure shows its marks alone and
  bars the choice of an observable.
- **I2b-1's flow** is drawn by its size on a logarithmic axis, with an open marker where it is
  negative. No model's sign differs from the reference's on any design. Uncharged designs are left
  out of it, as the scorer leaves them out.
- **The flow on the block outside** reads *not scored*, because the scorer prints no ρ for it.
- **A2-1's maps** are the section through the pore, mirrored about the axis. Their bands have fixed
  bounds, the same in every frame, and are contours of the logarithm on a grid of 0.025 nm.
- **W2's picture** follows the brief's ψ from the pore's radius outwards. Nearer the mouth's centre
  than one radius the brief defines nothing, and the picture shows the mouth's own value there.
- **I3-1's scales** are those of the curves shown, with zero always among them, so they change with
  the part. One scale for the three parts would flatten the landscape of the whole force. The two
  routes share the charge's part, so their curves lie on one another there. The step is the
  landscape's last value, and L1's numbers stand beside the whole force alone.
- **I5a-1's models** are boxes, of which one at least stays on. Its scale is one for both salts and
  for every choice of models. An open marker is a level that the mark of the chosen measure leaves
  out: S1 leaves out the first two levels on K1, and no mark reads the fifth.
- **I5a-1's working mesh** has the third level's size at the wall. C_S ran on K1 at 0.1 M on that mesh
  alone, so its one point there is drawn, with an asterisk at its value. The other models' values on
  the working mesh are in the text alternative.
- **I5a-1's bound on the rest norm** is a curve, because S3 sets it at three times v1's own on each
  level. The extraction computes it, and the checks compare it with C's norm and ratio.
- **I5b-1's points** stand in the order of the steps, without each solve's first. The independent
  check gives its ratios of S over v1 for a mode and names no case, so its range of 2.3 to 3.7 without
  stabilisation is shown for both cases, and so is its 6.4 with `slcw`.
- **I0-1 is HTML** and not SVG, because it is text that opens and links. Its `.svg` holds that
  HTML in a `foreignObject`, which a browser draws and most other viewers do not; its `.png` has
  no such limit.

## The typefaces

No library is loaded. The two typefaces are the only files under `pages/vendor/`.

| File | Version and source | Licence | SHA-256 |
|---|---|---|---|
| `inter/InterVariable.woff2` | Inter 4.1, from the package `inter-ui` 4.1.1; the same bytes as at `rsms.me/inter` | OFL-1.1 | `693b77d4f32ee9b8bfc995589b5fad5e99adf2832738661f5402f9978429a8e3` |
| `jetbrains-mono/jetbrains-mono-latin-wght-normal.woff2` | From the package `@fontsource-variable/jetbrains-mono` 5.3.1 | OFL-1.1 | `18be452724bfdc236c074ca94a249a7f41a86752c7d04ab258ce9ed5651f6a7e` |

## Departures from the brief

Ruling 4 is the parent session's, of 23 December 2026, in `ruling-4.md` at `581b88d` on
`claude/festive-allen-gqh2w1`. The author
confirmed it on the same day, as recorded at `e01894e`.

- **I2b-1 and the tolerant admission.** The entry's status names the fourth objective at 0.8 of
  the median, and the brief's table of checks leaves it out. By ruling 4 the figure draws it apart
  from M1 to M5, as fixed in the brief and outside the verdict, and the checks compare it with
  `results/scores.md`.
- **I3-1 and the parts of the force,** a correction to the entry's list of columns. The entry
  names `F_em_pN` and `F_hd_pN`. By ruling 4 the figure takes the parts as the spike's
  `compare.py` defines them: the flow's part is the force on the uncharged sphere, and the
  charge's part is the difference. `results/parts.csv` holds each part's step, and the checks
  compare the table with it; it holds no curve, so the curves come from `results/reference.csv`
  and `results/routes.csv`. The parts are offered at +50 mV alone and read *not run* at +25 and
  +100 mV.
- **I1-1 and one share near the rims.** For the current's sensitivity to the wall's charge at 0.1
  M and −100 mV, line 247 of Spike 1's `report.md` prints 32 %. Its
  `results/reported-wall-0.1M-100mV.json` gives 0.31495, which is 31 %. By ruling 4 the figure
  prints the file's 31 %, and that share is checked on the file. The other eleven are checked on
  the report's table.
- **The word *not run*.** The flow against the uncorrected reference is disabled and reads *not
  run*, as the brief says. The scorer prints the flow's marks in both of its tables with the same
  values, because the correction acts on the current alone.
- **The words *no charge* in I3-1.** An uncharged sphere has no charge's part, so nothing was left
  out of the runs there. That option is disabled and reads *no charge*, and not *not run*.

## The labels

These are the words on the slides that are neither the storyboard's text nor a label that an entry
gives in quotation marks. They are the navigation, the axes, a figure's own labels and its status. A
label that runs over lines has one row for each line. `#` stands for a number. `scripts/browser.py`
reads this list, and any other word on a slide is a finding.

<!-- labels: scripts/browser.py -->

- `` # % ``
- `` # C/m² ``
- `` # C/m², # mV ``
- `` # M ``
- `` # M, # mV ``
- `` # M, # mV, lower line ``
- `` # M, # mV, middle line ``
- `` # M, # mV, upper line ``
- `` # and # % ``
- `` # e, not run ``
- `` # mV ``
- `` # mV, # e ``
- `` # nm ``
- `` # of # ``
- `` # pA/nm ``
- `` # s ``
- `` # to # ``
- `` # × # ``
- `` #, not run ``
- `` #, stalled at # C/m², ``
- `` A path is the raising of the wall charge and then of the voltage to # mV. The totals hide the harder steps, by the independent check. ``
- `` Concentration ``
- `` Each panel has its own vertical scale. A negative drop is a current above the empty pore's. The routes count only the part of the analyte inside ``
- `` Full screen ``
- `` Illustration solved for the report ``
- `` Measure ``
- `` Mode ``
- `` Model ``
- `` Models ``
- `` Next ``
- `` Next slide ``
- `` Notes ``
- `` Observable ``
- `` Open: a level that the mark leaves out. ``
- `` Pause ``
- `` Play ``
- `` Previous ``
- `` Previous slide ``
- `` Range ``
- `` Ratio #, the analyte with # e ``
- `` Ratio #, the uncharged analyte ``
- `` Ringed, the worst of the #: the flow along the ring's axial position at # M and # mV, # × #. It is taken against a floor on the slope's size, used ``
- `` Run ``
- `` Schematic ``
- `` Spike #: the conclusion ``
- `` Spike #: the problem ``
- `` Spike #: the proposed solution ``
- `` Spike #: the results ``
- `` Spike 2b: the conclusion ``
- `` Spike 2b: the problem ``
- `` Spike 2b: the proposed solution ``
- `` Spike 2b: the results ``
- `` Spike 5a: the conclusion ``
- `` Spike 5a: the problem ``
- `` Spike 5a: the proposed solution ``
- `` Spike 5a: the results ``
- `` Spike 5b: the conclusion ``
- `` Spike 5b: the problem ``
- `` Spike 5b: the proposed solution ``
- `` Spike 5b: the results ``
- `` Spike 5c: the conclusion ``
- `` Spike 5c: the problem ``
- `` Spike 5c: the proposed solution ``
- `` Spike 5c: the results ``
- `` Text alternative ``
- `` The closing ``
- `` The gap by a cubic fit is the independent check's, which finds that the mark resolves the thickness to about # %, inside its limit of # %. The two ``
- `` The grey band, the fifth level: exploratory, run after the verdict. ``
- `` The marks judge ranks and not ``
- `` The opening ``
- `` The ratio also moves the analyte's surface potential and its screening. ``
- `` The spike's point, a scored design; converged, # iterations ``
- `` The spike's point, a stepping stone, not scored; converged, # iterations ``
- `` Voltage # mV ``
- `` Voltage # mV at # M ``
- `` Wall charge # C/m² ``
- `` a constriction at the centre ``
- `` a new point; converged, # solver steps ``
- `` a taper ``
- `` all at # M and # mV; registered ``
- `` at # mol/kg alone ``
- `` all six together ``
- `` and above, full model corrected ``
- `` at the mouths: ``
- `` below # ``
- `` below # and the points ``
- `` brief orders to be reported ``
- `` coupled law over v1 in this ``
- `` crowd ``
- `` filtering at # ``
- `` first run: registered ``
- `` first run: registered; second run: exploratory, after the independent check ``
- `` inside the membrane ``
- `` its slope along the wall ``
- `` limit # ``
- `` mesh # nm at the wall, # C/m² ``
- `` mode: # ``
- `` mode: # to # ``
- `` one of five replicas ``
- `` open: a position that the test does not judge ``
- `` order of the steps ``
- `` over diagonal law ``
- `` radius of # nm and above, full ``
- `` ranking at # ``
- `` ratio of medians, over diagonal ``
- `` ratio of medians, over v1 ``
- `` registered: the error that the ``
- `` registered: the three shares and the distortion at # nm ``
- `` registered; the verdict rests on the transport properties ``
- `` registered; Spike #'s model, ``
- `` registered; Spike #'s model, all ``
- `` registered; W1, all pores, full ``
- `` registered; W1, radius of # nm ``
- `` registered; W2, radius of # nm ``
- `` second force route: largest gap between its energy landscape and the full solves', kT ``
- `` second run: exploratory, after the independent check ``
- `` smaller where both are ``
- `` solved to # C/m² ``
- `` spread of Cl⁻, RT ``
- `` spread of Na⁺, RT ``
- `` the first row is registered and gives the classes; the other three are exploratory ``
- `` the independent check's own, ``
- `` the median, with its value; the points stand in the ``
- `` the ring's axial position ``
- `` the ring's charge ``
- `` the ring's radial position ``
- `` the ring's width ``
- `` the spike's point; converged, # solver steps ``
- `` the spike's state; a still frame ``
- `` to # ``
- `` values. ``
- `` vertical scales differ. ``
- `` wall charge # C/m², voltage # mV ``
- `` where the central difference is smaller. Against the derivative itself it is # × #, by the independent check. ``
- `` withdrawn ``
- `` × fail ``
- `` ε ``
- `` ✓ pass ``

<!-- end of labels -->

## The checks

`scripts/check.py --write` writes this table. A row holds where the two values agree to the digits
printed at the source, or where the bound is met.

<!-- checks: scripts/check.py -->

| Figure | What is compared | Source or bound | From the table | Holds |
|---|---|---|---|---|
| S4-1 | Model M's transport number at 1 mol/kg, in bands | 1.63 | 1.63 | yes |
| S4-1 | Its bar, two standard errors in bands | 0.58 | 0.58 | yes |
| S4-1 | Model O's conductivity at 1 mol/kg, in bands | -3.17 | -3.17 | yes |
| S4-1 | Every mark, against the table of the spike's report | 22 values | 22 values | yes |
| S4-1 | Every mark, by the brief's rule from the point and its bar | 22 values | 22 values | yes |
| S4-1 | Every band of the brief, against the band of the result files | 22 values, to 10⁻⁶ of each | 22 values, to 10⁻⁶ of each | yes |
| S4-2 | A state point at 1 mol/kg | 10.5 | 10.5 | yes |
| S4-2 | A state point at 0.1 mol/kg | 72 | 72 | yes |
| S4-2 | The friction at 1 mol/kg | 42 | 42 | yes |
| S4-2 | The friction at 0.1 mol/kg | 192 | 192 | yes |
| S4-2 | The lower end of that 72's line | 55 | 55 | yes |
| S4-2 | Every value, against the report's table | 8 values | 8 values | yes |
| S4-2 | Every class, by the limits that are drawn | 8 values | 8 values | yes |
| S4-3 | The distortion at 0.575 nm, from the profiles | 0.326 | 0.326 | yes |
| S4-3 | The distortion at 0.575 nm, registered | 0.326 | 0.326 | yes |
| S4-3 | The curve at 0.45 nm | 0.45 | 0.45 | yes |
| S4-3 | The curve at 0.5 nm | 0.40 | 0.40 | yes |
| S4-3 | The curve at 0.7 nm | 0.24 | 0.24 | yes |
| S4-3 | The curve at 0.8 nm | 0.19 | 0.19 | yes |
| S4-3 | The curve at 1 nm | 0.12 | 0.12 | yes |
| S4-3 | The curve at 1.5 nm | 0.05 | 0.05 | yes |
| S4-3 | The curve at each class mark, against the spike's report | 8 values | 8 values | yes |
| S4-3 | The compensated share at W1 | 0.846 | 0.846 | yes |
| S4-3 | The compensated share at W2′ | 0.638 | 0.638 | yes |
| S4-3 | The compensated share at W2 | 0.587 | 0.587 | yes |
| S4-3 | Each share, against the mean of its five replicas | 3 values, to 10⁻⁶ of each | 3 values, to 10⁻⁶ of each | yes |
| S4-3 | The class at the registered distance | distorts | distorts | yes |
| D4-07 | A state point, as registered | cheap at 1 mol/kg, rentable at 0.1 mol/kg | cheap at 1 mol/kg, rentable at 0.1 mol/kg | yes |
| D4-07 | The friction share, as registered | cheap at 1 mol/kg, rentable at 0.1 mol/kg | cheap at 1 mol/kg, rentable at 0.1 mol/kg | yes |
| D4-07 | Both force fields, as registered | not calibrated, not calibrated | not calibrated, not calibrated | yes |
| D4-07 | The wall, as registered | distorts | distorts | yes |
| S5a-1 | C's rest norm over v1's at 0.1 M, level4 | 1.79 | 1.79 | yes |
| S5a-1 | C's rest norm over v1's at 0.1 M, level5 | 2.63 | 2.63 | yes |
| S5a-1 | Both norms fall at every level | yes | yes | yes |
| S5a-2 | A's spread at 0.1 M | 0.32 | 0.32 | yes |
| S5a-2 | A's spread at 0.1 M | 0.32 | 0.32 | yes |
| S5a-2 | A's spread at 0.1 M | 0.32 | 0.32 | yes |
| S5a-2 | E's spread at 0.1 M | 0.022 | 0.022 | yes |
| S5a-2 | E's spread at 0.1 M | 0.022 | 0.022 | yes |
| S5a-2 | E's spread at 0.1 M | 0.022 | 0.022 | yes |
| S5a-2 | C's least spread on S1's meshes | 0.005 | 0.005 | yes |
| S5a-2 | C's largest spread on S1's meshes | 0.007 | 0.007 | yes |
| I5a-1 | C's rest norm over v1's at 0.1 M, level4 | 1.79 | 1.79 | yes |
| I5a-1 | C's rest norm over v1's at 0.1 M, level5 | 2.63 | 2.63 | yes |
| I5a-1 | K2's rest norms against `results/runs.csv` | 20 values | 20 values | yes |
| I5a-1 | The rest norm's bound, three times v1's | 12 values, to 10⁻⁶ of each | 12 values, to 10⁻⁶ of each | yes |
| I5a-1 | K2's levels | level3, level4 | level3, level4 | yes |
| S5b-1 | S's bias over v1's at 0.8 nm | 1.355 | 1.355 | yes |
| S5b-1 | Every bias under 1.5 times v1's | yes | yes | yes |
| S5b-2 | S under slcw at the pinned configuration | 121 | 121 | yes |
| S5b-2 | A under slcw at the pinned configuration | 86 | 86 | yes |
| S5b-2 | C+ under slcw at the pinned configuration | 122 | 122 | yes |
| S5b-2 | S under sl at the pinned configuration | 92 | 92 | yes |
| S5b-2 | The paths that stall | A slcw at 1.2 nm, S slcw at 1.2 nm | A slcw at 1.2 nm, S slcw at 1.2 nm | yes |
| S5b-2 | Every bar and stall against the report's table | 18 values | 18 values | yes |
| S5b-2 | `sl` takes fewer iterations | yes | yes | yes |
| I5b-1 | Every ratio of the report's table | 16 values | 16 values | yes |
| I5b-1 | The first run's medians against `results/timing.csv` | 12 values | 12 values | yes |
| I5b-1 | The check's extremes, in `check.md` | 3.7 and 6.4 | 3.7 and 6.4 | yes |
| A5b-1 | Without stabilisation S stops on the step to -0.08 C/m², at the gate | yes | yes | yes |
| A5b-1 | The gate's Cl⁻ value, -7.25171 | within 10⁻³ | -7.25171, off by 6.4e-08 | yes |
| A5b-1 | With the streamline term S reaches -0.12 C/m² and +50 mV | yes | yes | yes |
| A5b-1 | Its current there, 1.19254e-10 A | within 10⁻³ | 1.19254e-10 A, off by 2.9e-06 | yes |
| A5b-1 | Newton iterations of each step against `results/runs.csv` | 13 values | 13 values | yes |
| S5c-1 | A4 over A2 on the working mesh | 1.49 | 1.49 | yes |
| S5c-1 | A4 over A2 on the level4 mesh | 1.56 | 1.56 | yes |
| S5c-1 | A4m over A2 on the working mesh | 2.33 | 2.33 | yes |
| S5c-1 | A4m over A2 on the level4 mesh | 2.24 | 2.24 | yes |
| S5c-1 | C+ over v1 on working | 2.70 | 2.70 | yes |
| S5c-1 | C+ over v1 on level4 | 2.70 | 2.70 | yes |
| S5c-1 | C+ over v1 on clya | 2.24 | 2.24 | yes |
| S5c-1 | Every ratio under its bound | yes | yes | yes |
| S5c-1 | The check's own C+ over v1 | 2.83 | 2.83 | yes |
| S5c-2 | The largest gap between s=1 and Bf | 0.152 | 0.152 | yes |
| S5c-2 | The gap printed for the reacting species | 0.152 | 0.152 | yes |
| S5c-2 | The gap printed for no reaction | 0.165 | 0.165 | yes |
| I5c-1 | The largest flux difference at the published rate, % | 19 | 19 | yes |
| I5c-1 | and at a factor of 10⁶ | 3e-05 | 3e-05 | yes |
| I5c-1 | The profiles are those of S5c-2 | 2886 values, to 10⁻⁶ of each | 2886 values, to 10⁻⁶ of each | yes |
| A1-1 | The displacement's curve at 0.1M-100mV, over its median size | at most 10⁻⁶ | 4.4e-09 | yes |
| A1-1 | The charge's curve at 0.1M-100mV, over its median size | at most 10⁻⁶ | 5.2e-10 | yes |
| A1-1 | The displacement's curve at 0.1M+100mV, over its median size | at most 10⁻⁶ | 2.1e-09 | yes |
| A1-1 | The charge's curve at 0.1M+100mV, over its median size | at most 10⁻⁶ | 5.7e-10 | yes |
| A1-1 | The displacement's curve at 1M+100mV, over its median size | at most 10⁻⁶ | 1.5e-09 | yes |
| A1-1 | The charge's curve at 1M+100mV, over its median size | at most 10⁻⁶ | 3.9e-10 | yes |
| A1-1 | States drawn that converged | 6 | 6 | yes |
| S1-1 | The worst error of C1 | 1.0e-07 | 1.0e-07 | yes |
| S1-1 | Where it lies | 0.1M+100mV, q4, Q | 0.1M+100mV, q4, Q | yes |
| S1-1 | The combinations | 117 | 117 | yes |
| S1-1 | The directions | 13 | 13 | yes |
| S1-1 | All under the bound | 10⁻⁶ | 1.0e-07 | yes |
| S1-1 | The worst error against the derivative itself, in the report | 2.2e-07 | 2.2e-07 | yes |
| S1-2 | The gradient along the radius, pA/nm | 110.08 | 110.08 | yes |
| S1-2 | Its gap from the fit, % | 0.019 | 0.019 | yes |
| S1-2 | The gap along the thickness, % | 0.16 | 0.16 | yes |
| S1-2 | Points in each panel | 9 | 9 | yes |
| S1-2 | The thickness's gap by a cubic fit, % | 0.57 | 0.57 | yes |
| I1-1 | Eleven shares near a rim against the report's table | 11 values | 11 values | yes |
| I1-1 | The current's share for the wall's charge at 0.1 M and -100 mV, on the result file | 31 % | 31 % | yes |
| I1-1 | That part of the wall, % | 17 | 17 | yes |
| S3-1 | O1 at 0.3, +100 mV and -4 e, kT | 0.511 | 0.511 | yes |
| S3-1 | O2 at 0.3, +100 mV and -4 e, kT | 0.525 | 0.525 | yes |
| S3-2 | The positions L3 judges against `results/marks-blockade.csv` | 60 values | 60 values | yes |
| S3-2 | The reference at 0.1 with -4 e and -6.5 nm, % | -0.22 | -0.22 | yes |
| S3-2 | The reference at 0.1 with -4 e and +6.5 nm, % | 0.20 | 0.20 | yes |
| I3-1 | Every step of `results/marks-landscape.csv` | 96 values, to 10⁻⁶ of each | 96 values, to 10⁻⁶ of each | yes |
| I3-1 | The steps of each part against `results/parts.csv` | 38 values, to 10⁻⁶ of each | 38 values, to 10⁻⁶ of each | yes |
| S2-1 | The pooled rank agreement | 0.938 | 0.938 | yes |
| S2-1 | The median over cells | 0.864 | 0.864 | yes |
| S2-1 | The lowest cell | 0.093 | 0.093 | yes |
| S2-1 | Cells under the floor, all at 3.5 and 5 nm | 5 | 5 | yes |
| S2-1 | Cells not scored | 1 M at 3.5 and 5 nm | [(1.0, 3.5), (1.0, 5.0)] | yes |
| S2-2 | V3's conductance over the reference's, least | 0.56 | 0.56 | yes |
| S2-2 | and largest | 0.58 | 0.58 | yes |
| S2-2 | The designs | 450 | 450 | yes |
| I2-1 | V3's scored cells under the floor | Five of 28 | 5 of 28 | yes |
| I2-1 | M1 to M5 of each model, both ranges, against the report's tables | 38 values | 38 values | yes |
| I2-1 | Which of those marks fail | 38 values | 38 values | yes |
| I2-1 | The exploratory variant's marks, in `results/after-check.txt` | 8 values | 8 values | yes |
| I2-1 | V3's lowest cell, as in S2-1 | 0.093 | 0.093 | yes |
| D2-03 | The groups, and S2-1's cells | 30 | 30 | yes |
| D2-03 | The pores of one group, as its label says | 15 | 15 | yes |
| D2-03 | The pores of all groups | 450 | 450 | yes |
| D2-03 | The limits | 0.90, 0.80, 0.50 | 0.90, 0.80, 0.50 | yes |
| D2-08 | The ranking test as registered | 0.938, 0.864, 0.093 | 0.938, 0.864, 0.093 | yes |
| D2-08 | The same, computed for S2-1 | 0.938, 0.864, 0.093 | 0.938, 0.864, 0.093 | yes |
| D2-08 | With one series for the total current | 0.975, 0.907, 0.629 | 0.975, 0.907, 0.629 | yes |
| D2-08 | The limits | 0.90, 0.80, 0.50 | 0.90, 0.80, 0.50 | yes |
| D2b-05 | Spike 2's pores, as the product of its levels | 450 | 450 | yes |
| D2b-05 | Spike 2b's pores, as the product of its levels | 360 | 360 | yes |
| D2b-05 | Concentrations that both sets have | none | none | yes |
| D2b-05 | Every new level lies at or between seen ones | yes | yes | yes |
| D2b-07 | W2 on all pores, kept and near-best | 17 of 20, 1 near-best | 17 of 20, 1 near-best | yes |
| D2b-07 | W2 on 1 nm and above | 9 of 12, 0 near-best | 9 of 12, 0 near-best | yes |
| D2b-07 | The same at 0.8 of the median | 20 of 20, 0 near-best; 12 of 12, 0 near-best | 20 of 20, 0 near-best; 12 of 12, 0 near-best | yes |
| D2b-07 | W2's recall, and I2b-1's | 0.90, 0.75 | 0.90, 0.75 | yes |
| D2b-07 | W1's recall, and I2b-1's | 1.00, 1.00 | 1.00, 1.00 | yes |
| D2b-07 | The least count that meets the limit | 18, 11 | 18, 11 | yes |
| D2b-10 | W1 on both ranges, and S2b-2's first row | pass, pass | pass, pass | yes |
| D2b-10 | W2 on both ranges, and S2b-2's first row | pass, fail on M4 | pass, fail on M4 | yes |
| D2b-10 | Spike 2's model on both ranges | fail, fail | fail, fail | yes |
| D2b-10 | As measured, and S2b-2's last row | fail on M1, fail on M1, fail on M4, fail on M4 | fail on M1, fail on M1, fail on M4, fail on M4 | yes |
| D3-03 | The positions, and those of the full solves | -14.0, -10.0, -7.5, -6.5, -5.5, -4.0, -2.0, 0.0, 2.0, 4.0, 5.5, 6.5, 7.5, 10.0, 14.0 | -14.0, -10.0, -7.5, -6.5, -5.5, -4.0, -2.0, 0.0, 2.0, 4.0, 5.5, 6.5, 7.5, 10.0, 14.0 | yes |
| D3-03 | The ratios, and those of the full solves | 0.1, 0.2, 0.3, 0.5, 0.7 | 0.1, 0.2, 0.3, 0.5, 0.7 | yes |
| D5a-05 | The current's shift, % | -0.747 to 0.5443 | within 0.8 | yes |
| D5a-05 | The cation's share, shift | -0.01338 to -0.01038 | about 0.01 | yes |
| D5a-05 | The flow's shift at 0.1 M, % | -5.613 to -4.07 | -6 to -4 | yes |
| D5a-05 | The flow's shift at 1 M, % | -12.16 to -12.06 | -12 | yes |
| D5b-04 | The coupled law's shift, % | within 0.01 | 0.00989 | yes |
| D5b-04 | The diagonal law's shift, % | 21.9 lower | -21.92 | yes |
| I0-1 | Every cell of every card, as text | 84 values | 84 values | yes |
| I0-1 | The bands and their order | Wave 1, Wave 2, Wave 2b, Wave 3, *v1's own phases* | Wave 1, Wave 2, Wave 2b, Wave 3, *v1's own phases* | yes |
| S2b-1 | W1's lowest scored cell | 0.718 | 0.718 | yes |
| S2b-1 | W2's lowest scored cell | 0.854 | 0.854 | yes |
| S2b-1 | V3's lowest scored cell | -0.146 | -0.146 | yes |
| S2b-1 | W1 in the unscored cell at 0.6 M and 5 nm | 0.454 | 0.454 | yes |
| S2b-1 | Every cell against `results/scores.md`, to its two decimals | 72 values | 72 values | yes |
| S2b-2 | The errors that slide 2b-09 names | 4 values | 4 values | yes |
| S2b-2 | M1 for W1 in its fails | 0.454 | 0.454 | yes |
| S2b-2 | M4 for W2 on the whole set at the measured transport error | 0.85 | 0.85 | yes |
| S2b-2 | Every class against the report's table | 16 values | 16 values | yes |
| S2b-2 | The first row alone is registered | registered, then three exploratory | registered, then 3 exploratory | yes |
| S2b-2 | `check.md` repeats 0.454 and 0.85 | both | both | yes |
| I2b-1 | The strongest charge | -0.1 | -0.1 | yes |
| I2b-1 | M1 to M5, each model, range and reference | 76 values | 76 values | yes |
| I2b-1 | Which of those marks fail | 76 values | 76 values | yes |
| I2b-1 | The fourth objective at 0.8 of the median, recall and regret | 16 values | 16 values | yes |
| I2b-1 | Rank agreement in each cell, each model and observable | 288 values | 288 values | yes |
| I2b-1 | Rank agreement on the block outside, each model and reference | 32 values | 32 values | yes |
| A5c-1 | Bf at +100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | s=1 at +100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | s=0 at +100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | Bf at -100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | s=1 at -100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | s=0 at -100 mV, the largest difference in pH | at most 0.002 | 5.0e-08 | yes |
| A5c-1 | The largest gap from the reduction | 0.152 | 0.152 | yes |
| A5c-1 | States drawn that converged | 27 | 27 | yes |
| A2-1 | Conductance at 0 C/m², 3.816679e-11 S | within 0.5 % | 3.816679e-11 S, off by 0.0e+00 | yes |
| A2-1 | V3's conductance at 0 C/m² | within 10⁻⁶ | off by 1.1e-12 | yes |
| A2-1 | Conductance at -0.01 C/m², 6.334067e-11 S | within 0.5 % | 6.334067e-11 S, off by 0.0e+00 | yes |
| A2-1 | V3's conductance at -0.01 C/m² | within 10⁻⁶ | off by 3.6e-13 | yes |
| A2-1 | Conductance at -0.02 C/m², 9.707299e-11 S | within 0.5 % | 9.707299e-11 S, off by 0.0e+00 | yes |
| A2-1 | Conductance at -0.03 C/m², 1.229709e-10 S | within 0.5 % | 1.229709e-10 S, off by 0.0e+00 | yes |
| A2-1 | V3's conductance at -0.03 C/m² | within 10⁻⁶ | off by 1.7e-13 | yes |
| A2-1 | Conductance at -0.04 C/m², 1.438169e-10 S | within 0.5 % | 1.438169e-10 S, off by 0.0e+00 | yes |
| A2-1 | Conductance at -0.055 C/m², 1.690114e-10 S | within 0.5 % | 1.690114e-10 S, off by 0.0e+00 | yes |
| A2-1 | Conductance at -0.07 C/m², 1.893876e-10 S | within 0.5 % | 1.893876e-10 S, off by 0.0e+00 | yes |
| A2-1 | Conductance at -0.085 C/m², 2.065067e-10 S | within 0.5 % | 2.065067e-10 S, off by 0.0e+00 | yes |
| A2-1 | Conductance at -0.1 C/m², 2.212861e-10 S | within 0.5 % | 2.212861e-10 S, off by 0.0e+00 | yes |
| A2-1 | V3's conductance at -0.1 C/m² | within 10⁻⁶ | off by 4.2e-13 | yes |
| A2-1 | Na⁺ over bulk at the far edge | within 1 % of 1 | off by 2.2e-04 | yes |
| A2-1 | States drawn that converged | 9 | 9 | yes |
| D5c-02 | A limit, as S5c-1 draws it | limit with one: 1.4, with two: 1.8 | limit with one: 1.4, with two: 1.8 | yes |
| D5c-02 | A limit, as S5c-1 draws it | limit with one: 1.8, with two: 2.6 | limit with one: 1.8, with two: 2.6 | yes |
| D5c-09 | A limit, as S5c-1 draws it | limit: 3 times v1's step | limit: 3 times v1's step | yes |
| D5c-09 | A limit, as S5c-1 draws it | limit: 1.25 times this step | limit: 1.25 times this step | yes |
| 0-01 | The words on the slide and in its notes | 38 and 62 | 38 and 62 | yes |
| 0-02 | The words on the slide and in its notes | 26 and 72 | 26 and 72 | yes |
| 0-03 | The words on the slide and in its notes | 20 and 68 | 20 and 68 | yes |
| 1-01 | The words on the slide and in its notes | 37 and 79 | 37 and 79 | yes |
| 1-02 | The words on the slide and in its notes | 38 and 78 | 38 and 78 | yes |
| 1-03 | The words on the slide and in its notes | 39 and 79 | 39 and 79 | yes |
| 1-04 | The words on the slide and in its notes | 39 and 61 | 39 and 61 | yes |
| 1-05 | The words on the slide and in its notes | 37 and 117 | 37 and 117 | yes |
| 1-06 | The words on the slide and in its notes | 40 and 75 | 40 and 75 | yes |
| 2-01 | The words on the slide and in its notes | 34 and 72 | 34 and 72 | yes |
| 2-02 | The words on the slide and in its notes | 28 and 69 | 28 and 69 | yes |
| 2-03 | The words on the slide and in its notes | 40 and 80 | 40 and 80 | yes |
| 2-04 | The words on the slide and in its notes | 39 and 71 | 39 and 71 | yes |
| 2-05 | The words on the slide and in its notes | 39 and 63 | 39 and 63 | yes |
| 2-06 | The words on the slide and in its notes | 36 and 75 | 36 and 75 | yes |
| 2-07 | The words on the slide and in its notes | 40 and 68 | 40 and 68 | yes |
| 2-08 | The words on the slide and in its notes | 39 and 59 | 39 and 59 | yes |
| 2-09 | The words on the slide and in its notes | 39 and 77 | 39 and 77 | yes |
| 2b-01 | The words on the slide and in its notes | 37 and 114 | 37 and 114 | yes |
| 2b-02 | The words on the slide and in its notes | 40 and 65 | 40 and 65 | yes |
| 2b-03 | The words on the slide and in its notes | 40 and 79 | 40 and 79 | yes |
| 2b-04 | The words on the slide and in its notes | 40 and 118 | 40 and 118 | yes |
| 2b-05 | The words on the slide and in its notes | 33 and 78 | 33 and 78 | yes |
| 2b-06 | The words on the slide and in its notes | 38 and 75 | 38 and 75 | yes |
| 2b-07 | The words on the slide and in its notes | 40 and 79 | 40 and 79 | yes |
| 2b-08 | The words on the slide and in its notes | 40 and 78 | 40 and 78 | yes |
| 2b-09 | The words on the slide and in its notes | 36 and 78 | 36 and 78 | yes |
| 2b-10 | The words on the slide and in its notes | 40 and 80 | 40 and 80 | yes |
| 2b-11 | The words on the slide and in its notes | 40 and 80 | 40 and 80 | yes |
| 3-01 | The words on the slide and in its notes | 38 and 72 | 38 and 72 | yes |
| 3-02 | The words on the slide and in its notes | 40 and 72 | 40 and 72 | yes |
| 3-03 | The words on the slide and in its notes | 39 and 80 | 39 and 80 | yes |
| 3-04 | The words on the slide and in its notes | 38 and 79 | 38 and 79 | yes |
| 3-05 | The words on the slide and in its notes | 39 and 76 | 39 and 76 | yes |
| 3-06 | The words on the slide and in its notes | 39 and 80 | 39 and 80 | yes |
| 3-07 | The words on the slide and in its notes | 40 and 79 | 40 and 79 | yes |
| 3-08 | The words on the slide and in its notes | 40 and 79 | 40 and 79 | yes |
| 4-01 | The words on the slide and in its notes | 39 and 48 | 39 and 48 | yes |
| 4-02 | The words on the slide and in its notes | 32 and 33 | 32 and 33 | yes |
| 4-03 | The words on the slide and in its notes | 39 and 78 | 39 and 78 | yes |
| 4-04 | The words on the slide and in its notes | 38 and 80 | 38 and 80 | yes |
| 4-05 | The words on the slide and in its notes | 38 and 80 | 38 and 80 | yes |
| 4-06 | The words on the slide and in its notes | 38 and 74 | 38 and 74 | yes |
| 4-07 | The words on the slide and in its notes | 40 and 78 | 40 and 78 | yes |
| 5a-01 | The words on the slide and in its notes | 33 and 75 | 33 and 75 | yes |
| 5a-02 | The words on the slide and in its notes | 39 and 75 | 39 and 75 | yes |
| 5a-03 | The words on the slide and in its notes | 36 and 73 | 36 and 73 | yes |
| 5a-04 | The words on the slide and in its notes | 40 and 76 | 40 and 76 | yes |
| 5a-05 | The words on the slide and in its notes | 35 and 80 | 35 and 80 | yes |
| 5a-06 | The words on the slide and in its notes | 40 and 77 | 40 and 77 | yes |
| 5b-01 | The words on the slide and in its notes | 37 and 72 | 37 and 72 | yes |
| 5b-02 | The words on the slide and in its notes | 39 and 79 | 39 and 79 | yes |
| 5b-03 | The words on the slide and in its notes | 38 and 73 | 38 and 73 | yes |
| 5b-04 | The words on the slide and in its notes | 38 and 79 | 38 and 79 | yes |
| 5b-05 | The words on the slide and in its notes | 39 and 119 | 39 and 119 | yes |
| 5b-06 | The words on the slide and in its notes | 39 and 76 | 39 and 76 | yes |
| 5b-07 | The words on the slide and in its notes | 40 and 79 | 40 and 79 | yes |
| 5b-08 | The words on the slide and in its notes | 40 and 77 | 40 and 77 | yes |
| 5c-01 | The words on the slide and in its notes | 37 and 79 | 37 and 79 | yes |
| 5c-02 | The words on the slide and in its notes | 39 and 64 | 39 and 64 | yes |
| 5c-03 | The words on the slide and in its notes | 39 and 79 | 39 and 79 | yes |
| 5c-04 | The words on the slide and in its notes | 40 and 75 | 40 and 75 | yes |
| 5c-05 | The words on the slide and in its notes | 37 and 80 | 37 and 80 | yes |
| 5c-06 | The words on the slide and in its notes | 38 and 75 | 38 and 75 | yes |
| 5c-07 | The words on the slide and in its notes | 39 and 116 | 39 and 116 | yes |
| 5c-08 | The words on the slide and in its notes | 40 and 77 | 40 and 77 | yes |
| 5c-09 | The words on the slide and in its notes | 40 and 75 | 40 and 75 | yes |
| 5c-10 | The words on the slide and in its notes | 39 and 79 | 39 and 79 | yes |
| 5c-11 | The words on the slide and in its notes | 37 and 78 | 37 and 78 | yes |
| C-01 | The words on the slide and in its notes | 19 and 49 | 19 and 49 | yes |
| C-02 | The words on the slide and in its notes | 16 and 71 | 16 and 71 | yes |
| C-03 | The words on the slide and in its notes | 30 and 249 | 30 and 249 | yes |
| C-04 | The words on the slide and in its notes | 19 and 39 | 19 and 39 | yes |
| Text | `report.md` is the writer's at `fd6a59d` | equal | equal | yes |
| Text | `sources.md` is the writer's at `fd6a59d` | equal | equal | yes |
| Text | `figures.md` is the writer's at `fd6a59d` | equal | equal | yes |
| Text | `deck.md` is the writer's at `fd6a59d` | equal | equal | yes |
| Text | `deck-sources.md` is the writer's at `fd6a59d` | equal | equal | yes |
| Text | `report-illustrated.md` less its first line and its image lines | equal | equal | yes |
| Text | The deck's search tag | under 600, quoted here | 267 characters, quoted | yes |
| Contrast | ink on white | at least 4.5 | 17.8 | yes |
| Contrast | muted on white | at least 4.5 | 7.5 | yes |
| Contrast | muted on the frame | at least 4.5 | 7.0 | yes |
| Contrast | the accent on white | at least 4.5 | 6.7 | yes |
| Contrast | pass on the frame | at least 4.5 | 5.7 | yes |
| Contrast | fail on the frame | at least 4.5 | 6.1 | yes |
| Contrast | ink on the grid's fourth step | at least 4.5 | 7.0 | yes |
| Contrast | white on the grid's fifth step | at least 4.5 | 4.6 | yes |
| Contrast | white on the grid's last step | at least 4.5 | 8.8 | yes |
| Contrast | ink on the membrane | at least 4.5 | 12.2 | yes |

<!-- end of checks -->
