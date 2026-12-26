# The slides of the report-out

**Status:** words and visuals of the deck that tells [the report](../paper/report.md) to a viewer,
written under [brief-slides.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/brief-slides.md). The report is the only source. Planning only:
`SPECIFICATION.md` always governs.

## How an entry is laid out

A script builds the page from this file, so every entry has the same form.

- **A part** opens with a heading of the second level. Its words, without the number of slides, are
  the name of the part on the page.
- **A slide** opens with a heading of the third level: its identifier, a middle dot and its kind
  (opening, problem, idea, result, conclusion or closing).
- **A field** is an item of the list below that heading. It opens with its name in bold, and its
  further paragraphs are indented by two spaces. The fields come in this order, and one that a slide
  does not need is left out:

| Field | What it holds |
|---|---|
| **Title.** | The title on the slide |
| **Text.** | The text on the slide. On a conclusion slide three fields take its place: **We found.**, **May be planned.** and **Main reservation.** On a closing slide it may be followed by **Table.** |
| **Equation.** | The number in the report, the formula between `$$` and, in a nested list, each term with its label. A term stands between `$` signs, and an arrow separates it from its label |
| **Visual.** | A nested list: *Figure* (the identifier that it starts from), *Shows*, *Left out*, *Opens on*, *Controls*, *Labels* and *Corner*. Only words in quotation marks under *Labels* and *Controls* are drawn, together with the names of ions and models, the units and the numbers of the axes |
| **Text alternative.** | What the visual shows, for a viewer who cannot see it |
| **Notes.** | What the presenter says. The last line, in italics, names the section of the report |
| **As registered.** | On a conclusion slide, the verdict and the rulings word for word. For Spike 3 the field is called **In the words of the overview.** It follows the notes in their panel, under its own heading |
| **From.** | Where the report holds each statement and number. It is not shown |

*Corner* gives the small line in the corner of the visual. Where it is missing, there is no line.

## The opening

### 0-01 · opening

- **Title.** nanopnp computes what passes through a nanopore
- **Text.** Given a pore, a salt and a voltage, the program computes the electric current, the share
  of it that each ion carries and the flow of water. Its model, ePNP-NS, solves the electric field,
  the motion of the ions and the motion of the water together, because each of them acts on the
  others.
- **Visual.**
  - *Figure.* D0-01, in the report's style.
  - *Shows.* A cut through a membrane with a straight, upright pore between two reservoirs. Negative
    charges sit on the wall of the pore, with more Na⁺ than Cl⁻ beside it. A voltage source joins
    the reservoirs, its positive side at the bottom. One Na⁺ moves up and one Cl⁻ down. A thick
    arrow upwards is the current and a hollow one the water. At the right a panel lists the three
    results.
  - *Left out.* The line of the axis and its label.
  - *Labels.* "membrane", "pore", "charged wall", "reservoir" (twice), "voltage", "electric
    current", "water flow". The panel: "What the program returns", "current", "transport number: the
    share that Na⁺ carries", "electro-osmotic flow: the water that the field sets in motion".
  - *Corner.* "Schematic"
- **Text alternative.** An upright pore through a membrane joins two reservoirs of salt solution. A
  voltage drives Na⁺ up and Cl⁻ down, and both carry the current upwards. Water flows the same way,
  along the negatively charged wall. A panel lists what the program returns: the current, the
  transport number and the electro-osmotic flow.
- **Notes.** This is what nanopnp does today. An ion in a pore diffuses, it is pulled by the field,
  it is pushed away from places that are already crowded, and the water carries it along. Its charge
  shapes the field, and the force of the field on the ions sets the water in motion. So everything
  has to be solved together. The model is called ePNP-NS, after Poisson, Nernst and Planck for the
  field and the ions, and Navier and Stokes for the water. You will hear three words again and
  again. The current is what an experiment records. The transport number is the share of it that Na⁺
  carries. And the electro-osmotic flow is the water that comes along.

  *Report: Common ground, The equations of ePNP-NS; Current, transport number and flow.*
- **From.** *The equations of ePNP-NS*, first paragraph and below Eq. (G.4). *Current, transport
  number and flow*, first paragraph.

### 0-02 · opening

- **Title.** At low salt, sodium fills a negatively charged pore
- **Text.** The wall attracts a cloud of Na⁺. At 0.1 M the clouds of opposite walls meet in the
  middle of this pore, which is 4 nm wide, and Na⁺ carries 87% of the current. At 1 M the cloud
  covers only a thin layer at the wall, and the share falls to 51%.
- **Visual.**
  - *Figure.* G3, with the dimensions of G1.
  - *Shows.* Four maps of the pore side by side for one concentration, large: the potential, Na⁺ and
    Cl⁻ over their bulk values and the axial velocity. The first map carries the radius of the pore
    and the thickness of the membrane. A line under the maps gives the current's share.
  - *Left out.* The contour lines, and the second row, which the control brings up.
  - *Opens on.* 0.1 M.
  - *Controls.* "Salt": "0.1 M", "1 M". The colour scales stay the same.
  - *Labels.* "Electric potential, mV", "Na⁺ over its bulk value", "Cl⁻ over its bulk value", "Water
    velocity along the pore, m/s", "membrane", "radius 2 nm", "6 nm", "reach of the ion cloud: 0.96
    nm" (0.30 nm at 1 M), "0 mV" at the top, "+50 mV" at the bottom, "Na⁺ carries 87% of the
    current" (51% at 1 M).
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** Four coloured maps of a pore under +50 mV. At 0.1 M, Na⁺ is enriched across
  the whole pore and most of all at its wall, Cl⁻ is depleted, and the water flows fastest on the
  axis. At 1 M the enrichment is a thin layer at the wall, and Cl⁻ fills the rest of the pore.
- **Notes.** Here is a solution of the model. The pore has a radius of 2 nanometres, the membrane is
  6 nanometres thick, and the wall carries a negative charge. Four of the spikes use this pore, so
  we call it the base pore. At 0.1 molar the charge of the wall needs far more sodium than the salt
  outside offers, and the pore is full of it. When you switch to 1 molar, the cloud shrinks to a
  thin layer, and sodium and chloride share the current almost equally. The reach of the cloud is
  called the Debye length. These two regimes, thick cloud and thin cloud, come back in nearly every
  part of this talk.

  *Report: Common ground, The base pore.*
- **From.** *The base pore*, the text around Eq. (G.13), Table G.2 (transport numbers 0.869 and
  0.511) and Figure G3.

### 0-03 · opening

- **Title.** Eight spikes tested what the plan takes for granted
- **Text.** The plan for the program after version 1 has three waves. Each rested on an assumption
  that nobody had tested. We tested them in eight short studies, called spikes, and fixed the
  questions and the criteria of each before its runs. The deck takes them in numerical order.
- **Visual.**
  - *Figure.* D0-03, whose cards now hold questions.
  - *Shows.* Three columns, one for each wave, with a card for each spike: its number, large, and
    its question.
  - *Labels.* Column 1: "First wave: better physics". Cards: "3 · Does the empty pore tell us the
    force on a molecule in it?"; "5a · Can a model come to equilibrium when nothing drives it?"; "5b
    · Can we include the friction between the ions?"; "5c · What do further salts and a buffer
    cost?". Column 2: "Second wave: designing pores". Cards: "1 · Can one solve show how to reshape
    a pore?"; "2, 2b · Can a simple model discard poor pores?". Column 3: "Third wave: missing
    data". Card: "4 · Can molecular dynamics supply properties that nobody has measured?".
- **Text alternative.** Three columns of cards. The first wave, better physics, holds Spikes 3, 5a,
  5b and 5c. The second wave, designing pores, holds Spikes 1, 2 and 2b. The third wave, missing
  data, holds Spike 4. Each card gives the question that the spike asked.
- **Notes.** The first wave replaces the model of the electrolyte by one that respects
  thermodynamics, extends it to several salts and to buffers, and simulates how a single molecule
  moves through the pore. The second wave builds a tool that designs pores. The third obtains
  material data from molecular dynamics. All of this sounds reasonable, but every item leans on
  something that we had only assumed. A spike is a small study that tests one such assumption before
  anyone plans months of work on it. For each one I will show you the problem, the idea, what we
  found and what we may now plan.

  *Report: Summary; Common ground, How the prototypes were built and judged.*
- **From.** *Summary*, first paragraph. *Spike 1*, *2*, *3*, *4*, *5a*, *5b* and *5c*, each
  *Motivation*, for the questions.

## Spike 1: the gradient that shows how to reshape a pore

### 1-01 · problem

- **Title.** A pore of any shape has too many parameters to try
- **Text.** A designer asks which pore gives a wanted current. Changing one parameter at a time and
  solving again works for a handful of them. A wall of any shape, with any pattern of charge, has 20
  to 200 or more, and every step of the search would cost as many solves.
- **Visual.**
  - *Figure.* 1-a, panels (a) and (b).
  - *Shows.* The five displacements of the boundary and the ring of charge in the membrane beside
    the charge of the wall. An arrow leads from all of them to a gauge for the current.
  - *Left out.* Panel (c), the mesh, and the numbered list of the charge parameters.
  - *Labels.* "Move the wall": "radius", "cone", "constriction", "bump at the mouth", "membrane
    thickness". "Change the charge": "charge of the wall", "ring of charge in the membrane".
    "current?" at the gauge.
  - *Corner.* "Displacements drawn far too large"
- **Text alternative.** Five half sections of a pore, each with its boundary moved in another way,
  and one with a charged wall and a ring of charge in the membrane. An arrow leads from all of them
  to a gauge for the current.
- **Notes.** nanopnp computes the current through a given pore. A designer has the opposite
  question. Which pore gives me the current, or the selectivity, that I want? With a few parameters
  you can search by trial. But if the wall may take any shape, each parameter has to be varied by
  itself, and every variation is a solve. Our test case has eleven parameters: five move its
  boundary, and six change the charge. That is enough to find out whether there is a better way.
  What we need is the derivative of the current with respect to every one of them at once.

  *Report: Spike 1, Motivation and Methods.*
- **From.** *Motivation*, first two paragraphs. *Methods*, *The pore and its parameters*, and Figure
  1-a.

### 1-02 · idea

- **Title.** One backward solve gives the derivative for every parameter
- **Text.** Instead of following each parameter forwards, we ask how the current would respond to a
  small source anywhere in the pore. One linear solve gives this answer, called the adjoint state.
  After that, another parameter costs no solve.
- **Equation.** (1.3)
  $$\frac{\mathrm dJ}{\mathrm dp} = \frac{\partial J}{\partial p} + \boldsymbol\lambda^{\top}\frac{\partial\mathbf R}{\partial p}$$
  - $\mathrm dJ/\mathrm dp$ → "how the current changes with a parameter"
  - $\partial J/\partial p$ → "direct effect of the parameter"
  - $\boldsymbol\lambda$ → "adjoint state: response to a small source"
  - $\partial\mathbf R/\partial p$ → "change of the model's equations"
- **Visual.**
  - *Figure.* D1-02, simplified.
  - *Shows.* A row of boxes joined by arrows to the right, from the parameters to the current. Under
    it one dashed arrow runs back from the current to all parameters.
  - *Left out.* The small pore, and the split into shape and charge.
  - *Labels.* "11 parameters", "mesh: the triangles on which we solve", "distance to the wall",
    "equations of the model", "current". Upper arrow: "one solve of the pore". Lower arrow: "one
    adjoint solve, back to every parameter".
  - *Corner.* "Schematic"
- **Text alternative.** A chain of boxes leads from eleven parameters through the mesh, the distance
  to the wall and the equations of the model to the current. A single arrow leads back from the
  current to all parameters.
- **Notes.** This is an old method from optimal control. The model has one large matrix, and the
  solver already uses it. We take its transpose and solve once more. The result, lambda, tells how
  much the current would change if you placed a small source at any point. Whatever a parameter does
  to the equations, you multiply it by lambda and you have the derivative. The doubt was about our
  program. It computes the distance to the wall beforehand, and an automatic derivative does not
  notice that this distance changes when the wall moves. Without that step the gradient looks
  reasonable, but for the radius it is wrong by about 2%. We added it by hand.

  *Report: Spike 1, Theory.*
- **From.** *Theory*, Eqs. (1.1) to (1.3) and the paragraph below them; *The distance to the wall*.
  *Motivation*, third and fourth paragraphs. *Results*, *The distance to the wall cannot be left
  out* (2.1% at 0.1 M and 1.9% at 1 M, for the radius).

### 1-03 · result

- **Title.** The gradient is exact, and it describes the pore itself
- **Text.** We move the wall by stretching the mesh. The gradient agreed with small changes of the
  parameters in all 117 comparisons, but a stretched mesh could mislead us. So we also built nine
  pores of different radius, each with a new mesh. The slope of the curve through their currents
  differs from the gradient by 0.02%.
- **Visual.**
  - *Figure.* S1-2, with S1-1 reduced to a strip.
  - *Shows.* Left, large: the current against the change of the radius for the nine pores, with the
    fitted curve, which bends visibly, and the adjoint gradient as its tangent at the base pore.
    Right, smaller: the same for the thickness of the membrane. Below, one logarithmic axis with a
    dot for each of the 117 errors and the limit.
  - *Left out.* The rows of S1-1 for the single parameters, and the distinction by state and
    quantity.
  - *Labels.* "change of the current, pA", "change of the radius, nm", "each face moved outwards,
    nm", "a pore with its own mesh", "curve fitted to the nine pores", "the adjoint gradient",
    "slopes differ by 0.02%", "slopes differ by 0.16%", "relative error of the gradient, 117
    comparisons", "our limit".
- **Text alternative.** The currents of nine pores of different radius lie on a slightly bent curve,
  and the straight line of the adjoint gradient touches it at the base pore. The same holds for nine
  membranes of different thickness. Below, all 117 errors of the gradient lie at or below one part
  in ten million, and the limit was one in a million.
- **Notes.** Two different questions are answered here. The strip at the bottom asks whether we have
  the right derivative of the equations on our mesh. The largest error of all is one part in ten
  million. The upper plots ask something harder. A gradient can be exact for a mesh that is
  stretched and still not be the gradient of the pore. So we meshed new pores from scratch and
  compared the slopes at the base pore, where the line touches the curve. For the radius the
  evidence is strong, and it also holds in the two other states that we tried. For the thickness the
  comparison is good to about 1%. The cone, the constriction and the bump were never compared with a
  new mesh.

  *Report: Spike 1, Results and Discussion.*
- **From.** *Results*, *The gradient is exact* and Table 1.1 (0.019% and 0.16%). *Discussion*, the
  first item under *What the independent check confirmed and corrected*.

### 1-04 · result

- **Title.** The current responds most strongly at the rims of the pore
- **Text.** At 0.1 M about half of the response to moving the wall comes from within 0.5 nm of a
  rim, which is only 17% of the wall. At such a sharp corner the value also depends on the mesh. A
  design tool therefore has to round the rims or smooth the gradient there.
- **Visual.**
  - *Figure.* A1-1, animation.
  - *Shows.* The upright pore and, beside it at the same height, the change of the current for a
    displacement of the wall at each position. The position along the wall runs upwards. The bias
    goes from −100 to +100 mV at 0.1 M, and the last frame is 1 M at +100 mV. The bias and the
    concentration of the frame stand above the curve. The two stretches within 0.5 nm of a rim are
    shaded. The curve leaves the scale near the rims and is cut there, as in A1-1.
  - *Left out.* The lower curves, for the charge of the wall.
  - *Opens on.* 0.1 M, +100 mV, standing still.
  - *Controls.* "Play", and a slider "bias and salt" over the solved frames.
  - *Labels.* "position along the wall, nm", "change of the current, pA per nm of displacement and
    nm of wall", "rim" (twice), "within 0.5 nm of a rim", "curve cut at the edge of the scale". The
    frame of 1 M says "another scale".
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** An upright pore, and beside it a curve of the current's response to a
  displacement of the wall at each height. The curve is flat in the middle of the pore and grows
  steeply at both rims. Its sign changes with that of the bias.
- **Notes.** The same adjoint solve also tells us where along the wall the shape matters. Look at
  the two ends. We think the reason is that the current crowds at a sharp corner, so moving the
  corner has a large effect. But a sharp corner is also where the mathematical solution becomes
  singular, and there the value says as much about our mesh as about the pore. An optimiser that is
  free to move every point would happily sculpt the rims to suit the mesh. At 1 molar the rims hold
  less of the response of the current, about 31%, and two thirds of that of the flow.

  *Report: Spike 1, Results; The open decisions, number 6.*
- **From.** *Results*, *Where along the wall the shape matters*, and Figure A1-1. *Consequences for
  the replan*, second item.

### 1-05 · conclusion

- **Title.** A tool that improves a pore by its gradient can be planned
- **We found.** One backward solve gives the exact gradient for any number of parameters, in 0.67 of
  the time of one solve.
- **May be planned.** A design tool that changes the shape of the wall and its charge by following
  this gradient.
- **Main reservation.** We showed it on one straight cylinder and without an optimiser.
- **Visual.**
  - *Figure.* 1-a, panel (c), as a small picture.
  - *Shows.* The mesh after the wall is drawn in at the centre of the pore.
  - *Labels.* None.
- **Text alternative.** A mesh of triangles that follows a wall drawn in at its centre.
- **Notes.** The answer to our question is yes. Budget two thirds of a solve for each gradient,
  however many parameters you have. A second quantity, such as the flow beside the current, costs
  about half as much again, because the matrix can be kept. Three choices come with it. We have to
  say how the material behind the wall moves, and its charges with it. We need a rule for when a
  deformed mesh is replaced. And the rims need care, as you have just seen. What we have not shown
  is a complete design loop, a curved wall or a real protein pore. The same method would also tell
  how much each charged atom of a protein matters, but we did not vary the charge of an atom.

  *Report: Spike 1, Discussion and Consequences for the replan.*
- **As registered.** Verdict: "feasible. Level 2 may be planned".

  Ruling of the author, 23 December 2026, on both decisions that had been taken under delegation:
  "Confirm both".
- **From.** *Consequences for the replan*. *Discussion*, *The cost depends on the solve one compares
  with* and *What was not tested*. Table S.1. Appendix A, *Spike 1*.

## Spikes 2 and 2b: a one-dimensional model to screen pores

### 2-01 · problem

- **Title.** A quick model could discard poor pores before the full solve
- **Text.** A search for a good pore looks at many candidates, and the full model needs seconds to
  minutes for each. A one-dimensional model of a straight pore needs less than a millisecond. It
  does not have to predict the current. It is enough if it puts the pores in the right order.
- **Visual.**
  - *Figure.* D2-01, with the ranges of 2-a.
  - *Shows.* Candidate pores of different width, thickness and charge fall into a sieve. A few pass
    on to the full model, and the others are set aside. A small panel gives the ranges of the pores
    that we tried in the first study.
  - *Left out.* The second study, and the levels between the ends of each range.
  - *Labels.* "candidate pores", "1D model: less than a millisecond", "discarded", "full model in
    two dimensions: seconds to minutes". The panel: "450 pores in the first study", "radius 0.5 to 5
    nm", "membrane 4 to 12 nm", "NaCl 0.01 to 1 M", "wall charge −0.1 to +0.03 C/m²".
  - *Corner.* "Schematic"
- **Text alternative.** Many small pores fall on a sieve that stands for the one-dimensional model.
  A few pass through it to the full model, and the others are discarded. A panel lists the ranges of
  radius, thickness, salt and wall charge of the 450 pores in the first study.
- **Notes.** The gradient from Spike 1 improves one pore. Before that, a search has to find a pore
  worth improving, and it looks at a great many. The full model solves every candidate on a
  two-dimensional mesh. Far from its ends a straight pore looks the same at every height, so you
  only need the profile from the axis to the wall, and that is almost free. We asked one thing of
  this simple model. Does it put pores in the same order as the full model? If it does, a search may
  discard candidates on its word alone. The first study tried this on 450 pores and failed. A second
  study, Spike 2b, repaired the model, and I tell the two together.

  *Report: Spikes 2 and 2b, Motivation and Methods.*
- **From.** *Motivation*. *Methods*, *The pores*, first study. Figure 2-a.

### 2-02 · idea

- **Title.** The simple model turns a pore into resistors in a row
- **Text.** The current converges from the reservoir into one mouth, crosses the lumen, which is the
  inside of the pore, and leaves by the other mouth. The original model gave each ion a path of its
  own through these resistances and filled the mouths with the electrolyte of the reservoir. This
  version failed its test.
- **Equation.** (2.5)
  $$G_i = \left[\frac{L}{g_i}+\frac{1}{2R\kappa_i}\right]^{-1}$$
  - $G_i$ → "conductance of the pore for one ion"
  - $L/g_i$ → "resistance of the lumen"
  - $1/(2R\kappa_i)$ → "resistance of both mouths, bulk electrolyte"
- **Visual.**
  - *Figure.* D2-02.
  - *Shows.* A cut through the upright pore and beside it two chains of three resistors, one for
    each ion, with each resistor at the height of its part of the pore. The equation stands next to
    them, and each of its terms is joined to its resistors.
  - *Left out.* The enlarged double layer.
  - *Labels.* "mouth" (twice), "lumen", "Na⁺", "Cl⁻". Above the equation: "The original model, which
    failed".
  - *Corner.* "Schematic"
- **Text alternative.** An upright pore with a charged wall. Beside it stand two chains of three
  resistors, one for Na⁺ and one for Cl⁻, for the first mouth, the lumen and the second mouth. The
  formula adds the resistance of the lumen to that of the two mouths for each ion.
- **Notes.** Think of the pore as a small electrical circuit. Inside, the wall charge gathers its
  ion cloud, and the one-dimensional profile tells how well each ion is conducted there. Outside,
  the current has to squeeze from a wide reservoir into a narrow opening. That costs something too,
  and it is called the access resistance. For an uncharged pore its value has been known for a long
  time. In the original model sodium and chloride never exchange charge on the way, so each has to
  pass both mouths by itself. That sounded right. Keep the second term in mind, because the mistake
  is there.

  *Report: Spikes 2 and 2b, Theory.*
- **From.** *Theory*, *The mouths* and *Joining the parts*, Eq. (2.5).

### 2-03 · result

- **Title.** The original model ranks wide charged pores in the wrong order
- **Text.** We compared its order of the conductances with that of the full model in groups of 15
  similar pores. A correlation of 1 means the same order, and 0 means none. In five of the 28 groups
  that we scored, all with radii of 3.5 or 5 nm, it lies below our limit of 0.5. The original model
  therefore failed.
- **Visual.**
  - *Figure.* S2-1, with the pores of I2-1.
  - *Shows.* Left, the map of rank correlations with its numbers, radius across and salt down.
    Right, the 15 pores of one group: the conductance of the simple model against that of the full
    model, both over the bulk value, with the line of equality.
  - *Left out.* The other versions of the model, the other quantities and the table of criteria.
  - *Opens on.* The group at 0.1 M and 5 nm, with 0.093.
  - *Controls.* A click on a group of the map brings up its 15 pores.
  - *Labels.* "rank correlation of the conductance", "pore radius, nm", "NaCl, M", "below our limit
    of 0.5", "too close to rank", "conductance over its bulk value, full model", "conductance over
    its bulk value, simple model", "ringed: strongest wall charge, −0.1 C/m²", "Choose a group".
- **Text alternative.** A map of rank correlations. They are 0.85 or more for radii up to 1 nm and
  fall towards wide pores, to 0.09 at 5 nm and 0.1 M. Beside it, the 15 pores of that group, where
  those with the strongest wall charge conduct too little in the simple model.
- **Notes.** Each square is a group of 15 pores with the same radius and the same salt, because a
  search usually compares pores that are alike. Dark squares are good. On the right you see what
  goes wrong in the worst group. The ringed pores carry the strongest wall charge. In the full model
  they are among the best conductors, and the simple model puts them at the bottom. The transport
  number and the water flow were ranked almost perfectly, with correlations of more than 0.99. So
  the lumen is described well enough, and something else must be wrong for charged, wide pores at
  low salt. By the rules that we had fixed beforehand the model failed.

  *Report: Spikes 2 and 2b, Results.*
- **From.** *Results*, *The first study: the model fails, and only at one point*, Table 2.1 and
  Figure S2-1; *The reason lies at the mouths*, second paragraph. *Methods*, *How a ranking is
  judged*.

### 2-04 · result

- **Title.** The cloud of sodium spills out of the mouths and conducts there
- **Text.** On the axis at the mouths of a narrow, strongly charged pore at 0.01 M, Na⁺ is 20 to 29
  times as concentrated as in the reservoir. The original model assumed plain bulk electrolyte there
  and made the mouths of strongly charged pores 1.8 to 2.7 times too resistive. This explanation is
  exploratory, found after the outcome was known.
- **Visual.**
  - *Figure.* A2-1, animation.
  - *Shows.* Two maps of Na⁺ around one mouth side by side, from the full model and as the original
    model assumes it, while the wall charge rises from 0 to −0.1 C/m².
  - *Left out.* The map of the corrected model, the curves along the axis and the count of
    iterations.
  - *Opens on.* −0.1 C/m², standing still.
  - *Controls.* "Play", and a slider "wall charge" over the solved frames.
  - *Labels.* "full model", "what the original model assumes", "Na⁺ over its bulk value",
    "membrane", "2 nm", "NaCl 0.01 M, radius 1 nm".
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** Two maps of the same mouth. In the full model a dome of Na⁺ grows out of the
  pore into the reservoir as the wall charge rises. In the original model the enrichment ends
  sharply at the opening.
- **Notes.** Press play and watch the left picture. As the wall becomes more negative, sodium fills
  the pore and spills over into the reservoir. On the right is what the simple model assumed: a pore
  full of sodium with ordinary salt water directly in front of it. The model makes the pore
  selective for sodium and then sends the sodium through mouths where there is hardly any. At this
  low salt the mouths hold more than 90% of the total resistance of a strongly charged pore, so the
  error decides the ranking. We found this by solving each pore for three thicknesses and separating
  the part that grows with the thickness from the part that does not.

  *Report: Spikes 2 and 2b, Results and Discussion.*
- **From.** *Results*, *The reason lies at the mouths* (1.8 to 2.7 times and 90 to 97%, at −0.1
  C/m², 0.01 M and a thickness of 6 nm; 20 to 29 times for a radius of 1 nm) and Figure A2-1.

### 2-05 · idea

- **Title.** Two corrected models change only the mouths
- **Text.** In the single series Na⁺ and Cl⁻ share one path, so the mouths conduct with both. The
  corrected ion-specific model keeps a path for each ion, fills the mouths with the spilled cloud
  and lets the water carry its ions through them without resistance. For this pore both come much
  closer to the full model.
- **Visual.**
  - *Figure.* 2-b.
  - *Shows.* The three circuits over the same pore, and under each a bar for the resistance of the
    two mouths and the lumen, to one scale. The bars of the two models with a path for each ion hold
    the resistance to Na⁺, and that of the single series the resistance to both ions. The
    conductance stands under each bar, and that of the full model beside them all.
  - *Left out.* The numbers inside the bars and the sentences above the drawings.
  - *Labels.* "Original model", "Single series", "Corrected ion-specific model", "Na⁺", "Cl⁻", "Na⁺
    and Cl⁻", "carried by the water", "mouth", "lumen", "resistance to Na⁺" (over the bars of the
    original and the corrected ion-specific model), "resistance to both ions" (over that of the
    single series), "0.09 nS", "0.22 nS", "0.19 nS", "Full model: 0.22 nS", "radius 1 nm, thickness
    6 nm, −0.1 C/m², 0.01 M".
- **Text alternative.** Three circuits drawn over the same pore. The original model has two paths
  with large resistances at the mouths, and gives 0.09 nS. The single series has one path and gives
  0.22 nS. The corrected ion-specific model has two paths with smaller resistances at the mouths and
  a separate branch for the water, and gives 0.19 nS. The full model gives 0.22 nS.
- **Notes.** There are two ways to repair the circuit. The single series is the simplest. It treats
  the current as one stream, and then the chloride in the mouth helps out even when only sodium
  crosses the pore. The other one stays closer to the physics. Each ion keeps its own path, but the
  mouth now contains the cloud that you have just seen, fading into the reservoir. And the water,
  which carries the same salt through mouth and pore, no longer meets a resistance that is not
  there. No number in either model was fitted. Both were chosen with the results of the first study
  in view, though, so they had to prove themselves on pores that nobody had solved yet.

  *Report: Spikes 2 and 2b, Theory and Methods.*
- **From.** *Theory*, *Joining the parts*, Eq. (2.6), *A corrected ion-specific mouth term*, and
  Figure 2-b. *Methods*, *The pores* and *The one-dimensional models*.

### 2-06 · result

- **Title.** Both corrected models rank new pores well
- **Text.** The second study used 360 pores that had not been solved before. Over all of them the
  conductance has a rank correlation of 0.98 for the single series and 0.99 for the corrected
  ion-specific model. No scored group falls below 0.7 for either. The original model fails again, so
  the new pores were a real test.
- **Visual.**
  - *Figure.* S2b-1.
  - *Shows.* The three maps of rank correlation side by side with their numbers. The original model
    stands last.
  - *Labels.* "Single series", "Corrected ion-specific model", "Original model", "pore radius, nm",
    "NaCl, M", "below our limit of 0.5", "too close to rank, not scored".
- **Text alternative.** Three maps of rank correlation over radius and salt. The two corrected
  models are high nearly everywhere. The original model falls below 0.5 in six scored groups of the
  wider pores, down to −0.15.
- **Notes.** This is the same kind of map as before, for pores with four new salt concentrations.
  The two on the left are the corrected models, and they are dark almost everywhere. On the right is
  the original one, which breaks down for wide pores as it did in the first study. The two hatched
  groups at the highest salt were not scored. Their pores conduct so similarly that, with the error
  we had assumed for the full model, their order could have been noise. They will matter in a
  moment. One caution: the new pores lie between those of the first study. The success tells us that
  the models do not depend on the old grid. It says little about pores of another kind.

  *Report: Spikes 2 and 2b, Results and Discussion.*
- **From.** *Results*, *The second study: both corrections repair the ranking*, Table 2.2 and Figure
  S2b-1. *Discussion*, *What the second study does and does not add*.

### 2-07 · result

- **Title.** A hard threshold loses some of the best pores
- **Text.** We asked the corrected ion-specific model for the most cation-selective pores that still
  conduct at least as well as the median. A small error in the conductance is enough to push a good
  pore below that line. For radii of 1 nm and above the model kept 9 of the 12 best. With a margin
  it kept them all.
- **Visual.**
  - *Figure.* D2b-07, redrawn.
  - *Shows.* Above, an axis of the conductance with the threshold as a line. A good pore lies just
    above it by the full model and just below it by the simple one, and an arrow joins the two.
    Below, the 12 best pores as a row of discs, filled if kept and open if lost.
  - *Left out.* The row for all radii, and the values of the single series.
  - *Opens on.* The threshold at the median.
  - *Controls.* "Threshold": "at the median", "at 0.8 of the median". The second moves the line to
    the left of both positions and fills all the discs.
  - *Labels.* "conductance", "threshold", "by the full model", "by the simple model", "the 12 best
    pores with radii of 1 nm and above", "kept", "lost".
  - *Corner.* "Upper drawing schematic"
- **Text alternative.** A good pore lies just above a threshold on the conductance by the full model
  and just below it by the simple one. Of the 12 best pores 9 are kept and 3 are lost. With the
  threshold at 0.8 of the median all 12 are kept.
- **Notes.** This is the most realistic question in the study, because a good design always has to
  satisfy a condition as well. The three lost pores have something in common. They are strongly
  charged, at low salt, and their conductance lies just above the median, by at most 14%. The model
  is a few per cent off, puts them just below its own median, and a hard limit throws them out. Any
  model with a small error would do that. Now switch to the margin. If every pore passes that
  reaches 0.8 of the median, none is lost. We had fixed this margin before the runs, as an
  additional result, and it is not part of the criteria.

  *Report: Spikes 2 and 2b, Discussion.*
- **From.** *Results*, Table 2.2 and the paragraph before it. *Discussion*, *Why a hard threshold is
  dangerous*.

### 2-08 · result

- **Title.** Which model passes depends on how exact the reference is
- **Text.** Two pores can be ranked only if they differ by more than the error of the full model.
  With the errors that we had fixed beforehand, the single series passes on both ranges, and the
  corrected ion-specific model fails for radii of 1 nm and above. The errors measured afterwards are
  smaller, and with them neither passes everything.
- **Visual.**
  - *Figure.* S2b-2, first and last row.
  - *Shows.* A table of two rows and four columns, with "passes" or "fails" in each cell and the
    reason under each failure. The first row is framed.
  - *Left out.* The two rows with one error of each kind.
  - *Labels.* Columns: "Single series" and "Corrected ion-specific model", each with "all pores" and
    "1 nm and above". Rows: "Errors fixed beforehand: conductance 1%, transport number 0.005",
    "Errors measured afterwards, exploratory: 0.16% and 0.0002". Reasons: "ranks one group wrongly",
    "loses good pores at the hard threshold".
- **Text alternative.** With the errors fixed beforehand, the single series passes for all pores and
  for radii of 1 nm and above, and the corrected ion-specific model passes for all pores only. With
  the measured errors both models fail on both ranges.
- **Notes.** If two conductances are closer than the error of the full model, their true order is
  unknown, and nobody can say whether the simple model got it right. So our rules contain an error,
  and before the runs we set it at 1%. The first row gives the outcome that counts. Later we found
  that the full model is far more exact than that. With the measured errors the two groups that we
  had not scored come into play, and the single series gets one of them wrong. The corrected
  ion-specific model loses a pore for which we had accepted a near-equal substitute. These mistakes
  are real and small. Neither model has earned an unqualified pass, and the plan should not claim
  one.

  *Report: Spikes 2 and 2b, Discussion.*
- **From.** *Discussion*, *Which outcome should one believe?*, Table 2.3 and Figure S2b-2.

### 2-09 · conclusion

- **Title.** A fast filter can be planned, with a margin at every threshold
- **We found.** The original model failed. Two corrected models rank new pores well, and the
  ion-specific one also predicts their conductance, mostly within 20%.
- **May be planned.** The filter with the ion-specific model. The author chose it because the single
  series only ranks the conductance.
- **Main reservation.** It holds for evenly charged cylinders in at most 0.6 M NaCl, and with the
  errors that we measured neither model passes everything.
- **Visual.**
  - *Figure.* 2-b, the circuit of the corrected ion-specific model, as a small picture.
  - *Labels.* None.
- **Text alternative.** A pore with a cloud of ions at both mouths and a circuit with a path for
  each ion and one for the water.
- **Notes.** A search may use a fast filter. The rules that we had written did not say which model
  to take if the two passed on different ranges, so the author decided. The single series has the
  cleaner record against the criteria, but it is too high for every single pore, by 15% in the
  median and by up to a factor of two. The ion-specific model comes within 20% for 91% of the pores.
  The price is that no hard threshold may stand on its conductance. When the filter first meets
  shaped pores, it has to be tested again. And if you only want the largest transport number, you
  need no model at all. The wall charge divided by salt and radius ranks it.

  *Report: Spikes 2 and 2b, Discussion and Consequences for the replan.*
- **As registered.** Spike 2: "fail" on both ranges, "the whole set and the radii of 1 nm and
  above".

  Spike 2b, W1, the single series: "pass", "and outside the ranges", on both ranges. W2, the
  corrected ion-specific model: "pass", "and outside the ranges", on the whole set, and "fail", "on
  M4's fourth objective", on radii of 1 nm and above. V3, the original model as a control: "fail" on
  both ranges.

  After the independent check: "The passes hold at the registered nominal reference error; at the
  measured error W1 misses M1's floor and W2 misses M4."

  Rulings of the author, 23 December 2026. At the approval of the brief of Spike 2b, on the
  threshold: "Keep Spike 2's mark". On the model of the filter: "W2, tolerant threshold".
- **From.** *Results*, *One of the two also predicts*. *Consequences for the replan*. Table S.1.
  Appendix A, *Spikes 2 and 2b*.

## Spike 3: the force on an analyte from the open pore alone

### 3-01 · problem

- **Title.** Every position of a molecule in the pore costs a solve
- **Text.** To simulate how a molecule, the analyte, moves through a pore, one needs the force on it
  and the current at every position, for each voltage and each charge. The model gives them only
  with the molecule in place, one case at a time. Our comparison alone took 360 solves. The empty
  pore needs one for each voltage.
- **Visual.**
  - *Figure.* 3-a, panels (a) and (b).
  - *Shows.* The pore with the fifteen positions on its axis and a sphere at one of them, and the
    five sizes of the sphere in the pore.
  - *Left out.* Panel (c), the mesh, and the heights of the positions but for the outermost.
  - *Labels.* "membrane, 13 nm", "radius 4.5 nm", "15 positions", "5 sizes: radius of the sphere
    over that of the pore", "0.1", "0.2", "0.3", "0.5", "0.7".
- **Text alternative.** A pore with fifteen positions of a sphere along its axis, inside and in
  front of the pore. Beside it the five sizes of the sphere, from a tenth to seven tenths of the
  pore's radius.
- **Notes.** In an experiment you watch single molecules. One wanders into the pore, stays for a
  while and lowers the current as long as it is there. How long it stays depends on the forces along
  its path. The plan contains a simulation of this random walk, and it needs a map of the force and
  of the current. As a stand-in for the molecule we took a sphere with an electric charge on the
  axis of the pore. We varied its size, its position, its charge and the voltage, and every
  combination was a solve. That gave us a reference. The question was whether we could have had the
  same answers without all this work.

  *Report: Spike 3, Motivation and Methods.*
- **From.** *Motivation*. *Methods*, *The pore and the sphere*, and Figure 3-a.

### 3-02 · idea

- **Title.** The empty pore may already tell the force on a small sphere
- **Text.** A small sphere hardly disturbs the pore. The water that carries it and the field that
  pulls on it should then be those of the empty pore, averaged over the place where the sphere would
  sit. Its friction takes a small extra solve.
- **Equation.** (3.2)
  $$F(z) = \gamma(z)\left[\bar u_z+\mu_e\bar E_z\right]$$
  - $F(z)$ → "force on the sphere at height z"
  - $\gamma(z)$ → "friction of the sphere inside the pore"
  - $\bar u_z$ → "mean velocity of the water in its place"
  - $\mu_e\bar E_z$ → "drift of the charged sphere in the field"
- **Visual.**
  - *Figure.* 3-b.
  - *Shows.* The two maps of the axial velocity side by side, with the sphere in place and with its
    outline in the empty pore.
  - *Left out.* The sentences under the maps and the contour lines.
  - *Labels.* "Solved with the sphere in place", "Solved without it", "sphere: 0.3 of the pore's
    radius", "−4 e", "membrane", "water velocity along the pore, mm/s".
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** Two maps of the water's velocity in the same pore. In the first the water
  flows around a charged sphere on the axis. In the second the pore is empty, and a dashed circle
  shows where the sphere would be.
- **Notes.** On the left is the honest calculation, on the right the shortcut. In a pore with a
  negative wall the water flows with the field, so it pushes a negative sphere one way while the
  field pulls it the other way. The two can be equally strong. The formula says that the sphere
  would drift with the water, and in addition relative to the water because of its charge. Multiply
  this velocity by the friction and you have the force. The second term contains a number called the
  electrophoretic mobility. It includes the brake of the sphere's own ion cloud, and we took it from
  a formula that assumes a weakly charged sphere far from any wall. That is where the trouble will
  start.

  *Report: Spike 3, Theory.*
- **From.** *Theory*, *What the force consists of*, *The drift estimate*, *The mobility*, and Figure
  3-b. *Motivation*, second paragraph.

### 3-03 · result

- **Title.** The estimated force holds for small, weakly charged spheres
- **Text.** Summed along the path, the force gives an energy landscape. An error of 1 kT changes the
  dwell time, which the molecule spends in the pore, by a factor of 2.7. We allowed 0.5 to 1 kT. The
  estimate meets this up to 0.2 of the pore's radius, and 0.3 is undecided. The error grows with
  charge and voltage.
- **Visual.**
  - *Figure.* I3-1, with the errors of S3-1.
  - *Shows.* One large plot of the energy landscape along the axis, from the solves with the sphere
    and from the empty pore. Above it a line with the largest difference and the allowed one, from
    the table. The buttons for the size carry the outcome.
  - *Left out.* The plot of the force, the second estimate, and the separate parts of flow and
    charge.
  - *Opens on.* Size 0.2, +50 mV, −4 e.
  - *Controls.* "Size of the sphere": "0.1 holds", "0.2 holds", "0.3 undecided", "0.5 fails in some
    cases", "0.7 fails in some cases". "Voltage and charge": "+50 mV, 0 e", "+25 mV, −4 e", "+50 mV,
    −4 e", "+100 mV, −4 e", "+50 mV, −8 e". The case that was not solved, 0.1 with −8 e, is switched
    off.
  - *Labels.* "energy, kT", "position of the sphere, nm", "inside the pore", "solved with the
    sphere", "from the empty pore", "largest difference", "allowed".
- **Text alternative.** The energy of a charged sphere along the pore, from solves with the sphere
  and from the empty pore. At 0.2 of the pore's radius with −4 e at +50 mV the curves differ by at
  most 0.21 kT, and 0.98 kT was allowed. At 0.5 and 0.7 the difference passes the limit in some
  cases.
- **Notes.** Try the buttons. With an uncharged sphere the two curves lie on top of each other, up
  to fairly large sizes. So the part that comes from the water is easy. Now give it a charge and
  raise the voltage, and the curves separate. The effect of the charge is 6 to 10% too large up to a
  size of 0.3, and 40% at 0.7. At 0.3 one case out of five lies so close to its limit that we call
  it undecided, and then the plan takes the next smaller size. But small does not mean safe. At 0.2
  with a charge of −8 the error would pass 1 kT near +70 millivolts, by extrapolation. So the limit
  is not a law about sizes.

  *Report: Spike 3, Results and Discussion.*
- **From.** *Theory*, *From the force to a landscape*. *Methods*, *The criteria*. *Results*, *The
  force can be estimated up to a ratio of 0.2*, Tables 3.1 and 3.2. *Discussion*, *Small is not the
  same as safe*.

### 3-04 · result

- **Title.** The empty pore gives no usable estimate of the current
- **Text.** Inside the pore a simple estimate works for an uncharged sphere. A charged one also acts
  through its ion cloud, and a small one even raises the current on one side of the membrane. For
  charged spheres the estimate works again only at 0.7 of the pore's radius. That is too large to be
  useful, so no size range remains.
- **Visual.**
  - *Figure.* S3-2, the two panels for the size 0.1.
  - *Shows.* The change of the current against the position of the sphere, for the uncharged sphere
    and for the one with −4 e, each from the solves with the sphere and from the better one of the
    two estimates. Both panels have the same vertical scale.
  - *Left out.* The size 0.3 and the excluded-volume estimate.
  - *Labels.* "uncharged", "−4 e", "drop of the current, %", "position of the sphere, nm", "inside
    the pore", "solved with the sphere", "estimated from the volume", "the current rises here".
- **Text alternative.** Two plots of the drop of the current for a small sphere. For the uncharged
  sphere it is a low bump that the estimate follows. For the charged one the current rises by 0.2%
  on one side of the membrane and falls by about as much on the other, while the estimate stays near
  zero.
- **Notes.** The current is what the experiment records, so this matters. The estimate cuts the pore
  into slices, takes away the area of the sphere from each, and adds a factor of one and a half,
  because the field lines have to bend around it. For an uncharged sphere inside the pore that is
  quite good. Give the sphere a charge, and the picture turns over. A likely reason is that the
  sphere and its cloud of sodium let cations pass more easily than anions, so that salt piles up on
  one side. We did not test this. At 0.7 of the pore's radius the volume wins, and inside the pore
  the estimate holds in all cases. But a method for large spheres only is of no use to a plan.

  *Report: Spike 3, Results and Discussion.*
- **From.** *Results*, *The current cannot be estimated at any ratio in general* and Figure S3-2.
  *Discussion*, *Where the charge changes the current* and *What the independent check found*.
  *Consequences for the replan*.

### 3-05 · conclusion

- **Title.** The empty pore gives some forces but no usable current
- **We found.** The empty pore gives the force on small, weakly charged spheres at low bias, up to
  0.2 of its radius. It gives no usable estimate of the current.
- **May be planned.** The simple estimate for such analytes, and solves with the analyte in place
  for everything else.
- **Main reservation.** This holds for one pore, one salt and one wall charge, and no experiment has
  yet confirmed the forces of the model.
- **Visual.**
  - *Figure.* 3-b, the map without the sphere, as a small picture.
  - *Labels.* None.
- **Text alternative.** The velocity of the water in an empty pore, with the dashed outline of a
  sphere.
- **Notes.** So the shortcut is worth having, within limits. The planning note had guessed that it
  works up to 0.3 of the pore's radius. The answer is 0.2 for this pore, and size alone is not a
  sufficient rule. The plan has to state its range in charge, voltage and pore as well, or compare a
  few points with full solves for each pore. For everything else we need tables of solves over the
  positions. Those are planned in any case, so little extra work is lost. If you only want to know
  in which direction the force changes with the charge or the voltage, the estimate is good up to
  0.7. For the size of that change it is not.

  *Report: Spike 3, Discussion and Consequences for the replan.*
- **In the words of the overview.** "Force: up to a ratio of 0.2, undecided at 0.3. Current: at no
  ratio".
- **From.** *Consequences for the replan*. *Discussion*, *The ratio is not the only variable* and
  *Limits*. Table S.1. *The open decisions*, number 5. Appendix A, *Spike 3*.

## Spike 4: molecular dynamics of the bulk electrolyte

### 4-01 · problem

- **Title.** The model needs properties that are often not measured
- **Text.** ePNP-NS needs to know how fast the ions move and how well water screens a charge. For
  NaCl these properties have been measured. For another salt or a mixture the data are often
  incomplete, and inside a pore there are none. Molecular dynamics could supply them, but nobody
  knew its cost or its accuracy.
- **Visual.**
  - *Figure.* D4-01.
  - *Shows.* A box of water and ions at the left, an arrow with a question mark, and the pore of
    ePNP-NS at the right. The properties stand on the arrow.
  - *Left out.* The two explanations under the box.
  - *Labels.* "simulated atom by atom", "how fast each ion moves", "conductivity", "transport
    number", "permittivity: how well water screens a charge", "at what cost, and how accurate?",
    "ePNP-NS".
  - *Corner.* "Schematic"
- **Text alternative.** A box of water molecules and ions at the left and a pore at the right. An
  arrow from the box to the pore carries the names of the properties that the simulation would
  supply, with a question mark.
- **Notes.** So far everything has been about solving equations. Now we ask where the numbers in
  them come from. The corrections of ePNP-NS were fitted to measurements on sodium chloride. For
  other salts we would have to find or make such data. The plan therefore contains molecular
  dynamics, where you simulate a small box of water and ions atom by atom and read the properties
  from their motion. Two things were unknown. How long do you have to simulate, and do you converge
  to the right value? And there was a practical side. We have no cluster, only a subscription to
  Google Colab, which rents graphics processors by the hour.

  *Report: Spike 4, Motivation.*
- **From.** *Motivation*.

### 4-02 · idea

- **Title.** We simulated small boxes of salt water with two force fields
- **Text.** A force field says how the atoms attract and repel each other. In the scaled model the
  ions carry 0.75 of a charge, because real water molecules screen them with electrons that such a
  model leaves out. In the unscaled model they carry a whole charge. We ran each at 0.1 and at 1
  mol/kg, for 200 ns.
- **Visual.**
  - *Figure.* 4-b, panel (a), which can be turned by hand, and 4-a.
  - *Shows.* Large, the box at 1 mol/kg with its ions and the water around them. Beside it, small
    and to one scale, the boxes at 1 and at 0.1 mol/kg.
  - *Left out.* Panels (b) and (c), and the largest box of 4-a.
  - *Opens on.* The view of 4-b, standing still.
  - *Controls.* Turning the box by dragging or with the arrow keys while it has the focus, and
    "Reset the view".
  - *Labels.* "Na⁺", "Cl⁻", "water", "1 mol/kg: 20 pairs of ions, 1,110 waters, 3.24 nm", "0.1
    mol/kg: 8 pairs of ions, 4,441 waters, 5.11 nm", "Drag to turn the box".
- **Text alternative.** A cubic box with twenty Na⁺ and twenty Cl⁻ among water molecules, which can
  be turned. Beside it two boxes to one scale. The one at 0.1 mol/kg is larger and holds eight ions
  of each kind.
- **Notes.** You can turn this box with the mouse. The large spheres are the ions, and the waters
  closest to them are drawn as small spheres. Look at how the oxygens turn towards sodium and the
  hydrogens towards chloride. Why less than a whole charge? In a real solution the electrons of the
  water shift a little in the field of an ion and screen it. A model with fixed charges cannot do
  this, and reducing the charge to three quarters puts the effect back on average. We chose one
  force field of each kind. Every state was simulated five times for 40 nanoseconds, and the program
  that solves the pore had no part in it.

  *Report: Spike 4, Theory and Methods.*
- **From.** *Theory*, *Why ions with less than a whole charge?* *Methods*, *Two force fields* and
  *The boxes*. Figures 4-a and 4-b.

### 4-03 · idea

- **Title.** The spreading of the ions gives their diffusivity
- **Text.** An ion soon forgets its velocity and wanders at random. The mean square of its
  displacement then grows in a straight line, and a sixth of the slope is the diffusivity. The small
  box slows the ion down, and a known correction makes up for that. Here it is 15% of the result.
- **Equation.** (4.1)
  $$D_i = \frac16\,\frac{\mathrm d}{\mathrm dt}\big\langle\lvert\Delta\mathbf r_i(t)\rvert^2\big\rangle+\frac{2.837\,k_BT}{6\pi\eta L}$$
  - $D_i$ → "diffusivity of the ion"
  - $\frac16\,\frac{\mathrm d}{\mathrm dt}\langle\lvert\Delta\mathbf r_i\rvert^2\rangle$ → "a sixth
    of the slope of the mean-square displacement"
  - $2.837\,k_BT/(6\pi\eta L)$ → "correction for a box with edge L"
- **Visual.**
  - *Figure.* 4-e.
  - *Shows.* The mean-square displacement of Na⁺ against time with the shaded window and the fitted
    line. Below or beside it, the bar with the sixth of the slope and the correction.
  - *Left out.* The sentences of panel (b).
  - *Labels.* "mean-square displacement of Na⁺, nm²", "lag time, ps", "fitted here", "ten single
    pieces of the simulation", "average of all 100", "a sixth of the slope: 1.12", "correction:
    +0.20", "diffusivity, 10⁻⁹ m²/s", "scaled model, 1 mol/kg".
- **Text alternative.** The mean-square displacement of Na⁺ rises in a straight line with the lag
  time. Single pieces of the simulation scatter around the average. A bar below adds the correction
  for the small box, 0.20, to a sixth of the slope, 1.12, in units of 10⁻⁹ m²/s.
- **Notes.** This is how a picture of jostling atoms becomes a number. The pale lines are short
  pieces of the simulation, and you see how much they scatter. The dark line is the average of a
  hundred of them. So the length of the simulation decides how precise the result is. The box is
  small and repeats itself in all directions. When an ion moves, it drags water along, and so do all
  its copies, and this slows it down. The correction for that is well known and not small. The
  conductivity and the transport number come from the same idea, applied to all ions of one kind
  together. There is only one such sum in the box, so they need much more time.

  *Report: Spike 4, Theory.*
- **From.** *Theory*, *Self-diffusion*, Eq. (4.1), Figure 4-e, and *From the uncertainty to the
  cost*.

### 4-04 · result

- **Title.** Neither force field reproduces the measured properties of NaCl
- **Text.** We compared each property with measured data and allowed an error of about 10%. The
  scaled model has the right conductivity, but only because its Na⁺ is too fast and its Cl⁻ too
  slow. The transport number shows it. In the unscaled model both ions are too slow, and at 1 mol/kg
  the conductivity is a third too low.
- **Visual.**
  - *Figure.* S4-1.
  - *Shows.* The panel for 1 mol/kg, large: five rows, a point with its error bar for each model,
    and a shaded band for the tolerance.
  - *Left out.* The panel for 0.1 mol/kg, which the control brings up, the row for the permittivity
    at 1 mol/kg, and the note on the convention for the charges.
  - *Opens on.* 1 mol/kg.
  - *Controls.* "Concentration": "1 mol/kg", "0.1 mol/kg".
  - *Labels.* "scaled model", "unscaled model", "within our tolerance", "density", "diffusivity of
    Na⁺", "diffusivity of Cl⁻", "conductivity", "transport number", "permittivity" (0.1 mol/kg
    only), "difference from the measurement, in tolerances", "holds", "undecided", "fails".
- **Text alternative.** Points with error bars on both sides of a band that stands for the
  tolerance. At 1 mol/kg the scaled model lies inside for the density, the diffusivity of Na⁺ and
  the conductivity, and outside for the transport number. The unscaled model lies outside for both
  diffusivities and the conductivity.
- **Notes.** A simulation can be long enough and still give the wrong value, because the force field
  is wrong. A good conductivity can hide two errors. In the scaled model one ion is too fast and the
  other too slow, and the sum is right within 3%. The transport number gives it away. This failure
  is narrow and depends on how one estimates the statistical error. The unscaled model fails widely,
  mostly because its ions are slow. How can scaled charges conduct so well? Like the model's
  authors, we move the ions as scaled charges and count whole ones for the current. With 0.75 the
  conductivity at 1 mol/kg would be 4.62 and not 8.20 siemens per metre, and 8.41 is measured. So
  measured data stay the reference for sodium chloride.

  *Report: Spike 4, Results and Discussion.*
- **From.** *Results*, *Neither force field reproduces the measured bulk properties*, Table 4.2 and
  Figure S4-1. *Methods*, *The quality of the force fields*. *Discussion*, *Why the scaled model
  misses the split between the ions*, *Why the unscaled model conducts badly* and *How firm is the
  failure of the scaled model?* Table A.4b.

### 4-05 · result

- **Title.** A salt solution costs 10 to 72 hours on a rented GPU
- **Text.** That buys the diffusivities, the conductivity, the transport number and the permittivity
  at one concentration. The friction between the ions, which Spike 5b needs, takes 25 to 192 hours.
  Google, who rents out the GPUs, took back our first two machines. Once we ran a line of code at
  each visit, whenever we looked in, none was lost.
- **Visual.**
  - *Figure.* S4-2.
  - *Shows.* The four rows with a point and a bar for each model on a logarithmic axis of hours, and
    the two limits.
  - *Left out.* The note under the figure.
  - *Labels.* "properties at 1 mol/kg", "properties at 0.1 mol/kg", "friction at 1 mol/kg",
    "friction at 0.1 mol/kg", "scaled model", "unscaled model", "cheap: up to 50 hours", "rentable:
    up to 500 hours", "needs a cluster", "hours of an inexpensive GPU, the T4".
- **Text alternative.** Hours on a T4 on a logarithmic axis. The properties at 1 mol/kg take about
  10 hours and at 0.1 mol/kg 60 to 72. The friction takes 25 to 42 and 178 to 192 hours. All lie
  below the limit of 500 hours that would call for a cluster.
- **Notes.** No cluster is needed. The transport number is the slowest property and sets the cost of
  a solution. Dilute solutions are more expensive, because they need about twice the length and a
  larger box. We could not say what a viscosity costs, since our test on pure water came out 19% too
  low, for an unknown reason. Google took back our first two machines within 64 minutes of the last
  line of code that we ran on them, although the simulations were still running. In the third test
  we looked in about every 18 minutes and ran one trivial line each time. Since then, in more than
  50 hours, no machine was lost. We do not know Google's rule, so this rests on one comparison and
  that experience.

  *Report: Spike 4, Results and Discussion.*
- **From.** *Results*, *Rented GPUs can be used unattended*, *The set-up is right, except for the
  viscosity*, *A state point can be rented*, Table 4.1 and Figure S4-2. *Discussion*, *What the
  kernel call shows, and what it does not*.

### 4-06 · result

- **Title.** Whole charges on a wall hold a third more ions close by
- **Text.** Force fields for proteins give a charged group a whole charge, while our ions carry
  0.75. We compared two walls with the same total charge, in 18 whole charges and in 24 scaled ones.
  Within 0.575 nm the ions balance 85% of the first charge and 64% of the second. We cannot say
  which wall is closer to reality.
- **Visual.**
  - *Figure.* 4-c, with the left panel of S4-3.
  - *Shows.* The slit from the side at the left. At the right the first two walls seen face-on, each
    with a bar for the share of its charge that the near ions balance.
  - *Left out.* The third wall, the count of water molecules, and the right panel of S4-3.
  - *Labels.* "Na⁺", "Cl⁻", "water", "charged wall", "18 whole charges", "24 charges of 0.75",
    "share of the wall's charge balanced within 0.575 nm", "85%", "64%", "1 nm".
- **Text alternative.** A slit filled with water and ions between two walls with charged sites,
  where Na⁺ sits close to the sites. Beside it two faces with the same total charge, one with 18
  whole charges and one with 24 scaled ones. The ions close to the wall balance 85% of the charge of
  the first and 64% of the second.
- **Notes.** This matters once somebody simulates a real protein pore. You would take scaled ions,
  because they move more realistically, and put them beside a protein with whole charges. Is that a
  fair mixture? The ions notice the difference. At whole charges sodium seems to give up part of its
  water and sit directly on the wall, and at scaled ones it keeps its distance. The effect belongs
  to the first two layers of ions. If you count out to 1 nanometre, the walls look alike. We read
  that afterwards, so it is exploratory. And we do not know which wall is right. Ours is a lattice
  of points, and a real charged group spreads its charge over several atoms.

  *Report: Spike 4, Results and Discussion.*
- **From.** *Motivation*, fourth paragraph. *Methods*, *The slit*, and Figure 4-c. *Results*, *Whole
  charges on the wall hold a third more ions close to it* (0.846, 0.638 and a distortion of 0.326)
  and Figure S4-3. *Discussion*, *What holds the ions at the wall* and *The distortion depends on
  what one counts as near*.

### 4-07 · conclusion

- **Title.** Simulations are affordable, but measured data stay the reference
- **We found.** Bulk properties can be simulated on rented GPUs without anyone at the screen.
  Neither force field reproduces NaCl within our tolerances.
- **May be planned.** Simulations of bulk solutions, under a program that runs a line of code at
  each visit.
- **Main reservation.** Two results are narrow. The failure of the scaled model at 1 mol/kg depends
  on how the error is estimated, and the effect of the wall on the distance to which ions are
  counted.
- **Visual.**
  - *Figure.* 4-b, panel (b), Na⁺ with its first shell, as a small picture.
  - *Labels.* None.
- **Text alternative.** A sodium ion with the four water molecules around it.
- **Notes.** So the third wave can start, with modest hopes. If you simulate a salt without data,
  expect its diffusivities to be wrong by about as much as here, 7 to 26%. Of the two, the family of
  the scaled model is the one to continue with for transport. The planning note had expected 20 to
  200 nanoseconds for each solution. It takes 270 to 610, and more for the friction between the
  ions, which comes back in Spike 5b. Two jobs remain. Someone has to explain the missing 19% of the
  viscosity on a liquid that is well known. And before anyone simulates a pore, the charges of the
  wall need a test on something that looks more like a protein.

  *Report: Spike 4, Discussion and Consequences for the replan.*
- **As registered.** The verdict has four statements, and each after the first holds under the
  condition *held by a kernel call at each poll*:

  "Colab is usable unattended (G0 passes), held by a kernel call at each poll".

  "A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1
  mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed".

  "Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with unscaled ions:
  *not calibrated*".

  "*distorts*".

  Rulings of the author. 22 December 2026: the scaled model is Madrid-Transport, and the budget is
  110 hours of a T4. 23 December 2026: "Confirm all" for three rulings that had been taken on the
  author's behalf, "Raise to 240 units" for the budget, and "No, I touched neither" about the two
  lost runtimes.
- **From.** *Consequences for the replan*. Table S.1. *The open decisions*, numbers 10 and 11.
  Appendix A, *Spike 4*.

## Spike 5a: a model that respects equilibrium

### 5a-01 · problem

- **Title.** Without a voltage, the ions of ePNP-NS are not in equilibrium
- **Text.** When nothing drives the ions, adding one more must cost the same free energy everywhere
  in the pore. In ePNP-NS this cost varies for Na⁺ by a third of the thermal energy RT, because its
  diffusivities and mobilities were fitted to separate measurements. Buffers and further salts need
  a model that has an equilibrium.
- **Visual.**
  - *Figure.* D5a-01.
  - *Shows.* An upright pore between two equal reservoirs at 0 mV. Beside it, at the same height,
    the electrochemical potential of Na⁺, a straight line at equilibrium and with a dip inside the
    pore for ePNP-NS.
  - *Labels.* "0 mV", "same salt on both sides", "free energy to add one Na⁺: its electrochemical
    potential", "at equilibrium: the same everywhere", "ePNP-NS: varies by 0.32 RT".
  - *Corner.* "Schematic"
- **Text alternative.** An upright pore between two equal reservoirs without a voltage. Beside it, a
  straight line shows the free energy of a sodium ion at equilibrium, and a second line for ePNP-NS
  departs from it inside the pore.
- **Notes.** Leave a pore between two identical reservoirs, switch the voltage off, and nothing
  should happen. The ions still arrange themselves near the charged wall, but the energy it costs to
  add one more has to be the same everywhere. Otherwise they would move. In ePNP-NS it is not the
  same. How fast an ion diffuses and how fast it drifts in a field were fitted to two kinds of data.
  Einstein showed that at equilibrium the two are tied together, and in the fits this holds only for
  very dilute salt. You would hardly notice it in the current. But the ions stand in the wrong
  places, and a chemical equilibrium built on top of that would be wrong as well.

  *Report: Spike 5a, Motivation.*
- **From.** *Motivation*. *Results*, *The electrochemical potentials become uniform* (0.32 RT at 0.1
  M). *Discussion*, *What the criteria do and do not test*, last paragraph.

### 5a-02 · idea

- **Title.** We derived every driving force from one free energy
- **Text.** The free energy contains the ions, their size and the polarised water. From it follow
  the flux of each ion and the force on the water. Diffusivity and mobility are now tied together,
  and an ion pays for entering a strong field. We call this the consistent model.
- **Equation.** (5a.3)
  $$\mathbf{J}_i = -\mu_i c_i\nabla\tilde\mu_i + c_i\mathbf{u}$$
  - $\mathbf{J}_i$ → "flux of an ion"
  - $-\mu_i c_i\nabla\tilde\mu_i$ → "it moves down its electrochemical potential"
  - $c_i\mathbf{u}$ → "it is carried by the water"
- **Visual.**
  - *Figure.* D5a-02, simplified.
  - *Shows.* A box for the free energy at the left, from which three arrows lead to three small
    drawings, one for each change. The equation stands above them, large.
  - *Left out.* The pore at the right, and the tests.
  - *Labels.* "one free energy", "diffusion follows from the mobility", "an ion pays to enter a
    strong field", "the force on the water comes from the same energy".
  - *Corner.* "Schematic"
- **Text alternative.** One box, the free energy, leads to three changes of the model: diffusion
  that follows from the mobility, a cost for an ion in a strong field, and a force on the water that
  belongs to the same energy.
- **Notes.** The remedy is to stop writing the equations one by one. If all forces come from one
  energy, the model must have an equilibrium, and at zero voltage it can have no other steady state.
  The formula says it in one line. An ion moves down the slope of its electrochemical potential and
  is carried along by the water. If the potential is flat and the water stands still, nothing moves.
  Two things are new compared with ePNP-NS. We take the diffusivity from the mobility. And we add
  the energy that an ion pays in a strong field, because it takes the place of water that the field
  had polarised. The water feels the matching force.

  *Report: Spike 5a, Theory.*
- **From.** *Theory*, Eqs. (5a.1) to (5a.6). *Motivation*, third paragraph.

### 5a-03 · result

- **Title.** The consistent model brings the ions close to equilibrium
- **Text.** Tying diffusivity to mobility reduces the variation of the electrochemical potential of
  Na⁺ from 0.32 to 0.022 RT, and the cost of entering a strong field brings it below 0.01 RT. A
  finer mesh does not help ePNP-NS, so its variation belongs to the model. The solver reaches 150 mV
  in exactly as many steps as for ePNP-NS.
- **Visual.**
  - *Figure.* S5a-2, the panel for 0.1 M.
  - *Shows.* The variation for the three models against the size of the triangles at the wall, on a
    logarithmic axis, with our limit.
  - *Left out.* The panel for 1 M, the diamonds for the working mesh and the difference between open
    and filled symbols.
  - *Labels.* "variation of the electrochemical potential of Na⁺, RT", "size of the triangles at the
    wall, nm (finer to the right)", "ePNP-NS: 0.32", "diffusivity tied to mobility: 0.022",
    "consistent model: 0.0049", each at the finest mesh, "our limit: 0.01".
- **Text alternative.** Three nearly flat lines on a logarithmic axis. ePNP-NS lies at 0.32, the
  model with only the diffusivity tied to the mobility at 0.022, and the consistent model below the
  limit of 0.01, falling to 0.005 on the finest mesh.
- **Notes.** At equilibrium this number should be zero, so lower is better. The top line is ePNP-NS.
  It is flat, which means that no refinement of the mesh will cure it. The middle line shows what
  happens if you only tie diffusion to mobility. That is by far the largest step. The bottom line is
  the full consistent model. A small remainder is left there, and it still shrinks on finer meshes.
  We had asked whether the new terms would upset the solver. They did not. Along the whole path in
  voltage it needed exactly the same number of steps as for ePNP-NS.

  *Report: Spike 5a, Results.*
- **From.** *Results*, *The electrochemical potentials become uniform*, Table 5a.3 and Figure S5a-2;
  *Newton's method does not notice the difference* (45 iterations at 0.1 M and 42 at 1 M).

### 5a-04 · result

- **Title.** At the sharp rims of the pore a small flow remains
- **Text.** At equilibrium the water should stand still. On a mesh a small residual flow remains in
  both models, and refining removes it more slowly in the consistent one. The cause is a force at
  the sharp rims, where the permittivity jumps. The flow stays below a thousandth of that at +50 mV,
  and a smooth transition removes the trend.
- **Visual.**
  - *Figure.* 5a-b, with the ratio of I5a-1.
  - *Shows.* Left, large: the map of the force around one rim. Right: the flow of the consistent
    model over that of ePNP-NS against the size of the triangles, with our limit of 3.
  - *Left out.* The shares of 98.5% and 15%, the other measures and models of I5a-1, and 1 M. The
    working mesh is left out as well, because its triangles at the wall have the same size, 0.05 nm,
    as those of another mesh. The smooth transition has two points only, and no line joins them.
  - *Opens on.* The sharp rim.
  - *Controls.* "Rim": "sharp", "smooth transition". It changes the map and the points at the right.
  - *Labels.* "force that drives the residual flow", "membrane", "inside the pore", "0.1 nm",
    "residual flow, consistent model over ePNP-NS", "size of the triangles at the wall, nm (finer to
    the right)", "our limit: 3", "run afterwards, exploratory" at the finest mesh.
  - *Corner.* "Map: illustration solved for the report"
- **Text alternative.** A map around the corner between the pore and the face of the membrane. With
  a sharp rim a strong force sits on the corner, and with a smooth transition it is weaker and
  spread along the wall. Beside it, the ratio of the residual flows rises from 1.24 to 2.63 as the
  triangles shrink at a sharp rim. With the smooth transition it is about 0.9 at both points.
- **Notes.** The equations have a state without flow, but a computer solves them on triangles, and a
  small error is left. That is true of ePNP-NS as well. Look at the points on the right. The finer
  the mesh, the larger the flow of the consistent model becomes in comparison. We had allowed a
  factor of 3, and it stays below that on the meshes we had planned. A still finer one gives 2.63,
  so one or two levels further it would probably fail. The map shows why. The field grows without
  limit at a sharp corner, and the new term contains its square. If the permittivity changes
  smoothly across the wall, the trend is gone, on the two meshes that we solved. For ordinary use
  this hardly matters.

  *Report: Spike 5a, Results and Discussion.*
- **From.** *Results*, *The water comes to rest as the mesh is refined* and Figure S5a-1.
  *Discussion*, *How good is the limit of three?* and Figure 5a-b. *The open decisions*, number 2.
  *Consequences for the replan*, second item.

### 5a-05 · result

- **Title.** The current stays, but less water and less salt pass
- **Text.** Between equal reservoirs the current through the charged pore changes by less than 1%,
  and the water flow falls by 4 to 12%. Between unequal ones the consistent model carries 24% less
  salt than ePNP-NS. With one mobility for each ion it cannot match the diffusion of the salt as
  well. Spike 5b adds what is missing.
- **Visual.**
  - *Figure.* D5a-05.
  - *Shows.* Horizontal bars for the change from ePNP-NS, with a small drawing of the pore beside
    each group: equal reservoirs under a bias, and unequal reservoirs without a wall charge.
  - *Labels.* "change from ePNP-NS, %", "charged pore, equal reservoirs", "current: within 0.8%",
    "water flow at 0.1 M: −4 to −6%", "water flow at 1 M: −12%", "uncharged pore, 1 M against 0.15
    M", "salt flux: −24%".
- **Text alternative.** Bars for the change from ePNP-NS. The current stays within 0.8%. The water
  flow falls by 4 to 6% at 0.1 M and by 12% at 1 M. The salt flux between unequal reservoirs falls
  by 24%.
- **Notes.** What does this do to the quantities we care about? Between equal reservoirs the current
  is safe, and the transport number moves by only about 0.01. The water flow drops, most likely
  because more of the sodium now sits directly at the wall, where the water is held back. The last
  bar is the price. A salt in water has three transport properties: how well it conducts, how the
  current is shared, and how fast the neutral salt diffuses. With one mobility for each ion you can
  get two of them right. We lose the third, and between these unequal reservoirs the current fell
  too, by 4.4%. Mind that this compares two models. No measurement entered, so it does not tell
  which of them is closer to the truth.

  *Report: Spike 5a, Results and Discussion.*
- **From.** *Results*, *The current hardly changes, and the flow does*, Table 5a.4; *The salt flux
  between unequal reservoirs falls*. *Discussion*, *A loss of salt flux, but relative to what?*

### 5a-06 · conclusion

- **Title.** The next electrolyte model can be built on one free energy
- **We found.** The consistent model comes close to equilibrium, solves as easily as ePNP-NS and,
  between equal reservoirs, keeps its current to within 1%.
- **May be planned.** The consistent model, in the form in which the program solves its equations
  today.
- **Main reservation.** The residual flow at zero voltage meets our limit on the planned meshes. One
  or two levels further it would probably exceed it, because of the sharp rims.
- **Visual.**
  - *Figure.* 5a-b, the map of the sharp rim, as a small picture.
  - *Labels.* None.
- **Text alternative.** A dark spot of strong force at the sharp corner of a pore.
- **Notes.** This is the foundation of the first wave, and it holds. Three things go into the plan.
  The program should build its own terms, because our prototype computed some of them twice.
  Somebody has to decide what to do about the rims, if equilibrium itself matters: a smooth
  transition, a rounded edge or a finer mesh just there. And the comparison with experiments needs
  another quantity. The plan had listed the conductance and the transport number, and those hardly
  tell the two models apart. A measured water flow could. One limit to keep in mind: we did not ask
  whether the new model agrees better with experiments. Being consistent does not make it accurate.

  *Report: Spike 5a, Motivation and Consequences for the replan.*
- **As registered.** Verdict: "sound". By the brief this is the outcome when "S1, S2, S3, G2, G3 and
  N1 hold. Wave 1 plans Phase A's free-energy model on the kernel's present formulation, and Spikes
  5b and 5c build on C."

  Rulings of the author: none.
- **From.** *Consequences for the replan*. *Motivation*, last paragraph. Table S.1. *The open
  decisions*, numbers 2 and 7. Appendix A, *Spike 5a*.

## Spike 5b: friction between the ions

### 5b-01 · idea

- **Title.** Na⁺ and Cl⁻ slow each other down when they pass
- **Text.** A field pulls the two ions in opposite directions, and they rub against each other. When
  salt diffuses they travel together and do not rub against each other. The consistent model lacks
  this friction, so it carried less salt than ePNP-NS. The coupled-flux model adds it. The strength
  of the friction is a stand-in, taken from the fits of ePNP-NS.
- **Equation.** (5b.1)
  $$-\frac{c_+}{RT}\nabla\tilde\mu_+ = \frac{\mathbf{N}_+}{\mathcal{D}_+} + \frac{\xi}{\langle c\rangle}\left(c_-\mathbf{N}_+ - c_+\mathbf{N}_-\right)$$
  - $-\frac{c_+}{RT}\nabla\tilde\mu_+$ → "force that drives Na⁺"
  - $\mathbf{N}_+/\mathcal{D}_+$ → "friction with the water"
  - $\frac{\xi}{\langle c\rangle}(c_-\mathbf{N}_+ - c_+\mathbf{N}_-)$ → "friction with Cl⁻, zero
    when both move together"
- **Visual.**
  - *Figure.* 5b-b.
  - *Shows.* The two situations side by side, each with its bar for the resistance.
  - *Labels.* "in a field", "down a gradient of salt", "friction between the ions", "friction with
    the water", "no friction between the ions", "resistance to the current at 1 M: 26% is friction
    between the ions (stand-in)".
  - *Corner.* "Schematic"
- **Text alternative.** On the left Na⁺ and Cl⁻ move in opposite directions in a field, and a spring
  between them holds both back. On the right they move side by side down a gradient of salt, and
  nothing holds them back but the water. A bar gives 26% as the share of the friction between the
  ions at 1 M.
- **Notes.** The last spike ended with a quarter of the salt flux missing. Here is the physical
  reason. In a salt solution three pairs can rub: sodium and water, chloride and water, and sodium
  and chloride. The third pair matters only when the two ions pass each other. So a solution
  conducts less well than the diffusion of its ions would suggest. The formula balances the force on
  sodium against the two frictions. The last bracket is zero when both ions move at the same speed.
  The question was whether our program can solve this. Each flux now depends on both ions, and the
  program was designed for one at a time. What the true strength of the friction is, we did not ask.

  *Report: Spike 5b, Motivation and Theory.*
- **From.** *Motivation* and Figure 5b-b. *Theory*, *A balance of forces*, Eq. (5b.1), and *The
  three coefficients*.

### 5b-02 · result

- **Title.** With the friction, the salt flux returns to that of ePNP-NS
- **Text.** At the voltage where no current flows, the consistent model carries 21.9% less salt than
  ePNP-NS, while the coupled-flux model matches ePNP-NS to within 0.01%. The 24% of Spike 5a is this
  loss without an applied voltage. The agreement is built into the stand-in, so it shows that we
  assembled the equations correctly, not that they are true.
- **Visual.**
  - *Figure.* D5b-04.
  - *Shows.* Three bars for the salt flux as a share of that of ePNP-NS, beside a small uncharged
    pore between a reservoir at 1 M and one at 0.15 M.
  - *Labels.* "salt flux, % of ePNP-NS", "ePNP-NS", "consistent model: −21.9%", "coupled-flux model:
    the same within 0.01%", "1 M", "0.15 M", "no current flows".
- **Text alternative.** Three bars for the salt flux through an uncharged pore. That of the
  consistent model is 21.9% lower than that of ePNP-NS. That of the coupled-flux model is as high as
  that of ePNP-NS.
- **Notes.** The friction does what it should. Equilibrium survives as well: the coupled-flux model
  is as close to it as the consistent one, and the solver takes the same number of steps. But be
  careful with the word agreement. We chose the strength of the friction so that a bulk solution
  behaves as in ePNP-NS, so the salt flux had to come back unless we had made a mistake. There is
  one real prediction. In the cloud at a charged wall there is hardly any chloride to rub against,
  so sodium should move more freely there. In our charged pore at 0.1 molar this raises the current
  by 6.4%. Whether nature does the same is an open question.

  *Report: Spike 5b, Results and Discussion.*
- **From.** *Results*, *The coupled model keeps the equilibrium and the solver's path*; *It restores
  the salt flux*; *A charged pore conducts better at low salt*, Table 5b.1. *Discussion*, *Is the
  enhanced conduction near the wall real?*

### 5b-03 · result

- **Title.** On a coarse mesh, a little extra diffusion rescues the solve
- **Text.** Where the mesh is coarser than the ion cloud, Cl⁻ falls below zero and the solve stops.
  Stabilisation adds some diffusion. It was made for one equation, and here two are coupled. Applied
  to each ion by itself it still worked. It needed an exact wall distance that the program does not
  have, and its currents are not accurate.
- **Visual.**
  - *Figure.* A5b-1, animation, with the mesh of 5b-a.
  - *Shows.* The concentration of Cl⁻ along the wall without and with stabilisation, side by side,
    while the wall charge rises to −0.12 C/m² and then the bias to +50 mV. The left curve stops at
    −0.08 C/m². A small picture shows one triangle of 1.0 nm beside the reach of the ion cloud.
  - *Left out.* The fine mesh of 5b-a.
  - *Opens on.* The frame at −0.08 C/m², where the left solve stops.
  - *Controls.* "Play", and a slider "step" over the solved frames. Its last two steps change the
    bias and not the wall charge, so the values of both stand beside it.
  - *Labels.* "without stabilisation", "with stabilisation", "Cl⁻ near the wall, mol/L", "position
    along the wall, nm", "below zero: impossible", "the solve stopped here", "triangles of 1.0 nm at
    the wall", "ion cloud: 0.43 nm", "wall charge" and "bias", each with its value in the frame.
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** Two curves of the concentration of Cl⁻ along the wall. As the wall charge
  rises, the one without stabilisation dips below zero near a mouth, and the solve stops at −0.08
  C/m². The one with stabilisation stays positive up to −0.12 C/m².
- **Notes.** Press play. The wall becomes more negative, chloride is pushed away from it, and its
  concentration has to drop steeply. The triangles are about twice as wide as the cloud, so the
  solver cannot follow the drop and overshoots below zero. That is impossible, and the program
  stops. The classical remedy adds a little diffusion, where the mesh needs it. It was invented for
  one equation at a time. In our model the flux of each ion depends on both, and it was open whether
  the two would have to be stabilised together. Applied to each ion separately, it worked. We had
  fixed one such case beforehand. Two exploratory ones worked too with the term that acts along the
  drift. A second term, which acts across it, sometimes did harm.

  *Report: Spike 5b, Theory, Results and Discussion.*
- **From.** *Theory*, *Stabilisation*, and Figure 5b-a. *Methods*, *A supplied wall distance*.
  *Results*, *It also rescues the solve*, Figures S5b-2 and A5b-1. *Discussion*, *How far does the
  rescue reach?* and *A converged solution is not an accurate one*.

### 5b-04 · result

- **Title.** Each step of the solver takes 2 to 4 times as long
- **Text.** The solver approaches a solution in repeated steps, called Newton steps. Without
  stabilisation, one step of the coupled-flux model takes 2 to 4 times as long as one of ePNP-NS.
  The consistent model already accounts for about two thirds of the extra time. Nearly all of it
  goes into evaluating integrals over the triangles of the mesh.
- **Visual.**
  - *Figure.* I5b-1, simplified.
  - *Shows.* The time of each step as a dot and the median as a line, for the three models, with the
    ratio of the medians to ePNP-NS beside each.
  - *Left out.* The first run, which was unsteady, the choice of the reference, and the table of
    ratios.
  - *Opens on.* The base pore without stabilisation, second run.
  - *Controls.* "Pore": "base pore, 0.1 M", "long pore, 0.5 M". "Stabilisation": "none", "both
    terms".
  - *Labels.* "seconds for one step", "ePNP-NS", "consistent model", "coupled-flux model", "times as
    long as ePNP-NS", "timed after the independent check, exploratory".
- **Text alternative.** The seconds that one step takes, for three models. On the base pore without
  stabilisation the coupled-flux model takes 2.4 times as long as ePNP-NS. With both terms of the
  stabilisation it takes nearly 6 times as long.
- **Notes.** The number of steps is the same as before, but each one is slower. Compared with the
  consistent model the friction itself adds only 20 to 40%. The coupling brings no new unknowns, so
  solving the linear system takes as long as before. What takes time is computing the integrals on
  every triangle. The timings are uneven. Our first run was unsteady, so we repeated it after the
  independent check, and you see the second run here. If you switch both terms of the stabilisation
  on, a step takes about 6 times as long as in ePNP-NS. We do not recommend that. Normal runs need
  no stabilisation, and in an emergency one term is enough.

  *Report: Spike 5b, Results and Consequences for the replan.*
- **From.** *Results*, *The cost*, Table 5b.2. *Consequences for the replan*, first and second
  items. The caption of Table 5b.2, for the two runs.

### 5b-05 · conclusion

- **Title.** The friction can be planned, with work to make it faster
- **We found.** Friction between the ions restores the salt flux, and each ion can be stabilised by
  itself.
- **May be planned.** The coupled-flux model with the present stabilisation. The author accepted its
  cost, if the plan contains work to reduce it.
- **Main reservation.** The strength of the friction is a stand-in, and every rescue on a coarse
  mesh used an exact wall distance that the program does not have.
- **Visual.**
  - *Figure.* 5b-b, the left panel, as a small picture.
  - *Labels.* None.
- **Text alternative.** Two ions that move apart, with a spring between them.
- **Notes.** The plan had made this step conditional: only if it can be solved. On the cases that we
  ran, it can. No new method is needed that treats the two equations together. We asked the author
  whether a step that is 2 to 4 times slower is acceptable, and the answer was yes, with a work item
  to reduce it. The strength of the friction should come from measured data: the conductivity, the
  transport number and the diffusivity of the salt. Spike 4 tried to simulate it, and its two force
  fields gave different values. A salt with a divalent ion, such as calcium chloride, was not tried,
  and there the equations might behave less well.

  *Report: Spike 5b, Discussion and Consequences for the replan.*
- **As registered.** Verdict: "stabilised per species". By the brief this is the outcome when R1,
  R2, R3 and N1 hold and "P passes T1 and T2. v1's per-species operators serve, fed the model's own
  diffusivity and wind." T4 held as well.

  Rulings of the author. 22 December 2026, on the wall distance of the long pore: "Exact wall
  distance (Recommended)". 23 December 2026, on the cost of a Newton step: "Acceptable, plan a cost
  item".
- **From.** *Consequences for the replan*. *Discussion*, *What was not tested*. Table S.1. *The open
  decisions*, numbers 9 and 10. Appendix A, *Spike 5b*.

## Spike 5c: further ions, buffers and their cost

### 5c-01 · problem

- **Title.** Every further species adds an unknown field to the model
- **Text.** Experiments contain a buffer that holds the pH, and often a second salt. Each new
  species has to be solved for at every point of the pore, and a buffer reacts as well. We asked
  what further species cost, whether two equations can describe a buffer, and what the consistent
  model costs when it is built well.
- **Visual.**
  - *Figure.* D5c-01.
  - *Shows.* A charged pore with Na⁺ and Cl⁻, a further salt in another shape and the small species
    of a buffer. Three questions stand around it, each with a line to what it is about.
  - *Labels.* "Na⁺", "Cl⁻", "ion of a second salt", "buffer and protons", "What does a further
    species cost?", "Are two equations enough for a buffer?", "What does the consistent model
    cost?".
  - *Corner.* "Schematic"
- **Text alternative.** A pore that holds sodium and chloride, ions of a second salt, and the
  species of a buffer. Three questions around it ask for the cost of a further species, for a
  simpler description of the buffer and for the cost of the consistent model.
- **Notes.** An experiment is seldom done in pure sodium chloride. It contains a buffer, and often a
  second salt. The plan wants both, and later also proteins whose charge responds to the pH beside
  them. For the solver each species is one more concentration at every node of the mesh. How much
  work that is depends on the kind of species. A dilute one just travels through a solution whose
  properties it does not change. An ion of a second salt changes the viscosity, the permittivity and
  the mobilities of all the others, and then every equation depends on every ion. We did not test
  whether a computed pH is right, only the equations and their cost.

  *Report: Spike 5c, Motivation and Theory.*
- **From.** *Motivation*. *Theory*, *Why cost depends on the kind of species*.

### 5c-02 · result

- **Title.** Further species and the consistent model are affordable
- **Text.** A dilute species makes a Newton step about a quarter longer. One ion of a second salt
  adds half a step, and two add 1.2 to 1.3 steps. The consistent model, built so that nothing is
  computed twice, takes about three times as long as ePNP-NS. The further species were timed with
  ePNP-NS.
- **Visual.**
  - *Figure.* S5c-1.
  - *Shows.* Two groups of bars with their limits: four bars for further species, over ePNP-NS with
    two ions, and one for the consistent model over ePNP-NS. All are for the working mesh and the
    direct solver.
  - *Left out.* The finest mesh, the iterative solver, ClyA, the ratio to ePNP-NS with its own
    dielectric forces, and the quartiles.
  - *Labels.* "time of a step over that of ePNP-NS with two ions", "one dilute species: 1.24", "two
    dilute species: 1.49", "one ion of a second salt: 1.51", "two ions of a second salt: 2.33",
    "consistent model: 2.70", "our limit".
- **Text alternative.** Bars for the time of one step over that of ePNP-NS with two ions. One dilute
  species takes 1.24, two take 1.49, one ion of a second salt 1.51, two such ions 2.33 and the
  consistent model 2.70. Each bar ends below its limit.
- **Notes.** All bars stay below the limits that we had set. A second salt that shares an ion with
  the first, such as potassium chloride with sodium chloride, brings one new ion. Only a salt that
  shares none brings two. Now the last bar. The prototype of Spike 5a had been much slower, partly
  because it computed some terms twice. Built properly it takes 2.7 times as long as ePNP-NS. The
  independent check measured 2.83 against our limit of 3, and by its fastest times even 3.04. So
  plan for three times and not for less. Please do not multiply these numbers with each other or
  with those of Spike 5b. Each one was measured by itself.

  *Report: Spike 5c, Results and Discussion; Summary.*
- **From.** *Results*, *A dilute species costs a quarter of a Newton step and a further ion at least
  half*, Table 5c.2; *The consistent model costs about three times ePNP-NS*, Table 5c.5.
  *Discussion*, *How firm are the costs?* *Consequences for the replan*, first item. *Summary*, the
  paragraph after Table S.1.

### 5c-03 · idea

- **Title.** Two sums that no reaction can change describe the buffer
- **Text.** A buffer is an acid that can split into its base and a proton. With the hydroxide of the
  water that makes four species. Reactions turn them into one another but leave two sums alone, the
  total buffer and the excess of protons. If the reactions are fast, solving for these two is
  enough.
- **Equation.** (5c.5)
  $$\nabla\cdot\left(\mathbf J_\mathrm{HB}+\mathbf J_\mathrm B\right) = 0,\qquad \nabla\cdot\left(\mathbf J_\mathrm H-\mathbf J_\mathrm{OH}+\mathbf J_\mathrm{HB}\right) = 0$$
  - $\mathbf J_\mathrm{HB}+\mathbf J_\mathrm B$ → "flux of the total buffer"
  - $\mathbf J_\mathrm H-\mathbf J_\mathrm{OH}+\mathbf J_\mathrm{HB}$ → "flux of the excess protons"
  - $\nabla\cdot(\ldots)=0$ → "nothing is made or lost on the way"
- **Visual.**
  - *Figure.* 5c-a, simplified.
  - *Shows.* The two reactions with the proton that they share, and two frames around the species
    that belong to each sum.
  - *Left out.* The table of what each reaction adds.
  - *Labels.* "acid, HB", "base, B", "proton, H⁺", "hydroxide, OH⁻", "total buffer", "excess of
    protons".
  - *Corner.* "Schematic"
- **Text alternative.** An acid splits into a base and a proton, and water into a proton and
  hydroxide. One frame joins acid and base as the total buffer. Another joins the proton, the
  hydroxide and the proton bound in the acid as the excess of protons.
- **Notes.** This trick is well known from microfluidics. Take the total buffer, acid and base
  together. When an acid gives away its proton, one form becomes the other, and the sum stays the
  same. The same is true of the excess of protons if you also count those that are bound to the
  buffer. So the reactions drop out of these two equations, and that holds at any speed. The second
  step needs an assumption. If the reactions are fast compared with the journey through the pore,
  the pH and the total tell you all four concentrations. This saves two fields, and you need no rate
  constants, which are often unknown. But is the assumption true in a pore a few nanometres long?

  *Report: Spike 5c, Theory.*
- **From.** *Theory*, *A buffer and its reactions* and *From four equations to two*, Eqs. (5c.1) to
  (5c.6), and Figure 5c-a.

### 5c-04 · result

- **Title.** In this pore the buffer passes almost without reacting
- **Text.** We also solved a model that follows each reaction at its real rate. For 10 mM of an
  acetate-like buffer its pH lies close to that without any reaction. The two equations, which
  assume fast reactions, miss the fluxes of total buffer and excess protons by 16 to 19%. In 6 nm
  the ions cross before they can react.
- **Visual.**
  - *Figure.* A5c-1, animation.
  - *Shows.* The pH along the axis for the three models while the bias goes from −100 to +100 mV.
  - *Left out.* The lower curves for the difference, and the counts of iterations.
  - *Opens on.* +100 mV, standing still.
  - *Controls.* "Play", and a slider "bias" over the solved frames.
  - *Labels.* "pH on the axis", "position along the axis, nm", "inside the membrane", "two
    equations: fast reactions", "reactions at their real rate", "no reaction".
  - *Corner.* "Illustration solved for the report"
- **Text alternative.** Three curves of the pH along the pore, which is more acidic inside. At 0 mV
  they coincide. Under a bias the curve with the real reaction rate stays close to the one without
  reaction, and the two-equation model lies up to 0.15 lower inside the pore.
- **Notes.** At zero voltage all three curves coincide, as they must. The pore is more acidic than
  the reservoirs, because its negative wall attracts protons. Now move the bias. The two curves with
  and without reactions stay together, and the third moves away. The buffer behaves as if it did not
  react at all. The times explain it. At 100 millivolts a proton crosses the membrane in about one
  nanosecond and an acetate ion in about eight. A proton needs about 15 to meet a base, and an acid
  molecule more than a thousand to split. In the total current you would see only 0.23%. This is one
  buffer at one pH in one pore, so every other case needs its own estimate.

  *Report: Spike 5c, Theory, Results and Discussion.*
- **From.** *Results*, *In a pore of this length the buffer is not in equilibrium*, Table 5c.4,
  Figures S5c-2 and A5c-1. *Theory*, *When are the reactions fast enough?* *Discussion*,
  *Equilibrium or no reaction?*

### 5c-05 · conclusion

- **Title.** Further salts and a buffer can be planned, with new rules
- **We found.** Costs grow as hoped. The buffer's two equations failed one criterion, because the
  solver stops when a concentration falls slightly below zero.
- **May be planned.** Further species, the consistent model at three times the cost, and the two
  equations, which the author ruled "sound for planning".
- **Main reservation.** In the pore that we ran, the acetate-like buffer is far from equilibrium.
  The input files cannot describe further species yet.
- **Visual.**
  - *Figure.* 5c-a, the two reactions, as a small picture.
  - *Labels.* None.
- **Text alternative.** An acid that splits into its base and a proton.
- **Notes.** One result needs an explanation. We lowered the buffer in steps, and on the last step,
  to no buffer at all, the solver stopped. Its trial value was below zero by a few parts in a
  billion of the salt. By the rule that we had fixed, the buffer's equations then count as not
  sound. When we let the solver pass that point, it reached the correct solution in five steps. So
  the strict stop was at fault, on a path that ends at exactly zero. We did not change the rule
  afterwards. The author ruled that the equations are sound for planning. The plan needs a new rule
  for concentrations near zero, and it has to choose, for each buffer and pore, between fast and
  explicit reactions.

  *Report: Spike 5c, Results, Discussion and Consequences for the replan.*
- **As registered.** Part I, further species: "Scales".

  Part II, the buffer's two equations: "Not sound, by the brief's rule". After the independent
  check: "not sound, as registered, on Q3 alone".

  Part III, the cost of the consistent model: "Bounded".

  Ruling of the author, 23 December 2026, on how Part II counts for the planning of the first wave:
  "Sound for planning". The registered verdict is unchanged.
- **From.** *Results*, *One step fails*. *Discussion*, *Does the failed step condemn the two
  equations?* *Consequences for the replan*. Table S.1. *The open decisions*, numbers 1 and 3.
  Appendix A, *Spike 5c*.

## Closing

### C-01 · closing

- **Title.** What the plan can now count on
- **Text.** Each item can be planned in some form, and each has its reservation. The costs are
  relative to ePNP-NS and must not be multiplied with each other.
- **Table.**

  | Item | Spike | Conclusion |
  |---|---|---|
  | New electrolyte model | 5a | Sound, with a small residual flow at sharp rims |
  | Friction between the ions | 5b | Works at 2 to 4 times the cost of ePNP-NS without stabilisation; its strength is a stand-in |
  | Several salts | 5c | A dilute species costs a quarter of a step, one ion of a second salt half, two 1.2 to 1.3 |
  | Buffer | 5c | Two equations: failed one criterion, ruled sound for planning |
  | Cost of the new model | 5c | About three times ePNP-NS |
  | Motion of an analyte | 3 | Force from the empty pore for small, weakly charged spheres at low bias; no usable current |
  | Fast filter | 2, 2b | Corrected model with a margin at every threshold |
  | Gradient for design | 1 | Exact, for 0.67 of a solve |
  | Molecular dynamics | 4 | Affordable, and can run unattended; neither force field is accurate enough |

- **Visual.**
  - *Figure.* None. The table fills the slide.
- **Text alternative.** A table of nine items of the plan, each with its spike and its conclusion in
  one line.
- **Notes.** This is the whole talk on one page. The first five lines are the new physics of the
  first wave. The model that respects equilibrium works, it can take the friction, more salts and a
  buffer, and we know roughly what each of them costs. The next line is the motion of an analyte,
  where the shortcut gives some forces but no usable current. Then come the two levels of the design
  tool, a fast filter and an exact gradient. The last line is molecular dynamics, which we can
  afford but cannot yet trust to replace measurements. Every line has a reservation, and the report
  lists the most important one for each.

  *Report: Summary, Table S.1.*
- **From.** *Summary*, Table S.1 and the paragraph after it.

### C-02 · closing

- **Title.** Eleven decisions remain for the author
- **Text.** The spikes could inform these questions but not answer them. The numbers are those of
  the report, which explains each one.
- **Table.**

  | For the plan of | Number | Decision |
  |---|---|---|
  | The first wave | 1 | What to do when a concentration is zero or nearly zero |
  | The first wave | 2 | How to treat the sharp rims of the pore |
  | The first wave | 3 | Whether a buffer is in equilibrium or reacts explicitly |
  | The first wave | 4 | Which concentration sets the properties of a mixture |
  | The first wave | 5 | For which charge, bias and pore the force may be estimated |
  | The design tool | 6 | How a pore is deformed, meshed again and rounded at its rims |
  | Not yet named | 7 | Whether experiments should include a measured water flow |
  | Not yet named | 8 | Which cost the consistent model must not exceed |
  | Not yet named | 9 | Whether coarse meshes should get a distance to the wall |
  | Not yet named | 10 | Where viscosity and friction of a new electrolyte come from |
  | Simulated pores | 11 | Which charges a simulated wall should carry |

- **Visual.**
  - *Figure.* None. The table fills the slide, in four groups, each with its first column written
    once.
- **Text alternative.** Eleven open decisions in four groups: five for the first wave, one for the
  design tool, four without a plan so far and one for simulated pores.
- **Notes.** You do not need all of these today. Five belong to the first wave and come up as soon
  as it is planned. I would point at the first one, because without a new rule no species can have a
  concentration of zero, and at the third, because in our pore the simple description of the buffer
  was wrong by up to 19%. Number 6 belongs to the design tool, and number 11 to the simulation of
  pores. For the four in between nobody has yet said which plan takes them. For several of them we
  make a suggestion in the report. For the cost limit in number 8, for example, we suggest 1.25
  times ePNP-NS with its own dielectric forces switched on.

  *Report: Summary, The open decisions.*
- **From.** *The open decisions*, the introduction and numbers 1 to 11.

### C-03 · closing

- **Title.** The new parts have never been run together
- **Text.** Each spike tested one assumption by itself, on simple pores and mostly in NaCl. No spike
  compared a pore with an experiment.
- **Table.**

  | Not tested | Where we stand |
  |---|---|
  | The new parts together | Further species, the buffer and the gradient ran on ePNP-NS alone |
  | The filter and the estimated force against the new models | Their accuracy there is unknown |
  | Other salts and higher concentrations in molecular dynamics | KCl and 2 M were left out, and so was a wall made of protein |
  | Three dimensions | Nobody has solved a mesh in three dimensions |
  | An experiment on a pore | The validation remains a task of the planned phases |

- **Visual.**
  - *Figure.* None. The table fills the slide.
- **Text alternative.** A table of five things that no spike has tested, each with what follows from
  it.
- **Notes.** I want to end with what we do not know. Each part works by itself. But the buffer and
  the further salts were built on the old model, and so was the gradient. The reference pores for
  the fast filter and for the force came from the old model as well. So how well those two shortcuts
  do against the new one is an open question. The spikes also lean on each other. If something
  changes in the consistent model of Spike 5a, it has to be carried through 5b and 5c. And with the
  exception of the bulk properties in Spike 4, we compared calculations with calculations. The
  comparison with a real pore is still to come.

  *Report: What remains untested.*
- **From.** *What remains untested*, all four paragraphs.
