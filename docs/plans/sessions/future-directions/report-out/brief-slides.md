# Report-out — the slides, told from the new report: brief

**Status:** draft of the parent session, 25 December 2026, awaiting its independent review and the
author's approval. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

The author approved [the new report](paper/report.md) on 25 December 2026 and asked for the slides
to follow it. This brief asks for a new, shorter deck that tells the report's story in its language
and with its figures. It replaces [brief-storyboard.md](brief-storyboard.md) and the parts of
[brief-stage-2.md](brief-stage-2.md) on the slides. The science does not change: no spike is run,
nothing is solved anew and no verdict is touched.

## What the author decided

| Question | The author's answer |
|---|---|
| Length, now 73 slides | "About 45 slides" |
| Wording of a result slide | "Finding, then meaning" |
| Equations | "One key equation a spike" |
| Notes | "What to say aloud" |
| From the remarks of 23 December 2026, still in force | "highly intuitive visuals, with interactivity where is makes sense and with only the essential text needed to understand what we see"; for each spike the problem, the proposed solution, the results and a conclusion, in numerical order |

The audience is as before: the author, and a master's student in physics or biochemistry who has
read neither the report nor the spikes.

## What is wrong with the present deck

Many slides explain how a test was scored before they say what was learned about the pore. "Both
repairs clear every scored group's floor" and "with one near-best pore counted" are true, and a
viewer cannot use them. The codes (v1, W2, V3), the four short numbered points on each slide and
the separate parts for Spikes 2 and 2b add to this. The new deck leaves the scoring to the report.

## How a slide should sound

The author chose this example. It is the standard for every result slide:

> **A hard threshold loses some of the best pores**
>
> [figure]
>
> We asked the 1D model for the most cation-selective pores that still conduct at least as well as
> the median. A small error in the conductance is enough to push a good pore below that line. For
> radii of 1 nm and above the model kept 9 of the 12 best.

- **The title states the finding** in at most 12 words, as a sentence. It is no stronger than the
  report's own statement, or the text below restores what it leaves out.
- **The text** is one to three full sentences, at most 60 words, that give the reason or the
  consequence. It is a short paragraph, not numbered points. Many slides need fewer words.
- **A criterion, a limit or a count of cases** stands on a slide only where it decides the outcome.
- **The language is the report's:** the rules under *How the text should sound* in
  [brief-paper.md](brief-paper.md) hold, and so does its table of plain names. No code of a model or
  a criterion stands on a slide. A spike is named by its number and its subject.
- **A term of numerical methods** (adjoint, mesh, Newton step, stabilisation) gets a few plain words
  where it first appears.

**The notes** are what a presenter says: natural sentences to be spoken, 60 to 130 words, which is
half a minute to a minute. They do not read the slide out. They end with a line that names the
section of the report with the details, such as *Report: Spike 5a, Results*. On a conclusion slide
a separate paragraph, headed *As registered*, follows with the verdict and any ruling of the author
word for word, from the report's Appendix A. It is not spoken and not counted.

**The key equation** stands on the solution slide of its spike, large, and each term carries a label
in plain words. Its symbols are the report's, and a small line gives its number there. No other
slide shows an equation.

| Spike | Equation of the report | What the labels say |
|---|---|---|
| 1 | The second part of (1.3) | The direct effect of a parameter, and the adjoint state times the change of the equations |
| 2, 2b | The second part of (2.5) | The lumen and the two mouths in series, for one ion |
| 3 | (3.2) | The friction of the sphere times the water's velocity plus the drift in the field |
| 4 | (4.1) | The slope of the mean-square displacement, and the correction for the small box |
| 5a | The first part of (5a.3) | The ion moves down its electrochemical potential, and is carried by the water |
| 5b | The first part of (5b.1) | The driving force, the friction with the water and the friction with the other ion |
| 5c | (5c.5) | The two sums that a reaction cannot change: total buffer and excess protons |

## The deck, slide by slide

The plan has 47 slides. The writer may merge, split or reorder within a spike, and may choose
another figure where it tells the point better. The deck has between 42 and 50 slides. Identifiers
with a `D` or an `I` are the present deck's drawings and interactive figures; the others are the
report's figures.

| Part | Slides | What they show, in order, with the first candidate for the visual |
|---|---|---|
| Opening | 3 | What nanopnp computes (D0-01). What a solution looks like, on the real pore (G3, with the pore of G1). What the plan needs to know and which spike asks it (D0-03) |
| Spike 1 | 5 | The problem: many parameters, one current (1-a). The idea: one backward solve, with the equation (D1-02). The gradient agrees with small changes and with pores meshed afresh (S1-2). Where the wall matters most (A1-1). Conclusion |
| Spikes 2 and 2b | 9 | The problem: too many candidates for the full model (D2-01, 2-a). The idea: a pore as resistors, with the equation (D2-02). It ranks wide, charged pores wrongly (S2-1 or I2-1). Why: the counter-ions spill out of the mouth (A2-1). Two corrected mouths (2-b). Both rank new pores well (S2b-1). A hard threshold loses good pores and a margin keeps them (D2b-07). The outcome depends on how exact the reference is taken to be (S2b-2). Conclusion with the author's choice |
| Spike 3 | 5 | The problem: one solve for each position (3-a). The idea: read the force from the empty pore, with the equation (3-b). The force holds for small spheres (S3-1 or I3-1). The current does not, because of the ion cloud (S3-2). Conclusion |
| Spike 4 | 7 | The problem: properties that nobody has measured (D4-01). The simulated system (4-b turning, 4-a). From a trajectory to a property, with the equation (4-e). Neither force field is calibrated (S4-1). What it costs (S4-2). A wall of whole charges gathers more ions (4-c, S4-3). Conclusion |
| Spike 5a | 6 | The problem: at zero bias the ions are not in equilibrium (D5a-01). The idea: one free energy, with the equation (D5a-02). The potentials become uniform (S5a-2). A small flow remains at the sharp rims (5a-b, I5a-1). What changes under a bias (D5a-05). Conclusion |
| Spike 5b | 5 | The problem and the idea: ions drag each other, with the equation (5b-b). The salt flux returns (D5b-04). On a coarse mesh stabilisation rescues the solve (A5b-1, 5b-a). What a step costs (S5b-1 is not needed; I5b-1). Conclusion |
| Spike 5c | 4 | What further ions and the consistent model cost (S5c-1). The idea: two equations for a buffer, with the equation (5c-a). In this pore the buffer has no time to react (A5c-1). Conclusion, with the one criterion that failed and the author's ruling |
| Closing | 3 | The conclusions together (Table S.1, in one short line for each item). The eleven open decisions, grouped by who decides. What remains untested |

**Seven things have to be on the slides themselves,** and not only in the notes:

1. The original 1D model failed its test.
2. The corrected model that the author chose fails for radii of 1 nm and above with the hard
   threshold, and with the smaller errors that we measured neither corrected model passes
   everything.
3. The current of an analyte cannot be had from the empty pore at any size, and the force only for
   small, weakly charged spheres at low bias.
4. Neither force field reproduces NaCl within the tolerances.
5. The consistent model keeps a small spurious flow at sharp rims, and transports about a quarter
   less salt between unequal reservoirs until the friction is added.
6. The strength of the friction in Spike 5b is a stand-in.
7. The buffer's two equations failed one criterion and were ruled "sound for planning" by the
   author, and in the case that we ran the buffer is far from equilibrium.

A result that was obtained after the outcomes were known is called exploratory where it appears,
and an animation is called an illustration.

## The visuals

- **The picture carries the slide.** It takes at least half of the slide's area. A conclusion slide
  has a small picture that recalls the spike (a detail of one of its figures), beside three short
  statements: what we found, what may be planned, and the main reservation.
- **The figures are the report's** in style, names and colours: Na⁺ and Cl⁻ are the only purple and
  orange things, and each model keeps its colour. The present deck's drawings are brought to the
  same style. A figure made for a page is redrawn for a slide where its labels are too small: fewer
  panels, larger text, the same data.
- **All four animations** are used (A1-1, A2-1, A5b-1, A5c-1), and the 1 mol/kg box can be turned by
  hand. An interactive figure stays where a viewer would ask "what if", with at most two controls.
- **Text on a slide** is at least 22 px and a label at least 16 px, on a slide of 1280 by 720 px.
- **A small line in a corner** says *Schematic* for a drawing not to scale, and *Illustration solved
  for the report* where that holds. The word *registered* is dropped.
- **Data tables are copied unchanged** from `pages/data/` or `paper/page/data/`. A check compares
  their hashes, and compares each number in a slide's text or drawing with the report's.

## Who does what

| | The writer | The builder |
|---|---|---|
| Session | The report's writer (`session_01DnBK7gJXa4mmF5PJuxV4Jt`), Opus 5.6 at high effort | The builder of the report's figures and page (`session_01DnBK7bj2LEVCQwLwYXWMpk`), Opus 5.6 at high effort |
| Branch | `claude/report-slides`, from this branch | `claude/report-slides-build`, from this branch |
| Files | `slides/deck.md` | `slides/scripts/`, `slides/page/` |

- Everything new is in `report-out/slides/`. The present deck, the present report and the new report
  are read and not changed. The present deck's drawings and frame are copied from this branch,
  because only this branch has the repairs of the layout pass.
- **`slides/deck.md`** holds one entry for each slide: identifier, title, text, visual (its figure,
  what is left out, its opening state, its labels where they change), equation where there is one,
  a text alternative, notes, and *From*: the section, table or figure of the report that holds each
  statement and number. The report is the only source, so there is no separate list of sources. The
  deck says nothing that the report does not. If the writer finds the report wrong, that goes to the
  parent session.
- **The page** is one HTML file with the present deck's frame: arrow keys and buttons, an address
  for each slide, a panel for the notes and one for the text alternative, full screen. The words come
  from `deck.md` by script. It loads nothing from outside its own folder. The equations are set at
  build time, as on the report's page.
- Neither session opens a pull request, edits this brief or uses any cloud credential.

## The steps

1. The writer writes the whole `deck.md`. The builder starts at once with the frame, the style and
   the visuals that the table above names, and takes the words when they come.
2. One fresh Opus 5.6 agent at high effort checks `deck.md` against the report: every number and
   statement, the seven points above, and whether a master's student can follow each spike from the
   slides alone. The writer repairs, and the parent session confirms by reading the change.
3. The builder builds the deck and checks it in a browser at 1280 by 720 and 1920 by 1080 px: no
   text cut off or overlapping, nothing too small, every control working, no error and no request
   outside the folder.
4. The parent session looks at every slide once, lands the folder and puts the deck on a private
   artifact of its own.
5. The author reviews the whole deck. After the approval it takes the old one's place, and the
   parent session asks whether the superseded report, deck and scripts are removed from the branch.

There is no pilot and no further round of readers.
