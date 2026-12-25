# Report-out of the future-directions spikes — the storyboard of the deck

**Status:** written on 23 December 2026 under `brief-storyboard.md` at `d27f25b` and `ruling-5.md`,
and revised the same day under `ruling-7.md` at `d42eb19`, `ruling-9.md` at `16b4263`,
`ruling-10.md` at `58270f7`, `ruling-11.md` at `bed88d1`, `ruling-12.md` at `fde31c3`,
`ruling-13.md` at `28ba859` and `ruling-14.md` at `8f41432`, all on `claude/festive-allen-gqh2w1`.
Spike 4's slot was filled on 25 December 2026 under `ruling-15.md` at `aa7bff5`, on the same branch.
It holds the whole deck, 73 slides: the opening, Spikes 1, 2, 2b, 3, 4, 5a, 5b and 5c, and the
closing.
The approved [report.md](report.md) remains the full and traced record, and this storyboard states
no result that it does not. [deck-sources.md](deck-sources.md) traces every title, sentence, number
and depicted fact. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## How to read an entry

Each slide has one entry. Its heading gives the identifier and the kind of slide: opening, problem,
solution, result, conclusion or closing.

- **Title** and **Words** are the text on the slide, word for word. The words are numbered in the
  order in which they stand, and the number in brackets is their count, of at most 40.
- **Ruling** is a ruling that bears on a verdict, quoted with its date. It stands on the slide and
  is not counted. A ruling that sets a spike up is quoted in the notes instead. On 2b-11 the
  author's reason for the ruling stands under it, in the deck's words, and is not counted either.
- **List** holds the entries of a list on a closing slide, word for word. They are not counted.
- **Visual** is one of two things.
  - *A figure of [figures.md](figures.md)*, by its identifier. *Setting* says what it opens on and
    how its labels read on this slide: each label is given in quotation marks, beside the label that
    it replaces: the built figure's, as its module stands on `claude/report-out-figures` at
    `ee4b99b`, and at `89e5d1b` for I3-1, I5a-1 and I5b-1, or the entry's where the figure is not
    built, as for S4-1, S4-2 and S4-3. A label that no *Setting* names is
    unchanged. *Left out* names what the deck omits. The figure's entry in `figures.md` still
    governs its data, its check and what would mislead.
  - *A new diagram*, with the identifier `D` and the slide's own. *Elements and labels* lists
    everything drawn, with each label in quotation marks and the count of the labels' words, of at
    most 40. *Layout*, *What carries meaning* and *What moves or responds* follow. *Depicted facts*
    numbers each fact the diagram shows; `deck-sources.md` gives its source under the same number.
- **Text alternative** says what the visual shows, for a viewer who cannot see it. A figure that the
  deck does not simplify keeps the text alternative of its entry in `figures.md`.
- **What the viewer must grasp** is what someone who sees the slide for ten seconds should be able
  to say.
- **What would mislead** is what the drawing of a new diagram must avoid.
- **Notes** are what a presenter adds aloud. A viewer opens them from the slide. The number in
  brackets is their count, of at most 80, or 120 on a slide with an animation, and 250 on C-03.
  *The verdict as registered* stands in the notes of a conclusion slide, in quotation marks, and is
  not counted.

A word is counted as any run of characters between spaces that holds a letter or a digit, and a
percent sign counts as a word, whether or not punctuation follows it.

## The drawing conventions

Every new diagram that shows a pore follows these, so that the same thing looks the same on every
slide.

- **The pore** is drawn as a cut along its axis, and the axis runs from left to right. The membrane
  is an upright slab in the middle, the pore is a channel through it, and a reservoir lies on each
  side. A *mouth* is one of the pore's two openings.
- **The same things keep the same marks.** The membrane is a grey slab. A fixed charge on the wall
  is a small bare minus or plus sign on the wall's line, without a circle. A cation is a filled
  circle marked `+`, and an anion is an open circle marked `−`. An analyte is a large sphere.
- **One arrow means one thing.** A thin arrow that starts at an ion is that ion's motion. A thick
  solid arrow is an electric current, and it points the way positive charge is carried; it is drawn
  only where a slide speaks of a current. A hollow arrow is the water flow. A dashed arrow is the
  electric field, and an arrow drawn from the centre of a body is a force on that body. The order of
  steps, from one box or stage of a diagram to the next, is a grey line with an open head, which is
  none of these arrows. Cations and anions that a field moves in opposite directions carry currents
  that add; carried the same way by the water, their currents are opposite and cancel.
- **A circuit** is drawn under the pore, with each resistor under the part of the pore that it
  stands for.
- **Colours** are those of *The look* in `brief-stage-2.md`. The two ions take the deck's two series
  colours, and no colour carries a meaning alone: each mark also differs in shape or sign.
- **The axes of a chart** keep their units, and the entry says which axis is linear and which is
  logarithmic. An axis of a grid of groups lists levels and has no scale.
- **No identifier on a slide.** The identifier of a figure or a diagram stays in this storyboard.
- **The status** is a word on every visual, at the drawing's lower right. A new diagram carries
  *Schematic*, or the status of the table it draws from where its entry says so. A figure carries
  the status its entry gives.
- **An animation** opens on its first frame and plays when the viewer starts it. Each frame keeps
  the status that its entry in `figures.md` orders.
- **The models keep the same names.** *v1* is nanopnp's validated model. Where a simpler model
  stands beside it, the slides call it *the full model*: it is solved on the 2D cut. *The 1D model*
  is the reduced model of Spikes 2 and 2b; Spike 2 scored three versions of it, and the slides show
  the third, which Spike 2b's part calls *Spike 2's model*.

## The opening

### 0-01 · opening

- **Title.** nanopnp computes how ions and water cross a nanopore
- **Words.** (38)
  1. From a pore, a salt and a voltage, nanopnp computes the current, each ion's share of it and the
     water flow.
  2. Its validated model is called v1, or the full model where a simpler one stands beside it.
- **Visual.** New diagram `D0-01`, *Schematic*.
  - *Elements and labels.* (29 words of labels)
    - (a) The membrane, an upright grey slab. Label: "membrane".
    - (b) The pore, a straight channel through the membrane, with small minus signs along its wall.
      Labels: "pore"; "charged wall".
    - (c) A reservoir on each side of the membrane. Labels: "reservoir"; "reservoir".
    - (d) Cations and anions in both reservoirs and in the pore, with more cations than anions
      inside the pore. Labels: "Na⁺"; "Cl⁻".
    - (e) A voltage source joined to the two reservoirs, its positive side at the left. Label:
      "voltage".
    - (f) Inside the pore, one cation with a thin motion arrow to the right and one anion with a
      thin motion arrow to the left. No label.
    - (g) One thick arrow through the pore to the right, for the electric current that the two ions
      carry together. Label: "electric current".
    - (h) A hollow arrow through the pore to the right. Label: "water flow".
    - (i) A dashed line along the pore's axis. Label: "axis of symmetry".
    - (j) A panel at the right, under a heading, that lists what the model returns. Labels: "what
      the model returns"; "conductance"; "cation's share of the current"; "water flow rate".
  - *Layout.* The cut of the pore fills the left two thirds of the slide, drawn by the conventions.
    The panel stands at the right.
  - *What carries meaning.* The signs carry meaning: a negative wall, more cations than anions
    inside the pore, the two ions moving in opposite directions, one electric current in the
    direction in which the cations move, and the water moving with the cations. The pore's shape and
    size and the number of ions are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. A voltage across the membrane drives an ion current through the pore, and the conductance
      is that current over the voltage.
    - F2. The cation's share of the current, which is its transport number, and the water's flow
      rate are computed with the conductance.
    - F3. A charged wall holds more counter-ions than co-ions near it.
    - F4. Cations and anions move in opposite directions under the field, and their electric
      currents add.
    - F5. With a negatively charged wall the water flows with the field, the way the cations move.
    - F6. The model is solved on a 2D cut that stands for a round pore by symmetry about its axis.
- **Text alternative.** A cut through a membrane with a pore between two reservoirs of salt
  solution. A voltage moves the cations one way through the pore and the anions the other way, and
  the two carry one electric current. Water flows with the cations along the negatively charged
  wall. A panel lists what the model returns: the conductance, the cation's share of the current and
  the water flow rate.
- **What the viewer must grasp.** nanopnp takes a pore, a salt and a voltage and returns the
  current, each ion's share of it and the water flow.
- **What would mislead.** The straight cylinder read as the only shape that nanopnp solves. The
  number and the places of the ions read as data. The pore read as drawn to scale. The two thin
  arrows read as two currents that cancel.
- **Notes.** (62) The model is called ePNP-NS: extended Poisson–Nernst–Planck and Navier–Stokes, the
  equations for the potential, the ions and the water. It solves the electric potential, the ions'
  concentrations and the flow together. The pore is taken as round, so a flat cut through it stands
  for the whole pore. The share of the current that the cation carries is called its transport
  number.

### 0-02 · opening

- **Title.** Eight spikes tested ideas before the plan is rewritten
- **Words.** (26)
  1. A spike is a short study that tests an idea before nanopnp's next plan relies on it.
  2. An independent checker then tried to break each result.
- **Visual.** New diagram `D0-02`, *Schematic*.
  - *Elements and labels.* (31 words of labels)
    - (a) A box for the spike's brief. Label: "brief: the question and the pass marks, registered
      before any run".
    - (b) A box for the spike's own session. Label: "the runs".
    - (c) A box for the check. Label: "independent check".
    - (d) A box for the verdict. Label: "verdict, in the registered words".
    - (e) A box with a dashed outline for a ruling. Label: "ruling of nanopnp's author, where one
      was given".
    - (f) A box for the plan. Label: "the next plan".
    - (g) An arrow from each box to the next, and a second arrow from the verdict past the dashed
      box to the plan. No label.
  - *Layout.* Six boxes in one row from left to right, joined by arrows.
  - *What carries meaning.* The order of the boxes carries meaning. The dashed outline and the arrow
    past it mean that not every spike has a ruling. The boxes' sizes are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Each spike ran from a brief whose marks were registered before any solve, in a session of
      its own.
    - F2. A fresh agent then checked each result, told to try to break it, and the overview lists an
      outcome only after that check.
    - F3. A ruling of the author stands beside a verdict and changes none.
    - F4. The spikes deliver their measurements before the waves of the plan are planned.
- **Text alternative.** A chain of six steps from left to right. A brief registers the question and
  the pass marks before any run, the spike runs, an independent check follows, and the verdict is
  given in the registered words. Where nanopnp's author gave a ruling it stands after the verdict,
  and the next plan comes last.
- **What the viewer must grasp.** Each spike is judged against marks fixed in advance, and every
  result was then checked independently.
- **What would mislead.** The ruling read as a step that every spike went through, or as a part of
  the verdict.
- **Notes.** (72) "Registered" means fixed in writing before any run, as each spike's marks were.
  The plan is nanopnp's plan for the work after its first version, and the author is the scientist
  who writes nanopnp. Each brief's draft was read twice by a fresh reviewer before its approval and
  was not edited afterwards. On a conclusion slide the verdict is told in a plain sentence, and
  these notes then quote its registered words.

### 0-03 · opening

- **Title.** Each spike serves a part of the plan
- **Words.** (20)
  1. The deck takes the spikes in number order.
  2. Each part tells a problem, a proposal, the results and a conclusion.
- **Visual.** New diagram `D0-03`, *Schematic*.
  - *Elements and labels.* (39 words of labels)
    - (a) Three boxes side by side, of equal height, each headed by a part of the plan. Labels:
      "electrolyte physics, analyte motion"; "pore design"; "molecular dynamics".
    - (b) In the first box, four cards one under another. Labels: "3 analyte forces"; "5a ions in
      balance at rest"; "5b friction between ions"; "5c more species, buffer".
    - (c) In the second box, three cards one under another. Labels: "1 shape, charge sensitivity";
      "2 fast 1D model"; "2b repaired model".
    - (d) In the third box, one card. Label: "4 simulated salt".
  - *Layout.* The three boxes stand side by side across the slide, in the order given, the first the
    widest. Inside a box the cards stand in number order from the top. No lines join the cards.
  - *What carries meaning.* The box in which a card stands carries meaning. The cards' sizes and the
    boxes' widths are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Spike 3 bears on BD-1, the open pore's fields, in Wave 1, and Spikes 5a, 5b and 5c on Wave
      1's free-energy model, coupled flux, further species, buffer and assembly.
    - F2. Spikes 2 and 2b bear on the 1D pre-filter of Level 1 in Wave 2, and Spike 1 on Level 2,
      the adjoint gradient, in Wave 2b.
    - F3. Spike 4 bears on MD-2, bulk electrolyte MD, in Wave 3.
    - F4. The cards' labels retell what each spike is about: the adjoint gradient for shape and
      charge; the 1D reduced model's ranking, at a cost of 0.46 ms; two repaired mouth terms; the
      force on an analyte; bulk electrolyte MD; v1's closures in one free-energy structure, so that
      the ions are in balance at rest; the ions' mutual friction; further species and the buffer.
    - F5. The three boxes are the plan's waves: the first extends the electrolyte's physics and
      follows an analyte's motion, the second designs pores, and the third brings in molecular
      dynamics.
- **Text alternative.** Three boxes stand for three parts of the plan. The first, electrolyte
  physics and analyte motion, holds Spikes 3, 5a, 5b and 5c. The second, pore design, holds Spikes
  1, 2 and 2b. The third, molecular dynamics, holds Spike 4. Each card names its spike in a few
  words, such as "2 fast 1D model".
- **What the viewer must grasp.** The eight spikes feed three parts of the plan, and four of them
  feed the first.
- **What would mislead.** A card's place inside its box read as a result. A colour or a mark on a
  card read as a verdict: this map carries none.
- **Notes.** (68) The three boxes are the plan's Waves 1, 2 and 3. Spike 1's gradients belong to a
  later step of the second wave, which was conditional on that spike. Spikes 1 and 3 also bear on
  phases of v1 itself. The overview lists five spikes: Spike 5 was run in three parts, and Spike 2b
  followed Spike 2's failure. The closing returns to this map with every verdict.

## Spike 1 — gradients for design

### 1-01 · problem

- **Title.** Sculpting a pore needs the slope in every parameter
- **Words.** (37)
  1. A later design tool sculpts the wall and its charge, with 20 to 200 or more parameters.
  2. It needs a result's slope in every one, such as the current's; the model does not give it for
     free.
- **Visual.** New diagram `D1-01`, *Schematic*.
  - *Elements and labels.* (19 words of labels)
    - (a) The pore, drawn by the conventions, with a negative wall. No label.
    - (b) Along the wall, a row of short double-headed arrows across it, each a possible
      displacement of the wall. Label: "move the wall?".
    - (c) Beside the upper wall, on the membrane's side of its line, a second row of signs, plus and
      minus by turns, each with a question mark after it. Label: "change its charge?".
    - (d) A meter on the pore's ion current. Label: "current".
    - (e) A faint band along the wall inside the pore. Label: "distance to the wall, used by the
      model".
    - (f) A line of text beside the pore. Label: "20 to 200+ parameters".
  - *Layout.* The pore fills the slide. The wall's own minus signs stand on the wall's line all
    along both walls, as the conventions draw them. The double-headed arrows cross the upper wall,
    and the signs with question marks stand between them, set off from the line. The band lies along
    the lower wall, and the meter stands at the right mouth.
  - *What carries meaning.* The double-headed arrows across the wall and the signs with question
    marks stand for the two kinds of parameter; they are neither an ion's motion nor a current. The
    band stands for a field that the model computes from the wall's position. The number and the
    places of the arrows and signs are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Level 2 sculpts a wall and its charge by gradients.
    - F2. Level 2 has 20 to 200 or more parameters.
    - F3. The model's wall-distance field is handed to the equations as a fixed field, so the shape
      derivative sees none of its dependence on the shape.
- **Text alternative.** A pore whose wall carries many small arrows across it and many charge signs
  with question marks: each is a parameter that a design tool could change. A meter reads the
  current. A band along the wall stands for the distance to the wall, which the model uses and which
  depends on the wall's position.
- **What the viewer must grasp.** A gradient-based design tool needs a result's slope in every shape
  and charge parameter, and the model does not give it for free.
- **What would mislead.** The arrows read as a design that was made: no pore was sculpted. The
  band's width read as a length.
- **Notes.** (79) The tool is Level 2 of the design track in nanopnp's next plan, which comes after
  the search of Spikes 2 and 2b. The gradient is not free because the model hides how some of its
  parts depend on the wall, among them the distance to the wall. The brief's reviewer had already
  built such a gradient, so the spike does not ask whether one can be had. It measures one against
  marks registered beforehand, and builds no optimiser.

### 1-02 · solution

- **Title.** One backward solve gives a result's slope in all parameters
- **Words.** (38)
  1. An adjoint is one extra solve, run backwards through the model. It gives one result's slope in
     every parameter at once.
  2. For the wall's shape it also runs back through the mesh and the distance to the wall.
- **Visual.** New diagram `D1-02`, *Schematic*.
  - *Elements and labels.* (40 words of labels)
    - (a) At the top, the pore by the conventions, with a negative wall and without what 1-01 adds
      to it. In the cut, a ring of fixed charge round the pore shows as two like clusters of minus
      signs inside the membrane, one above the channel and one under it, a little to the right of
      the membrane's middle. Label: "ring of fixed charge".
    - (b) Under it, a row of five boxes joined by grey lines with open heads, from left to right.
      Labels: "5 shape parameters"; "mesh: the grid of the solve"; "distance to the wall"; "the
      model's equations"; "one result, such as the current".
    - (c) A sixth box over the second and the third, joined by a grey line of its own straight to
      the fourth box. Label: "6 charge parameters".
    - (d) A long grey line with an open head above the boxes, from left to right. Label: "one
      solve".
    - (e) A long dashed grey line with an open head under the boxes, from right to left, with a
      branch to the box of charge parameters. Label: "one adjoint solve: that result's slope in
      every parameter".
  - *Layout.* The pore stands in the upper third. The boxes fill the middle, with the forward line
    above them and the backward line under them.
  - *What carries meaning.* The order of the boxes and the directions of the lines carry meaning: a
    shape parameter acts through the mesh and the distance to the wall, and a charge parameter
    enters the equations straight. The counts of parameters are the source's. The boxes' sizes and
    the number of signs in the ring are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. A gradient is one transposed solve of the state and one transposed pass through the
      wall-distance chain for each quantity, whatever the number of parameters.
    - F2. Five shape parameters, the radius and the membrane's thickness among them, and six charge
      parameters of the wall and of a ring were differentiated.
    - F3. The base is a cylinder with a ring of fixed charge added in the membrane: −4 e, its centre
      3.0 nm from the axis and 1.5 nm from the membrane's middle.
    - F4. A shape parameter moves the mesh, and the wall-distance field depends on the shape.
    - F5. A charge parameter enters the equations by the wall's charge or the ring's, and moves no
      mesh.
- **Text alternative.** A chain of five boxes: the shape parameters, the mesh, the distance to the
  wall, the model's equations and one result, such as the current. The charge parameters join the
  chain at the equations. One solve runs along it. One adjoint solve runs back from the result,
  through the equations to the charge parameters, and on through the distance and the mesh to the
  shape parameters. It returns that result's slope in every parameter. The pore above carries a ring
  of fixed charge in its membrane.
- **What the viewer must grasp.** One extra solve, run backwards, gives one result's slope in every
  parameter; for the wall's shape it also runs back through the mesh and the wall distance.
- **What would mislead.** The chain read as the program's own structure: it is a sketch of what the
  gradient must pass through.
- **Notes.** (78) The test compares the slopes with brute force: a result's change when one
  parameter is nudged both ways, and, for two parameters, the slope through nine pores meshed
  afresh. A control leaves the distance step out and must then be wrong. A gradient may cost at most
  one solve. Three results: the current, the cation's current and the water flow. Three states: NaCl
  at 0.1 M at +100 and −100 mV, and at 1 M at +100 mV.

### 1-03 · result

- **Title.** Every slope matches a brute-force check
- **Words.** (39)
  1. Each slope was checked by nudging its parameter both ways: 117 cases.
  2. The worst error is 1.0 × 10⁻⁷; the limit is 10⁻⁶.
  3. A control without the distance step must fail, and does: wrong by 2.1 × 10⁻² at 0.1 M.
- **Visual.** Figure `S1-1` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The rows are the
    13 directions, and the error runs along the horizontal axis, which is logarithmic. The two
    groups of rows are headed "charge" and "shape", in place of "Charge, mark C1" and "Shape, mark
    S1", and the rows keep their names, from "the wall's charge" to "all five together", but for "a
    bump at the upper mouth", which reads "a bump at the right mouth". A line over the rows reads
    "the 11 parameters, and all of a kind together". The axis reads "relative error of the adjoint's
    slope", in place of "error of the gradient, relative", and the line "limit, 10⁻⁶", in place of
    "bound 10⁻⁶". In the legend the three results are headed "result" and keep "the current", "the
    Na⁺ current" and "the flow", and the three states are headed "state" and keep their salt and
    voltage. The status line reads "registered", in place of "registered, marks C1 and S1". In the
    note under the drawing "gradient" reads "slope" and the rest stays.
  - *Left out.* Nothing.
- **What the viewer must grasp.** The adjoint's slopes agree with brute-force differences in every
  case, far inside the limit.
- **Notes.** (79) The 117 are 13 changes of the pore, for three results at three states: the 11
  parameters, all six of charge together and all five of shape together. The control is the
  current's slope along the radius. The worst error is taken against a floor on the slope's size;
  against the slope itself it is 2.2 × 10⁻⁷. An adjoint built beforehand by the brief's reviewer
  agrees with the session's for all 11 parameters at two states to 1.4 × 10⁻¹².

### 1-04 · result

- **Title.** The slope follows pores that are meshed afresh
- **Words.** (39)
  1. Nine radii and nine thicknesses, 17 pores in all, were meshed afresh.
  2. Along the radius the adjoint's slope lies 0.019 % from the fitted one (limit 2 %).
  3. Along the thickness the test can tell to about 1 %.
- **Visual.** Figure `S1-2` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The two panels
    are headed "radius" and "membrane thickness", in place of "Along the radius" and "Along the
    membrane's thickness". The horizontal axes keep "change of the radius, nm" and "move of each
    face outwards, nm", and the vertical axes read "change of the current, pA", in place of "current
    less the base's, pA"; all are linear. The legend reads "a freshly meshed pore", "fit through the
    nine pores" and "the adjoint's slope", in place of "the quadratic fit of M1" and "the adjoint's
    tangent at the base" for the second and the third. In each panel the values keep their headings,
    "slope by the radius:" and "slope by each face's move:", and the rows read "adjoint" and "fit",
    in place of "tangent" and "fit", with "apart" and "apart, cubic fit" unchanged. The status line
    reads "registered", in place of "registered, mark M1", and a line beside it "all at 0.1 M and
    +100 mV". The note under the drawing stays, with "limit" for "bound".
  - *Left out.* Nothing.
- **What the viewer must grasp.** The adjoint's slope agrees with the slope through freshly meshed
  pores, closely along the radius and to about 1 % along the thickness.
- **Notes.** (61) The unchanged pore is one of the nine in each panel. Along the thickness the
  quadratic fit gives 0.16 %, which flatters: a cubic fit gives 0.57 % for the current and 0.96 %
  for the flow. The comparison was made at one state, 0.1 M and +100 mV, and the other three shapes
  were never compared with a fresh mesh.

### 1-05 · result

- **Title.** The wall's shape matters most near the pore's two rims
- **Words.** (37)
  1. One adjoint solve gives the current's slope all along the wall.
  2. At 0.1 M about half the shape's part lies within 0.5 nm of a rim,
  3. where the values are the mesh's as much as the pore's.
- **Visual.** Animation `A1-1` of `figures.md`, *illustration*.
  - *Setting.* It opens on its first frame, at −100 mV, and plays when the viewer starts it, through
    −50, 0, +50 and +100 mV at 0.1 M, and closes on the still frame at 1 M and +100 mV; a slider
    steps through the frames. The pore's outline lies across the top, from left to right, and the
    two curves stand in two panels under it, one above the other, on one horizontal axis, "position
    along the wall, nm", from −3 to +3, whose two ends are marked "rim: where the wall meets the
    membrane's face". The upper panel is headed "if the wall moves" and its axis reads "slope per nm
    of wall moved, pA/nm for each nm of wall", in place of the entry's "the derivative of the
    current with respect to the wall's normal displacement"; the lower is headed "if the wall's
    charge changes" and its axis reads "slope per unit of wall charge, pA per C/m² for each nm of
    wall", in place of "with respect to its charge". Both are linear, with a line at zero. Each
    panel keeps one scale for the five voltages at 0.1 M. The upper scale ends at the largest size
    that the curve has farther than 0.2 nm from a rim; nearer, the curve is cut at the panel's edge
    and marked "off the scale". The still frame has scales of its own and says "another scale". Each
    frame names its state: "the spike's state" at −100 and +100 mV and at 1 M, and "a new state" at
    −50, 0 and +50 mV. The frame at 0 mV adds "no current at 0 mV, whatever the wall: both slopes
    are zero". The words *Illustration solved for the report* stand on every frame. Of the entry's
    *What must be said*, the third item of the words stands on the slide and the rest is in the
    notes.
  - *Left out.* Nothing.
- **Text alternative.** Two curves along the pore's wall change as the voltage goes from −100 to
  +100 mV. The current's slope with the wall's position is largest near the two rims at every
  voltage but zero. At 0.1 M its slope with the wall's charge is large near one rim and smaller near
  the other, and the larger rim changes with the voltage's sign; at 1 M it is large near both. At 0
  mV both are zero.
- **What the viewer must grasp.** The current responds most to moving the wall near the rims, where
  the computed slope is partly the mesh's; at 0.1 M its response to the wall's charge is larger near
  one rim than near the other.
- **Notes.** (117) An illustration solved for the report, not the spike's own data. The spike took
  slopes at −100 and +100 mV and at 1 M; the other three frames are new. For the charge, the rim
  with the larger slope changes with the voltage's sign. The curve for the wall's position depends
  on how a displacement is spread into the mesh, and the check did not repeat this measure. The wall
  within 0.5 nm of a rim is 17 % of its length. At 1 M it holds 31 % of the shape's part for the
  current and 67 % for the flow. A sculpted rim needs a rounded rim, or a rule that smooths the
  computed displacement.

### 1-06 · conclusion

- **Title.** Gradients for design are feasible
- **Words.** (40)
  1. The gradient is feasible, and Level 2, the gradient-based design tool, may be planned.
  2. The independent check upheld it, at about 0.67 of a solve.
  3. Main limit: one straight pore; no curved or real wall, no meshing within a loop.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** An exact gradient can be had for less than the cost of one solve,
  on the one straight-walled pore that was tested.
- **Notes.** (75) The 0.67 is against an undamped solve, as an optimiser would run it. The result
  holds without added artificial diffusion and does not show that the tool works. Three questions
  stay open: how a displacement spreads into the membrane, the change of mesh between steps, and the
  rim. Ruling, 23 December 2026, nanopnp's author: "Confirm both", of the brief's approval and of
  passing a side check, outside the marks, that read 1.02 × 10⁻¹⁰ against 10⁻¹⁰.
  - *The verdict as registered.* "feasible. Level 2 may be planned".

## Spike 2 — a fast 1D model as a first sieve

### 2-01 · problem

- **Title.** A design search could use a cheap first sieve
- **Words.** (34)
  1. A design tool in nanopnp's next plan searches among candidate pores.
  2. A cheap model could discard candidates before the full model is solved for them, if it ranks
     them as the full model does.
- **Visual.** New diagram `D2-01`, *Schematic*.
  - *Elements and labels.* (15 words of labels)
    - (a) A row of small pores of different radius and wall charge, each drawn by the conventions.
      Label: "candidate pores".
    - (b) A sieve under the row. Label: "cheap 1D model".
    - (c) Pores that leave the sieve at its side, drawn faint. Label: "discarded".
    - (d) A box under the sieve, which the remaining pores enter. Label: "full 2D model: seconds to
      tens of minutes each".
    - (e) An arrow from the row through the sieve to the box. No label.
  - *Layout.* From top to bottom: the candidates, the sieve and the full model. The discarded pores
    leave at the side.
  - *What carries meaning.* The order carries meaning: the cheap model comes first, and the full
    model sees only what passes it. The number of pores, the share that is discarded and the pores'
    shapes are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. An optimiser may discard candidates on the 1D model alone, before the full model is solved
      for them.
    - F2. A full solve takes seconds for a coarse cylinder and tens of minutes for a ClyA reference
      case.
- **Text alternative.** A row of candidate pores falls through a sieve that is labelled as a cheap
  1D model. Some are discarded there. The rest go on to the full 2D model, which takes seconds to
  tens of minutes for each pore.
- **What the viewer must grasp.** A cheap model can serve as a first sieve only if it ranks pores as
  the full model does.
- **What would mislead.** The share of pores discarded read as a number. The sieve read as a part of
  nanopnp that exists: it is the proposal under test.
- **Notes.** (72) The plan is nanopnp's plan for the work after its first version. Its first design
  tool, Level 1, is a search without gradients over 3 to 15 parameters, and the sieve is the
  pre-filter proposed for it. A coarse cylinder solves in seconds, and the protein pore ClyA in tens
  of minutes. The spike asks about ranking alone: not whether the 1D model predicts absolute values,
  nor whether either model matches experiment.

### 2-02 · solution

- **Title.** The 1D model gives each ion three resistors
- **Words.** (28)
  1. Each mouth adds an access resistance: the cost of funnelling current into the opening.
  2. Each ion gets a chain of its own, with bulk electrolyte at the mouths.
- **Visual.** New diagram `D2-02`, *Schematic*.
  - *Elements and labels.* (21 words of labels)
    - (a) The pore between its two reservoirs, drawn by the conventions, with a negative wall.
      Labels: "pore interior"; "mouth"; "mouth".
    - (b) An inset across the pore's radius: the counter-ion's concentration rises towards the wall
      and the co-ion's falls. Label: "double layer: sets each ion's conductance inside".
    - (c) Under the pore, a chain of three resistors for the cation: one under each mouth and one
      under the pore's interior. Label: "Na⁺".
    - (d) Under that chain, a like chain for the anion. Label: "Cl⁻".
    - (e) One mark shared by the four mouth resistors. Label: "access resistance, bulk electrolyte".
    - (f) Lines that join the two chains at both ends, and a line of text under them. Label: "the
      model as proposed".
  - *Layout.* The pore stands in the upper half and the two chains under it, each resistor under the
    part of the pore that it stands for. The inset stands above the pore's interior.
  - *What carries meaning.* The count of resistors, the part of the pore each stands under and the
    separate chain for each ion carry meaning. The resistors' sizes and the shapes of the inset's
    curves are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Each ion's conductance in the pore's interior stands in series with that ion's own mouth
      resistance, and the two ions' conductances add.
    - F2. A mouth's resistance is the access resistance at that ion's bulk conductivity.
    - F3. Inside the pore the ions follow the radial Poisson–Boltzmann profile of a charged
      cylinder, which gives each ion's conductance per length.
    - F4. A pore's total resistance is its interior's and two access resistances in series.
- **Text alternative.** The pore with two chains of resistors under it, one chain for each ion. Each
  chain has a resistor under each mouth and one under the pore's interior. The mouth resistors are
  marked as access resistances at bulk electrolyte, and an inset shows the double layer across the
  pore's radius, which sets each ion's conductance inside.
- **What the viewer must grasp.** The 1D model treats the pore's interior and its two mouths as
  resistors in a row, with one row for each ion.
- **What would mislead.** The chain for each ion read as established physics: it is the brief's
  choice, which the spike found wrong. The resistors' sizes read as values.
- **Notes.** (69) Nothing in the model is fitted. Three versions were scored. They take the
  electrolyte's properties at infinite dilution, at the salt's own concentration, and with the full
  model's local factors on the mobility and the viscosity as well. The slides show the third, which
  came closest, and call it the 1D model. The profile across the radius is the Poisson–Boltzmann
  solution, and the access resistance is Maxwell and Hall's.

### 2-03 · solution

- **Title.** Test one: both models must rank 450 pores alike
- **Words.** (40)
  1. The full model is the reference; its allowed numerical error is the reference error.
  2. Ranked: the conductance over its bulk value, from a simple formula for the same pore,
     uncharged.
  3. Rank agreement: 1 is the same order, −1 the reverse.
- **Visual.** New diagram `D2-03`, *Schematic*.
  - *Elements and labels.* (40 words of labels)
    - (a) A grid of 30 groups, six columns by five rows, each group drawn as a small stack of pores.
      Label: "one group: 15 pores".
    - (b) The grid's two axes. Labels: "radius, nm"; "NaCl concentration, M".
    - (c) A tag on the grid. Label: "scored: pores span 5 reference errors or more".
    - (d) Beside the grid, two columns that hold the same five pores, each column in the order one
      model gives. A line joins each pore's two places; one pair of neighbours is swapped, so two
      lines cross. Labels: "full 2D model"; "1D model".
    - (e) An upright scale beside the columns, with three ticks and a pointer near its top. Labels:
      "1"; "0"; "−1"; "rank agreement".
    - (f) A line of text under the columns. Label: "asked: 0.90 overall, 0.80 in the median group,
      0.50 in every scored group".
  - *Layout.* The grid stands at the left. The two ordered columns stand at the right with the scale
    beside them and the line of text under them.
  - *What carries meaning.* The grid's 30 groups and its two axes carry meaning, a crossing of two
    lines stands for a disagreement in order, and the scale's ends are the measure's. The pores in
    the columns, the pair that is swapped and the pointer's place are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The set is a full factorial of 450 pores: five concentrations of NaCl from 0.01 to 1 M,
      six radii from 0.5 to 5 nm, five wall charges and three thicknesses.
    - F2. A group is one concentration and one radius, 15 pores, so the grid has 30 groups.
    - F3. A group is scored where the reference's values span at least five reference errors, and
      the marks were registered before any reference solve.
    - F4. The ranking test asks a rank agreement of the conductance over its bulk value of at least
      0.90 over all pores, 0.80 in the median scored group and 0.50 in every scored group.
    - F5. The measure compares the order of the pores in the two models.
- **Text alternative.** A grid of 30 groups of pores, by six radii and five salt concentrations,
  with 15 pores in each group. A group is scored where its pores span at least five reference
  errors. Beside the grid the same pores are listed in the order that each model gives them, and a
  line joins each pore's two places. A scale reads rank agreement from −1, for the reverse order,
  through 0 to 1, for the same order, and the limits asked stand under it.
- **What the viewer must grasp.** The first test asks whether the 1D model puts the pores in the
  full model's order of conductance over its bulk value, group by group.
- **What would mislead.** The crossing lines read as the result: they show the measure and not a
  measurement. The pointer read as a score. The three limits read as a pass: a pass needs the second
  test and three further marks too.
- **Notes.** (80) The full model is v1, every correction on, at +50 mV. The bulk value is that of
  the same pore and its mouths, filled with a solution that conducts as its ions do at infinite
  dilution. The error allowed is 1 % of the conductance; in a group whose pores differ by less than
  five such errors, the order could be noise. Every rule was registered beforehand. Two ranges are
  judged: all pores, and radii of 1 nm and above.

### 2-04 · solution

- **Title.** Test two: a filter must keep the best designs
- **Words.** (39)
  1. Recall is the number of kept pores that are best or near-best, over the number of the best.
  2. Near-best: at most one reference error below the last of the best.
  3. The test asks a recall of 0.90 on average.
- **Visual.** New diagram `D2-04`, *Schematic*.
  - *Elements and labels.* (40 words of labels)
    - (a) A row of 20 small pores in the full model's order, best at the left. Label: "full model's
      order".
    - (b) A mark on the first two pores of the row, and the third drawn in a shape of its own.
      Labels: "best: top tenth"; "near-best".
    - (c) A second row with the same 20 pores in the 1D model's order, and a bracket over its first
      six. Label: "kept: 1D model's top three tenths".
    - (d) A line from each of these three pores to its place in the second row: the first best pore
      and the near-best one end inside the bracket, and the second best pore outside. Label:
      "recall: (1 best + 1 near-best) of 2".
    - (e) A list of the goals for which "best" is read. Labels: "best by: conductance over its bulk
      value"; "cation's share of current"; "that share among pores conducting at least the median".
  - *Layout.* The two rows stand one above the other at the left, with the lines between them. The
    list of goals stands at the right.
  - *What carries meaning.* Two of 20 and six of 20 carry meaning: a tenth and three tenths. That
    one best pore and the near-best one fall inside the bracket, and the other best pore outside,
    only shows how recall is counted. The pores' order in the second row is only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The filter keeps three tenths of the designs and must recall the best tenth, with a mean
      recall of at least 0.90 and a regret of at most 0.05.
    - F2. Three goals count: the largest conductance over its bulk value, the largest transport
      number, and the largest transport number among the designs whose conductance is at least the
      median.
    - F3. Recall counts the kept designs that are best or near-best, over the number of the best,
      and is capped at 1; a near-best design lies no more than one reference error below the last of
      the best.
    - F4. The transport number is the cation's share of the current.
- **Text alternative.** Twenty pores are listed twice: in the full model's order, with its best
  tenth marked, and in the 1D model's order, with the top three tenths that a filter keeps. Recall
  counts the kept pores that are best or near-best, over the number of the best: here one best pore
  is lost and a near-best one is kept in its place, so the recall is one best and one near-best over
  two best, which is full. A list gives the three goals by which "best" is read: the conductance
  over its bulk value, the cation's share of the current, and that share among pores that conduct at
  least the median.
- **What the viewer must grasp.** The second test asks whether a filter built on the 1D model keeps
  the full model's best designs, or ones as good within the reference error.
- **What would mislead.** The drawn example read as a result: it shows how recall is counted. The
  near-best pore read as one of the best. The three goals read as one.
- **Notes.** (71) Recall is capped at 1. For the cation's share the reference error is 0.005. A
  fourth goal, the largest water flow, is reported and does not count. Each goal is read within one
  salt concentration, and the recall is averaged over the concentrations. The test also limits the
  regret, which is how far the best kept design falls short of the best. A pass needs both tests and
  three further marks.

### 2-05 · result

- **Title.** The 1D model misranks the conductance of wide pores
- **Words.** (39)
  1. The conductance over its bulk value misses the floor in five groups; the cation's share and
     water flow rank almost perfectly overall.
  2. Recall is 0.76, short of 0.90, for the cation's share among pores conducting at least the
     median.
- **Visual.** Figure `I2-1` of `figures.md`, interactive, *registered*.
  - *Setting.* It opens on the conductance and all pores, for the third version of the 1D model, and
    shows the grid of S2-1 for the choice. The observable control reads "conductance over its bulk
    value", "cation's share of the current" and "water flow", in place of the entry's "The
    observable". The range control reads "all pores" and "radius of 1 nm and above", in place of
    "the whole set" and "radii of 1 nm and above"; on the second, the two columns of narrower pores
    are greyed. The grid's axes read "radius, nm", as in the built S2-1, and "NaCl concentration,
    M", in place of its "c₀, M", and the key's colours are headed "rank agreement with the full
    model", in place of "ρ". The two hatched groups read "not scored: pores differ by less than 5
    reference errors". Beside the grid stand three numbers for the choice, labelled "all pores
    together", "median group" and "lowest group" in place of "pooled", "median" and "lowest cell",
    each with the word "limit" and its value where the brief sets one. A number that misses its
    limit carries the word "misses". The groups below 0.50 are outlined for the conductance alone,
    which is the one observable with a floor, and the key's line on the outline reads "below the
    floor of 0.50: 5 of 28 scored groups", in place of "under the floor of 0.50"; on the second
    range the count is left out. On the cation's share and on the water flow no group is outlined,
    and the key's line on the outline is not shown, its count included. The status word stays.
  - *Left out.* The scatter of S2-2, which stands on 2-06. The marks other than those three numbers.
    The model control: the figure stays on the third version, and the two simpler versions, the
    one-line index and the exploratory variant with one series for the total current are not
    offered. The exploratory variant stands on 2-08.
- **Text alternative.** A grid of 30 groups, by salt concentration and pore radius, with the 1D
  model's rank agreement printed in each. For the conductance over its bulk value, agreement is high
  in narrow pores and falls under the floor of 0.50 in five groups, at radii of 3.5 and 5 nm; two
  groups are not scored. Three numbers stand beside the grid: 0.938 for all pores together, 0.864 in
  the median group and 0.093 in the lowest. Controls switch to the cation's share of the current and
  to the water flow, and to the pores of radius 1 nm and above.
- **What the viewer must grasp.** Over all pores together the 1D model ranks the cation's share and
  the water flow almost perfectly, and it misranks the conductance of wide pores.
- **Notes.** (63) Overall, the cation's share ranks at 0.996 and the water flow at 0.997. For radii
  of 1 nm and above all three miss, at 0.874, 0.705 and 0.093, and the recall is 0.80. The recall is
  for the third goal of the filter test. One evaluation costs 0.46 ms. Two simpler versions were
  scored too, and none of the three reaches a pass.

### 2-06 · result

- **Title.** Charged pores at low salt conduct too little in 1D
- **Words.** (36)
  1. Ringed points, of strongest wall charge, fall below the line at low salt.
  2. An exploratory diagnosis, made after the scores were seen: the model's mouths resist up to 2.7
     times as much as the full model's.
- **Visual.** Figure `S2-2` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it. The horizontal axis reads "full 2D model: conductance over its
    bulk value", in place of the built figure's "conductance over its bulk value, by the 2D
    reference". The vertical axis reads "1D model: conductance over its bulk value", in place of
    "conductance over its bulk value, by V3". Both axes are logarithmic. The ringed points are
    labelled "strongest wall charge, −0.1 C/m²", in place of "ringed: −0.1 C/m², the strongest wall
    charge". The colouring by concentration and its legend stay, and so do the status word and the
    note under the drawing that the marks judge ranks and not values.
  - *Left out.* Nothing.
- **What the viewer must grasp.** For strongly charged pores at low salt the 1D model's conductance
  is too low, and its mouths resist too much.
- **Notes.** (75) The diagnosis splits each pore's resistance into its interior's and its mouths',
  from the three thicknesses. The 2.7 is measured against the full model, for a strongly charged
  pore at low salt, where most of the resistance sits at the mouths. It shows where the 1D model's
  resistance is wrong, and not that a corrected mouth term would pass. With too much resistance at
  the mouths, charging a wide, short pore lowers the predicted conductance.

### 2-07 · result

- **Title.** The independent check traced the failure to the mouths
- **Words.** (40)
  1. The check reproduced every score; no reference error it found or simulated brings the ranking
     near a pass.
  2. The fault is in the mouths: part is arithmetic, part the spike's own reading, which the check
     supports but does not prove.
- **Visual.** New diagram `D2-07`, *Schematic*.
  - *Elements and labels.* (30 words of labels)
    - (a) The pore and the two chains of D2-02, drawn alike, for a pore that carries the cation
      alone: the anion's chain is faint. Labels: "Na⁺"; "Cl⁻".
    - (b) The two mouth resistors of the cation's chain, drawn larger than on 2-02 and marked.
      Label: "by arithmetic: Na⁺ alone at bulk mouths meets 2.55 times the uncharged mouth
      resistance".
    - (c) In the pore's drawing, a faint cloud of cations around each mouth. Along the cloud at one
      mouth, a thick current arrow parallel to the axis and pointing to the right, as the current
      does on 0-01, struck through. Label: "the spike's reading, supported and not proved:
      conduction along the double layer is missing".
  - *Layout.* As D2-02, without its inset. The mark on the cation's mouth resistors stands under the
    chains, and the label of the missing conduction stands beside the mouth with the struck-through
    arrow.
  - *What carries meaning.* Two separate labels carry meaning: the first names what follows from the
    model's chain for each ion, and the second names the spike's own reading. The mouth resistors
    are larger than on 2-02 and not to scale. The cloud's size and shape are only drawn; 2b-01 shows
    it as solved.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The model gives each ion a series of its own with bulk electrolyte at the mouths, so a
      pore that carries Na⁺ alone gets 2.55 times the uncharged mouth resistance.
    - F2. That the term lacks the double layer's conduction near the mouths is the session's reading
      and the wording the parent session takes; the check says that the counter-ion's cloud at the
      mouths supports that reading and does not prove it.
    - F3. The counter-ion's cloud spills out of the pore at the mouths.
- **Text alternative.** The pore with its two chains of resistors, drawn as before, for a pore that
  carries the cation alone. The cation's two mouth resistors are enlarged: by arithmetic, Na⁺ alone
  at mouths of bulk electrolyte meets 2.55 times the uncharged mouth resistance. Around each mouth a
  faint cloud of cations is drawn, and the conduction along it is marked as missing from the model,
  which is the spike's own reading, and one that the check supports and does not prove.
- **What the viewer must grasp.** The check confirmed the failure and placed it in how the model
  treats the mouths.
- **What would mislead.** The cloud read as a computed field. The two labels read as one cause. The
  factor of 2.55 read as the error of every pore, or as the 2.7 of 2-06: it is arithmetic for a pore
  that carries the cation alone, and the 2.7 was measured.
- **Notes.** (68) The 2.55 follows from the chain for each ion: with bulk electrolyte at its mouths,
  the cation alone conducts 2.55 times worse there than both ions together. The 2.7 of the last
  slide was measured against the full model. The spike's report first named the cause "the access
  term of an uncharged pore", and that name is withdrawn. The check calls the term a fault of the
  brief.

### 2-08 · result

- **Title.** One chain for both ions would have passed, afterwards
- **Words.** (39)
  1. Exploratory: the check tried one chain for the total current after the reference was seen.
  2. It meets every mark and cannot carry a verdict.
  3. Its conductance is too high for 98 % of pores.
  4. The tables show rank agreement.
- **Visual.** New diagram `D2-08`, *Schematic*, with its right half marked *exploratory*.
  - *Elements and labels.* (40 words of labels)
    - (a) At the left, the two chains of D2-02, one for each ion. Label: "as registered: a chain for
      each ion".
    - (b) At the right, one chain of three resistors for both ions together. Label: "exploratory:
      one chain for the total current".
    - (c) Under each half, a small table of the ranking test: three headed columns, with the half's
      three numbers in the first row and their limits in the second. Labels: "all pores"; "median
      group"; "lowest group"; "0.938"; "0.864"; "0.093"; "limit"; "0.90"; "0.80"; "0.50"; "all
      pores"; "median group"; "lowest group"; "0.975"; "0.907"; "0.629"; "limit"; "0.90"; "0.80";
      "0.50".
  - *Layout.* Two halves side by side, drawn alike, with one table under each, the two tables drawn
    alike.
  - *What carries meaning.* One chain against two carries meaning, the numbers are the sources', and
    the word *exploratory* on the right half carries meaning. The resistors' sizes are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. On the whole set the third version's ranking test gives 0.938, 0.864 and 0.093.
    - F2. With one series for the total current it gives 0.975, 0.907 and 0.629 on the whole set.
    - F3. The limits are 0.90 for all pores together, 0.80 for the median group and 0.50 for the
      lowest.
    - F4. The variant lies outside the brief and was tried after the reference was seen.
- **Text alternative.** Two circuits side by side. The left one, as registered, has a chain for each
  ion and reaches a rank agreement of 0.938 for all 450 pores together, 0.864 in the median group
  and 0.093 in the lowest. The right one, marked exploratory, has one chain for the total current
  and reaches 0.975, 0.907 and 0.629, against limits of 0.90, 0.80 and 0.50.
- **What the viewer must grasp.** One chain for the total current would have met the marks, but it
  was tried afterwards and carries no verdict.
- **What would mislead.** The right half read as a pass: it lies outside the brief and cannot carry
  a verdict.
- **Notes.** (59) The numbers are the rank agreement of the conductance over its bulk value, on the
  whole set. This variant ranks better and predicts worse. It lies outside the brief, so the fail is
  of the three versions that the brief defined, and not of 1D filters. Spike 2b registers this
  series as W1, the first of its two repairs.

### 2-09 · conclusion

- **Title.** The 1D model failed its registered test
- **Words.** (39)
  1. It failed on the whole set of 450 pores and for radii from 1 nm.
  2. This alone gives no 1D sieve; the author's ruling on Spike 2b does.
  3. Main limit: its mouths are at fault, not 1D models generally.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** The 1D model as the brief defined it failed, and the fault lies in
  how it treats the mouths.
- **Notes.** (77) Nanopnp's author gave no ruling on this spike. The verdict covers uniformly
  charged straight cylinders at +50 mV in NaCl; it says nothing about shaped pores, a charge that
  varies along the axis, or rectification. For the largest cation's share no 1D model is needed: a
  one-line formula of wall charge, concentration and radius ranks it at 0.98. For the largest
  conductance or flow alone the 1D model filters well, with a recall of at least 0.97.
  - *The verdict as registered.* "fail" on both ranges, "the whole set and the radii of 1 nm and
    above".

## Spike 2b — the 1D model with repaired mouths

### 2b-01 · problem

- **Title.** The counter-ions spill out of the pore's mouth
- **Words.** (37)
  1. Spike 2's model assumes bulk electrolyte outside the pore.
  2. At low salt, the ion cloud of a charged pore suggests that its mouths conduct better than that.
     It does not show that a repair fixes the ranking.
- **Visual.** Animation `A2-1` of `figures.md`, *illustration*.
  - *Setting.* It opens on its first frame, at a wall charge of zero, and plays when the viewer
    starts it, through the nine wall charges to −0.1 C/m²; a slider steps through the frames. For
    the deck the drawing is turned so that the pore's axis runs from left to right, as the
    conventions ask: the map shows one mouth, the upper one of the solved pore, facing right, with
    the pore's middle at the map's left edge and z increasing to the right, as in the curve along
    the axis. Only this mouth is shown. The map is headed "Na⁺ around the mouth, over its bulk
    value", for the built figure's "Na⁺ over its bulk value around the upper mouth". The solved
    picture is headed "full 2D model, solved", for "2D reference, solved", and the 1D picture "what
    Spike 2's model assumes: bulk electrolyte outside", for "V3: bulk electrolyte outside". The
    curve along the axis stays, headed "Na⁺ over its bulk value, on the axis", for "Na⁺ over bulk,
    on the axis"; its legend reads "full 2D model" and "Spike 2's model", for "2D reference" and
    "V3", and its axis title "position along the axis, nm; the mouth shown is at +3", for "z along
    the axis, nm; the upper mouth is at +3". The map shows about 3.9 nm on either side of the pore's
    axis, and the curve runs 9 nm either way along it, as the slide is built. The position is on a
    linear axis and the concentration on a logarithmic one. The words *Illustration solved for the
    report* stand on it, and each frame keeps the status that the entry orders. Of the entry's *What
    must be said*, the second item of the words stands on the slide and the rest is in the notes.
  - *Left out.* The 1D picture of W2 with its curve along the axis and its line in the legend, all
    of which stand on 2b-04.
- **Text alternative.** As the wall charge rises from zero to −0.1 C/m² at low salt, a cloud of
  counter-ions grows out of the pore's mouth into the reservoir. Beside it, the 1D picture of Spike
  2's model keeps bulk concentration outside the pore at every charge.
- **What the viewer must grasp.** Counter-ions crowd the mouths of a charged pore at low salt, where
  Spike 2's model has plain bulk electrolyte.
- **Notes.** (114) An illustration solved for the report, not the spikes' own data. The salt is NaCl
  at 0.01 M, a low concentration, at +50 mV; the pore has a radius of 1 nm in a membrane of 6 nm,
  and is solved with the full model. It is one of Spike 2's designs, on which the second repair of
  the next slides was developed, and not one of Spike 2b's 360 new pores. Spike 2's check gives Na⁺
  on the axis at the mouths as 20 to 29 times its bulk value at this radius. That is a guide for the
  last frame and not a test, because the check does not give the thickness.

### 2b-02 · problem

- **Title.** Salt carried by the water was counted as conduction
- **Words.** (40)
  1. In a wide pore the water carries both ions along; their currents cancel.
  2. Spike 2's model counts each as conduction through that ion's mouths: they no longer cancel.
  3. It wrongly ranks a strongly charged wide pore below an uncharged one.
- **Visual.** New diagram `D2b-02`, *Schematic*.
  - *Elements and labels.* (28 words of labels)
    - (a) A wide pore between its reservoirs, drawn by the conventions, with a hollow arrow to the
      right for the water flow through it. Labels: "water flow"; "wide pore, 0.1 M and above".
    - (b) In the flow, one cation and one anion side by side, each with a thin motion arrow to the
      right. Label: "bulk salt, carried along".
    - (c) Beside the two ions, two thick current arrows of equal length: the cation's to the right
      and the anion's to the left. Label: "equal and opposite currents: they cancel".
    - (d) Under the pore, the two chains of D2-02, drawn alike. On the resistor of the pore's
      interior in each chain, a short thick current arrow: to the right in the cation's chain and to
      the left in the anion's. Labels: "Na⁺"; "Cl⁻".
    - (e) A bracket in each chain from the added arrow to that chain's two mouth resistors. Label:
      "each meets its own mouths: no longer cancel".
  - *Layout.* As D2-02, with a wider pore and without the inset. The two ions and their arrows stand
    inside the pore, and the two added arrows stand on the resistors of the pore's interior.
  - *What carries meaning.* The thin arrows are motion and the thick arrows are electric current, as
    in the conventions. Both ions move the same way, and their currents are equal and opposite. Each
    added current is tied to its own chain's mouths. The pore's width and the direction of the flow
    are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. In a wide pore at 0.1 M and above, the electro-osmotic flow moves bulk salt.
    - F2. The cation's conductance per length rises and the anion's falls by the same amount, and
      the two cancel in the current.
    - F3. A series for each ion puts each half against that ion's mouths, where they no longer
      cancel.
- **Text alternative.** A wide pore with water flowing through it and carrying a cation and an anion
  along in the same direction. Their electric currents are equal and opposite, and cancel. In the
  two chains under the pore, the model adds the cation's current to one chain and the anion's to the
  other, and each meets the mouth resistors of its own chain, so the two no longer cancel.
- **What the viewer must grasp.** The 1D model counts the salt that the water carries as a current
  through each ion's own mouths, where its two halves no longer cancel.
- **What would mislead.** The two thick arrows read as currents of different size: they are equal
  and opposite. The direction of the flow read as a result.
- **Notes.** (65) The 1D model counts the charge that each ion carries in the water flow as part of
  that ion's conductance. The flow in fact carries bulk salt through the mouths without any
  conduction there. The brief of Spike 2b names this as the second fault of the chain for each ion,
  and gives the wrong ranking of a strongly charged wide pore as its effect.

### 2b-03 · solution

- **Title.** Repair W1: one chain for the total current
- **Words.** (40)
  1. W1 is the chain Spike 2's check tried: one for both ions, with mouths of bulk electrolyte.
  2. No ion then meets the mouths alone: the factor of 2.55 goes, and the currents of the carried
     salt cancel inside the pore.
- **Visual.** New diagram `D2b-03`, *Schematic*.
  - *Elements and labels.* (10 words of labels)
    - (a) The pore of D2-02, drawn alike. Labels: "pore interior"; "mouth"; "mouth".
    - (b) Under the pore, one chain of three resistors. Label: "both ions together".
    - (c) One mark shared by the two mouth resistors. Label: "bulk electrolyte".
    - (d) A line of text under the chain. Label: "W1".
  - *Layout.* As D2-02, with one chain in place of two and without the inset.
  - *What carries meaning.* One chain where D2-02 has two carries meaning. The resistors' sizes are
    only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. W1 is one series for the total current: the pore's interior with mouths that conduct as
      bulk electrolyte does, with both ions together.
- **Text alternative.** The pore with one chain of three resistors under it: a mouth, the pore's
  interior and a mouth, for both ions together. The mouth resistors are marked as bulk electrolyte.
- **What the viewer must grasp.** W1 treats the total current as one flow through the mouths and the
  pore's interior.
- **What would mislead.** The one chain read as a new model of each ion: W1 takes the cation's share
  of the current from the two chains of Spike 2's model.
- **Notes.** (79) W1 and W2 are the names that Spike 2b's brief gives its two repairs. W1 is the
  chain that Spike 2's check tried afterwards, now registered before the test. It changes the
  conductance alone: the cation's share of the current is still that of Spike 2's model. It leaves
  the mouths at bulk electrolyte, so it does not add the conduction of the ion cloud. The carried
  salt cancels because the two ions' conductances are added before the mouths.

### 2b-04 · solution

- **Title.** Repair W2: mouths that follow each ion's concentration
- **Words.** (40)
  1. W2 keeps a chain for each ion.
  2. For the ion cloud, each mouth takes a concentration between the pore's and the bulk's. The salt
     the water carries passes outside the chains.
  3. This pore is one that W2 was developed on.
- **Visual.** Animation `A2-1` of `figures.md`, *illustration*, in full.
  - *Setting.* As on 2b-01: turned so that the pore's axis runs from left to right, one mouth facing
    right, opening on the first frame and playing when the viewer starts it. The labels are those of
    2b-01. The map shows about 3.7 nm on either side of the pore's axis, and the curves run 9 nm
    either way along it, as the slide is built. The second 1D picture is shown and headed "what W2
    assumes: raised at the mouth", for the built figure's "W2: raised at the mouth", and its curve
    stands on the axis under the legend's "W2". The words *Illustration solved for the report* stand
    on it, and each frame keeps the status that the entry orders. Of the entry's *What must be
    said*, the third item of the words stands on the slide and the rest is in the notes.
  - *Left out.* Nothing.
- **What the viewer must grasp.** W2 lets each mouth conduct at a concentration between the pore's
  and the bulk's, and takes the water's salt out of the chains.
- **Notes.** (118) W2 repairs the two faults of the last slides: the ion cloud's missing conduction
  at the mouths, and the salt that the water carries. An ion's concentration at a mouth is the
  geometric mean of its mean inside the pore and its bulk value, fading to the bulk outwards. The
  mouths then conduct the counter-ion better and the co-ion worse. The pore is one of Spike 2's
  designs, not one of Spike 2b's 360. Spike 2's check gives Na⁺ on the axis at the mouths as 20 to
  29 times its bulk value at this radius: a guide for the last frame and not a test. The enrichment
  does not show that a correction would repair the ranking.

### 2b-05 · solution

- **Title.** The repairs were tested on pores not seen before
- **Words.** (33)
  1. Both repairs were chosen with Spike 2's results in view, so there their scores are a fit.
  2. The test is 360 new cylinders at four new salt concentrations, under Spike 2's two tests.
- **Visual.** New diagram `D2b-05`, *registered*: the levels are drawn to scale from the two briefs'
  tables.
  - *Elements and labels.* (39 words of labels)
    - (a) A chart of salt concentration, on a logarithmic axis, against pore radius on a linear one.
      Labels: "NaCl concentration, M"; "radius, nm".
    - (b) Hollow marks at Spike 2's levels: 0.01, 0.03, 0.1, 0.3 and 1 M by 0.5, 0.75, 1, 2, 3.5 and
      5 nm. Label: "Spike 2: 450 pores, seen".
    - (c) Filled marks at the new levels: 0.02, 0.06, 0.2 and 0.6 M by 0.6, 0.85, 1.5, 2.5, 4 and 5
      nm. Label: "Spike 2b: 360 new pores".
    - (d) A line across the chart at a radius of 1 nm. Label: "second range: radius of 1 nm and
      above".
    - (e) A box beside the chart. Label: "block beyond Spike 2's ranges, scored apart: 48 pores, a
      20 nm membrane or −0.15 C/m²".
  - *Layout.* The chart fills the left two thirds, with the radius along the horizontal axis. The
    box stands at the right.
  - *What carries meaning.* The places of the marks carry meaning and are drawn to scale on both
    axes, from the tables of levels in the two briefs. The marks' sizes are only drawn. The wall
    charges and the thicknesses are not drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Spike 2's levels of concentration and radius.
    - F2. Spike 2b's levels of concentration and radius.
    - F3. No concentration is one of Spike 2's, and every level lies at or between levels that Spike
      2 solved.
    - F4. The block has 48 pores with a membrane of 20 nm or a wall charge of −0.15 C/m², beyond
      Spike 2's ranges, and is scored apart.
    - F5. The two ranges are all pores and radii of 1 nm and above.
- **Text alternative.** A chart of salt concentration against pore radius. Hollow marks show the
  levels of Spike 2's 450 pores, and filled marks the levels of the 360 new ones, whose four
  concentrations fall between Spike 2's. A line marks the second range, radii of 1 nm and above, and
  a box names the block of 48 pores beyond Spike 2's ranges, which is scored apart.
- **What the viewer must grasp.** The repairs are scored on new pores, which lie between the ones
  they were chosen on.
- **What would mislead.** The chart read as the whole design: the wall charge and the thickness vary
  too. The new set read as a wide extrapolation: every level lies at or between Spike 2's. The block
  read as a test that separates the repairs from Spike 2's model: that model holds there too.
- **Notes.** (78) Every new level lies at or between levels that Spike 2 solved, so by the brief the
  set tests mainly that the scores are smooth between the levels already seen. The block tests more,
  but Spike 2's model holds there too, so it does not separate the repairs from it. The reference is
  corrected to an unbounded reservoir. The brief's reviewer had forecast W1 passing, Spike 2's model
  failing and W2 at the limit of the filter test.

### 2b-06 · result

- **Title.** Both repairs rank the pores; Spike 2's model fails again
- **Words.** (38)
  1. Ranking conductance over its bulk value, both repairs clear every scored group's floor.
  2. Where charging a pore raises the full model's conductance, Spike 2's model lowers it in 28 of
     71 cases, W2 in one, W1 in none.
- **Visual.** Figure `S2b-1` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it. The three panels are headed "W1", "W2" and "Spike 2's model,
    as a control", the last in place of the built figure's "V3, the control". The axes read "radius,
    nm", unchanged, and "NaCl concentration, M", in place of "c₀, M". In the key the colours are
    headed "rank agreement with the full model", in place of "ρ"; the outline of a group reads
    "below the floor of 0.50", in place of "under the floor of 0.50"; and the hatch reads "not
    scored at the assumed reference error; value shown apart", in place of "not scored, its value
    apart". The status line reads "registered; the hatched groups are not scored and enter no
    class", in place of "registered; the hatched cells are not scored and enter no registered
    class".
  - *Left out.* Nothing.
- **What the viewer must grasp.** The two repairs rank the conductance in every scored group, and
  Spike 2's model fails again on the new pores.
- **Notes.** (75) The floor is a rank agreement of 0.50. Spike 2's model falls to −0.146 in its
  lowest group; the lowest groups of W1 and W2 are 0.718 and 0.854. The grids do not show the
  charging: 72 pairs, each one pore uncharged and at −0.1 C/m², for every salt, radius and thickness
  of the new set; the conductance rises in 71. The two hatched groups are not scored at the
  reference error the brief assumed.

### 2b-07 · result

- **Title.** With a hard threshold, W2 loses some best designs
- **Words.** (40)
  1. Goal: the largest cation's share among pores that conduct at least the median, a hard
     threshold.
  2. On all pores W2 just meets the limit, with one near-best pore counted.
  3. From 1 nm up it keeps 9 of 12 and fails.
- **Ruling.** 23 December 2026, nanopnp's author, at the approval of this spike's brief: the filter
  test keeps Spike 2's threshold, at the median, and a looser one stands outside the verdict: "Keep
  Spike 2's mark".
- **Visual.** New diagram `D2b-07`, *registered* at the median; its second setting is marked as
  outside the verdict.
  - *Elements and labels.* (39 words of labels)
    - (a) A row for the best designs on all pores: 17 filled dots, then one filled mark of another
      shape for the near-best design, then 3 hollow dots. Label: "all pores: 20 best".
    - (b) A row of 12 dots for the best designs at radii of 1 nm and above: 9 filled and 3 hollow.
      Label: "1 nm and above: 12 best".
    - (c) A key for the three kinds of dot. Labels: "kept"; "lost"; "near-best, kept".
    - (d) A reading at the end of each row. Labels: "recall 0.90"; "recall 0.75".
    - (e) An upright mark on each row where the least count that meets the limit ends: in the first
      row after the eighteenth mark, which at the median is the near-best one, and in the second
      after the eleventh dot. Label: "limit".
    - (f) A control with two settings for the model's threshold. Labels: "at its median
      (registered)"; "at 0.8 of it (fixed beforehand, outside the verdict)".
    - (g) A line of text under the rows. Label: "W1: 1.00 on both".
    - (h) At the second setting, a line of text at the end of each row. Label: "every best kept".
  - *Layout.* The two rows of dots stand one above the other, with the readings at their right ends.
    The control stands above the rows and the line of text under them.
  - *What carries meaning.* The counts of filled and hollow dots carry meaning and are the sources'
    numbers, and the limit's mark stands after the eighteenth mark of the first row and the eleventh
    dot of the second, the least counts that meet a recall of 0.90. The near-best mark is one that
    is kept, and not one of the 20 best. Which pore a dot stands for is only drawn.
  - *What moves or responds.* The control switches the threshold, and the diagram opens at the
    median. At the median the dots are as listed. At 0.8 of the median every dot of both rows is
    filled; the near-best mark, the two readings and the line on W1 are hidden, so that the first
    row holds its 20 dots alone; and the words "every best kept" stand at the end of each row. The
    limit's mark then stands after the eighteenth of the 20 dots in the first row, and stays after
    the eleventh of the 12 in the second.
  - *Depicted facts.*
    - F1. On all pores W2 keeps 17 of the 20 best designs and one near-best design, a recall of
      0.90.
    - F2. At 1 nm and above it keeps 9 of 12, a recall of 0.75.
    - F3. The limit on the mean recall is 0.90, which is 18 of 20 on all pores; of 12, eleven are
      needed.
    - F4. W1's recall is 1.00 on both ranges.
    - F5. With the model admitting at 0.8 of its own median, a level the brief fixed outside the
      verdict, W1 and W2 keep every best design on both ranges.
- **Text alternative.** Two rows of dots stand for the best designs, by the cation's share of the
  current among pores that conduct at least the median: 20 on all pores and 12 at radii of 1 nm and
  above. With the threshold at the model's median, W2 keeps 17 of the 20 and one near-best design,
  which counts as kept, a recall of 0.90 against a limit of 0.90, and 9 of the 12, a recall of 0.75.
  With the threshold at 0.8 of the median, which stands outside the verdict, every best design is
  kept in both rows.
- **What the viewer must grasp.** W2 loses a few of the best designs at a hard threshold, and none
  at a looser one that stands outside the verdict.
- **What would mislead.** The looser threshold read as part of the verdict. The near-best design
  read as one of the 20 best. A hollow dot read as a particular pore.
- **Notes.** (79) The 20 best are five at each of four concentrations. The full model and W2 each
  take the median of their own conductance. A near-best one lies within one reference error of the
  last of the best. The pores W2 loses all carry −0.1 C/m² at 0.02 or 0.06 M, just above the
  reference's median; W2 puts them just below its own. The brief fixed the looser level of 0.8
  before any solve, so these pores test it once.

### 2b-08 · result

- **Title.** W2 also predicts the conductance; W1 only ranks it
- **Words.** (40)
  1. No test judges these errors.
  2. W1's conductance is too high for all 360 pores, by a factor up to 2.1.
  3. W2's is more than 20 % off for 9 % of them; its largest error is a factor of 1.68.
- **Visual.** Figure `I2b-1` of `figures.md`, interactive, *registered*.
  - *Setting.* It opens on W2, the conductance, all pores and the corrected reference, and shows the
    scatter of the chosen model against the full model, drawn as S2-2 is, with the line of equality.
    The model control reads "W1", "W2" and "Spike 2's model", the last in place of the built
    figure's "V3, the control". The range control reads "all pores" and "radius of 1 nm and above",
    in place of "the whole set" and "radii of 1 nm and above". The axes read "full 2D model:
    conductance over its bulk value" and "1D model: conductance over its bulk value", in place of
    the built figure's "G/V0, corrected reference" and "G/V0, W2", and both are logarithmic. The
    colouring by concentration with its legend stays, and the points at −0.1 C/m² are ringed as in
    S2-2, which the built figure does not do; the legend labels the rings "strongest wall charge,
    −0.1 C/m²", as on 2-06. The status line reads "registered; W2, all pores, full model corrected
    as if the reservoir were endless", in place of the built figure's "registered; W2, the whole
    set, corrected reference"; its model and its range follow the two controls, in the words that
    the controls show.
  - *Left out.* The grid of S2b-1, which stands on 2b-06. Every mark beside the figure, and with
    them the fourth objective at 0.8 of the median, which stands on 2b-07. The block outside the
    ranges, as a range and with its rank agreement. The observable control: the figure stays on the
    conductance. The reference control: the figure stays on the corrected reference, which gives the
    verdict. The one-line index, which gives a ranking and no conductance.
- **Text alternative.** A scatter of each pore's conductance in the chosen 1D model against the full
  model's, with the line of equality. For W2 all but 9 % of the points lie within 20 % of the line.
  For W1 every point lies above it. Controls switch the model and the range of pores.
- **What the viewer must grasp.** W2's conductance is within 20 % of the full model's for most
  pores, and W1's is always too high.
- **Notes.** (78) W1's conductance is too high by a median of 15 %. W2's largest error is at a
  radius of 0.6 nm, with a weak charge at low salt. At 1 nm and above its conductance is more than
  20 % off for 2 % of the pores, and in the block beyond the ranges for none. On the cation's share,
  the 95th percentile of its error is 0.051. The block extends the thickness and the wall charge
  alone.

### 2b-09 · result

- **Title.** At the measured reference error, neither repair passes
- **Words.** (36)
  1. A smaller reference error makes both tests harder.
  2. Two more groups are then scored; in one, W1 misranks the conductance over its bulk value
     (0.454).
  3. The near-best design that W2 kept no longer counts (recall 0.85).
- **Visual.** Figure `S2b-2` of `figures.md`, static. Its first row is *registered* and gives the
  verdict; its other three rows are *exploratory*.
  - *Setting.* As its entry gives it, with the built figure's labels replaced as follows. The rows'
    headings are headed "reference error allowed for: conductance, cation's share", in place of
    "Errors in the rule". Each row takes a heading of its own in place of the built label that has
    the form "1 % of G, 0.005 of t₊": the first reads "assumed by the brief: 1 %, 0.005", the second
    "conductance as measured: 0.16 %, 0.005", the third "cation's share as measured: 1 %, 0.0002"
    and the fourth "both as measured: 0.16 %, 0.0002". The word under each heading stays,
    "registered, gives the classes" on the first row and "exploratory" on the other three. Under
    "W1" and under "W2" the columns read "all pores", in place of "the whole set", and "1 nm and
    above", unchanged. A failed cell keeps its cross and the word "fail", and under it "ranking at"
    or "filtering at" stands with the value, in place of "M1 at" and "M4 at". The status line above
    the table stays.
  - *Left out.* Nothing.
- **What the viewer must grasp.** The passes depend on the reference error that the brief assumed:
  at the measured error W1 fails on ranking and W2 on filtering.
- **Notes.** (78) The spike measured the error by solving on finer meshes and in a larger reservoir:
  at most 0.16 % of the conductance, and 0.00005 or less of the cation's share, taken as 0.0002. A
  group is scored where its pores span at least five reference errors: at 0.16 % two more groups do.
  W2's eighteenth design lies 0.0031 below the last of the best in the cation's share. The
  registered classes stand: the brief fixed the errors beforehand.

### 2b-10 · conclusion

- **Title.** The passes rest on the reference error the brief assumed
- **Words.** (40)
  1. The passes also held in the block beyond Spike 2's ranges, where Spike 2's model holds too.
  2. The author's ruling takes W2 with a tolerant threshold; 0.8 of the model's median counts as
     tested once.
  3. Neither repair's pass is unqualified.
- **Ruling.** 23 December 2026, the author: "W2, tolerant threshold".
- **Visual.** New diagram `D2b-10`, *registered*: a table of the classes in plain words. The line
  under the table is *exploratory*, and says so.
  - *Elements and labels.* (40 words of labels)
    - (a) A table with three rows, for the three models, and two columns, for the two ranges.
      Labels: "W1"; "W2"; "Spike 2's model"; "all pores"; "radius of 1 nm and above".
    - (b) A heading over the table. Label: "at the reference error the brief assumed".
    - (c) The six cells, each a plain word or phrase in one size and weight. Labels: "passes";
      "passes"; "passes"; "fails the filter test"; "fails"; "fails".
    - (d) A line under the table, set as the cells are. Label: "exploratory, as measured, both
      ranges: W1 fails ranking, W2 fails filtering".
  - *Layout.* The table stands at the centre of the slide with its heading above it and the line
    under it. The cells of W1's row read "passes" and "passes"; W2's read "passes" and "fails the
    filter test"; Spike 2's model's read "fails" and "fails".
  - *What carries meaning.* Each cell's word carries meaning and is the registered class in plain
    words. No colour, mark or size ranks a class: "fails" is set as "passes" is.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. W1 is classed "pass" on both ranges.
    - F2. W2 is classed "pass" on the whole set and "fail", "on M4's fourth objective", on radii of
      1 nm and above.
    - F3. Spike 2's model, the control, is classed "fail" on both ranges.
    - F4. The passes hold at the registered nominal reference error; at the measured error W1 misses
      the ranking test's floor and W2 misses the filter test.
    - F5. With both errors as measured, in a row computed after the independent check, W1 fails the
      ranking test and W2 the filter test on both ranges.
- **Text alternative.** A table of three models by two ranges, at the reference error the brief
  assumed. W1 passes on all pores and at radii of 1 nm and above. W2 passes on all pores and fails
  the filter test at radii of 1 nm and above. Spike 2's model fails on both. A line under the table,
  marked exploratory, says that with the reference errors as measured W1 fails on ranking and W2 on
  filtering, on both ranges.
- **What the viewer must grasp.** Both repairs pass as registered where Spike 2's model fails, W2 on
  one range only, and neither passes at the measured reference error.
- **What would mislead.** A colour or a mark that ranks a class. The line on the measured error read
  as the verdict: it is exploratory, and the table gives the registered classes. The ruling read in
  place of a class.
- **Notes.** (80) V3 is the brief's name for Spike 2's model. M1 is the ranking test, and its floor
  is the limit of 0.50 in every scored group. M4 is the filter test, and its fourth objective is the
  largest cation's share among pores that conduct at least the median. "Outside the ranges" means
  that a repair also held on the block of pores beyond Spike 2's ranges of thickness and wall
  charge. The ruling stands beside these classes and changes none.
  - *The verdict as registered.* W1: "pass", "and outside the ranges", on both ranges. W2: "pass",
    "and outside the ranges", on the whole set, and "fail", "on M4's fourth objective", on radii of
    1 nm and above. V3, the control: "fail" on both ranges. "The passes hold at the registered
    nominal reference error; at the measured error W1 misses M1's floor and W2 misses M4."

### 2b-11 · conclusion

- **Title.** The plan filters with W2, at a lowered conductance threshold
- **Words.** (40)
  1. On both ranges W2's three ranking scores for conductance over its bulk value beat W1's.
  2. At a hard threshold W1 recalls 1.00; W2 0.90, and 0.75 from 1 nm.
  3. Main limit: uniformly charged cylinders to 0.6 M; shaped pores unchecked.
- **Ruling.** 23 December 2026, the author: "W2, tolerant threshold".
- **Ruling.** The author's reason: W2's one failed mark is cured by the lower threshold, with which
  both repairs keep every best design on both ranges, though outside the verdict. At the measured
  reference error, in an exploratory reading, W1 fails in the ranking itself, at 0.454 in one group
  against the floor of 0.50, and no threshold cures a ranking.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** W2 ranks the conductance over its bulk value better than W1 and
  predicts it, W1 recalls more at a hard threshold, and the plan takes W2 with a lowered threshold,
  for uniformly charged cylinders until shaped pores are checked.
- **Notes.** (80) On all pores, W2 against W1: 0.991 and 0.980 together, 0.952 and 0.898 in the
  median group, 0.854 and 0.718 in the lowest. W2 fails from 1 nm up. W1 also ranks the cation's
  share better, by 0.001 to 0.004, and costs 0.74 ms against 0.80 ms; both are far within limits.
  The lowered threshold is 0.8 of the model's median, tested once on unseen cylinders. The plan uses
  W2 for ranking, and for a value with a stated tolerance.

## Spike 3 — the force on an analyte from the empty pore

### 3-01 · problem

- **Title.** Each analyte position costs one full solve
- **Words.** (38)
  1. A planned tool follows an analyte, the molecule to be sensed, through the pore. It needs the
     force on it, and the current, at every position.
  2. One full solve gives one position, one voltage and one analyte charge.
- **Visual.** New diagram `D3-01`, *Schematic*.
  - *Elements and labels.* (14 words of labels)
    - (a) The pore, drawn by the conventions, with a few bare minus signs on its wall and no ions.
      No label.
    - (b) A sphere on the pore's axis, at the pore's centre, with a force arrow from its centre
      along the axis. Labels: "analyte"; "force".
    - (c) Faint copies of the sphere at other places on the axis, inside the pore and in both
      reservoirs. Label: "other positions".
    - (d) A meter on the pore's ion current. Label: "current".
    - (e) A line of text under the pore. Label: "one full solve: one position, one voltage, one
      charge".
  - *Layout.* The pore fills the slide, with the solid sphere at its centre and the faint copies
    along the axis on both sides.
  - *What carries meaning.* One solid sphere against many faint ones carries meaning: a solve holds
    one position. The number of copies, their places and the arrow's length and direction are only
    drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. BD-1 needs the force on an analyte at each axial position, and the current with the
      analyte there, for every bias and analyte charge.
    - F2. One solve with the analyte embedded gives one position at one bias and one charge.
- **Text alternative.** A pore with a sphere, the analyte, on its axis and an arrow for the force on
  it. Faint copies of the sphere mark the other positions that a simulation of its motion would
  need. One full solve gives the force and the current for one position, one voltage and one analyte
  charge.
- **What the viewer must grasp.** Mapping the force on an analyte by full solves takes one solve for
  every position, voltage and charge.
- **What would mislead.** The faint spheres read as analytes present together: each is a separate
  solve. The arrow read as a computed force.
- **Notes.** (72) The tool is BD-1, in Wave 1 of nanopnp's next plan: it follows an analyte's random
  motion along the pore and reports trends with voltage and pH. A solve with the analyte in place is
  called the blocked pore, and the pore without it the open pore. A planning note guesses that the
  open pore serves up to a ratio of radii of 0.3, and says that no source gives the ratio.

### 3-02 · solution

- **Title.** Proposal: read the force off the empty pore
- **Words.** (40)
  1. Solve the empty pore once, then one small flow problem per position.
  2. One force route averages flow and field over the analyte's space; the other gets the flow's
     part from pushes on the water.
  3. Current comes from the volume blocked.
- **Visual.** New diagram `D3-02`, *Schematic*.
  - *Elements and labels.* (35 words of labels)
    - (a) The pore without an analyte, with a few bare minus signs on its wall, hollow arrows for
      the water flow and dashed arrows for the electric field, both along the channel from left to
      right. Labels: "empty pore, solved once"; "water flow"; "electric field".
    - (b) A dashed outline of a sphere on the axis inside the pore, with two or three faint minus
      signs in it. Label: "where a negative analyte would be".
    - (c) Two force arrows from the centre of the dashed outline, along the axis: one to the right,
      with the flow, and one of like length to the left, against the field. Labels: "flow's part:
      the water drags it"; "charge's part: the field pulls its charge".
    - (d) Light hatching inside the sphere's dashed outline, with a line from it to its label under
      the pore. Labels: "blocked volume"; "× 3/2: the field bends round it".
  - *Layout.* The pore fills the slide, drawn as on 3-01, with the dashed outline where 3-01 has the
    solid sphere.
  - *What carries meaning.* The dashed outline carries meaning: no analyte is in the solve. So do
    the four directions. With a negative wall the water flows the way the field points, so the
    flow's part points to the right, and the charge's part on a negative analyte to the left. The
    two force arrows are forces, not motion or current. Their lengths are only drawn, and are alike
    because the two parts nearly cancel near a ratio of 0.3. The hatched sphere stands for the
    volume that the analyte takes from the current.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The first force route is the sphere's drag times the sum of two averages over the volume
      that the sphere would occupy: the open pore's axial velocity, and the sphere's free mobility
      times the open pore's axial field.
    - F2. Each route uses the open pore's solution and a unit Stokes solve that gives the sphere's
      drag at each position. With a voltage of +50 mV and a negative wall the flow's part points
      along the field and the charge's part of a negative sphere against it.
    - F3. The current's routes raise the pore's resistance by the volume that the sphere excludes,
      as it is or multiplied by 3/2, the factor by which a small insulating sphere distorts a
      uniform field.
- **Text alternative.** The empty pore with its water flow and its electric field, both from left to
  right, and a dashed outline where a negative analyte would be. Two arrows on the outline stand for
  the two parts of the estimated force: the water's drag, to the right, and the field's pull on the
  negative charge, to the left. The outline is hatched, for the volume that the analyte would block,
  from which the current is estimated, with or without a factor of 3/2.
- **What the viewer must grasp.** The cheap route solves the empty pore once and estimates the force
  and the current from its fields.
- **What would mislead.** The dashed sphere read as present in the solve: the pore is empty. The
  arrows' lengths read as forces.
- **Notes.** (72) Each position needs the sphere's drag, from one linear flow problem. The second
  force route replaces the average of the flow by the electric push on the water, added up over the
  fluid around the analyte; the charge's part is the same in both. A current route raises the pore's
  resistance by the blocked volume. The other multiplies that rise by 3/2, because a small
  insulating sphere bends the field round itself.

### 3-03 · solution

- **Title.** The test: 360 full solves, five analyte sizes
- **Words.** (39)
  1. A sphere's size is its ratio: its radius over the pore's.
  2. Force summed along the axis is an energy landscape; the estimate's must agree within 0.5 to 1
     kT.
  3. The estimated drop in current must agree within a fifth.
- **Visual.** New diagram `D3-03`, *Schematic*, with the pore and the five spheres drawn to scale
  from the brief's table.
  - *Elements and labels.* (36 words of labels)
    - (a) The pore, drawn to scale: a radius of 4.5 nm through a membrane of 13 nm. Labels: "pore
      radius 4.5 nm"; "membrane 13 nm".
    - (b) Five circles about one centre on the axis, for the five spheres, with radii of 0.1, 0.2,
      0.3, 0.5 and 0.7 of the pore's, and a heading beside them. Labels: "ratio:"; "0.1"; "0.2";
      "0.3"; "0.5"; "0.7".
    - (c) Fifteen ticks on the axis at the positions of the sphere's centre: 0, ±2, ±4, ±5.5, ±6.5,
      ±7.5, ±10 and ±14 nm. They are not evenly spaced. Label: "15 positions, −14 to +14 nm".
    - (d) A list of the five conditions beside the pore, and a line under it. Labels: "+50 mV: 0, −4
      and −8 e"; "+25 and +100 mV: −4 e"; "kT: the thermal energy".
  - *Layout.* The pore fills the left two thirds, with the circles at its centre and the ticks along
    its axis. The list of conditions stands at the right.
  - *What carries meaning.* The radii of the pore and of the five spheres, the membrane's thickness
    and the places of the ticks carry meaning and are drawn to scale. The reservoirs' size is only
    drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The pore is a cylinder of radius 4.5 nm through a 13 nm membrane, with a wall charge of
      −0.02 C/m², in 0.3 M NaCl.
    - F2. Five ratios were run: 0.1, 0.2, 0.3, 0.5 and 0.7, which are radii of 0.45 to 3.15 nm.
    - F3. The sphere's centre sat at fifteen positions on the axis, from −14 to +14 nm.
    - F4. The five conditions are +50 mV with 0, −4 and −8 e, and −4 e at +25 and at +100 mV.
    - F5. The reference is 360 blocked-pore solves.
- **Text alternative.** The pore drawn to scale, 4.5 nm in radius through a 13 nm membrane, with
  five circles at its centre for spheres of 0.1 to 0.7 of its radius. Fifteen ticks along the axis
  mark the sphere's positions, from −14 to +14 nm. A list gives the five conditions of voltage and
  analyte charge: +50 mV with 0, −4 and −8 e, and −4 e at +25 and +100 mV.
- **What the viewer must grasp.** The empty-pore route is judged against 360 full solves by how far
  its energy landscape strays, as the analyte grows.
- **What would mislead.** The five circles read as analytes present together: each solve holds one
  sphere. The ticks read as a mesh.
- **Notes.** (80) In each condition the landscape's limit is half the largest size of the full
  solves' landscape, held between 0.5 and 1 kT. The drop in current must agree within a fifth where
  it exceeds 2 %, and elsewhere within 0.4 % of the empty pore's current, with the sphere wholly
  inside the pore. A landscape within 0.1 kT of its limit is undecided, and the plan then takes the
  lower ratio. With −8 e the smallest sphere was left out.

### 3-04 · result

- **Title.** On this pore the force routes hold up to 0.2
- **Words.** (38)
  1. At ratios of 0.1 and 0.2 every case stays within its limit.
  2. At 0.3 one case lies above its limit, by 0.011 kT for the first route, and so counts as
     undecided.
  3. At 0.5 and 0.7 cases fail.
- **Visual.** Figure `S3-1` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The two rows of
    panels are headed "first force route: largest gap between its energy landscape and the full
    solves', kT" and "second force route: …" with the same words, in place of "Route O1: largest
    difference of the landscape, kT" and "Route O2: …". The five columns keep their headings, such
    as "+50 mV, −4 e", and the empty place at 0.1 keeps "not run". The horizontal axis reads
    "analyte radius over pore radius", in place of "ratio of the sphere's radius to the pore's"; it
    lists the five ratios, and the vertical axes are linear. The legend keeps "holds", "undecided"
    and "fails", and its fourth entry reads "the case's own limit, ± 0.1 kT", in place of "the
    condition's own mark, ± 0.1 kT". The status line reads "registered", in place of "registered,
    mark L1". The note under the drawing reads "The ratio also moves the analyte's surface potential
    and its screening", with "analyte" for "sphere".
  - *Left out.* Nothing.
- **What the viewer must grasp.** On this pore the force from the empty pore holds for analytes up
  to 0.2 of the pore's radius and is undecided at 0.3.
- **Notes.** (79) The error grows with the voltage and the analyte's charge. The independent check
  upheld the result and explains 0.3: its limit is lower there, and the error does not jump. The
  full solves' landscape is almost flat there, which sets the limit at its floor of 0.5 kT, and a
  result within 0.1 kT of its limit is undecided. At +100 mV with −4 e the error is larger at 0.1,
  at 0.76 kT, than at 0.2 and 0.3.

### 3-05 · result

- **Title.** The flow's part is right, the charge's part too large
- **Words.** (39)
  1. The first route's flow part is right within 0.034 kT up to a ratio of 0.3.
  2. The charge's part, summed right through the pore, is 6 to 10 % too large up to 0.3, and 40 % at
     0.7.
- **Visual.** Figure `I3-1` of `figures.md`, interactive. Its two parts are *reported, outside the
  verdict*; the registered mark L1 judges the whole force.
  - *Setting.* The figure stands twice, side by side, with one set of controls for both: the left
    copy shows the flow's part and the right copy the charge's part, and each is headed by the name
    of its part, "the flow's part" and "the charge's part". One key of the curves may serve both
    copies. It opens on the ratio 0.2 and +50 mV with −4 e. The ratio control reads "0.1", "0.2",
    "0.3", "0.5" and "0.7". The condition control reads "no charge", "−4 e" and "−8 e", in place of
    the built figure's "+50 mV, 0 e", "+50 mV, −4 e" and "+50 mV, −8 e", under the heading
    "analyte's charge, at +50 mV", in place of "Condition"; at the ratio 0.1 the condition with −8 e
    is disabled and reads *not run*. With no charge the right copy is empty and reads "no charge, so
    no charge's part". The curves are labelled "full solves", in place of "the blocked-pore
    reference", and "first force route" and "second force route", in place of "route O1" and "route
    O2". In the right copy the two routes are one curve, labelled "both force routes". The upper
    axis reads "force on the analyte, pN", in place of "force, pN", the lower "energy landscape,
    kT", in place of "landscape, kT", and the horizontal axis "position on the axis, nm", in place
    of "z, nm". All three axes are linear. The status line reads "reported, outside the verdict; the
    registered test judges the whole force", in place of "registered, mark L1, which judges the
    landscape of the whole force".
  - *Left out.* The control of the part, which the two copies replace. The whole force, whose error
    3-04 shows, and the conditions at +25 and +100 mV, for which the two parts were not solved.
- **Text alternative.** Two pairs of curves along the pore at +50 mV, for the chosen ratio and
  analyte charge: the force on the analyte, and under it the energy landscape. On the left, for the
  flow's part, both force routes follow the full solves closely up to a ratio of 0.3. On the right,
  for the charge's part, the one curve of both routes gains more energy from end to end than the
  full solves: 6 to 10 % more up to 0.3, 20 % at 0.5 and 40 % at 0.7. With no charge the right side
  is empty.
- **What the viewer must grasp.** The empty pore gives the water's drag on the analyte well and
  overestimates the field's pull on its charge.
- **Notes.** (76) The flow's part is the force on the uncharged sphere, and the charge's part is the
  rest. The percentages are of the energy gained from end to end. Point by point, by the independent
  check, the charge's part is off by up to +16 % at 0.3, +45 % at 0.5 and +190 % at 0.7, the worst
  near one mouth. A trend with charge comes out 6 to 14 % too large up to 0.3.

### 3-06 · result

- **Title.** A charged analyte changes the current beyond its volume
- **Words.** (39)
  1. For an uncharged sphere, blocked volume times 3/2 matches the full solves inside the pore.
  2. A small charged sphere raises the current on one side and lowers it on the other.
  3. Outside the mouths neither estimate sees the analyte.
- **Visual.** Figure `S3-2` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The four panels
    are headed "Ratio 0.1, the uncharged analyte", "Ratio 0.1, the analyte with −4 e" and the same
    two at 0.3, with "analyte" for the built "sphere". The vertical axes read "drop in current, % of
    the empty pore's", in place of "blockade, % of the open pore's current", and the horizontal axes
    "analyte's position on the axis, nm", in place of "sphere's position on the axis, nm"; all are
    linear. The curves read "full solves", "blocked volume" and "blocked volume × 3/2", in place of
    "the blocked-pore reference", "C1, the excluded section" and "C2, the slice formula", and the
    open marks "a position that the test does not judge", in place of "a position that L3 does not
    judge". The word "lumen" reads "inside the pore". A line under the legend reads "all at +50 mV".
    The status line reads "registered inside the pore; the values at the mouths and outside are
    reported beside it", in place of the built line that begins "registered, mark L3 inside the
    lumen". The note under the drawing stays, with "drop" for "blockade", "analyte" for "sphere",
    "empty pore" for "open pore" and "the pore" for "the lumen".
  - *Left out.* Nothing.
- **Text alternative.** Curves of the drop in current along the pore, at +50 mV. For the uncharged
  analyte the curve of the blocked volume times 3/2 follows the full solves inside the pore, and
  that of the blocked volume alone lies below it. For the charged analyte at the smaller ratio the
  full solves change sign across the pore, and neither estimate does.
- **What the viewer must grasp.** Inside the pore the blocked volume times 3/2 gives the current for
  an uncharged analyte, and nothing here gives what an analyte's charge does to it.
- **Notes.** (80) At the centre, up to 0.5, the blocked volume alone gives 0.60 to 0.68 of the full
  solves' drop. With −4 e the charge's effect is 0.21 to 0.33 % of the open current, more than the
  volume's at a ratio of 0.1. At 10 nm, beyond the mouth, the current still drops 2.7 % at 0.7.
  Probes at the centre suggested the factor, so agreement there is no independent evidence. The
  uncharged sphere was solved at +50 mV alone.

### 3-07 · conclusion

- **Title.** Force from the empty pore up to 0.2; current not
- **Words.** (40)
  1. The force can be had from the empty pore up to a ratio of 0.2, undecided at 0.3; the current at
     no ratio.
  2. The independent check upheld this.
  3. Main limit: this 0.2 belongs to one pore, salt and wall charge.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** The empty pore gives the force for analytes up to 0.2 of this
  pore's radius, and it does not give the current.
- **Notes.** (79) The verdict takes every voltage and charge together. The uncharged analyte's
  current did follow from the blocked volume × 3/2, at every ratio inside the pore, but at +50 mV
  alone. "At no ratio" is the lower end of a range, none to 0.1. At 0.1 the full solves' drop never
  exceeds 0.49 %, so an estimate of no drop would also be undecided. The verdict's words are the
  overview's; the spike's report gives ranges. The author gave no ruling.
  - *The verdict as registered.* "Force: up to a ratio of 0.2, undecided at 0.3. Current: at no
    ratio".

### 3-08 · conclusion

- **Title.** The plan may use the empty pore within limits
- **Words.** (40)
  1. Up to 0.2 the force may come from the empty pore: the flow's part widely, the charge's for weak
     charge and low voltage.
  2. Beyond that, and for a charged analyte's current: full solves.
  3. Provisional until the model's forces are validated.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** The plan may take the force from the empty pore for small, weakly
  charged analytes at low voltage, and needs full solves beyond.
- **Notes.** (79) How far the route reaches in voltage, charge and pore is still an open decision:
  at 0.2 with −8 e its error passes 1 kT near +70 mV, by extrapolation. The sources put no number on
  "weak" or "low". Signs and orders of the trends hold up to 0.7, though their sizes are overstated.
  The wall's charge was not varied, so a trend with pH is untested. One of v1's own later phases
  computes the full solves as tables.

## Spike 4 — a salt solution by molecular dynamics

### 4-01 · problem

- **Title.** Molecular dynamics could supply the salt's bulk properties
- **Words.** (39)
  1. A later part of nanopnp's next plan computes a salt solution's properties atom by atom, by
     molecular dynamics.
  2. Not known: its cost in GPU time, and whether it returns the bulk properties v1, the validated
     model, was fitted to.
- **Visual.** New diagram `D4-01`, *Schematic*.
  - *Elements and labels.* (36 words of labels)
    - (a) At the left, a cubic box filled with water molecules and a few cations and anions, drawn
      by the conventions for ions. Labels: "molecular dynamics: every atom moves"; "force field: the
      rules by which atoms attract and repel".
    - (b) At the right, the pore of D0-01, drawn small. Label: "the full model, v1".
    - (c) Between them, a grey line with an open head from the box to the pore, as from one step to
      the next, with a list on it. Label: "bulk properties: density, diffusivity, conductivity,
      cation's share of the current, permittivity".
    - (d) A question mark on the line. Label: "at what cost, and how true?".
  - *Layout.* The box stands at the left, the pore at the right and the line between them, with the
    list above the line and the question under it.
  - *What carries meaning.* The line's direction carries meaning: the properties computed in the box
    are those that the full model takes as given. The number of molecules and the box's size are
    only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The spike is the calibration of MD-2, bulk electrolyte molecular dynamics, which gates
      Wave 3.
    - F2. The bulk properties compared with v1's corrections file are the density, each ion's
      diffusivity, the conductivity, the transport number and the permittivity.
    - F3. The spike asks how long a trajectory each bulk property needs for a stated standard error,
      and which of two force fields returns the properties that v1's corrections file was fitted to.
- **Text alternative.** A box of water molecules and ions, simulated atom by atom, stands beside the
  pore of the full model. A line from the box to the pore lists the bulk properties that such a
  simulation could supply: density, diffusivity, conductivity, the cation's share of the current and
  permittivity. A question mark asks what they cost and how true they are.
- **What the viewer must grasp.** Molecular dynamics could compute the salt properties that the full
  model now takes from fits, but its cost and its accuracy are not known.
- **What would mislead.** The box read as a part of the pore's model: it is bulk solution, far from
  any pore. The list read as results.
- **Notes.** (48) A force field is the set of rules by which the simulated atoms attract and repel
  one another; the spike compares two. A standard error says how well a property has converged. The
  spike does not fit a correction, and it does not measure transport inside a pore.

### 4-02 · solution

- **Title.** A pilot on rented GPUs, run unattended
- **Words.** (32)
  1. NaCl at 0.1 and 1 mol/kg is simulated on rented GPUs, unattended, with two force fields.
  2. One scales its ions' charges down. A charged slab tests such ions against whole wall charges.
- **Visual.** New diagram `D4-02`, *Schematic*.
  - *Elements and labels.* (18 words of labels)
    - (a) At the left, two boxes of salt solution, one with few ions and one with many. Labels: "0.1
      mol/kg"; "1 mol/kg".
    - (b) Under the boxes, two tags for the force fields. Labels: "scaled-charge ions";
      "whole-charge ions".
    - (c) At the right, a slab with bare minus signs in a regular row on its face and a layer of
      cations against it. Labels: "charged wall"; "whole wall charges"; "scaled ions".
    - (d) Above all three, a small picture of a graphics card joined to a cloud. Label: "rented
      GPUs, unattended".
  - *Layout.* The two boxes stand at the left with their tags under them, the slab at the right, and
    the picture of the card across the top.
  - *What carries meaning.* Fewer ions in the first box than in the second carries meaning, and so
    does the pairing of scaled ions with whole wall charges at the slab. The numbers of ions and of
    sites are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The pilot runs NaCl at 0.1 and 1 mol/kg.
    - F2. Two force fields are compared: one with scaled-charge ions, which the author ruled to be
      Madrid-Transport, and one with unscaled ions.
    - F3. A charged wall tests how far a double layer changes when scaled-charge ions meet unscaled
      wall charges. The wall's charge is negative.
    - F4. The runs are made unattended by a cloud session on rented GPUs, for hours at a time.
- **Text alternative.** Two boxes of salt solution, at 0.1 and 1 mol/kg, each simulated with two
  force fields: one with scaled-charge ions and one with whole-charge ions. Beside them a slab with
  whole negative charges on its face meets a layer of scaled-charge cations. A graphics card joined
  to a cloud stands for the rented GPUs that run unattended.
- **What the viewer must grasp.** The pilot simulates NaCl at two concentrations with two force
  fields, and one charged wall, on rented GPUs.
- **What would mislead.** The slab read as a pore's wall: it is a generic wall. The number of ions
  read as the concentrations' ratio.
- **Notes.** (33) The pilot is smaller than what the overview asks. It leaves out KCl, 2 M, a second
  scaled-charge model in bulk, the viscosity of a salt solution and a wall made of protein.

### 4-03 · solution

- **Title.** Four questions, each with a mark fixed beforehand
- **Words.** (39)
  1. Plumbing: a 2-hour run survives, restarts and is retrieved.
  2. Cost: GPU hours for each property.
  3. Calibration: each property within a band of v1's.
  4. Wall: does the share of its charge that ions cancel change by over 0.15 of itself?
- **Visual.** New diagram `D4-03`, *registered*: the marks are the brief's.
  - *Elements and labels.* (39 words of labels)
    - (a) Four cards in a row, one for each question, each with a pictogram from D4-02: the card and
      cloud, a clock on a box, a box with a ruler, and the slab. Labels: "plumbing"; "cost";
      "calibration"; "wall".
    - (b) Under the cost card, three classes on a line. Labels: "cheap: up to 50 T4 GPU hours";
      "rentable: up to 500"; "cluster: above".
    - (c) Under the calibration card, a short list of bands. Labels: "density 0.5 %"; "diffusivity
      10 %"; "conductivity 10 %, 15 % in dilute salt".
    - (d) Under the wall card, three classes. Labels: "distorts"; "does not distort at this charge";
      "undecided".
  - *Layout.* The four cards stand in one row, with each card's classes or bands under it.
  - *What carries meaning.* The classes and the bands are the brief's words and numbers. The cards'
    order is the order of the brief's questions. The pictograms are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The plumbing's mark: a run of 2 hours survives, restarts and is retrieved, and a watchdog
      releases a silent runtime.
    - F2. The cost is classed as cheap at 50 T4-hours or less, rentable up to 500 and cluster above.
    - F3. The calibration's bands are 0.5 % for the density, 10 % for each ion's diffusivity, and 10
      % at 1 mol/kg and 15 % at 0.1 mol/kg for the conductivity.
    - F4. The wall is classed as *distorts*, *does not distort at this charge* or *undecided*, on a
      threshold of 0.15 for the relative change in the share of the wall's charge that the ions near
      it cancel, between whole and scaled wall charges.
- **Text alternative.** Four cards, one for each question. The plumbing: a run of 2 hours must
  survive, restart and be retrieved. The cost: the GPU hours for each property, classed as cheap at
  50 T4-hours or less, rentable up to 500 and cluster above. The calibration: each bulk property
  within a band of v1's value, such as 0.5 % for the density. The wall: distorts, does not distort
  at this charge, or undecided, by how far the share of its charge that nearby ions cancel changes.
- **What the viewer must grasp.** The pilot answers four questions, on plumbing, cost, calibration
  and the wall, against marks fixed before any run.
- **What would mislead.** A class or a band read as a result: the results follow on the next slides.
- **Notes.** (78) Two more marks test the set-up: each force field on pure water, and the
  scaled-charge one on the salt at 1 mol/kg; a model that fails is void. The conductivity's band is
  10 % at 1 mol/kg and 15 % at 0.1. The cation's share of the current has bands of 0.04 and 0.05,
  and the permittivity one of 10 %, at 0.1 mol/kg alone. The wall's test sets whole charges against
  scaled ones of the same total.

### 4-04 · result

- **Title.** Colab held, and each cost measured is cheap or rentable
- **Words.** (38)
  1. Without a line of code run at each poll, two Colab machines of two were lost; with it, none in
     50.6 hours.
  2. Bulk properties and friction: cheap at 1 mol/kg, rentable at 0.1.
  3. The viscosity has no class.
- **Visual.** Figure `S4-2` of `figures.md`, static, *registered*.
  - *Setting.* The one panel, with these labels. The rows read "bulk properties, 1 mol/kg", "bulk
    properties, 0.1 mol/kg", "friction between the ions, 1 mol/kg" and "friction between the ions,
    0.1 mol/kg", in place of a state point and the friction share. The two points are named
    "scaled-charge ions" and "whole-charge ions", in place of models M and O. The axis reads "GPU
    hours, on a T4" and is logarithmic. The classes read "cheap", "rentable" and "cluster", with the
    limits "50" and "500". The thin line's legend reads "95 % range, from the averaging blocks
    alone". The note under the panel reads "viscosity: no class, because its set-up test failed".
  - *Left out.* Nothing.
- **Text alternative.** Four rows of two points on a scale of GPU hours. At 1 mol/kg the bulk
  properties take 10.5 and 10.0 hours and the friction 42 and 25, all under the limit of 50 for
  cheap. At 0.1 mol/kg they take 60 and 72, and 178 and 192, between 50 and 500, which is rentable.
  The first number of each pair is for the scaled-charge ions.
- **What the viewer must grasp.** Molecular dynamics can run unattended on Colab's rented GPUs if
  each poll runs code, and dilute salt costs several times more than concentrated salt.
- **Notes.** (80) A poll is a regular look at whether the machine still runs, by a second session
  and scheduled tasks. The worse force field sets each class. Friction is the drag between the ions,
  which Spike 5b takes from v1's fits. Its class at 1 mol/kg is not certain: 42 hours could be 32 to
  57. The viscosity has no class: water's came out 19 % low against the model's published value,
  unexplained. Production ran on a faster GPU, the L4.

### 4-05 · result

- **Title.** Neither force field passes the calibration
- **Words.** (38)
  1. Scaled-charge ions: the conductivity is right to 3 %, but the split between the ions is wrong.
  2. Whole-charge ions: too slow, with a conductivity 32 % low at 1 mol/kg.
  3. The first failure is narrow, the second clear.
- **Visual.** Figure `S4-1` of `figures.md`, static, *registered*.
  - *Setting.* Both panels, headed "1 mol/kg" and "0.1 mol/kg", with these labels. The rows read
    "density", "cation's diffusivity", "anion's diffusivity", "conductivity", "cation's share of the
    current" and "permittivity", in place of the symbols and the transport number, each with its
    band as the entry gives it. The two points are named "scaled-charge ions" and "whole-charge
    ions", in place of models M and O. The axis reads "difference from v1's value, in bands" and is
    linear, and the shaded strip reads "allowed". The marks keep "holds", "fails" and "undecided".
    The note under the panels reads "bars: two standard errors each way; undecided: the bar crosses
    the band's edge".
  - *Left out.* Nothing.
- **Text alternative.** Two panels of points around a shaded band of allowed differences. At 1
  mol/kg the scaled-charge ions sit in or at the edge of the band, but for the cation's share of the
  current, which fails narrowly. The whole-charge ions fall far below it in both diffusivities and
  the conductivity. At 0.1 mol/kg both fail on the cation's diffusivity, and the scaled-charge ions
  on the permittivity too.
- **What the viewer must grasp.** Neither force field returns all of the salt's measured properties
  within the bands, so v1's fits stay the reference.
- **What would mislead.** The permittivity's failure read as the one that decides: the verdict rests
  on the transport properties.
- **Notes.** (80) The conductivity is scored with whole charges, as the brief says; with those
  simulated it is 4.62 S/m for 8.41 at 1 mol/kg. The cation is 7 to 13 % too fast and the anion 10 %
  too slow: at 1 mol/kg the cation carries 0.432 of the current for 0.366. That fails only with the
  registered averaging blocks of 2 ns. With whole runs as blocks the verdict itself is undecided.
  The independent check calls the failure probably real.

### 4-06 · result

- **Title.** A wall of whole charges distorts the ion layer
- **Words.** (38)
  1. Two walls carry the same charge, in 18 whole or 24 scaled sites.
  2. Within 0.575 nm, scaled ions cancel a third more of the whole-charge wall's charge.
  3. Counted beyond about 0.8 nm, the test no longer says so.
- **Visual.** Figure `S4-3` of `figures.md`, static. The three shares and the distortion at 0.575 nm
  are *registered*; the distortion at every other distance is *exploratory*.
  - *Setting.* Both panels, with these labels. The left panel is headed "share of the wall's charge
    that ions within 0.575 nm cancel", and its bars read "18 whole charges", "24 scaled charges,
    same total" and "18 scaled charges, smaller total", in place of W1, W2′ and W2. The right panel
    is headed "how much more at whole charges than at the same total in scaled ones", its horizontal
    axis reads "distance from the wall to which ions are counted, nm" and its line at 0.15
    "threshold". The upright line reads "0.575 nm, fixed beforehand". Along the top the class stands
    as a mark at each distance that has one: "distorts" at 0.45, 0.50, 0.575, 0.70 and 0.80 nm,
    "undecided" at 0.85 nm, and "does not distort at this charge" at 1.0 and 1.5 nm; the gaps
    between them carry no label. A note under the panel reads "a class counts two standard errors
    either way". The bars carry no error bars, and a note under them reads "standard errors: 0.004,
    0.005 and 0.009". The curve away from 0.575 nm is marked "exploratory".
  - *Left out.* Nothing.
- **Text alternative.** Three bars show the share of a wall's charge that nearby scaled ions cancel:
  0.85 at 18 whole charges, 0.64 at 24 scaled charges of the same total and 0.59 at 18 scaled ones.
  Beside them a curve gives how much more the whole charges gather than the same total in scaled
  ones. It falls from 0.45 to 0.05 as ions are counted further from the wall, from 0.45 to 1.5 nm,
  and crosses the threshold of 0.15 between 0.8 and 1.0 nm.
- **What the viewer must grasp.** Close to the wall, scaled ions cancel a third more of its charge
  where that charge is whole than where it is scaled.
- **What would mislead.** The curve read as a set of registered results: only the distance of 0.575
  nm was fixed beforehand. The difference read as an error of the whole charges: nothing here says
  which wall is nearer to a real one.
- **Notes.** (74) The distance is where the layer of cations thins out first at the scaled wall, by
  the brief's rule. The distortion there is 0.326 ± 0.012, against a threshold of 0.15. The spike
  does not show which wall is nearer to a real one. This wall is a lattice of point charges at one
  charge, with one force field: it indicates the size of the effect and does not measure it for a
  protein's wall.

### 4-07 · conclusion

- **Title.** Colab works unattended, but neither force field is calibrated
- **Words.** (40)
  1. Colab runs unattended if each poll runs code.
  2. Cost: cheap at 1 mol/kg, rentable at 0.1; viscosity unclassed.
  3. Neither force field is calibrated.
  4. Whole wall charges distort the ion layer.
  5. Main limit: "narrow" classes turn with another averaging or distance.
- **Visual.** New diagram `D4-07`, *registered*: the classes are the spike's.
  - *Elements and labels.* (35 words of labels)
    - (a) The four cards of D4-03 in the same order and with the same pictograms, each headed as
      there. Labels: "plumbing"; "cost"; "calibration"; "wall".
    - (b) On the plumbing card, its verdict. Label: "Colab: usable unattended, with code run at each
      poll".
    - (c) On the cost card, three lines. Labels: "cheap at 1 mol/kg"; "rentable at 0.1 mol/kg";
      "viscosity: no class".
    - (d) On the calibration card, one line for each force field, the first with a tag. Labels:
      "scaled-charge ions: not calibrated"; "narrow"; "whole-charge ions: not calibrated".
    - (e) On the wall card, its class, with the same tag. Labels: "distorts"; "narrow".
  - *Layout.* As D4-03: the four cards in one row, each class where that slide showed the classes to
    choose from.
  - *What carries meaning.* The classes are the registered ones. The tag stands on the two classes
    that another choice, of averaging or of distance, would turn. It is the word "narrow" in the
    text's own colour and size, inside a thin grey outline, at the right of its class. No colour,
    mark or size ranks a class.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The four statements of the verdict: the executor usable unattended, held by a kernel call
      at each poll; the cost cheap at 1 mol/kg and rentable at 0.1 mol/kg, for the bulk properties
      and the friction, with no class for the viscosity; both models not calibrated; and the wall
      distorts.
    - F2. Two classes are narrow: model M's, on its transport number at 1 mol/kg, and the wall's, on
      the distance to which the ions are counted.
- **Text alternative.** The four cards of the spike's questions, now with their answers. Colab is
  usable unattended, with code run at each poll. The cost is cheap at 1 mol/kg and rentable at 0.1
  mol/kg, with no class for the viscosity. Neither force field is calibrated, the scaled-charge ions
  narrowly. The wall distorts the layer, narrowly too.
- **What the viewer must grasp.** Bulk simulations come at a cost that can be rented, but neither
  force field replaces measured data, so v1's fits stay the reference.
- **What would mislead.** A tag read as a doubt about the registered class: every class stands as
  registered.
- **Notes.** (78) Narrow means that another choice turns the class: for the scaled-charge ions whole
  runs as averaging blocks, for the wall a longer distance. The author gave no ruling on the result.
  Set-up rulings: 22 December 2026, the author approved the brief. 23 December 2026, the author:
  "Confirm all", for a third try at a run that survives, one GPU at a time and the main runs; and
  "Raise to 240 units", compute units, from 132, for the budget.
  - *The verdict as registered.* Executor: "Colab is usable unattended (G0 passes), held by a kernel
    call at each poll". Each of the other three is also *held by a kernel call at each poll*. Cost:
    "A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1
    mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed".
    Calibration: "Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with
    unscaled ions: *not calibrated*". Wall: "*distorts*".

## Spike 5a — one consistent energy model

### 5a-01 · problem

- **Title.** At zero voltage, v1's ions are not in balance
- **Words.** (33)
  1. With no voltage a pore should be in balance: each ion's electrochemical potential is then flat.
  2. In v1, nanopnp's validated model, the laws were fitted and do not come from one free energy.
- **Visual.** New diagram `D5a-01`, *Schematic*.
  - *Elements and labels.* (21 words of labels)
    - (a) The pore at rest, drawn by the conventions, with no arrows and a voltage source that reads
      zero. Label: "0 V".
    - (b) Under the pore, a strip with two lines along the axis: a dashed flat line, and a solid
      line that lies on it in the reservoirs, falls below it at each mouth and runs level between
      them. Labels: "electrochemical potential of Na⁺"; "in balance: flat"; "v1: not flat".
    - (c) A bracket between the two lines over the middle of the pore. Labels: "spread: 0.32 RT";
      "RT: the thermal energy per mole".
  - *Layout.* The pore stands in the upper half and the strip under it, on the same horizontal
    scale.
  - *What carries meaning.* A flat line against one that is not flat carries meaning, and so does
    the side: v1 holds less Na⁺ at the negative wall than balance asks for, so its line lies below.
    The bracket's value is the source's, a root mean square over the pore's core, and v1's line is
    drawn level there so that the bracket has one height. The line's shape at the mouths and the
    scale of the strip are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. A consistent model rests at zero bias, with each ion's electrochemical potential constant.
    - F2. In v1 the spread of the Na⁺ potential at rest is 0.32, in units of RT, on the spike's
      first case at 0.1 M. v1 has less Na⁺ at the wall than the consistent model.
    - F3. The spread is the root mean square over the lumen's core of an ion's electrochemical
      potential less its reservoir value.
- **Text alternative.** The pore at zero voltage, with nothing moving. Under it, the electrochemical
  potential of Na⁺ along the axis is drawn twice: as a flat line, which is what balance requires,
  and as v1 gives it, which lies lower inside the pore. The departure, the spread, is 0.32 RT.
- **What the viewer must grasp.** At rest a consistent model keeps each ion's potential flat, and v1
  does not.
- **What would mislead.** The solid line read as a computed profile: only its spread is the
  source's. The picture read as a flaw in v1's validated currents, which it does not show.
- **Notes.** (75) An ion's electrochemical potential is its energy per mole, chemical and electrical
  together. The laws in question are v1's diffusivities and mobilities, its account of the ions'
  size and its permittivity. v1's ions hardly move at rest; what v1 lacks is the distribution that a
  flat potential gives. The spread is the root-mean-square departure from the reservoir's value over
  the pore's core. The spike does not ask whether a consistent model agrees better with experiment.

### 5a-02 · solution

- **Title.** Proposal: place v1's laws in one free-energy structure
- **Words.** (39)
  1. The prototype is v1 with three changes, so that its laws fit one free energy.
  2. Tests at rest: potentials flat within 0.01 RT; flow at most 3 times v1's.
  3. Test under voltage: at most 1.5 times v1's solver steps.
- **Visual.** New diagram `D5a-02`, *Schematic*.
  - *Elements and labels.* (27 words of labels)
    - (a) A wide base. Label: "one free energy".
    - (b) Three blocks standing on the base, each with a small pictogram: a cation with its thin
      motion arrow and a faint cloud of small cations spreading from it, joined by a link; an ion
      between dashed field arrows, with the letter ε beside it; and a small square of water with a
      force arrow from its centre. Labels: "diffusion tied to mobility"; "permittivity's drop with
      salt, in each ion's energy"; "water pushed by charge and by concentration differences alone".
    - (c) Beside the blocks, the pore at rest from D5a-01, with a flat line under it. Label: "at
      rest: flat".
    - (d) A grey line with an open head from the base to the pore. No label.
  - *Layout.* The base and its three blocks fill the left two thirds. The pore at rest stands at the
    right, drawn as on 5a-01.
  - *What carries meaning.* Three blocks on one base carry meaning: three changes that share one
    free energy. The arrows of the pictograms are those of the conventions, and the letter ε is the
    permittivity. The flat line stands for what the structure promises at rest. The pictograms are
    only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The prototype is v1 with three changes: the Einstein relation exact on the mobility, the
      permittivity's decrement in each ion's chemical potential, and a body force taken from the
      composition alone.
    - F2. The structure promises that the model rests at zero bias.
- **Text alternative.** Three blocks stand on one base, the free energy: diffusion tied to mobility,
  the permittivity's drop with salt counted in each ion's energy, and the water pushed by its charge
  and by differences in concentration alone. Beside them the pore at rest has a flat line under it,
  which is what the structure promises.
- **What the viewer must grasp.** The prototype changes three of v1's laws so that they fit one free
  energy, which should put the model in balance at zero voltage.
- **What would mislead.** The flat line read as a result: this slide shows the promise, and the next
  the measurement.
- **Notes.** (75) The tie between diffusion and mobility is the Einstein relation. A salt lowers the
  water's permittivity, and that drop now counts in each ion's energy. The flow at rest should be
  zero; a computed one is left in every model, and it must shrink as the mesh, the grid of the
  solve, is refined. The spread must also be at most a tenth of v1's. A solver step is one
  correction of the solver's guess.

### 5a-03 · result

- **Title.** The prototype's ions are in balance at rest
- **Words.** (36)
  1. At 0.1 M the spread of Na⁺ falls from 0.32 RT in v1 to between 0.005 and 0.007 on the meshes
     that the test reads (limit 0.01).
  2. Tying diffusion to mobility alone brings it to 0.022.
- **Visual.** Figure `S5a-2` of `figures.md`, static, *registered*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The two panels
    keep "0.1 M" and "1 M". The horizontal axes read "mesh size at the wall, nm; finer to the
    right", in place of "wall's element size, nm; finer to the right", and the vertical axes "spread
    of the Na⁺ potential at rest, RT", in place of "spread of the Na⁺ potential, RT"; all are
    logarithmic. The legend reads "v1", "diffusion tied to mobility alone" and "prototype", in place
    of "the control: the Einstein relation exact alone" and "C, the prototype" for the second and
    the third, and "open: a level that the test leaves out", in place of "open: a level that S1
    leaves out"; "in a diamond: the working mesh" stays. The line reads "limit of 0.01", in place of
    "ceiling of 0.01". The status line reads "registered", in place of "registered, mark S1". The
    note under the drawing reads "The test reads the working mesh and the two finest levels. The
    mesh is the grid of triangles on which the model is solved.", in place of the built note that
    begins "S1 reads the working mesh"; the notes of this slide give that note's second sentence.
  - *Left out.* Nothing.
- **What the viewer must grasp.** In the prototype the potential of Na⁺ at rest is nearly flat, and
  at 0.1 M, on the meshes tested, more than forty times closer to balance than in v1.
- **Notes.** (73) These values are for Na⁺ on the sharp-walled cylinder. At 1 M the spread falls
  too, from 0.13 to about 0.003. By the check, this test looks at the tie between diffusion and
  mobility more sharply than at the permittivity's drop: what is left is 20 to 30 % of that drop's
  whole contribution. The like test with a blended wall is the stronger evidence. The first two mesh
  levels are not judged.

### 5a-04 · result

- **Title.** Sharp rims drive a small flow at rest
- **Words.** (40)
  1. The prototype's flow at rest is at most 1.79 times v1's (limit 3).
  2. A finer, exploratory mesh gives 2.63 times at 0.1 M.
  3. Cause: a force at sharp rims, from the permittivity's drop with salt; a blended wall removes
     it.
- **Visual.** Figure `I5a-1` of `figures.md`, interactive, *registered*, with the fifth level marked
  *exploratory*.
  - *Setting.* The figure stands twice, side by side, with one set of controls for both: the left
    copy shows the case "sharp wall" and the right copy "permittivity blended across the wall", in
    place of the built figure's "K1" and "K2", as their headings. It opens on 0.1 M, the flow at
    rest over v1's, and the prototype alone. The salt control reads "0.1 M" and "1 M". The measure
    control reads "spread of Na⁺", "spread of Cl⁻", "flow at rest" and "flow at rest over v1's", in
    place of "the spread of Na⁺", "the spread of Cl⁻", "the rest norm" and "the rest norm over
    v1's". The model control reads "v1", "diffusion tied to mobility alone" and "prototype", the
    last two in place of "E, the Einstein relation exact alone" and "C, the prototype". The
    horizontal axis reads "mesh size at the wall, nm; finer to the right", in place of "wall's
    element size, nm; finer to the right", and is logarithmic; the ratio stands on a linear axis
    from 0 to 3.5, and the other measures on logarithmic ones. The limit of the ratio reads "limit,
    3", that of the spread "limit, 0.01" and that of the flow at rest "limit, 3 times v1's", each in
    place of "the bound" with the same number. The status line reads "registered; the fifth level is
    exploratory" on the left copy and "registered" on the right, without the mark that the built
    figure names. The line on the grey band stays. In the right copy the first, the second and the
    fifth level, 0.2, 0.1 and 0.0125 nm, read *not run*, as built. A line under the left copy reads
    "sharp wall, at the working mesh: this flow is at most 8 × 10⁻⁴ of the flow at +50 mV".
  - *Left out.* The two controls that no sentence of the deck needs, "B" and "C_S" of the entry: v1
    with dielectric forces of its own, and the prototype without the force that keeps a blended wall
    quiet.
- **What the viewer must grasp.** The prototype's small flow at rest shrinks as the wall's mesh is
  refined, but more slowly than v1's where a force at sharp rims drives it; with a blended wall it
  stays near v1's.
- **Notes.** (76) The four registered meshes refine the wall alone; a mesh refined at the rims
  themselves was not tried. The flow at rest falls at every refinement. What rises is its ratio to
  v1's: at 0.1 M it would probably pass the limit one or two levels finer, while at 1 M the fifth
  mesh gives 1.34. At the finest mesh 99.7 % of the squared force out of balance lies within 0.05 nm
  of a rim.

### 5a-05 · result

- **Title.** Current and cation's share hold; water and salt flows drop
- **Words.** (35)
  1. On the charged cylinder v1's current, and the cation's share of it, hardly change.
  2. Its water flow falls, by 12 % at 1 M.
  3. Between unequal reservoirs, an uncharged pore passes 24 % less salt.
- **Visual.** New diagram `D5a-05`, *reported, outside the verdict*, with its bars drawn to scale
  from the first and the second table of *The shift from v1* and *The salt flux between unequal
  reservoirs* in Spike 5a's `report.md` and from its `results/shift.csv`, at `b7869d9`.
  - *Elements and labels.* (39 words of labels)
    - (a) A horizontal axis of change against v1, in per cent, from −25 to +5, with a line at zero.
      Label: "change against v1, %".
    - (b) A hatched band from −0.8 to +0.8 for the current: a range, and no single value. Label:
      "current, charged cylinder: within 0.8 %".
    - (c) A bar from zero to −4 whose end from −4 to −6 is hatched, as a range, and under it a bar
      from zero to −12, for the water flow. Labels: "water flow: −4 to −6 % at 0.1 M"; "−12 % at 1
      M".
    - (d) A bar from zero to −24, set apart by a thin line above it. Label: "salt through an
      uncharged pore, unequal reservoirs: −24 %".
    - (e) A line of text beside the current's band. Label: "cation's share: moves by about 0.01".
  - *Layout.* The bars lie one under another on a common axis, with the zero line marked and each
    label at its bar's end.
  - *What carries meaning.* The bars' lengths and signs carry meaning and are drawn to scale. A
    solid bar starts at zero, and hatching marks a range of values. The thin line parts the charged
    cylinder, above it, from the uncharged pore. The bars' thickness is only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. On the charged cylinder the prototype keeps v1's current within 0.8 % and moves the
      transport number by about 0.01.
    - F2. There it lowers the flow by 4 to 6 % at 0.1 M and by 12 % at 1 M.
    - F3. On the uncharged pore between unequal reservoirs, at zero applied bias, the diagonal law
      carries 24 % less salt flux than v1.
- **Text alternative.** Bars show how far the prototype moves v1's results. On the charged cylinder
  the current stays within 0.8 %. The water flow is 4 to 6 % lower at 0.1 M and 12 % lower at 1 M.
  The cation's share of the current moves by about 0.01. In an uncharged pore between unequal
  reservoirs the salt flux is 24 % lower.
- **What the viewer must grasp.** On the charged cylinder the prototype leaves the current and the
  cation's share of it nearly as v1 has them, and lowers the water flow.
- **What would mislead.** A bar read as an error of v1 or of the prototype: each is a difference
  between two models, and neither is a measurement.
- **Notes.** (80) Shifts are against v1, not against a measurement, and for ClyA with its charge
  they are unmeasured. In the uncharged pore the total current falls too, by 4.4 %. The prototype
  takes v1's number of solver steps, 45 at 0.1 M and 42 at 1 M, but each step costs 3.2 to 6.3 times
  v1's. The plan's comparison with experiment lists the conductance and the cation's share, which
  hardly tell the two apart; a measured flow would have to join.

### 5a-06 · conclusion

- **Title.** The consistent model is sound
- **Words.** (40)
  1. The prototype, v1 with three changes, is sound: one free energy, and balance at zero voltage.
  2. The plan may build on it.
  3. Main limit: at sharp rims the bound on its flow at rest would probably fail on finer meshes.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** With three changes v1 becomes consistent, for as many solver steps
  as before, each three to six times as long; sharp rims are where its rest is weakest.
- **Notes.** (77) The bound, 3 times v1's flow, would probably fail one or two mesh levels finer;
  the flow itself falls. The independent check upheld the verdict, and the author gave no ruling. It
  covers one radius, one wall charge, NaCl at two concentrations and voltages up to 150 mV. At a
  rim, weigh first a blended wall, or a rounded rim, which was not tried. A plan that stops here
  states its price: less salt flux and flow.
  - *The verdict as registered.* "sound".

## Spike 5b — friction between the ions

### 5b-01 · problem

- **Title.** v1 and the consistent model leave out the ions' friction
- **Words.** (37)
  1. v1 drives each ion by its own fitted diffusion and mobility.
  2. Spike 5a's consistent model drives it by its own electrochemical potential alone: the diagonal
     law.
  3. Neither has friction between the ions; the plan would add it.
- **Visual.** New diagram `D5b-01`, *Schematic*.
  - *Elements and labels.* (14 words of labels)
    - (a) The pore, drawn faint, with one dashed field arrow along its axis that points to the
      right, near the top wall. No label.
    - (b) A cation at the left of the centre and an anion at its right. A thin motion arrow starts
      at each ion's edge, above its middle: the cation's points to the right, with the field, and
      the anion's to the left. Labels: "Na⁺"; "Cl⁻"; "motion".
    - (c) On each ion, a force arrow from a small dot at its centre, twice as heavy as the motion
      arrow and in the same direction. Label: "what drives this ion alone".
    - (d) Between the two ions, a faint dashed link with a question mark. Label: "friction between
      the ions: left out".
  - *Layout.* The two ions stand at the centre of the slide, large, side by side on the pore's axis
    and moving towards each other, with the pore faint behind them.
  - *What carries meaning.* The arrows' directions carry meaning, and so does the link that is
    dashed and faint: each ion is driven alone, and their mutual friction is absent. The motion
    arrow starts at the ion's edge and the force arrow at its centre, which tells the two apart. The
    arrows' lengths are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. v1 drives each ion by its own fitted diffusivity and mobility, and the diagonal law of the
      consistent model drives each ion by its own electrochemical potential.
    - F2. The coupled flux adds the ions' mutual friction, which both laws leave out.
- **Text alternative.** A cation moves to the right through the pore, with the field, and an anion
  to the left. Each carries one force arrow, for what drives that ion alone. A faint, dashed link
  between them stands for their mutual friction, which v1 and the consistent model both leave out.
- **What the viewer must grasp.** Both laws so far drive each ion separately and leave out the
  friction between the two.
- **What would mislead.** The dashed link read as a force that v1 computes. The ions' sizes read as
  their radii. The picture read as one law: it stands for v1's and for the diagonal law, which
  differ in what drives an ion.
- **Notes.** (72) The two laws differ. v1 fits an ion's diffusion and its mobility apart; the
  diagonal law ties the two together. In a salt the ions also rub against each other. The plan's
  third step would replace the diagonal law, for the main salt, by a law with that friction, of the
  Stefan–Maxwell kind. If the solver could not carry it, the plan would stop one step earlier and
  keep the diagonal law.

### 5b-02 · solution

- **Title.** Proposal: a flux in which each ion drags the other
- **Words.** (39)
  1. The coupled law takes Spike 5a's consistent model and lets each ion drag the other.
  2. Each ion's drag on the water is reset too.
  3. The friction's size is a stand-in from v1's fits: only the law's form is tested.
- **Visual.** New diagram `D5b-02`, *Schematic*.
  - *Elements and labels.* (26 words of labels)
    - (a) The two ions of D5b-01, drawn alike and in the same places, each with its motion arrow and
      its force arrow, and the field arrow above them. Labels: "Na⁺"; "Cl⁻"; "motion"; "what drives
      this ion alone".
    - (b) Between them, a solid link drawn as a dashpot. Label: "friction between the ions".
    - (c) On each ion, a second, shorter force arrow from the same dot at its centre, pointing the
      way the other ion moves. Label: "drag from the other ion".
    - (d) A ring of small dots, the water, round each ion. Label: "drag on the water: reset".
    - (e) A tag on the link. Label: "stand-in, from v1's fits".
  - *Layout.* As D5b-01, with the link solid and the second arrows and the rings added.
  - *What carries meaning.* The solid link and the second arrow on each ion carry meaning: each
    ion's motion acts on the other. The rings mark where a second quantity changed. The arrows'
    lengths and the dots' number are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The coupled model is the diagonal model with the coupled law, which adds the ions' mutual
      friction and sets each ion's friction with the water anew.
    - F2. The friction between the ions is a stand-in taken from v1's own fits.
- **Text alternative.** The same two ions, now joined by a solid link that stands for the friction
  between them. Each ion carries a second arrow, the drag from the other ion, and a ring of water,
  whose drag on it is set anew. A tag on the link says that the friction's size is a stand-in taken
  from v1's fits.
- **What the viewer must grasp.** The coupled law adds friction between the two ions, with a
  stand-in for its size.
- **What would mislead.** The link's strength read as measured: its size is a stand-in. The second
  arrows read as larger or smaller than the first.
- **Notes.** (79) Three models ran: v1, the diagonal law and the coupled law. The coupled law must
  balance at zero voltage, return v1's conduction and salt transport away from charged walls, and
  need at most 1.5 times the diagonal law's solver steps as the voltage rises. Each ion now moves 14
  to 34 % more easily through the water, which makes up for the friction. At a charged wall one ion
  is scarce, the friction fades, and the current can rise.

### 5b-03 · solution

- **Title.** Can v1's stabilisers carry the coupled law on coarse meshes?
- **Words.** (38)
  1. A mesh too coarse for a wall's charged layer can abort the solve.
  2. A stabiliser adds artificial diffusion, which smooths concentrations and fades on finer meshes.
  3. v1 has two per ion, fed here with the coupled law's coefficients.
- **Visual.** New diagram `D5b-03`, *Schematic*.
  - *Elements and labels.* (29 words of labels)
    - (a) A close view of the pore's wall, drawn as a level line at the bottom with minus signs on
      it and a thin layer of counter-ions above it. Label: "double layer: ions held at the wall".
    - (b) Over it, a mesh of triangles much larger than the layer is thick. Label: "mesh, the grid
      of the solve".
    - (c) A warning triangle with an exclamation mark inside the lowest mesh triangle. Label: "the
      solve can abort".
    - (d) Beside it, the same view. A cation above the layer has a thin motion arrow straight down
      to the wall. Short double-headed strokes without a fill stand along that path, and others lie
      across it, level with the wall. Labels: "streamline term: smooths along the ion's path";
      "crosswind term: smooths across it".
  - *Layout.* Two views side by side, drawn alike: at the left the coarse mesh over the thin layer
    with the warning, at the right the same with the ion's path and the strokes.
  - *What carries meaning.* Triangles larger than the layer's thickness carry meaning, and so do the
    two directions of smoothing: the path runs straight at the wall, because the wall is charged
    while no voltage is on. The strokes are none of the conventions' arrows. The triangles' number
    and the layer's thickness are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The spike asks whether the coupled law can take a stabilised mode that vanishes with the
      mesh and rescues an under-resolved double layer.
    - F2. v1's stabilised mode has two terms: the streamline term and the crosswind term.
    - F3. The wall's charge is raised from zero at zero voltage, and the voltage follows.
- **Text alternative.** Two close views of the wall. In the first, the mesh's triangles are much
  larger than the thin layer of ions held at the wall, and a warning says that the solve can abort.
  In the second, an ion's path runs straight at the wall, and two stabilising terms smooth the
  concentration along that path and across it.
- **What the viewer must grasp.** v1's stabilising terms might let the coupled law be solved on a
  mesh too coarse for the double layer.
- **What would mislead.** The right-hand view read as an accurate solution: a stabilised mode buys
  convergence on such a mesh, not a result.
- **Notes.** (73) "Artificial" means that the term is the solver's, not the physics'. The test pore
  has a radius of 2 nm through a 13 nm membrane, in 0.5 M salt. What a stabiliser adds to the
  current must fall with the mesh and stay at most 1.5 times v1's. Where v1 aborts, the coupled law
  must converge with both terms, in at most 1.5 times v1's solver steps and 1.2 times the diagonal
  law's.

### 5b-04 · result

- **Title.** The coupled law keeps balance and recovers v1's salt flux
- **Words.** (38)
  1. It is in balance at zero voltage and needs as many solver steps as the diagonal law.
  2. Away from charged walls it returns v1's current and salt flux, by construction.
  3. The diagonal law passes 21.9 % less salt.
- **Visual.** New diagram `D5b-04`, *registered*, with its bars drawn to scale from the table *The
  salt flux between unequal reservoirs* of Spike 5b's `report.md` and from its `results/k3.csv`, at
  `08427d0`.
  - *Elements and labels.* (21 words of labels)
    - (a) A vertical axis of salt flux through an uncharged pore between unequal reservoirs, as a
      share of v1's, linear from 0 to 100 %. Labels: "salt flux, % of v1's"; "uncharged pore,
      unequal reservoirs".
    - (b) Three bars: one at 100 for v1, one at 78.1 for the diagonal law, one at 100 for the
      coupled law. Labels: "v1"; "diagonal law: 21.9 % lower"; "coupled law: v1's within 1 × 10⁻⁴".
  - *Layout.* Three bars side by side on one axis, with each label above its bar.
  - *What carries meaning.* The bars' heights carry meaning and are drawn to scale. Their widths and
    order are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. In an uncharged pore between unequal reservoirs, at the voltage where no current flows,
      the coupled law returns v1's salt flux within 1 × 10⁻⁴, where the diagonal law loses 21.9 %.
- **Text alternative.** Three bars show the salt flux through an uncharged pore between unequal
  reservoirs, as a share of v1's. The diagonal law's bar stands 21.9 % lower than v1's. The coupled
  law's bar is level with v1's, within 1 × 10⁻⁴.
- **What the viewer must grasp.** The coupled law gives back the salt flux that the diagonal law
  loses against v1, as it was built to do, and keeps the balance at zero voltage.
- **What would mislead.** The bars read as measurements of a salt: they compare models with v1,
  never with an experiment.
- **Notes.** (79) The match shows that the law is assembled rightly, not that its salt flux is the
  measured one: its friction comes from v1's fits. v1's current returns within 7 × 10⁻⁵. The solver
  takes 45 steps at 0.1 M and 42 at 1 M. The salt flux is taken where no current flows; Spike 5a's
  24 % is this loss at zero voltage. On the charged cylinder at 0.1 M and +50 mV the current is 6.4
  % above v1's.

### 5b-05 · result

- **Title.** The streamline term carries the solve past the abort
- **Words.** (39)
  1. As the wall charge rises on a coarse mesh, the plain solve aborts; the streamline term carries
     it to full charge and voltage.
  2. The ions' distance to the wall was supplied exactly; even so the currents are not accurate.
- **Visual.** Animation `A5b-1` of `figures.md`, *illustration*.
  - *Setting.* It opens on its first frame, at a wall charge of zero, and plays when the viewer
    starts it, through the wall charges to −0.12 C/m² and then the voltages +25 and +50 mV; a slider
    steps through the frames. Two charts stand side by side, headed "without stabilisation" and
    "with the streamline term", in place of the entry's `none` and `sl`. Each shows one line. The
    horizontal axis is the position along the pore's wall, from −6.5 to 6.5 nm, the membrane's two
    faces, and reads "position along the pore, nm". The vertical axis reads "Cl⁻ near the wall,
    mol/L", in place of "Cl⁻'s concentration near the wall"; it is linear from −0.05 to 0.55 and the
    same in both charts and in every frame. The zero line is drawn, and the strip below it is
    hatched and reads "below zero: impossible", so that a negative concentration is a line that dips
    into the strip. Under each chart a line of text gives the wall charge and the voltage that its
    run has reached: this is the entry's progress of the two runs. The run that aborts stops on the
    step to −0.08 C/m², on the frame labelled "Not a solution: the iterate at which the positivity
    gate failed", and keeps that frame while the other run goes on. The words *Illustration solved
    for the report* stand on every frame. Of the entry's *What must be said*, the second item of the
    words stands on the slide and the rest is in the notes.
  - *Left out.* The cell Péclet number.
- **Text alternative.** Two panels step through a rising wall charge on a coarse mesh. The run
  without stabilisation stops before the full charge, where the co-ion's concentration turns
  negative at the wall. The run with the streamline term reaches the full charge and the full
  voltage.
- **What the viewer must grasp.** With the streamline term the coupled law converges where the plain
  solve aborts, but the result on such a mesh is not accurate.
- **Notes.** (119) An illustration solved for the report, not the spike's own data. The plain run
  aborts on the step to −0.08 C/m²: an iterate, the solver's present guess, gives a negative Cl⁻,
  and a gate that keeps concentrations positive stops it. The wall slows the ions near it, so every
  solve needs their distance to it. It takes the exact one, by the author's ruling of 22 December
  2026, because the program refuses this mesh on its own distance field; a result's record does not
  show the substitution. The mesh is 1.0 nm at the wall, the pore is the 13 nm one, in 0.5 M NaCl.
  On this mesh adding the crosswind term changes the current by 23 %.

### 5b-06 · result

- **Title.** One rescue is registered; the streamline term alone looks sturdier
- **Words.** (39)
  1. Registered: every plain solve aborts; the coupled law converges with the streamline term alone
     or with both terms.
  2. Exploratory: on a coarser mesh v1 and the coupled law stall with both terms; with the
     streamline term alone all converge.
- **Visual.** Figure `S5b-2` of `figures.md`, static. Its first group is *registered*; its other two
  groups are *exploratory*.
  - *Setting.* As its entry gives it, with these labels in place of the built ones. The bars lie
    along the horizontal axis, which is linear and reads "solver steps along the whole path", in
    place of "Newton iterations in total". The groups' headings read "mesh 1.0 nm at the wall, −0.12
    C/m²" and so on, in place of "wall 1.0 nm, −0.12 C/m²", because the length is the mesh's and not
    the wall's, and the line under the first reads "registered: the test judges both terms
    together", in place of "registered: T2 judges slcw alone"; under the other two "exploratory"
    stays. The bars are named "v1", "diagonal law" and "coupled law", in place of "v1", "C⁺" and
    "S". The legend reads "streamline term alone" and "streamline and crosswind terms", in place of
    "sl, the streamline term alone" and "slcw, with the crosswind term"; "a path that stalled, its
    bar up to the last charge solved" stays, and so do the words at a stalled bar. The status line
    reads "the case in the frame is registered: the test judges both terms together, and the
    streamline term alone is reported beside it; the other two are exploratory, run after the
    independent check", in place of the built line that begins "the framed configuration is
    registered". The note under the drawing stays, with "voltage" for "bias".
  - *Left out.* Nothing.
- **What the viewer must grasp.** The registered rescue is one case, and the streamline term alone
  is the more robust way to it.
- **Notes.** (76) In the registered case, 1.0 nm at −0.12 C/m², the coupled law takes 121 solver
  steps with both terms, against v1's 86 and the diagonal law's 122, and 92 with the streamline term
  alone. With both terms the total hides the harder steps: over the last three solves the coupled
  and diagonal laws take 67, against v1's 41. The exploratory cases are −0.16 C/m², and 1.2 nm. A
  path stalls at 100 steps in one solve.

### 5b-07 · result

- **Title.** Without stabilisation a step costs two to four times v1's
- **Words.** (40)
  1. Without stabilisation the coupled law's solver step takes 2.1 to 3.7 times v1's; with both
     terms, 5.6 to 6.4.
  2. About two thirds of the extra is the diagonal law's, by the second timing.
  3. The streamline term alone was not timed.
- **Visual.** Figure `I5b-1` of `figures.md`, interactive. Its first run is *registered*; its second
  run, made after the independent check, is *exploratory*.
  - *Setting.* It opens on both runs, each marked as its entry says, for the charged cylinder,
    without stabilisation, with v1 as the reference of the ratio, where the built figure opens on
    "C⁺". The case control reads "charged cylinder, 6 nm long" and "longer pore, 13 nm", in place of
    the built figure's "K1" and "P". The mode control reads "no stabilisation" and "streamline and
    crosswind terms", in place of `none` and `slcw`. The run control reads "first run", "second run"
    and "both", unchanged, and the control "Ratio over" reads "the diagonal law" and "v1", in place
    of "C⁺" and "v1". The models are labelled "v1", "diagonal law" and "coupled law", in place of
    "v1", "C⁺" and "S", and the axis reads "seconds for one solver step", in place of "seconds of
    each step", and is linear. The status line reads "registered" for the first run, in place of
    "registered, mark T4", and stays for the second. In every view in which the first run shows,
    also while v1 is the reference, the first run's ratio of the coupled law's step over the
    diagonal law's stands under the ratios with the word "withdrawn" beside it: for the charged
    cylinder, 1.66 without stabilisation and 1.92 with both terms. The report withdraws these two
    alone, so the longer pore has no such line. The check's own ratios are printed under the others
    and named as the check's, only while v1 is the reference, where the built figure prints them
    always: 2.3 to 3.7 without stabilisation, and 6.4 with both terms. The check gives them for no
    one pore, so they stay when the case changes.
  - *Left out.* Nothing.
- **What the viewer must grasp.** Without stabilisation the coupled law's solver step costs two to
  four times v1's, and by the second timing most of the extra comes with the consistent model, not
  with the friction.
- **Notes.** (79) The coupled law's step takes about 1.2 to 1.4 times the diagonal law's, timed
  again alone on the machine; the first numbers, 1.66 and 1.92, are withdrawn. The cost's mark, 2.5
  times the diagonal law's step and 3 with both terms, holds. The machine's load was not recorded.
  Three spikes timed separate builds of the consistent model against v1: 3.2 to 6.3 times in Spike
  5a; here 1.70 and 1.96; 2.70 in Spike 5c. These ratios do not multiply.

### 5b-08 · conclusion

- **Title.** The coupled flux can be stabilised with v1's tools
- **Words.** (40)
  1. Fed the coupled law's own diffusivity and drift, v1's terms stabilise it ion by ion.
  2. The plan may add the friction, relying on the streamline term.
  3. Main limit: one registered rescue, which a user cannot run yet; a stand-in friction.
- **Ruling.** 23 December 2026, the author, on a step's cost of 2 to 4 times v1's without
  stabilisation and about 6 times with the crosswind term: "Acceptable, plan a cost item".
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** The plan may add the friction between ions, with the streamline
  term as its rescue and a work item to cut the cost.
- **Notes.** (77) On 22 December 2026 the author chose "Exact wall distance (Recommended)": the 13
  nm pore is solved with the exact distance to its wall, because the program refuses its own there
  on coarse meshes. "Cost item": the plan carries work to cut the cost of assembly. The independent
  check upheld the verdict and every mark. The result covers one radius for each pore, one salt and
  voltages up to 150 mV. The friction's size needs measured data.
  - *The verdict as registered.* "stabilised per species".

## Spike 5c — more species, a buffer and the cost of the model

### 5c-01 · problem

- **Title.** The plan adds more salts and a pH buffer
- **Words.** (37)
  1. nanopnp's next plan wants more salts, and a buffer: a weak acid and its base that hold the pH.
  2. Each further species is one more field to solve.
  3. The spike asks three questions, one in each part.
- **Visual.** New diagram `D5c-01`, *Schematic*.
  - *Elements and labels.* (33 words of labels)
    - (a) The pore, by the conventions, holding four kinds of marks: the salt's Na⁺ and Cl⁻; one
      further cation and one further anion, drawn like them but with a double outline; and small
      dots without a sign, half the ions' size, for the buffer's species and protons. Labels: "Na⁺";
      "Cl⁻"; "further ions"; "buffer and H⁺".
    - (b) Three question tags around the pore. Labels: "Part I: what does a further species cost?";
      "Part II: is a shortcut for the buffer sound?"; "Part III: what does Spike 5a's consistent
      model cost?".
  - *Layout.* The pore stands at the centre, with the three tags to its left, above it and to its
    right.
  - *What carries meaning.* Four kinds of marks in one pore carry meaning: more species are solved
    together. The number of each kind and their places are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The next plan adds further salts and buffers to the one salt that v1 solves.
    - F2. Part I asks what a solver step costs with a third and a fourth species, for step 1 of the
      plan's Phase A.
    - F3. Part II asks whether the buffer's reduction to total buffer and pH is formulated soundly,
      and whether the reaction is fast enough in a pore of this length.
    - F4. Part III asks what the consistent model costs to assemble once it builds its own terms.
- **Text alternative.** A pore that holds four kinds of species: the salt's two ions, a further pair
  of ions, and a buffer with its protons. Three tags ask the spike's three questions: what a further
  species costs, whether a shortcut for the buffer is sound, and what Spike 5a's consistent model
  costs.
- **What the viewer must grasp.** A richer electrolyte means more species to solve, and the spike
  asks what that costs and whether the buffer can be simplified.
- **What would mislead.** The marks for the further ions read as a particular salt. The dots read as
  concentrations.
- **Notes.** (79) The spike has three parts, each with a verdict of its own. Parts I and III are
  questions of cost, and Part II one of formulation. A buffer holds the pH by taking up and giving
  off protons. Spike 5a's consistent model is v1 with three changes, so that its laws fit one free
  energy. Parts I and II ran on Spike 5a's charged cylinder, and Part III there and on the protein
  pore ClyA, all with no stabilisation.

### 5c-02 · solution

- **Title.** Part I: add a species, time one solver step
- **Words.** (39)
  1. A solve proceeds in steps; the spike times one.
  2. It adds dilute tracers, or a second salt's further ions.
  3. v1's corrections, its fitted laws for what salt does to the solution, read the further ions and
     ignore the tracers.
- **Visual.** New diagram `D5c-02`, *Schematic*.
  - *Elements and labels.* (39 words of labels)
    - (a) Three small pores in a row: the first with the salt's two ions; the second with two small
      dots added; the third with one further cation and one further anion added, drawn as on 5c-01.
      Labels: "two ions"; "tracers: dilute, ignored by the corrections"; "further ions: read by the
      corrections".
    - (b) A stopwatch over the row. Label: "time of one solver step".
    - (c) Under the second pore and under the third, a short rule with two numbers, the first for
      one added species and the second for two. Labels: "limit with one: 1.4, with two: 1.8"; "limit
      with one: 1.8, with two: 2.6".
    - (d) A caption under the two rules. Label: "times the two-ion step, direct solver".
  - *Layout.* The three pores stand in a row, the stopwatch over them, and each limit under the pore
    that it belongs to.
  - *What carries meaning.* What is added from one pore to the next carries meaning, and so does
    each limit's place under its pore. Each pore shows the case with two added species. The dots'
    places are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. A tracer is a dilute species that no correction reads, and buffer species are of this
      kind.
    - F2. An ion of a mixture takes the main salt's fits and enters the corrections with it, and
      step 1's further salts are of this kind.
    - F3. The registered test bounds the step under the direct solver at 1.4 times the two-ion
      step's for one tracer and 1.8 for two, and at 1.8 and 2.6 times for one and two ions of a
      mixture.
- **Text alternative.** Three pores in a row: one with the salt's two ions, one with dilute tracers
  added, which the corrections do not read, and one with further ions added, which they do. A
  stopwatch times one solver step for each. Under each added kind stands its limit, as a multiple of
  the two-ion step with the direct solver: 1.4 and 1.8 for one and two tracers, 1.8 and 2.6 for one
  and two further ions.
- **What the viewer must grasp.** The spike adds species of two kinds to v1 and times one solver
  step against a limit set beforehand.
- **What would mislead.** The stopwatch read as the time of a whole solve: one step is timed. The
  limits read as measured values.
- **Notes.** (64) Each step corrects the last guess. v1's corrections are its fitted laws, which
  read one concentration at each point. Buffer species are tracers, and the plan's further salts are
  further ions. Each step solves a linear system, directly or by an iterative solver. The limits
  above are for the direct solver, and the iterative solver has limits on its iterations and on its
  fields.

### 5c-03 · result

- **Title.** One further species adds a quarter to half a step
- **Words.** (39)
  1. One tracer adds about a quarter of a step, one further ion about half.
  2. A cation and an anion together make it 2.2 to 2.3 times as long.
  3. All stay within limits; closest is one tracer, 1.26 against 1.4.
- **Visual.** Figure `S5c-1` of `figures.md`, static, *registered*, left panel alone.
  - *Setting.* The left panel as built, with these labels. The panel is headed "added species, on
    Spike 5a's cylinder", in place of the built "Further species, on K1". The four groups keep "one
    tracer", "two tracers", "one further ion" and "two further ions". The rows read "working mesh,
    direct solver", "finest mesh, direct solver", "working mesh, iterative solver" and "finest mesh,
    iterative solver", in place of "working, direct", "finest, direct", "working, split" and
    "finest, split". The horizontal axis keeps "step's time over the two-ion step's" and is linear.
    Each "bound" with its number reads "limit" with that number. The legend reads "median, direct
    solver", "median, iterative solver", "quartiles of the step's time" and "limit", in place of
    "median, split solver" and "registered bound" for the second and the fourth; the entry for the
    check's own median goes with the right panel. The status line reads "registered; the iterative
    solver's ratios have no limit", in place of "registered, marks X1, Y1 and Y2; the split solver's
    ratios have no bound". Two lines stand under the panel: "mesh: the grid of triangles on which
    the model is solved" and "the test judges the median; a quartile's line may cross a limit".
  - *Left out.* The right panel, which stands on 5c-10, and the two notes under the drawing, which
    belong to it.
- **Text alternative.** Bars of the time of one solver step over the two-ion step's, for one and two
  tracers and for one and two further ions, on two meshes and under two solvers. Every bar of the
  direct solver lies below its limit. The closest is one tracer on the finest mesh, at 1.26 against
  a limit of 1.4.
- **What the viewer must grasp.** One tracer adds about a quarter of a solver step and one further
  ion about half; a further cation and anion together more than double the step. All are within the
  limits set.
- **Notes.** (79) Direct solver, working and finest mesh: one tracer 1.24 and 1.26, two tracers 1.49
  and 1.56, one further ion 1.51 and 1.55, two further ions 2.33 and 2.24, so the second further ion
  adds 0.7 to 0.8 of a step. A tracer's cost is mostly in the linear solve. A further ion's is in
  building the equations, because each then reads every ion. The iterative solver's iterations do
  not grow with more species: 42 to 43 for every model.

### 5c-04 · conclusion

- **Title.** Part I: further species scale
- **Words.** (40)
  1. Adding species scales: every limit holds.
  2. Plan a quarter of a step for a dilute species, half for one further ion, 2.2 to 2.3 steps in
     all for a pair.
  3. Main limit: the input files cannot yet state such species.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** Further species scale, and the plan can count their cost by kind.
- **Notes.** (75) The author gave no ruling on this part. The limits on time are the direct
  solver's. The iterative solver has limits on its iterations and its fields, which hold, and the
  independent check did not test them. One decision stays open: which concentration v1's corrections
  should read when there is more than one salt. A dilute species needs a scale of its own, because
  v1's convergence test does not see one far below the salt.
  - *The verdict as registered.* "Scales".

### 5c-05 · solution

- **Title.** Part II: two equations stand in for the buffer
- **Words.** (37)
  1. In full, the buffer is four reacting species.
  2. The shortcut assumes equilibrium and solves two equations: total buffer and pH.
  3. It is the limit of a reaction that is fast against the species' passage through the pore.
- **Visual.** New diagram `D5c-05`, *Schematic*.
  - *Elements and labels.* (40 words of labels)
    - (a) At the left, two reactions one above the other, each species a dot with its name: HB
      joined to H⁺ and B, and under it water joined to H⁺ and OH⁻. The sign between the two sides is
      a pair of opposed half-headed strokes, as chemists write it. HB, B, H⁺ and OH⁻ are ringed as
      the four; water is not. H⁺ stands in both reactions and is one species: its two dots lie one
      above the other inside one ring, so that four rings are drawn. Labels: "HB ⇌ H⁺ + B"; "H₂O ⇌
      H⁺ + OH⁻"; "four species that react".
    - (b) At the right, two boxes. Labels: "total buffer"; "pH".
    - (c) A caption over the two boxes. Label: "the shortcut: two equations".
    - (d) A broad pale chevron from the left group to the right. Label: "if reactions are fast".
    - (e) Under both, a strip of six small boxes with a heading. Labels: "six tests"; "at rest";
      "under voltage"; "down to no buffer"; "wall charge set by pH"; "cost"; "against fast
      reactions".
  - *Layout.* The two reactions stand at the left, the two boxes at the right, and the chevron
    between them. The strip of tests runs across the foot of the slide.
  - *What carries meaning.* Four against two carries meaning, and so does the chevron's label: the
    two equations are a limit of the four species. The half-headed strokes are reactions that run
    both ways, and the chevron is a limit and not a motion; neither is an arrow of the conventions.
    The dots' places are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Part II solved four reacting species, HB, B, H⁺ and OH⁻, whose two reactions, the buffer's
      and water's, carry one factor: 0 is no reaction, 1 the published rate, and a large factor
      approaches the reduction.
    - F2. The reduction is the buffer's two equations, for the total buffer and the pH, and the
      limit of its kinetic model.
    - F3. By the electrolyte note's correction, the reduction is the limit of a reaction that is
      fast against transit.
    - F4. The part has six registered tests: equilibrium at rest, a path in voltage, a path in the
      total buffer, the regulated wall, the cost, and agreement of the reacting species with the
      reduction.
- **Text alternative.** Four reacting species, HB, B, H⁺ and OH⁻, stand at the left, joined by two
  reactions that run both ways and share H⁺: the buffer's and water's. At the right stand the
  shortcut's two equations, for the total buffer and the pH. A chevron says that the two equations
  are what the four species become when the reaction is fast. A strip names the six tests: at rest,
  under voltage, down to no buffer, with a wall charge set by the pH, for cost, and against fast
  reactions.
- **What the viewer must grasp.** The buffer can be solved as two equations in place of four
  species, which is exact in the limit of a reaction that is fast against the species' passage, and
  six tests judge the two equations.
- **What would mislead.** The chevron read as a claim that real buffers are fast enough: that is
  what the part tests. The ringed species read as a reaction in a circle: there are two reactions,
  which share H⁺.
- **Notes.** (80) The tests ask for equilibrium at rest, a path in voltage, a path in the amount of
  buffer (10, 1, 0.1 and 0 mM), a wall whose charge follows the pH, a bounded cost, and agreement
  with the reacting species at 10⁵ times the published rate or more. HB is the buffer's acid and B
  its base. Buffers: Tris-like at pH 7.5, acetate-like at pH 4. The part is not sound where the path
  in the amount of buffer fails.

### 5c-06 · result

- **Title.** Every test passes but the step to no buffer
- **Words.** (38)
  1. Five of six tests pass.
  2. A gate stops a solve whose buffer falls below zero by more than rounding.
  3. The step from 0.1 mM to none trips it.
  4. Exploratory: where the gate only takes note, the step converges.
- **Visual.** New diagram `D5c-06`, *Schematic*; its numbers are the report's, and the axis is not
  to scale.
  - *Elements and labels.* (31 words of labels)
    - (a) A vertical axis of the total buffer, not to scale, with a zero line across the slide.
      Labels: "total buffer"; "zero".
    - (b) Three level strokes that come down from left to right like stairs, each with a tick.
      Labels: "10 mM"; "1 mM"; "0.1 mM"; "each converges".
    - (c) A dashed line just under the zero line, across the slide. Label: "gate: −10⁻¹² of the
      salt's concentration".
    - (d) From the third stroke, a row of small open dots, the solver's guesses, that comes down
      towards the zero line, crosses it and the dashed line, and ends there in a cross. Labels:
      "next: no buffer"; "one guess: −2.5 × 10⁻⁹ of the salt's concentration"; "the solve stops".
  - *Layout.* The axis stands at the left edge and the zero line runs across the slide in its lower
    third. The stairs fill the left two thirds, and the row of guesses the right third.
  - *What carries meaning.* Height is the amount of buffer. Three amounts that converge and one row
    of guesses that is cut carry meaning, and so does the last guess's place under the gate. The row
    of dots is the solver's course and is no arrow of the conventions. The heights and the depth of
    the dip are not to scale.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Totals of 10, 1 and 0.1 mM converge.
    - F2. On the step from 0.1 mM to a reservoir with no buffer, one iterate takes the total to −2.5
      × 10⁻⁹ of the salt, and the solve aborts on the gate.
    - F3. The gate stops a solve where the total falls below −10⁻¹² of the salt's concentration.
- **Text alternative.** A vertical axis of the total buffer. Three steps come down, at 10, 1 and 0.1
  mM, and each is marked as converged. On the way from 0.1 mM to none, one guess of the solver dips
  under zero, to −2.5 × 10⁻⁹ of the salt's concentration. That is below a gate at −10⁻¹², and the
  solve stops there.
- **What the viewer must grasp.** The buffer's equations pass every test of their physics; what
  fails is how a solve gets to exactly no buffer.
- **What would mislead.** The dip read as a wrong answer: it is one intermediate guess of the
  solver, on the way to a correct state. The axis read as to scale.
- **Notes.** (75) By the independent check, the failure lies in where the gate sits and in the path
  to a total of exactly zero, not in the two equations. A negative total is harmless to them, and a
  charged tracer in v1 overshoots the same way, to −1.58 × 10⁻⁹. The checker tested +50 mV alone.
  v1's own gate is strict, so v1 cannot state a concentration of zero at all. The exploratory run
  came after the test.

### 5c-07 · result

- **Title.** In the case run, the buffer does not reach equilibrium
- **Words.** (39)
  1. Case: acetate-like buffer, pH 4, membrane 6 nm thick.
  2. The four reacting species stay beside the curve with no reaction; the shortcut's pH differs
     from theirs by up to 0.152 at ±100 mV.
  3. One buffer, one pH, one pore.
- **Visual.** Animation `A5c-1` of `figures.md`, *illustration*.
  - *Setting.* It opens on its first frame, at −100 mV, and plays when the viewer starts it, through
    the nine voltages to +100 mV; a slider steps through the frames. The three curves read
    "shortcut: two equations (the model judged)", "four reacting species, published rate" and "no
    reaction", in place of the built "the reduction", "reacting species, published rate" and "no
    reaction". The upper axis reads "pH along the pore's axis", in place of "pH on the axis", the
    lower "pH less the shortcut's", in place of "pH less the reduction's", and the horizontal
    "position along the axis, nm", in place of "z along the axis, nm"; all are linear. The control
    and the frame's heading read "Voltage", in place of "Bias". The membrane keeps its two dashed
    faces and its label. Each frame keeps the status that the entry orders: "the spike's point" or
    "a new point", with its count of "solver steps", in place of "iterations". The words
    *Illustration solved for the report* stand on it. Of the entry's *What must be said*, the third
    item of the words stands on the slide and the rest is in the notes.
  - *Left out.* Nothing.
- **What the viewer must grasp.** For this buffer and pore the reaction is too slow for the
  shortcut: the pH follows the curve with no reaction.
- **Notes.** (116) An illustration solved for the report, not the spike's own data. The salt is NaCl
  at 0.15 M with 10 mM of buffer. The spike ran the shortcut at six of the nine voltages, the
  reacting species at four and no reaction at two; the other frames are new. Every path starts at
  rest, because a cold start under voltage can fail. At the published rate and ±100 mV two fluxes
  that no reaction changes, of total buffer and of total acid, lie +19.0 % and −15.9 % from the
  shortcut's, and within 1.4 % of no reaction. Made a million times faster, the reactions agree with
  the shortcut to 3 × 10⁻⁵ in such a flux.

### 5c-08 · conclusion

- **Title.** Part II: not sound as registered, on one test
- **Words.** (40)
  1. Not sound as registered: the shortcut fails one test, the path to no buffer.
  2. Its physics passes; the plan may use it, with a rule for the gate near zero.
  3. Main limit: the case run's buffer does not reach equilibrium.
- **Ruling.** 23 December 2026, nanopnp's author, asked how Part II should count for the planning of
  nanopnp's next plan: "Sound for planning".
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** The shortcut failed one registered test by the way a solve reaches
  no buffer; the author still counts it as sound for planning, and whether it applies depends on the
  buffer and the pore.
- **Notes.** (77) The ruling leaves the registered verdict unchanged; Q3 in its words is the path in
  the amount of buffer. The choice between shortcut and reacting species has to be made by buffer
  and pore. The check estimates the scales of the case run: the species pass through the pore in
  about 1 ns for H⁺ and 8 ns for the buffer's, the reactions take 15 to 1,280 ns, and the reaction
  length is 7 to 9 nm.
  - *The verdict as registered.* "Not sound, by the brief's rule"; after the check, "not sound, as
    registered, on Q3 alone".

### 5c-09 · solution

- **Title.** Part III: time the consistent model's solver step
- **Words.** (40)
  1. The consistent model is Spike 5a's, built here to compute each term once.
  2. Its step has two limits: one against v1, one against v1 with dielectric forces.
  3. Those pull water where the permittivity changes, and ions where the field does.
- **Visual.** New diagram `D5c-09`, *Schematic*.
  - *Elements and labels.* (33 words of labels)
    - (a) Three blocks in a row, each with a small stopwatch. Labels: "v1"; "v1 with dielectric
      forces switched on"; "consistent model, each term built once".
    - (b) A bracket from the third block to the first. Label: "limit: 3 times v1's step".
    - (c) A bracket from the third block to the second. Label: "limit: 1.25 times this step".
    - (d) A caption under the row. Label: "timed on the cylinder and on the protein pore ClyA".
  - *Layout.* The three blocks stand in a row, with the two brackets over them and the caption
    beneath.
  - *What carries meaning.* Which block each bracket reaches carries meaning: the consistent model's
    step is held against two references, each with its own limit. The blocks' sizes are only drawn.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. Part III timed the consistent model, built to assemble each term once, against v1 and
      against v1 with its own dielectric pair, on the cylinder and on ClyA's mesh.
    - F2. The registered tests bound its step at 1.25 times that of v1 with its own dielectric pair,
      and at 3 times v1's.
    - F3. Each ratio is of the time of one solver step.
- **Text alternative.** Three blocks in a row: v1, v1 with its own dielectric forces switched on,
  and the consistent model with each term built once. Each has a stopwatch for one solver step. The
  consistent model's step may take at most 3 times v1's and at most 1.25 times that of v1 with its
  dielectric forces. The timing ran on the cylinder and on the protein pore ClyA.
- **What the viewer must grasp.** The spike times one solver step of the consistent model against v1
  and against v1 with its dielectric forces, each with a limit set beforehand.
- **What would mislead.** The brackets read as measured values: they are the limits. The stopwatch
  read as the time of a whole solve.
- **Notes.** (75) The question is what the consistent model costs to assemble once it builds its own
  terms: to assemble is to build the equations of a solver step. v1 has dielectric forces that are
  off by default; the consistent model always counts the permittivity's drop, so it is also held
  against v1 with them on. The answer feeds the step of nanopnp's next plan that builds this model.
  The cylinder is Spike 5a's, on two meshes.

### 5c-10 · result

- **Title.** The consistent model's step: 2.70 times v1's on the cylinder
- **Words.** (39)
  1. The limit, 3, judges the median; the independent check's was 2.83, and 3.04 by fastest times.
  2. On the protein pore ClyA the step costs 2.24 times v1's.
  3. Against v1 with its dielectric forces switched on, it costs the same.
- **Visual.** Figure `S5c-1` of `figures.md`, static, *registered*, right panel alone.
  - *Setting.* The right panel as built, with these labels. The panel is headed "the consistent
    model's step", in place of the built "The consistent model, C⁺". The two groups read "over v1"
    and "over v1 with its own dielectric forces switched on", in place of "C⁺ over v1" and "C⁺ over
    B". The rows read "cylinder, working mesh", "cylinder, finest mesh" and "ClyA, a protein pore",
    in place of "K1, working mesh", "K1, finest mesh" and "ClyA". The horizontal axis keeps "step's
    time over the reference's" and is linear. The two bounds read "limit 3" and "limit 1.25", in
    place of "bound 3" and "bound 1.25". The legend reads "median", "quartiles of the step's time",
    "limit" and "the independent check's own median", in place of "median, direct solver" and
    "registered bound" for the first and the third; the entry for the split solver goes with the
    left panel. The check's diamond stays at 2.83, on the line of its own that the built figure
    names "the check's median", under the row of the cylinder's working mesh, and the second
    diamond, at 1.015 in the other group, stays as built. The status line reads "registered". A line
    under the panel reads "the test judges the median; a quartile's line may cross a limit". Of the
    two notes under the drawing, the first goes, and the second reads "The consistent model's step
    over v1's on the cylinder's working mesh is 2.70 here and 2.83 by the independent check, against
    the limit of 3: the margin is thin", in place of the built note that begins "C⁺ over v1 on K1's
    working mesh".
  - *Left out.* The left panel, which stands on 5c-03, and the built note "B is v1 with its own
    dielectric pair".
- **Text alternative.** Bars of the consistent model's step time over v1's, and over that of v1 with
  its own dielectric forces, on the cylinder's two meshes and on ClyA's mesh. Over v1 the bars stand
  at 2.70, 2.70 and 2.24, below a limit of 3. The check's own value, 2.83, is marked beside them.
- **What the viewer must grasp.** The consistent model costs somewhat under three of v1's solver
  steps, by a thin margin.
- **Notes.** (79) Each value is a ratio of median step times. The cost comes with the salt's
  lowering of the permittivity, whose term reads the potential's second derivatives. v1 with its own
  dielectric forces switched on costs the same: the consistent model takes 1.01, 0.99 and 1.02 times
  its step (limit 1.25). On ClyA the ratio to v1 falls because the linear solve is a larger share of
  the step. Void timing sets were retaken, and no retake turned a verdict.

### 5c-11 · conclusion

- **Title.** Part III: the cost of assembly is bounded
- **Words.** (37)
  1. Building the consistent model's equations, its assembly, has a bounded cost: both limits on its
     step hold.
  2. The plan counts it at about three times v1's.
  3. Main limit: the margin is thin, 2.70 and 2.83 against 3.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** One whole step of the consistent model, the building of its
  equations and the linear solve, takes about three of v1's, just inside the limit.
- **Notes.** (78) Nanopnp's author gave no ruling on this part. This factor and the coupled law's
  two to four times are both against v1's step and do not multiply: the coupled law takes about 1.2
  to 1.4 times the consistent model's step. For the plan's step that builds this model, the spike's
  session withdrew a limit of 3 times v1's step that it had suggested, and kept 1.25 times the step
  of v1 with its own dielectric forces switched on.
  - *The verdict as registered.* "Bounded".

## The closing

### C-01 · closing

- **Title.** The verdicts, spike by spike: 1 to 3
- **Words.** (19)
  1. Each verdict is told as on its conclusion slide, with any ruling of the author that bears on
     it.
- **List.** (its entries are not counted)
  1. Spike 1, gradients for design. The gradient is feasible, and Level 2, the gradient-based design
     tool, may be planned.
  2. Spike 2, a fast 1D model. It failed as registered, on the whole set of 450 pores and for radii
     from 1 nm. The author gave no ruling.
  3. Spike 2b, the repaired 1D model, on a new set of 360 pores. At the reference error the brief
     assumed, W1 passes on all pores and at radii of 1 nm and above; W2 passes on all pores and
     fails the filter test at radii of 1 nm and above; Spike 2's model fails on both. The passes
     also held in the block beyond Spike 2's ranges, where Spike 2's model holds too. Exploratory,
     with the errors as measured, on both ranges: W1 fails ranking and W2 fails filtering. Rulings,
     23 December 2026, the author: the filter test keeps its threshold at the median, "Keep Spike
     2's mark"; the plan takes W2 with a lowered one, "W2, tolerant threshold".
  4. Spike 3, forces on analytes. The force can be had from the empty pore up to a ratio of 0.2, the
     analyte's radius over the pore's, undecided at 0.3; the current at no ratio. The author gave no
     ruling.
- **Visual.** New diagram `DC-01`, *Schematic*: the map of 0-03 again.
  - *Elements and labels.* (39 words of labels)
    - (a) The three boxes of D0-03 with their eight cards and labels as there; the cards of Spikes
      1, 2, 2b and 3 in full and the other four faint. Labels: "electrolyte physics, analyte
      motion"; "pore design"; "molecular dynamics"; "3 analyte forces"; "5a ions in balance at
      rest"; "5b friction between ions"; "5c more species, buffer"; "1 shape, charge sensitivity";
      "2 fast 1D model"; "2b repaired model"; "4 simulated salt".
    - (b) Beside the boxes, the list's four entries, set in one size and weight for all four. Each
      opens with the word "Spike" and its number, the number set in the card's own style. No label.
  - *Layout.* The three boxes stand in the left third, one under another, with their cards as on
    0-03. The four entries stand at the right, one under another, in number order. No lines join a
    card and its entry.
  - *What carries meaning.* The number that an entry shares with its card carries meaning. Faint
    cards are those that C-02 takes up. No colour, mark or size ranks a verdict: a failure is set as
    a pass is.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The verdict of each of Spikes 1, 2, 2b and 3, as its conclusion slide tells it, and each
      ruling of the author that bears on it.
- **Text alternative.** The map of the opening again, with the cards of Spikes 1, 2, 2b and 3 in
  full. Beside it stands each one's verdict in a plain sentence: the gradient is feasible; the 1D
  model failed; of its two repairs W1 passes on both ranges and W2 on one, at the reference error
  the brief assumed, and in an exploratory reading with the errors as measured neither passes; and
  the force can be had from the empty pore up to a ratio of 0.2, the current at none. The author's
  rulings stand beside the verdict of Spike 2b.
- **What the viewer must grasp.** Gradients are feasible. The 1D model failed; both its repairs pass
  as registered, W2 on one range only, and neither at the measured error. The force holds up to a
  limit, and the current does not.
- **What would mislead.** A colour, a mark or a size that ranks a verdict. A ruling read in place of
  a verdict. A failure set smaller than a pass.
- **Notes.** (49) W1 is one chain for the total current; W2 keeps a chain for each ion, with
  repaired mouths. For Spike 3, "at no ratio" is the lower end of a range from none to 0.1. The
  ruling that set Spike 1 up stands in the notes of its conclusion.
  - *The verdict as registered.* Spike 1: "feasible. Level 2 may be planned".
  - *The verdict as registered.* Spike 2: "fail" on both ranges, "the whole set and the radii of 1
    nm and above".
  - *The verdict as registered.* Spike 2b: W1, "pass", "and outside the ranges", on both ranges. W2,
    "pass", "and outside the ranges", on the whole set, and "fail", "on M4's fourth objective", on
    radii of 1 nm and above. V3, the control, "fail" on both ranges. "The passes hold at the
    registered nominal reference error; at the measured error W1 misses M1's floor and W2 misses
    M4."
  - *The verdict as registered.* Spike 3: "Force: up to a ratio of 0.2, undecided at 0.3. Current:
    at no ratio".

### C-02 · closing

- **Title.** The verdicts, spike by spike: 4 to 5c
- **Words.** (16)
  1. Spike 4 has four statements, and Spike 5c a verdict for each of its three parts.
- **List.** (its entries are not counted)
  1. Spike 4, simulated salt. Colab's rented GPUs run unattended if each poll of the machine runs
     code. The cost of the salt's bulk properties, and of the friction between its ions, is cheap at
     1 mol/kg and rentable at 0.1 mol/kg; the viscosity has no class. Neither force field is
     calibrated. Whole wall charges distort the layer of scaled ions. The author gave no ruling on
     the result.
  2. Spike 5a, ions in balance at rest. The prototype, v1 with three changes, is sound: one free
     energy, and balance at zero voltage. The author gave no ruling.
  3. Spike 5b, friction between ions. Fed the coupled law's own diffusivity and drift, v1's terms
     stabilise it ion by ion. Ruling, 23 December 2026, the author, on a step's cost of 2 to 4 times
     v1's without stabilisation and about 6 times with the crosswind term: "Acceptable, plan a cost
     item".
  4. Spike 5c, more species and a buffer. Part I: adding species scales; every limit holds. Part II:
     not sound as registered; the buffer's shortcut fails one test, the path to no buffer. Ruling,
     23 December 2026, the author, asked how Part II should count for the planning of nanopnp's next
     plan: "Sound for planning". Part III: the cost of building the consistent model's equations is
     bounded; both limits on its step hold.
- **Visual.** New diagram `DC-02`, *Schematic*: the map of 0-03 again.
  - *Elements and labels.* (39 words of labels)
    - (a) The three boxes of D0-03 with their eight cards, as on C-01; the cards of Spikes 4, 5a, 5b
      and 5c in full and the other four faint. Labels: "electrolyte physics, analyte motion"; "pore
      design"; "molecular dynamics"; "3 analyte forces"; "5a ions in balance at rest"; "5b friction
      between ions"; "5c more species, buffer"; "1 shape, charge sensitivity"; "2 fast 1D model";
      "2b repaired model"; "4 simulated salt".
    - (b) Beside the boxes, the list's four entries, set in one size and weight for all four. Each
      opens with the word "Spike" and its number, the number set in the card's own style. No label.
  - *Layout.* As DC-01, with the entries of Spikes 4, 5a, 5b and 5c at the right.
  - *What carries meaning.* The number that an entry shares with its card carries meaning. No
    colour, mark or size ranks a verdict.
  - *What moves or responds.* Nothing.
  - *Depicted facts.*
    - F1. The verdict of each of Spikes 4, 5a, 5b and 5c, for Spike 5c of each part, as its
      conclusion slide tells it, and each ruling of the author that bears on it.
- **Text alternative.** The map of the opening again, with the cards of Spikes 4, 5a, 5b and 5c in
  full. In Spike 4, Colab's rented GPUs run unattended if each poll of the machine runs code, a
  salt's cost is cheap at 1 mol/kg and rentable at 0.1 mol/kg, neither force field is calibrated,
  and whole wall charges distort the ion layer. Spike 5a's prototype is sound. Spike 5b's coupled
  law can be stabilised with v1's own terms, and the author accepted its cost, with a work item to
  cut it. Of Spike 5c's three parts, adding species scales, the buffer's shortcut is not sound as
  registered, on one test, which the author ruled "Sound for planning", and the cost of building the
  consistent model's equations is bounded.
- **What the viewer must grasp.** Simulated salt can be rented, but neither force field is
  calibrated. The consistent model is sound, its coupled law can be stabilised, more species scale,
  and the buffer's shortcut failed one test, which the author ruled sound for planning.
- **What would mislead.** A colour, a mark or a size that ranks a verdict. The ruling on Part II
  read in place of its verdict. Spike 4's four statements read as one pass or one failure.
- **Notes.** (71) The ruling on Part II of Spike 5c leaves its registered verdict unchanged. Q3, in
  that verdict, is the brief's name for the path in the amount of buffer. The coupled law adds the
  friction between the ions to the consistent model. The "cost item" is a work item to cut the cost
  of assembly. The rulings that set Spikes 4 and 5b up stand in the notes of their conclusions.
  - *The verdict as registered.* Spike 4: "Colab is usable unattended (G0 passes), held by a kernel
    call at each poll". Each of the other three is also *held by a kernel call at each poll*. "A
    state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1
    mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed".
    "Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with unscaled ions:
    *not calibrated*". The wall: "*distorts*".
  - *The verdict as registered.* Spike 5a: "sound".
  - *The verdict as registered.* Spike 5b: "stabilised per species".
  - *The verdict as registered.* Spike 5c: Part I, "Scales". Part II, "Not sound, by the brief's
    rule"; after the check, "not sound, as registered, on Q3 alone". Part III, "Bounded".

### C-03 · closing

- **Title.** Eleven decisions are still open
- **Words.** (30)
  1. nanopnp's next plan decides 1 to 5.
  2. The plan for gradient-based design decides 6.
  3. No one is named yet for 7 to 10.
  4. The plan for simulated pores decides 11.
- **List.** (its entries are not counted)
  1. How should the solver's gate treat a species at or near zero? Spike 5c.
  2. What keeps the consistent model at rest at a sharp rim? Spike 5a.
  3. For which buffer and pore will the buffer's shortcut do? Spike 5c.
  4. Which concentration do v1's corrections read when salts are mixed? Spike 5c.
  5. Up to what voltage, charge and pore does the empty-pore force hold? Spike 3.
  6. How do the membrane, the mesh and the rim follow a moved wall? Spike 1.
  7. Does a measured water flow join the plan's comparison with experiment? Spike 5a.
  8. What limit does the plan set on the consistent model's cost? Spike 5c.
  9. Should v1's distance to the wall also hold on coarser meshes? Spike 5b.
  10. Where do a viscosity and the friction's size come from? Spike 4.
  11. Which charges should a simulated wall carry beside scaled ions? Spike 4.
- **Visual.** The list alone, as text, with no figure.
  - *Setting.* The eleven entries keep one count from 1 to 11 and one size, and stand in four groups
    with a space between them: 1 to 5, 6, 7 to 10, and 11. Each sentence of the words is the heading
    of its group, in the order given. No group and no entry is marked as more important than
    another.
- **What the viewer must grasp.** Eleven decisions remain: five for nanopnp's next plan, one each
  for the plans of gradient-based design and of simulated pores, and four that no plan has yet.
- **Notes.** (249) 1: The step to no buffer aborts on a trial −2.5 × 10⁻⁹ of the salt; without the
  gate an exploratory run converged. 2: On a finer mesh the flow at rest reaches 2.63 times v1's at
  0.1 M. A blended permittivity removes that; a rounded or finely meshed rim is untested. 3: In the
  case run total buffer's and total acid's fluxes lie 19 and 16 % from the shortcut's. 4: For one
  salt the corrections read the mean of its two ions' concentrations. Cost does not decide the rule
  for more. 5: At a ratio of 0.2 with −8 e the force's error passes 1 kT near +70 mV, by
  extrapolation. 6: A wall's shift spreads into the membrane, the mesh changes between steps, and a
  sculpted rim needs smoothing or rounding. 7: The consistent model lowers the flow by 4 to 12 %, on
  one charged cylinder. The conductance and the cation's share move by less than 1 % and about 0.01.
  8: The spike's limit was 3 times v1's step; its session kept, for the plan, 1.25 times that of v1
  with dielectric forces. 9: On Spike 5b's coarse meshes v1's wall distance is wrong, and the
  program refuses to solve. 10: Simulated water's viscosity is 19 % low against the model's
  published value, unexplained; neither force field fixes the friction's size. 11: Whole and scaled
  wall charges differ by a third close to the wall; which is nearer to a real wall is not known.

### C-04 · closing

- **Title.** What no spike tested
- **Words.** (19)
  1. The verdicts hold for what was run. Two kinds of thing were not, and some spikes rest on
     others.
- **List.** (its entries are not counted)
  1. Asked for and not run. Spike 4's pilot leaves out KCl, 2 M, a second scaled-charge model in
     bulk, a salt solution's viscosity and a protein wall. The coupled law ran neither with the
     permittivity blended across the wall nor with the concentrations' logarithms as its variables.
     No 3D mesh was solved.
  2. Never run together. Further species, the buffer and the gradients ran on v1 alone, without
     stabilisation. The references of Spikes 2, 2b and 3 ran on v1 alone, not on the consistent
     model or the coupled law. The coupled law's solver step was not timed with the streamline term
     alone.
  3. What rests on what. Spike 5b, and Part III of Spike 5c, build on Spike 5a's model, and Spike 2b
     on Spike 2's. Spike 4 tested the friction that Spike 5b took from v1's fits: one force field
     supports its sign at 1 mol/kg, and neither fixes its size.
- **Visual.** None: a slide of text alone.
- **What the viewer must grasp.** Further species, the buffer and the gradients never ran on the
  consistent model or its coupled law; that, and what was asked for and not run, remain untested.
- **Notes.** (39) The second scaled-charge model is Madrid-2019; by the author's ruling the pilot's
  is Madrid-Transport. A blended permittivity changes gradually from the membrane to the water. The
  approved report is the full and traced record of everything on these slides.
