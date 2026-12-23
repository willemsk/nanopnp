# Report-out, stage 2 — ruling 5: a presentable deck, and no page

**Status:** draft of 23 December 2026, not yet reviewed and not yet approved. It records the
author's remarks on the checkpoint slice and what they change in
[brief-stage-2.md](brief-stage-2.md), which is not edited. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

## What the author said

The author looked at the slice (the builder's commit `d35c53d`) and wrote, on 23 December 2026:

> For the slides: these should be like a presentable deck, meaning: highly intuitive visuals, with
> interactivity where is makes sense and with only the essential text needed to understand what we
> see. Each spike should have visual descriptions of the problem and the proposed solution(s),
> followed by the obtained results, and finally a conclusion. The spikes can be described in
> numerical order.
>
> For the page: I think we can drop this. Anything interactive can be ported to the slides.
>
> Any prose should be in natural, readily understood sentences, using jargon only when needed.
> Target audience is me (PhD in biochemistry/physics), but target master level audience.

The author then answered three questions of the parent session.

| Question | The author's answer |
|---|---|
| Who writes the deck's storyboard, and when the author judges it | "Fable writes, I see slides": the writer session writes it, a check tests it against the sources, and the author judges words and visuals together on built slides |
| Whether the remark on prose reaches the written report | "Deck only": the approved report stands and gets its static figures |
| Which part of the deck is built first for the author's look | "Spikes 2 and 2b" |

## What changes

1. **The explorable page is dropped.** `pages/page.html`, its style sheet, its module and the
   script that generates it are removed from the builder's branch, and no mark applies to a page.
2. **The deck is built from a storyboard.** The writer session writes `deck.md` under
   [brief-storyboard.md](brief-storyboard.md). It fixes, slide by slide, the words and the visual.
   The author's earlier answer "Report's words only" is withdrawn by the remarks above: the deck's
   words are now the storyboard's.
3. **The order of the deck** is the storyboard's: the spikes in numerical order, each told as the
   problem, the proposed solution or solutions, the results and a conclusion. The fixed order of
   *The slides* in the brief no longer applies.
4. **The deck gains visuals that `figures.md` does not hold.** The storyboard specifies each new
   diagram. A figure of `figures.md` appears in the deck only where the storyboard places it, in
   the form the storyboard gives, and its entry in `figures.md` still governs its data and its
   check.
5. **The checkpoint is a new slice:** every slide of Spikes 2 and 2b, with the deck's opening
   slides. The builder hands it back, the parent session shows it to the author privately, and the
   builder builds no slide of another spike until the author's answer.

## What stays

- **The written report** stands as approved. The builder still builds the 14 static figures of
  `figures.md` and generates `report-illustrated.md`, under the brief's marks.
- **The data, the checks and the showcases** stay as the brief has them: every number drawn is in
  a table that traces to a source, the browser computes nothing, each registered check is met, and
  an animation shows solved states alone, on fixed scales, labelled as an illustration.
- **The rules of the host** and the deck's form stay: one HTML file that pages sideways and loads
  only its own files.
- **The rules on verdicts** stay. A registered verdict is quoted in its registered words, a ruling
  stands beside it with its date and never in its place, a failure is as prominent as a pass, and
  no verdict is coloured by how good it is. The storyboard carries these rules for the deck's
  words, and the builder carries them for its drawing.

## The marks, as they now read for the builder

B1, B2, B7, B8, B10 and B11 are unchanged. B5 is unchanged for the illustrated report. The
others read as follows.

| Mark | What is required |
|---|---|
| B3, nothing misleading | As the brief has it for a figure of `figures.md`. For a diagram of the storyboard, each item of its *What would mislead* is avoided, and `build.md` says how |
| B4, what must be read off | As the brief has it for the static figures. For each slide of the deck, a fresh reader who sees the slide alone says what it shows, and the answer holds what the storyboard's entry names under *What the viewer must grasp* |
| B6, no new claim | Every word on a slide is the storyboard's, word for word, or a label: an axis, a legend, a control, a figure's status, the navigation. The builder adds no sentence. A diagram shows the elements its entry lists and no other. Each verdict and ruling is set as the storyboard gives it |
| B9, it works | As the brief has it, without the page: both sizes of a slide, every control, the keyboard, no request outside the folder, no text under 16 px at 1280 by 720 px, nothing cut off and nothing that scrolls but an opened text alternative |

A slide whose entry the builder cannot build as written goes back to the parent session as a
doubt. The builder does not rewrite an entry.

## The order of work

1. This ruling and the storyboard's brief are reviewed independently and approved by the author.
2. The writer writes `deck.md`, and the parent session has it checked by two fresh agents: one
   against the sources, one as a reader at master's level who sees the storyboard alone.
3. The builder builds the slice of Spikes 2 and 2b from the checked storyboard and hands it back.
4. The author looks at the slice. Changes come back as rulings, to the writer for words and
   visuals and to the builder for the drawing.
5. The builder builds the rest, the whole is checked as the brief says, and the parent session
   shows the deck to the author privately.

The static figures and the illustrated report do not wait for the storyboard.
