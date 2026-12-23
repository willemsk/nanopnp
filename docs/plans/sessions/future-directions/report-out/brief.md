# Report-out of the future-directions spikes — stage 1, the written report: brief

**Status:** draft of 23 December 2026, awaiting an independent review and the author's approval.
Once approved, the approval is recorded here in a commit that precedes the writer's first commit,
and the file is not edited afterwards; later rulings go in `ruling-N.md` beside it. Planning only,
not normative requirements: `SPECIFICATION.md` always governs.

The spikes of [00-overview.md](../00-overview.md) each ran from a brief under
[spikes/](../spikes/), with marks registered before any solve and an independent check of the
result. This brief asks for one report that carries their results to the author's replan
([01-project-replan-input.md](../01-project-replan-input.md)). It covers the written report alone.
A second brief, written once the author has approved the report's text, covers the figures, an
explorable page and a set of slides.

## What the author decided

The author answered these on 23 December 2026, and the brief follows them.

| Question | The author's answer |
|---|---|
| Who the report is for | "Me, for the replan" |
| The companion to the written report | "Both, shared figures": an explorable page and HTML slides that share one set of figures |
| Where field pictures and animations come from | "Solve showcase cases anew": illustrations solved for the report, labelled as such |
| Who writes and who builds | "Fable 5.2 writes, Opus builds" |
| The animations | All four offered: "Ion cloud at the mouth", "pH through the pore", "Stabilisation rescue", "Sensitivity along the wall" |
| When to start | "Now, with open slots" for Spike 2b and Spike 4 |
| The order of the two stages | "Strictly in sequence": the author approves the full text before any figure is built |
| Where the page and the slides live | "Artifact plus source in repo" |

## The reader and the purpose

The reader is the author, who wrote nanopnp and the notes the spikes test. The report explains no
physics the notes already hold. It exists so that the author can decide, wave by wave, what the
replan may now build, at what risk, and what is still to be ruled. A reader who stops after the
front part must already know every verdict and every open decision.

## What stage 1 delivers

All three files go in this folder, on the writer's own branch.

1. **`report.md`**, the report, with a caption in place of each figure.
2. **`figures.md`**, the specification of every figure and animation that stage 2 builds.
3. **`sources.md`**, the table that traces every number of the report to a committed file.

Stage 1 builds no figure, runs no solve and judges nothing anew.

## The sources

The writer reads each spike's brief, report, check and rulings, and nothing else as evidence. A
session's messages, this brief's own summaries and the writer's memory are not sources.

| Spike | Report, on its branch at the commit | Brief, check and rulings, on this branch |
|---|---|---|
| 5a, the variational pair | `claude/spike-5a-consistent-pair` at `b7869d9` | [spike-5a-consistent-pair/](../spikes/spike-5a-consistent-pair/) |
| 5b, the coupled flux | `claude/spike-5b-coupled-flux` at `08427d0` | [spike-5b-coupled-flux/](../spikes/spike-5b-coupled-flux/) |
| 5c, species, buffer, assembly | `claude/spike-5c-species-buffer-cost` at `542fe70` | [spike-5c-species-buffer-cost/](../spikes/spike-5c-species-buffer-cost/) |
| 3, the open pore's fields | `claude/spike-3-open-pore-route` at `87110b6` | [spike-3-open-pore-route/](../spikes/spike-3-open-pore-route/) |
| 1, the adjoint gradient | `claude/spike-1-adjoint` at `3dbeea8` | [spike-1-adjoint/](../spikes/spike-1-adjoint/) |
| 2, the 1D model's ranking | `claude/spike-2-1d-rom` at `9e12d25` | [spike-2-1d-rom/](../spikes/spike-2-1d-rom/) |
| 2b, two repaired mouth terms | **slot**, see below | [spike-2b-mouth-terms/](../spikes/spike-2b-mouth-terms/) |
| 4, bulk electrolyte MD | **slot**, see below | [spike-4-md-calibration/](../spikes/spike-4-md-calibration/) |

The overview's table *Spike outcomes* and the dated correction in
[first-principles-electrolyte-models.md](../first-principles-electrolyte-models.md) are sources
too. Where a spike's report and its check disagree, the report-out states both and says which one
the overview follows. Three faults that the spikes found in v1 were fixed on `main` by pull
requests 1031, 1032 and 1033; the writer reads those pull requests for what each fixed.

**The two slots.** Spike 2b's result is being checked and Spike 4 is still running. The writer
gives each its section with the question and the registered marks from its brief, and the line
*Result: not yet checked* in place of a result. The parent session sends a message with the
report's commit when each check is recorded, and the writer then fills the section, its row of the
front part and its rows of `sources.md`. The writer hands the report back with the slots open and
does not wait for them.

## The shape of the report

The order is fixed. The limits on length are in mark R5.

1. **The front part, *In brief*.** It is organised by the waves of the replan, not by the order in
   which the spikes ran. It holds three things.
   - A table with one row for each item of a wave that a spike bears on. Its columns are the item,
     the spike, the verdict as registered, what the replan may now plan, the caveat that matters
     most, and the decision still open.
   - *Decisions open for the author*, a numbered list. Each entry says what is to be decided, what
     the evidence is and which section holds it.
   - *What the spikes found beside their questions*: the faults in v1 and their fixes, and
     corrections to the notes.
2. **One section for each spike,** in the order of the waves they bear on, with these parts in this
   order.
   - *The question*, in one or two sentences, and the item of the replan that depends on it.
   - *What was done*: the cases, the reference, and the marks registered before any solve.
   - *The result*: the verdict as registered, in bold, then the numbers that carry it.
   - *What the independent check found*, and what the spike answered.
   - *Caveats*, each in a sentence.
   - *What it means for the replan*.
   - *Rulings of the author*, where there are any, each with its date.
3. **How the spikes were run:** the protocol, and what each spike cost in core-hours or compute
   units.
4. **Where everything is:** each branch and commit, and the files a reader would open first.

## Rules for the writing

1. **A verdict is quoted as registered.** The writer uses the class the spike's report gives, word
   for word, and does not re-judge it. A ruling of the author is quoted as a ruling, with its date,
   beside the registered verdict and never in its place.
2. **A failure is as prominent as a pass.** Spike 2 failed as registered, and one mark of Spike 5c
   was not met. Each stands in the front part's table in the same type as a pass.
3. **What a spike found after its scores were seen is called exploratory,** as its report calls it.
4. **The writer's own inference is marked.** A sentence that draws a consequence for the replan
   which no source states begins *The writer's reading:* and stands only under *What it means for
   the replan*.
5. **Every number comes from a committed file,** and has its row in `sources.md`. The writer
   computes nothing beyond a sum, a difference or a ratio of two traced numbers, and marks each
   such number *derived* with its arithmetic.
6. **Plain language.** The verdict comes first in each section. A symbol is defined where it first
   appears in a section. A sentence makes one point. No claim is stronger than its evidence and none
   is hedged beyond it. The text follows `.claude/rules/internal-docs.md`: British English, prose
   lines of at most 100 characters, and no bare `|` inside a table cell.
7. **A figure is a caption for now.** Where a figure belongs, the report has a block quote that
   starts with the figure's identifier from `figures.md` and gives its caption. The text must read
   completely without the figure.

## The specification of the figures

`figures.md` gives one entry for each figure, with these fields: an identifier; the spike; the claim
of the report it supports; its kind; its data; what the reader must be able to read off it; what
would make it misleading; and its text alternative. The kinds are these.

- **Static,** drawn from committed tables. At most two for each spike appear in the report.
- **Interactive,** drawn from the same tables, for the page and the slides. At most one for each
  spike, and one for the front part that shows the waves with their verdicts.
- **Animation,** an illustration solved anew. There are exactly the four the author chose.

For a static or an interactive figure, the entry names each file, its commit and its columns. For
an animation, the entry gives the case: the pore, the electrolyte, the swept quantity with its
values, and the fields shown. The case is one the spike itself ran, taken from its committed
scripts. The entry names the script on the spike's branch that can produce the fields, or says
that none can and what stage 2 would have to write. Every animation's caption says that it is an
illustration solved for the report and not the spike's own data.

| Animation | Spike | What it must show |
|---|---|---|
| Ion cloud at the mouth | 2 and 2b | The counter-ion's cloud leaving the mouth as the wall charge rises at low salt, beside what a 1D model assumes there |
| pH through the pore | 5c | The pH and the buffer along the axis as the bias sweeps, with the reaction and without it |
| Stabilisation rescue | 5b | The under-resolved two-ion solve with the per-species stabilisation and without it |
| Sensitivity along the wall | 1 | The adjoint gradient of the current on the wall, for shape and for charge |

## The marks

These are registered before the writer starts. The check of stage 1 reports against each.

| Mark | What is required |
|---|---|
| R1, traced numbers | Every number in `report.md` has a row in `sources.md` that gives the file, the commit and the place in the file. The check tests every number of the front part and 40 others drawn at random. None is untraceable, and none differs from its source beyond rounding to the figures shown |
| R2, verdicts | Each verdict in the front part and in a spike's section is word for word the class in that spike's report and agrees with the overview's row. Each ruling of the author carries its date and is labelled a ruling |
| R3, caveats | Every caveat and every item *not checked* in a spike's `check.md` appears in that spike's section, or `sources.md` lists it as left out with the reason |
| R4, nothing new | The report holds no result, number or verdict that no source holds, apart from derived numbers under rule 5 and marked readings under rule 4 |
| R5, length | The front part has at most 900 words, each spike's section at most 900, *How the spikes were run* at most 400, and the whole report at most 9,500. Tables and captions count |
| R6, the reader's test | A fresh reader with `report.md` alone answers each question below as its key has it. The reader also lists every sentence of the front part that cannot be followed without opening another file, and that list is empty |
| R7, form | The text meets rule 6, and `uv run --frozen just land` passes |

### The questions of the reader's test

The keys are drawn from the overview's rows as they stand at this brief's commit. Questions for
Spike 2b and Spike 4 are added by a ruling when each is checked.

| Question | Key |
|---|---|
| 1. Is the variational pair of Spike 5a sound, and what limits the bound on its flow at rest? | Sound. The bound holds on the brief's meshes and would probably fail one or two levels finer, because of the mouths' sharp rims |
| 2. May Wave 1 plan the symmetric two-ion flux with v1's stabilisation, and what does a Newton step cost? | Yes, stabilised per species. A step costs 1.2 to 1.4 times the diagonal law's and 2 to 4 times v1's without stabilisation. The author accepts the cost, with a work item to cut it |
| 3. What did Spike 5c's registered verdict say of the buffer's two equations, and what did the author rule? | Not sound as registered, on one mark: the step to a reservoir with no buffer aborts on the brief's gate. The author rules it sound for planning, and the plan carries a rule for the gate on a trace species at or near zero |
| 4. Does the buffer reach equilibrium in Spike 5c's pore? | No. At acetic acid's rate the kinetic model lies within 1.4 % of no reaction at all, in the 6 nm pore that was tested |
| 5. How does the cost of a Newton step grow with further species, and what does the consistent model's assembly cost? | With two tracers or two further ions, 1.6 and 2.3 times the two-ion step's. Assembly costs about 2.8 times v1's, close to its bound of 3 |
| 6. Up to which size ratio may BD-1 take its force from the open pore's fields, and its current? | The force up to a ratio of 0.2, undecided at 0.3; the current at no ratio. Provisional until Phase 11 validates the forces, and the 0.2 belongs to this pore, salt and wall charge |
| 7. May Wave 2b plan the adjoint gradient, and what is not shown? | Yes, feasible. It is shown on one pore, in the mode `none`, with affine elements. A curved or real wall, a free contour's rims and meshing within a loop are not shown |
| 8. Did the 1D model of Spike 2 pass, and where does the failure lie? | It failed as registered on both ranges. The failure lies in the brief's mouth term and not in 1D models in general |
| 9. Which faults in v1 did the spikes find, and are they fixed? | A mouth seam named as an electrode in about one cylinder in four, an uncompiled cell-Péclet diagnostic, and an uncaught error for a species missing from the corrections file. All three are fixed on `main` by pull requests 1031 to 1033 |
| 10. Which decisions are still open for the author? | At least the rule for the gate on a trace species at or near zero. The report's own list is compared with the overview and the checks, and may hold no decision that a source records as settled |

## Rules for the session

- **The branch** is `claude/report-out`, cut from `claude/festive-allen-gqh2w1`. The writer fetches
  each spike's branch by name to read it, and changes nothing on any of them.
- **No solve** is run, and no script of a spike. No cloud credential is used and no Google or Colab
  service is called. No pull request is opened.
- **Every change is landed** with `uv run --frozen just land <log>`.
- **A doubt goes to the parent session** by message, and the writer carries on with what does not
  depend on the answer. A source that looks wrong is reported, not corrected.
- **This brief is not edited.** A departure from it is recorded in a section *Departures from the
  brief* at the end of `sources.md`.

## The hand-back and the check

The writer sends the parent session one message with the commit, the word count of each part, and a
list of the places where sources disagree or a mark could not be met. The parent session then has
stage 1 checked by a fresh reader against R1 to R7, records the check in `check.md` in this folder,
and puts the report to the author. The author's changes come back to the writer as rulings. Stage 2
starts from the text the author approves.

## What stage 2 will take from this

The second brief is not written yet. It will take as fixed: the approved text and its captions,
`figures.md`, the four animations, one set of figure components shared by the report's static
figures, the explorable page and the slides, and the page and the slides published as private
artifacts with their source committed beside the report.
