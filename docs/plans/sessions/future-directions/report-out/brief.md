# Report-out of the future-directions spikes — stage 1, the written report: brief

**Status:** approved by the author on 23 December 2026, as written, after an independent review of
the first draft and that reviewer's second pass (Opus 5.6 at high effort, the same day). The author
answered "Approve and launch" to the whole, and "Start with a slot open" to the parent session's
proposal under *The two slots*. This commit precedes the writer's first commit, and the file is not
edited afterwards; later rulings go in `ruling-N.md` beside it. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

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

Only the files listed here are evidence. A session's messages, this brief's own summaries and the
writer's memory are not.

| Spike | Report and result files, on its branch at the commit | Brief, check and rulings, on this branch |
|---|---|---|
| 5a, the variational pair | `claude/spike-5a-consistent-pair` at `b7869d9` | [spike-5a-consistent-pair/](../spikes/spike-5a-consistent-pair/) |
| 5b, the coupled flux | `claude/spike-5b-coupled-flux` at `08427d0` | [spike-5b-coupled-flux/](../spikes/spike-5b-coupled-flux/) |
| 5c, species, buffer, assembly | `claude/spike-5c-species-buffer-cost` at `542fe70` | [spike-5c-species-buffer-cost/](../spikes/spike-5c-species-buffer-cost/) |
| 3, the open pore's fields | `claude/spike-3-open-pore-route` at `87110b6` | [spike-3-open-pore-route/](../spikes/spike-3-open-pore-route/) |
| 1, the adjoint gradient | `claude/spike-1-adjoint` at `3dbeea8` | [spike-1-adjoint/](../spikes/spike-1-adjoint/) |
| 2, the 1D model's ranking | `claude/spike-2-1d-rom` at `9e12d25` | [spike-2-1d-rom/](../spikes/spike-2-1d-rom/) |
| 2b, two repaired mouth terms | **slot**, see below | `brief.md` alone of [spike-2b-mouth-terms/](../spikes/spike-2b-mouth-terms/) |
| 4, bulk electrolyte MD | **slot**, see below | `brief.md` and the rulings of [spike-4-md-calibration/](../spikes/spike-4-md-calibration/) |

Four further sources count:

- the overview's sections *Pre-implementation technical spikes* and *Spike outcomes*;
- the dated correction in
  [first-principles-electrolyte-models.md](../first-principles-electrolyte-models.md);
- the replan's wave table in [01-project-replan-input.md](../01-project-replan-input.md);
- `docs/code_reviews/pr1031.md`, `pr1032.md` and `pr1033.md` on `main`, for the three faults of v1
  that the spikes found and that pull requests 1031 to 1033 fixed. A pull request's page is not a
  committed file and is not a source.

**Which source governs.**

- **A measured number** comes from a spike's report, a result file or its `check.md`. A registered
  limit comes from the spike's brief, and what a ruling decides comes from the ruling. The overview
  is not a source for a number where one of these holds it.
- **A correction outranks what it corrects.** Several reports were corrected in a later section
  (*After the independent check*) or by their check, and the first numbers still stand higher up
  and in the result files. Where a later section or the check corrects a number or a reading, the
  report-out uses the corrected one. The first one appears only beside it, labelled as withdrawn.
  `sources.md` names the correcting passage.
- **Where a report and its check still disagree,** the report-out states both and says which one
  the overview follows.

**The two slots.** Spike 2b's result is being checked and Spike 4 is still running.

- Until the parent session's message for a slot, the writer opens no report, result file or commit
  log of that spike's branch, and quotes nothing from
  `spike-2b-mouth-terms/development.md`, whose scores are on designs already seen.
- The slot's section holds the question and the registered marks from its brief, and the line
  *Result: not yet checked*. Its row of the front part has *Result: not yet checked* as its verdict
  and *nothing yet* under what the replan may plan. A ruling of a slot's spike is given by its date
  and what it decides, and its measurements are not quoted.
- The parent session's message names the report's commit and the commit of this branch that holds
  the spike's `check.md` and its row of the overview. The writer reads the latter with `git show`
  and merges nothing. It then fills the section, the front part and `sources.md`.
- The parent session has every filled part, and the whole front part, checked again against the
  marks.
- The writer hands the report back with the slots open and does not wait for them.
- **A proposal of the parent session, for the author to accept or refuse at approval.** The author
  chose "Strictly in sequence". With a slot still open when the rest of the text is approved,
  stage 2 would start on the approved text and build a slot's figures only after that slot's text
  is approved. If the author refuses, stage 2 waits for both slots.

## The shape of the report

The order is fixed. The limits on length are in mark R5.

1. **The front part, *In brief*.** It is organised by the waves of the replan, not by the order in
   which the spikes ran. It holds four things.
   - A table with one row for each item of the replan that a spike bears on. Its columns are the
     item, the spike, the verdict as registered, what the replan may now plan, the caveat that
     matters most, and the decision still open. A spike that bears on two waves has two rows, and a
     row *v1's own phases* holds what bears on Phases 9 to 12. The cells on what may be planned and
     on the caveat repeat a source or a sentence of the spike's section; they hold no inference of
     the writer's.
   - *Decisions open*, a numbered list. Each entry says what is to be decided, whether the author
     or the plan decides it, what the evidence is and which section holds it.
   - *What no spike tested*: what the overview's list of spikes asked for and no spike ran, the
     combinations of results that were never run together, and which spikes build on which.
   - *What the spikes found beside their questions*: the faults of v1 that are fixed, the limits
     of v1 that stand, and corrections to the notes.
2. **One section for each spike,** in the order of the waves they bear on, with these parts in this
   order.
   - *The question*, in one or two sentences, and the item of the replan that depends on it.
   - *What was done*: the cases, the reference, and the marks registered before any solve. Where a
     check records that a mark was written after a run was seen, the section says so.
   - *The result*: the verdict as registered, in bold, then the numbers that carry it.
   - *What the independent check found*, and what the spike answered.
   - *Limits and caveats*, each in a sentence.
   - *What it means for the replan*.
   - *Rulings*, where there are any, each with its date. A ruling the parent session made is named
     as the parent session's, with the author's later confirmation.
3. **How the spikes were run:** the protocol, and what each spike cost in core-hours or compute
   units.
4. **Where everything is:** each branch and commit, and the files a reader would open first.

## The verdicts, word for word

Mark R2 compares the report-out with this table. Capitals follow the sentence.

| Spike | The verdict | The source of the wording |
|---|---|---|
| 5a | "sound" | The report's first line |
| 5b | "stabilised per species" | The report's first line |
| 5c, Part I | "Scales" | The report's table of verdicts |
| 5c, Part II | "Not sound, by the brief's rule", which the report's later section and the check give as "not sound, as registered, on Q3 alone" | The report's table of verdicts; `check.md` |
| 5c, Part III | "Bounded" | The report's table of verdicts |
| 3 | "Force: up to a ratio of 0.2, undecided at 0.3. Current: at no ratio" | The overview's row. The report gives a table of crossovers and no class in words |
| 1 | "feasible. Level 2 may be planned" | The report's first line |
| 2 | "fail" on both ranges, "the whole set and the radii of 1 nm and above" | The report's *In brief* |

The author's ruling on Part II of Spike 5c is quoted as **"Sound for planning"**, from the
question and answer of 23 December 2026 in that spike's `check.md`. The report's last section words
the same ruling differently, and the check's wording governs.

## Rules for the writing

1. **A verdict is quoted as registered,** in the words of the table above, and is not re-judged.
   No sentence beside it weakens or strengthens it; a caveat from a source, stated as a caveat,
   does not count as one. A ruling is quoted as a ruling, with its date,
   beside the registered verdict and never in its place.
2. **A failure is as prominent as a pass.** Spike 2 failed as registered, and one mark of Spike 5c
   was not met. Each stands in the front part's table in the same type as a pass.
3. **What a spike found after its scores were seen is called exploratory,** as its report calls it.
4. **The writer's own inference is marked.** A sentence that draws a consequence for the replan
   which no source states begins *The writer's reading:* and stands only under *What it means for
   the replan*. An entry of *What no spike tested* may state that something was not run, and
   `sources.md` names the briefs that show it.
5. **Every number comes from a source,** by the rules of *Which source governs*, and has its row in
   `sources.md`. A number is a measured or computed quantity, a count or a limit; a date, an
   identifier, a commit and the number of a spike, a section or a pull request are not. The writer
   computes nothing beyond a sum, a difference or a ratio of two traced numbers, and marks each
   such number *derived* with its arithmetic.
6. **Plain language.** The verdict comes first in each section. A symbol or a spike's own label is
   defined where it first appears in a section. A sentence makes one point.
7. **Form.** The text follows `.claude/rules/internal-docs.md`: British English, prose lines of at
   most 100 characters, and no bare `|` inside a table cell.
8. **A figure is a caption for now.** Where a figure belongs, the report has a block quote that
   starts with the figure's identifier from `figures.md` and gives its caption. The text must read
   completely without the figure.

## The specification of the figures

`figures.md` gives one entry for each figure, with these fields:

- an identifier, the spike, and the claim of the report it supports;
- its kind and its status: registered, exploratory or illustration;
- its data, and where one file supersedes another, which one;
- its axes, with units and scale, and any registered limit to be drawn;
- what the reader must be able to read off it, and what would make it misleading;
- its caption and its text alternative.

The kinds are these.

- **Static,** drawn from committed tables. At most two for each spike appear in the report.
- **Interactive,** drawn from the same tables, for the page and the slides. At most one for each
  spike, and one for the front part that shows the waves with their verdicts.
- **Animation,** an illustration solved anew. There are exactly the four the author chose.

For a static or an interactive figure, the entry names each file, its commit and its columns.

For an animation, the entry gives the pore, the electrolyte, the swept quantity with its values,
and the fields shown. The sweep runs between states the spike itself ran, and the entry lists which
of its points the spike ran and which are new. The entry names the script on the spike's branch
that can produce the fields, or says that none can and what stage 2 would have to write. The
caption says that the animation is an illustration solved for the report and not the spike's own
data. Where the spike's solve did not converge beyond a point, or its report calls the values
there inaccurate or the mesh's own, the entry and the caption say so.

| Animation | Spike | What it must show |
|---|---|---|
| Ion cloud at the mouth | 2, and 2b once its slot is filled | The counter-ion's cloud leaving the mouth as the wall charge rises at low salt, beside what a 1D model assumes there |
| pH through the pore | 5c | The pH along the axis as the bias changes, for each model of the buffer the spike ran: the reduction that is judged, the reacting species, and no reaction |
| Stabilisation rescue | 5b | The under-resolved two-ion solve without stabilisation and with the per-species streamline term, as far as each converges. The caption says that the exact wall distance was supplied |
| Sensitivity along the wall | 1 | The adjoint gradient of the current on the wall, for shape and for charge, in the states the spike ran |

## The marks

These are registered before the writer starts. The check of stage 1 reports against each.

| Mark | What is required |
|---|---|
| R1, traced numbers | Every number in `report.md` has a row in `sources.md` that gives the file, the commit and the place in the file, and for a corrected number the correcting passage. The checker lists by script every numeral of `report.md`, and tests every number of the front part and at least five drawn at random from each further section. None is untraceable, none differs from its source beyond rounding to the figures shown, and a withdrawn number appears only beside its correction, labelled as withdrawn |
| R2, verdicts | Each verdict in the front part and in a spike's section is in the words of the table *The verdicts, word for word*, and no sentence beside it changes its strength; a source's caveat, stated as a caveat, does not count as one. Each ruling carries its date and whose it is |
| R3, limits and caveats | Every caveat and every item *not checked* in a spike's `check.md`, and every limit its report states in the sections named here, appears in that spike's section: *What the spike does not show* for Spikes 5a, 5b and 5c; *What feasible does not establish* for Spike 1; *Limits* for Spike 2; *In brief*, *What the result means* and *After the independent check* for Spike 3; for a slot, the sections the parent session's message names. One may be left out only if it changes no verdict, no number of the report-out and no statement on the replan. The section then says how many were left out, and `sources.md` lists each with the reason |
| R4, nothing new | The report holds no result, number or verdict that no source holds, apart from derived numbers under rule 5, and marked readings and stated absences under rule 4 |
| R5, length | At most 1,300 words for the front part, 1,200 for each of the sections on Spikes 5c and 2, 900 for each other section, 400 for *How the spikes were run*, 400 for *Where everything is*, and 10,500 in all. Words are counted as the tokens between white space after every `\|` and every table's rule row is removed. Captions do not count |
| R6, the reader's test | A fresh reader who has `report.md` and the questions, and neither this brief nor the keys, answers each question. An answer passes when it holds every element of its key and nothing that contradicts one. The reader also lists every symbol and every spike's own label of the front part that is not defined there, and that list is empty. Standard terms of physics and numerics do not count |
| R7, form | The text meets rule 7, and `uv run --frozen just land` passes |

Two agents check stage 1. One reports against R1 to R5 and R7 with every source open. The other is
R6's reader and sees the report and the questions alone.

### The questions of the reader's test

The keys are drawn from the sources as they stand at this brief's commit; a key's elements are
separated by semicolons. The parent session holds back five further questions, drawn from the
checks' caveats, which the writer does not see. Questions for Spike 2b and Spike 4 are added by a
ruling when each is checked.

| Question | Key |
|---|---|
| 1. Is the variational pair of Spike 5a sound, and what limits the bound on its flow at rest? | Sound; the bound holds on the brief's meshes; it would probably fail one or two levels finer; the cause is the decrement at the mouths' sharp rims |
| 2. May Wave 1 plan the symmetric two-ion flux, how is it stabilised, and what does a Newton step cost? | Yes; v1's per-species operators stabilise it when fed its own diffusivity and wind; the rescue was shown at one under-resolved configuration; the streamline term alone is the more robust; a step costs 1.2 to 1.4 times the diagonal law's; 2 to 4 times v1's without stabilisation; about 6 times v1's with the crosswind term; the cost with the streamline term alone was not measured; the author accepts the cost, with a work item to cut it; the friction is a stand-in, so no parameterisation is tested |
| 3. What did Spike 5c's registered verdict say of the buffer's two equations, and what did the author rule? | Not sound as registered, on one mark; the step to a reservoir with no buffer aborts on the brief's gate; the author rules it sound for planning; the plan carries a rule for the gate on a trace species at or near zero |
| 4. Does the buffer reach equilibrium in Spike 5c's pore? | Not in the case tested; that case is 10 mM of the acetate-like buffer at pH 4 and ±100 mV in the 6 nm pore; there the kinetic model lies within 1.4 % of no reaction at all |
| 5. How does the cost of a Newton step grow with further species, and what does the consistent model cost beside v1? | With two tracers, 1.6 times the two-ion step's; with two further ions, 2.3 times; the split solver's iterations do not grow; a step of the consistent model costs 2.7 to 2.8 times v1's on the small pore, against a bound of 3; a plan counts about three |
| 6. Up to which size ratio may BD-1 take its force from the open pore's fields, and what of the current? | The force up to a ratio of 0.2; undecided at 0.3; the current at no ratio, so a charged analyte's blockade needs blocked-pore tables; an uncharged sphere's blockade follows the slice formula with its factor of 3/2; provisional until Phase 11 validates the forces; the 0.2 belongs to this pore, salt and wall charge and is not a size limit |
| 7. May Wave 2b plan the adjoint gradient, and what is not shown? | Yes, feasible; shown on one pore, in the mode `none`, with affine elements; not shown: a curved or real wall, a free contour's rims, meshing within a loop |
| 8. Did the 1D model of Spike 2 pass, where does the failure lie, and may Wave 2 plan the pre-filter on it? | It failed as registered on both ranges; the failure lies in the brief's mouth term and not in 1D models in general; Wave 2 does not plan the pre-filter on this evidence; a second brief tests repaired mouth terms on designs not yet seen |
| 9. Which faults of v1 that the spikes found are fixed, and which limits of v1 that they found stand? | Fixed on `main` by pull requests 1031 to 1033: a seam at a pore's mouth named as an electrode, an uncompiled cell-Péclet diagnostic, and an uncaught error for a species missing from the corrections file. Standing: the wall-distance gate refuses `epnp-ns` with its wall corrections on a coarse mesh of Spike 5b's pore; v1's gate cannot state a concentration of zero; v1's update test and damping do not see a species far below the salt |
| 10. Which decisions does the report list as open, and whose is each? | The list holds at least these three, each for Wave 1's plan: the rule for the gate on a trace species at or near zero; a blend of the permittivity or a mesh refined at the rims, for the consistent model's rest; the reduction or reacting species, by buffer and pore. It holds none that a source records as settled: the cost of Spike 5b's step, Part II of Spike 5c for planning, and the approval of Spike 1's brief |

## Rules for the session

- **The branch** is `claude/report-out`, cut from `claude/festive-allen-gqh2w1`. The writer fetches
  the branch of each spike that is not a slot, and `main`, by name to read them, and changes
  nothing on any of them.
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
stage 1 checked by the two agents named under the marks, records the check in `check.md` in this
folder, and puts the report to the author. The author's changes come back to the writer as rulings.
Stage 2 starts from the text the author approves.

## What stage 2 will take from this

The second brief is not written yet. It will take as fixed: the approved text and its captions,
`figures.md`, the four animations, and one set of figure components shared by the report's static
figures, the explorable page and the slides. The page and the slides are published privately, and
their source is committed beside the report.
