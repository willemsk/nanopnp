# Report-out of the future-directions spikes — the storyboard of the deck: brief

**Status:** approved by the author on 23 December 2026, after an independent review and that
reviewer's second pass (Opus 5.6 at high effort, the same day). The author answered "Approve and
launch" to the whole, and "Plain sentence on slide" to the question of how a verdict appears on a
conclusion slide. That answer changed rule 3, mark K2 and the lines that follow from them after
the review; the changes are the author's and were not reviewed again. The approval's commit
`641b6f3` lost rules 4 to 9 of *Rules for the words* through a fault in the parent session's
script, which the writer reported before its first commit. The next commit restored them word for
word from the reviewed draft at `d76ace3`, and the file is not edited afterwards; later rulings go
in `ruling-N.md` beside it. Planning only, not normative requirements: `SPECIFICATION.md` always
governs.

The author looked at the first slice of stage 2 and asked for a different deck
([ruling-5.md](ruling-5.md) quotes the remarks): a presentable one, with intuitive visuals,
interactivity where it makes sense and only the essential text. This brief asks the writer of the
report for that deck's storyboard. The builder then builds the deck from it and adds no word.

## The audience and the purpose

The reader is still the author, but the deck is pitched at a master's student in physics or
biochemistry who has not read the notes. Such a viewer knows what an ion channel, a double layer,
a Debye length, a diffusion coefficient and a conductance are. The viewer has not met nanopnp,
the replan or any spike, and may not know the vocabulary of numerical methods.

The deck lets that viewer follow, for each spike, what the problem was, what was proposed, what
was found and what it means. The approved report remains the full and traced record; the deck is
its visual telling.

## What the writer delivers

Two files in this folder, on the writer's branch `claude/report-out`.

1. **`deck.md`**, the storyboard: one entry for each slide, in the deck's order.
2. **`deck-sources.md`**, which traces the storyboard to committed files: a row for every
   number, for every fact a diagram depicts, and for every title, sentence, text alternative,
   *What the viewer must grasp* and note, naming the sentence of the report or of another source
   that it retells.

The writer builds no figure, runs no solve and judges nothing anew. `report.md`, `figures.md` and
`sources.md` are not changed by this work.

## The sources

- **A result, a number or a verdict comes from the approved `report.md`,** and through its
  `sources.md` from the spikes' files, under the rules of *Which source governs* in
  [brief.md](brief.md). The deck states none that the report does not.
- **A problem and a proposed solution may also be told from the spike's `brief.md`,** the notes
  of this bundle that the brief names, and `knowledge/`. An idea that a spike later found wrong
  is drawn as what was proposed and not as fact.
- **Spike 4 is still a slot.** Its problem and its proposed solution are told from its brief. A
  ruling of that spike is given by its date and what it decides, and its measurements are not
  quoted. Its results and its conclusion are one slide that reads *Result: not yet checked*.
  Nothing of its running session, its messages or its branch is used.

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
   - *The conclusion*, one or two slides: the verdict, what it means for the plan, and the limit
     that matters most.
3. **The closing,** at most six slides: the map again with every verdict on it, over as many
   slides as it needs to be read, the decisions still open, and what no spike tested.

Spike 5c has three parts, each with its own verdict; it may repeat the slides from the solution
to the conclusion for each part. Spikes 2 and 2b tell one story, and the animation A2-1 may stand
in either part.

## An entry of the storyboard

Each slide has one entry with these fields.

- **An identifier,** the spike and a running number, such as `2b-04`, and the slide's kind:
  opening, problem, solution, result, conclusion or closing.
- **The title,** one plain statement of what the slide shows, of at most ten words. A title says
  the point ("The counter-ions spill out of the pore's mouth"), not the topic ("Mouth effects").
- **The words on the slide,** at most 40 beside the title, as one to three sentences or a short
  list. Many slides need fewer, and a slide may have none. Three things do not count towards the
  40: a ruling quoted with its date, the labels of the visual, and the entries of the closing's
  lists. In the notes, a verdict quoted in its registered words does not count towards the 80.
- **The visual,** which is one of two things.
  - *A figure of `figures.md`*, by its identifier, with the setting it opens on and anything left
    out for the deck. A figure may be simplified by leaving parts out, and never by changing a
    value. Its entry in `figures.md` still governs its data, its check and what would mislead,
    and the storyboard's entry points to it.
  - *A new diagram*, with the identifier `D` and the slide's own, such as `D2b-01`. Its entry
    gives: every element drawn and its label, at most 40 words of labels in all; the layout in a
    sentence or two; which of its sizes, directions, signs and counts carry meaning and which are
    only drawn; what moves or responds, if anything does; and for each depicted fact its source.
    A quantity drawn to scale names its table.
- **The text alternative,** for a new diagram and for a figure that the deck simplifies: two or
  three sentences that say what the visual shows, for a viewer who cannot see it.
- **What the viewer must grasp,** in one sentence: what someone who sees the slide for ten
  seconds should be able to say.
- **What would mislead,** for a new diagram, as in `figures.md`.
- **The notes,** at most 80 words, optional, and at most 120 on a slide with an animation: what a
  presenter adds aloud. A viewer opens them from the slide, so they are part of the deck's text
  and are held to every rule below.

## Rules for the words

1. **Natural sentences.** A sentence is one a person would say to a colleague from another group.
   It has a subject and a verb, makes one point and needs no second reading.
2. **Jargon only when needed.** A term of the spikes, a symbol or a label such as V3, W2 or M4
   appears only if the slide cannot do without it, and is explained in plain words on the slide
   where it first appears in that spike's part. The same holds for a term of numerical methods:
   a mesh, a Newton iteration, a Péclet number, stabilisation, an adjoint. Each gets a few plain
   words where it first appears in a part.
3. **A verdict is told in a plain sentence, and its registered words are one step away.** The
   conclusion slide gives one plain sentence that says what the verdict is and what it means. The
   sentence says no more and no less than the registered verdict. The verdict in its registered
   words, as the table *The verdicts, word for word* of [brief.md](brief.md) and
   [ruling-1.md](ruling-1.md) give it, stands in quotation marks in that slide's notes, which a
   viewer opens from the slide. An author's ruling stands on the slide beside the plain sentence,
   with its date, told as a ruling and never as the verdict.
4. **A failure is told as plainly as a pass.** Three results must each stand on their conclusion
   slide and on the closing map.
   - Spike 2 failed as registered, on both ranges.
   - One mark of Spike 5c's second part was not met, and the author ruled it sound for planning.
   - Spike 2b: at the reference errors its brief assumed, W1 passes on both ranges, and W2 passes
     on the whole set and fails on radii of 1 nm and above. With both errors as measured, neither
     passes: W1 on its ranking and W2 on its recall of the best designs. Ruling 1 orders a
     sentence beside these classes. The slide says the same in plain words, in both halves, and
     the notes hold ruling 1's sentence word for word; that one quotation is exempt from rule 2.
5. **A limit that matters stands on the slide.** The limit that matters most for a spike is on
   its conclusion slide, in the words that count towards the 40. A limit without which a title or
   a sentence would be false stands on that slide, not in the notes. A title may be shorter than
   its source, and where it drops a scope ("in the case run", "on this pore") or a hedge, the
   words on the slide give it back.
6. **Every number is traced,** by the rules of [brief.md](brief.md), and has its row in
   `deck-sources.md`. A number may be rounded for the slide to fewer figures than its source
   shows, and the row gives both. The writer computes nothing beyond a sum, a difference or a
   ratio of two traced numbers, marked *derived*.
7. **Nothing new.** The deck states no result, verdict or reading that the report does not. A
   plain rewording of a sentence of the report is not new, and its row names the sentence.
8. **What was found after the scores were seen is called exploratory,** and an animation is
   called an illustration, in those words, on the slide.
9. **Form.** British English, prose lines of at most 100 characters, and no bare `|` inside a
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
   answers a question the slide raises: another salt, another radius, another model. The
   interactive figures of `figures.md` are the first candidates, and the hand-back lists each one
   left out with the reason.
5. **The four animations of `figures.md` are used,** each in its spike's part, labelled as an
   illustration. The entry names which limits of the animation's *What must be said* stand on the
   slide, in plain words: at least any without which the picture would mislead. The rest go in
   the notes.
6. **A diagram depicts only what a source states.** It may simplify, and then it carries the word
   *Schematic*. It invents no mechanism, no number and no shape that the sources do not give. A
   schematic that moves shows no number and no scale. A control on a diagram that changes a
   quantity shows values of a traced table and no other.
7. **No colour ranks a verdict.** The closing map gives each verdict in the plain sentence of
   its conclusion slide, or in a shorter one that says no more, with the registered words in the
   notes.

## The marks

These are registered before the writer starts. The check reports against each.

| Mark | What is required |
|---|---|
| K1, traced | Every number on a slide or in its notes, and every fact a diagram depicts, has a row in `deck-sources.md` that names the file, the commit and the place. The checker tests every number and every diagram. None is untraceable and none differs from its source beyond the rounding its row states |
| K2, verdicts | Each spike's conclusion, for Spike 5c each part's, gives the verdict in one plain sentence on the slide and in its registered words in the notes, with each ruling on the slide, dated. The closing map does the same. Spike 4's reads *Result: not yet checked*. The checker compares each plain sentence with the registered words beside it: it says no more and no less, and no other sentence changes the verdict's strength. The three results of rule 4 are each on their slide and on the map, and Spike 2b's carries both halves |
| K3, nothing new | Every title, sentence, text alternative, *What the viewer must grasp* and note has its row, and the checker compares each with the sentence it names. None states more than its source: no scope lost, no hedge lost, no *exploratory* lost, no result, verdict or reading that `report.md` does not hold. Where a title is shorter than its source, the slide's words restore what it dropped |
| K4, the shape | The order and the kinds of slide are those of *The shape of the deck*; the limits on words, titles, labels and notes hold as *An entry of the storyboard* counts them; the deck has at most 70 slides; the four animations are placed |
| K5, the viewer's test | The parent session makes, by script, an extract of `deck.md` that holds each slide's title, words and rulings, and the description of its visual, and nothing else. A fresh reader, told to read as a master's student who knows none of the spikes, has the extract alone. For each spike the reader says what the problem was, what was proposed, what the main result was, what the verdict is and what limits it most. Each answer holds every element of a key that the parent session writes from the report before the test and holds back. The reader also lists every symbol, label and technical term that is not explained on its slide or on an earlier slide of the part, and that list is empty |
| K6, buildable | Each entry gives the builder all it needs: a figure's setting, or a diagram's elements, labels, layout, meaning and behaviour. The checker lists every entry for which it would have to guess |
| K7, form | The text meets rule 9, and `uv run --frozen just land` passes |

Two fresh agents check the storyboard. One reports against K1 to K4, K6 and K7 with every source
open. The other is K5's reader.

## Rules for the session

- **The writer** is the session that wrote the report, on its branch `claude/report-out`. It
  first takes this brief and ruling 5 from `claude/festive-allen-gqh2w1` with `git show` and
  merges nothing.
- **No solve** is run, and no script of a spike. No cloud credential is used and no Google or
  Colab service is called. No pull request is opened and nothing is published.
- **Every change is landed** with `uv run --frozen just land <log>`.
- **A doubt goes to the parent session** by message, and the writer carries on with what does not
  depend on the answer. A source that looks wrong is reported, not corrected.
- **The opening and the part of Spikes 2 and 2b come first.** The writer hands them back as soon
  as they are written, so that their check and the builder's slice can start, and then writes the
  rest. The author's remarks on the built slice reach the writer as a ruling, and the writer
  applies them to every part before the whole is handed back.
- **This brief is not edited** after its approval. Later rulings go in `ruling-N.md` beside it.

## The hand-back and the check

The writer sends the parent session one message for the first part and one for the whole. Each
gives the commit, the count of slides and of words for each spike, each interactive figure of
`figures.md` left out with the reason, and the places where a rule or a mark could not be met.
The parent session has each checked by the two agents named under the marks, records the checks
in `check.md`, and names the checked commit to the builder. The author judges the deck on built
slides, and the author's changes come back as rulings.
