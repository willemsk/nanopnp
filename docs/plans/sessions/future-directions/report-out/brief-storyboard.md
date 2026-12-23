# Report-out of the future-directions spikes — the storyboard of the deck: brief

**Status:** draft of 23 December 2026, not yet reviewed and not yet approved. No work starts from
it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

The author looked at the first slice of stage 2 and asked for a different deck
([ruling-5.md](ruling-5.md) quotes the remarks): a presentable one, with intuitive visuals,
interactivity where it makes sense and only the essential text. This brief asks the writer of the
report for that deck's storyboard. The builder then builds the deck from it and adds no word.

## The audience and the purpose

The reader is still the author, but the deck is pitched at a master's student in physics or
biochemistry who has not read the notes. Such a viewer knows what an ion channel, a double layer
and a finite-element mesh are, and has not met nanopnp, the replan or any spike.

The deck lets that viewer follow, for each spike, what the problem was, what was proposed, what
was found and what it means. The approved report remains the full and traced record; the deck is
its visual telling and claims nothing the report does not.

## What the writer delivers

Two files in this folder, on the writer's branch `claude/report-out`.

1. **`deck.md`**, the storyboard: one entry for each slide, in the deck's order.
2. **`deck-sources.md`**, which traces every number and every depicted fact of the storyboard to
   a committed file, as `sources.md` does for the report.

The writer builds no figure, runs no solve and judges nothing anew. `report.md`, `figures.md` and
`sources.md` are not changed by this work.

## The sources

The sources are those of [brief.md](brief.md), under its rules of *Which source governs*, with
three additions:

- the approved `report.md` and its `sources.md`, as a way in to the spikes' files and not in
  their place;
- each spike's `brief.md`, for the problem it set and the solution it proposed;
- the notes of this bundle that a spike's brief names, and `knowledge/`, for what a diagram of the
  problem must show.

Spike 4 is still a slot. Its problem and its proposed solution are told from its brief and
rulings. Its results and its conclusion are one slide that reads *Result: not yet checked*, and
nothing of its running session, its messages or its branch is used.

## The shape of the deck

The deck has at most 70 slides, in this order.

1. **The opening,** at most four slides: what nanopnp computes, in one picture of a pore; what
   the spikes were for; and a map of the eight spikes that the closing returns to.
2. **One part for each spike,** in the order 1, 2, 2b, 3, 4, 5a, 5b, 5c, with these slides in
   this order.
   - *The problem*, one or two slides: a picture of what goes wrong or what is not known, in the
     pore itself where that is possible.
   - *The proposed solution or solutions*, one to three slides: a picture of the idea, and one of
     how it was put to the test where the test is not obvious.
   - *The results*, one to four slides: what was measured, each as one figure, animation or
     interactive figure.
   - *The conclusion*, one slide: the verdict, what it means for the plan, and the limit that
     matters most.
3. **The closing,** at most four slides: the map again with every verdict on it, the decisions
   still open, and what no spike tested.

A spike with several parts (5c) or two ranges (2, 2b) may repeat the middle slides for each part,
within the limit.

## An entry of the storyboard

Each slide has one entry with these fields.

- **An identifier,** the spike and a running number, such as `2b-04`, and the slide's kind:
  opening, problem, solution, result, conclusion or closing.
- **The title,** one plain statement of what the slide shows, of at most ten words. A title says
  the point ("The counter-ions spill out of the pore's mouth"), not the topic ("Mouth effects").
- **The words on the slide,** at most 40 in all beside the title, as one to three sentences or a
  short list. Many slides need fewer, and a slide may have none.
- **The visual,** which is one of two things.
  - *A figure of `figures.md`*, by its identifier, with the setting it opens on and anything left
    out for the deck. A figure may be simplified by leaving parts out, and never by changing a
    value. Its entry in `figures.md` still governs its data, its check and what would mislead.
  - *A new diagram*, with the identifier `D` and the slide's own, such as `D2b-01`. Its entry
    lists every element drawn and its label, what moves or responds if anything does, the layout
    in a sentence or two, and for each depicted fact its source. A quantity drawn to scale names
    its table. A schematic says that it is a schematic.
- **What the viewer must grasp,** in one sentence: what someone who sees the slide for ten
  seconds should be able to say.
- **What would mislead,** as in `figures.md`.
- **Speaker's notes,** at most 80 words, optional: what a presenter adds aloud. A limit or a
  caveat that does not fit on the slide goes here, traced like the rest. The notes are part of
  the deck's text and are held to the same rules.

## Rules for the words

1. **Natural sentences.** A sentence is one a person would say to a colleague from another group.
   It has a subject and a verb, makes one point and needs no second reading.
2. **Jargon only when needed.** A term of the spikes, a symbol or a label such as V3, W2 or M4
   appears only if the slide cannot do without it, and is explained in plain words on the slide
   where it first appears in that spike's part. A standard term at master's level (double layer,
   Debye length, Newton iteration, Péclet number) needs no explanation. A term above that level is
   explained or avoided.
3. **A verdict keeps its registered words.** The conclusion slide quotes the verdict as the table
   *The verdicts, word for word* of [brief.md](brief.md) and [ruling-1.md](ruling-1.md) give it,
   in quotation marks, and beside it one plain sentence that says what it means. The plain
   sentence explains and does not strengthen or weaken. An author's ruling stands beside its
   verdict with its date and never in its place.
4. **A failure is told as plainly as a pass.** Spike 2 failed as registered, one mark of Spike 5c
   was not met, and Spike 2b's passes hold at the nominal reference errors alone. Each is on its
   conclusion slide and on the closing map.
5. **Every number is traced,** by the rules of [brief.md](brief.md), and has its row in
   `deck-sources.md`. A number may be rounded for the slide to fewer figures than its source
   shows, and the row gives both. The writer computes nothing beyond a sum, a difference or a
   ratio of two traced numbers, marked *derived*.
6. **Nothing new.** The deck states no result, verdict or reading that the report does not. A
   plain rewording of a sentence of the report is not new; `deck-sources.md` names the sentence.
7. **What was found after the scores were seen is called exploratory,** and an animation is
   called an illustration, in those words, on the slide.
8. **Form.** British English, prose lines of at most 100 characters, and no bare `|` inside a
   table cell, as `.claude/rules/internal-docs.md` asks.

## Rules for the visuals

1. **The picture carries the slide.** If the words were removed, a viewer should still see what
   the slide is about. A slide of text alone is allowed for a conclusion and for the closing's
   lists.
2. **Show the pore.** Where a problem or a solution lives in space, the diagram draws the pore,
   the membrane, the ions or the analyte, in one consistent style through the deck: the same
   orientation, the same colours for the same things.
3. **One idea to a diagram.** A problem and its solution are two diagrams, drawn alike so that the
   difference is what the eye finds.
4. **Interactivity where a viewer would ask "what if".** A control earns its place when moving it
   answers a question the slide raises: another salt, another radius, another model. At most one
   interactive figure for each spike, and none where a still says it.
5. **The four animations of `figures.md` are used,** each in its spike's part, with its label as
   an illustration and its *What must be said* in the words on the slide or in the notes.
6. **A diagram depicts only what a source states.** It may simplify, and it says so. It invents no
   mechanism, no number and no shape that the sources do not give.
7. **No colour ranks a verdict.** The closing map shows each verdict in its words.

## The marks

These are registered before the writer starts. The check reports against each.

| Mark | What is required |
|---|---|
| K1, traced | Every number on a slide or in its notes, and every fact a diagram depicts, has a row in `deck-sources.md` that names the file, the commit and the place. The checker tests every number and every diagram. None is untraceable and none differs from its source beyond the rounding its row states |
| K2, verdicts | Each conclusion slide and the closing map quote the verdict in its registered words, with each ruling beside it, dated. No sentence beside a verdict changes its strength. The three failures of rule 4 are each on their slide and on the map |
| K3, nothing new | The deck holds no result, verdict or reading that `report.md` does not, apart from derived numbers. Each plain rewording is true to the sentence it names |
| K4, the shape | The order and the kinds of slide are those of *The shape of the deck*; no slide has more than 40 words beside its title, no title more than ten words and no notes more than 80; the deck has at most 70 slides; each spike has at most one interactive figure; the four animations are placed |
| K5, the viewer's test | A fresh reader, told to read as a master's student who knows none of the spikes, has `deck.md` alone. For each spike the reader says what the problem was, what was proposed, what was found and what it means, and each answer holds every element of a key the parent session writes from the report before the test and holds back. The reader also lists every term it did not understand where it stood, and that list is empty |
| K6, buildable | Each entry gives the builder all it needs: a figure's setting, or a diagram's elements, labels, layout and behaviour. The checker lists every entry for which it would have to guess |
| K7, form | The text meets rule 8, and `uv run --frozen just land` passes |

Two fresh agents check the storyboard. One reports against K1 to K4, K6 and K7 with every source
open. The other is K5's reader and sees `deck.md` and the questions alone.

## Rules for the session

- **The writer** is the session that wrote the report, on its branch `claude/report-out`. It
  first takes this brief and ruling 5 from `claude/festive-allen-gqh2w1` with `git show` and
  merges nothing.
- **No solve** is run, and no script of a spike. No cloud credential is used and no Google or
  Colab service is called. No pull request is opened and nothing is published.
- **Every change is landed** with `uv run --frozen just land <log>`.
- **A doubt goes to the parent session** by message, and the writer carries on with what does not
  depend on the answer. A source that looks wrong is reported, not corrected.
- **The part of Spikes 2 and 2b comes first.** The writer hands it back, with the opening, as
  soon as it is written, so that its check and the builder's slice can start, and then writes the
  rest.
- **This brief is not edited** after its approval. Later rulings go in `ruling-N.md` beside it.

## The hand-back and the check

The writer sends the parent session one message for the first part and one for the whole, each
with the commit, the count of slides and of words for each spike, and the places where a rule or
a mark could not be met. The parent session has each checked by the two agents named under the
marks, records the checks in `check.md`, and passes the checked storyboard to the builder. The
author judges the deck on built slides, and the author's changes come back as rulings.
