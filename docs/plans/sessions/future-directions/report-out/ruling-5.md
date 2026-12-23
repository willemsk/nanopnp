# Report-out, stage 2 — ruling 5: a presentable deck, and no page

**Status:** approved by the author on 23 December 2026, after an independent review and that
reviewer's second pass (Opus 5.6 at high effort, the same day). The author answered "Approve and
launch". It records the author's remarks on the checkpoint slice and what they change in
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

The author then answered five questions of the parent session, the last two at approval.

| Question | The author's answer |
|---|---|
| Who writes the deck's storyboard, and when the author judges it | "Fable writes, I see slides": the writer session writes it, a check tests it against the sources, and the author judges words and visuals together on built slides |
| Whether the remark on prose reaches the written report | "Deck only": the approved report stands and gets its static figures |
| Which part of the deck is built first for the author's look | "Spikes 2 and 2b" |
| Whether the page is dropped for good | "Drop the page" |
| How a verdict appears on a conclusion slide | "Plain sentence on slide": the slide gives a plain sentence and the author's ruling, and the registered words stand in the slide's notes |

## What changes

1. **The explorable page is dropped.** `pages/page.html`, its style sheet, its module and the
   script that generates it are removed from the builder's branch, and no mark applies to a page.
   This withdraws half of the author's earlier answer "Both, shared figures" in the table of
   [brief.md](brief.md): the companion to the written report is now the deck alone.
2. **The deck is built from a storyboard.** The writer session writes `deck.md` under
   [brief-storyboard.md](brief-storyboard.md). It fixes, slide by slide, the words and the visual.
   The author's earlier answer "Report's words only" is withdrawn by the remarks above: the deck's
   words are now the storyboard's.
3. **The order of the deck** is the storyboard's: the spikes in numerical order, each told as the
   problem, the proposed solution or solutions, the results and a conclusion.
4. **The deck gains visuals that `figures.md` does not hold.** The storyboard specifies each new
   diagram. A figure of `figures.md` appears in the deck only where the storyboard places it, in
   the form the storyboard gives, and its entry in `figures.md` still governs its data and its
   check.
5. **The checkpoint is a new slice:** the deck's opening slides and every slide of Spikes 2 and
   2b. The builder hands it back, the parent session shows it to the author privately, and the
   builder builds no slide of another spike until the author's answer.
6. **The hold on the static figures is lifted.** The brief's checkpoint and the last line of
   [ruling-4.md](ruling-4.md) forbade any further figure module. The builder now builds the
   modules and exports of all 14 static figures and the illustrated report, without waiting for
   the storyboard.

## The brief, section by section

| Section of `brief-stage-2.md` | After this ruling |
|---|---|
| *What is fixed* | Stays, but for "the page and the slides share one set of figures": the report's static figures and the deck share it |
| *What stage 2 delivers* | Stays without `pages/page.html`. `pages/slides.html` is built from `deck.md` |
| *The data* | Stays, and binds a diagram too: a quantity it draws to scale is in a traced table |
| *What this brief adds to the entries* | Stays, for each figure the storyboard places |
| *The illustrated report* | Stays |
| *The four showcases* | Stays, with B7 as amended below |
| *The explorable page* | Void |
| *The slides* | Replaced by the storyboard and by B9 below. Its proposal on the deck's words is void |
| *The look* | Stays, and binds a diagram as it binds a figure. A diagram's status word is *Schematic*, or the status of the table it draws from. An interactive figure opens on the setting the storyboard gives, which is a registered one |
| *The rules of the host* | Stays, for the deck alone |
| *The marks* and the checks of the interactive figures | As amended below. A check binds only a figure that is built |
| *The checkpoint* | Replaced by item 5 above |
| *Rules for the session* | Stays. `deck.md`, `deck-sources.md` and `brief-storyboard.md` join the files the builder does not edit |
| *The hand-back and the check* | Stays, for the deck alone. The hand-back also lists each interactive figure of `figures.md` that the storyboard left out |
| *The slot* | Replaced: when Spike 4 is checked, a ruling names the commits of `report.md`, `figures.md` and `deck.md`. The builder builds the new static figures and the slides of Spike 4's results and conclusion, and regenerates the illustrated report and the deck |

## The marks, as they now read for the builder

B1, B8, B10 and B11 are unchanged. B5 is unchanged for the illustrated report, and a figure of
`figures.md` keeps its caption on a slide only where the storyboard gives it. The others read as
follows.

| Mark | What is required |
|---|---|
| B2, the checks | As the brief has it, for every figure that is built: all 14 static figures, and each interactive figure and animation that the storyboard places |
| B3, nothing misleading | As the brief has it for a figure of `figures.md`. For a diagram of the storyboard, each item of its *What would mislead* is avoided, what its entry says carries meaning (a size, a direction, a sign, a count) is drawn so, and `build.md` says how |
| B4, what must be read off | As the brief has it for the static figures. For each slide of the deck, a fresh reader who sees the slide, after the earlier slides of its part, says what it shows, and the answer holds what the storyboard's entry names under *What the viewer must grasp* |
| B6, no new claim | Every word on a slide or in its notes is the storyboard's, word for word, or a label: an axis, a legend, a control, a figure's status, the navigation. A figure's text alternative is the entry's, of `figures.md` or of the storyboard. The builder adds no sentence. A diagram shows the elements its entry lists and no other. Each verdict and ruling is set as the storyboard gives it |
| B7, the illustrations | As the brief has it, but for *What must be said*: the words *Illustration solved for the report* stand on the animation; the limits that the storyboard puts on the slide stand there in its words; and the rest of the entry's *What must be said* stands in the slide's notes |
| B9, it works | In headless Chromium, with `pages/` served by a local static server: the deck loads with no request outside the folder and no error in the console; every slide draws at 1280 by 720 px and at 1920 by 1080 px; no text is under 16 px at the smaller size, none is cut off, and nothing scrolls but an opened panel; every option of every control changes its figure, or is disabled and reads *not run*; the keyboard reaches every control, pages the deck and opens a slide's notes; the static export of a figure shows the same marks as its module drawn in full, as `figures.md` gives it, and a simplified form on a slide leaves out only what the storyboard names; the rules of *The look* and of *The rules of the host* hold |

**The notes of a slide** are part of the deck. Each slide that has them shows a control that
opens them in a panel, by click and by key, as a figure's text alternative opens.

**A schematic that moves** is not an animation under B7. It carries the word *Schematic*, shows
no number and no scale, and a control on a diagram that changes a quantity picks rows of a traced
table.

A slide whose entry the builder cannot build as written goes back to the parent session as a
doubt. The builder does not rewrite an entry.

## The order of work

1. This ruling and the storyboard's brief are reviewed independently and approved by the author.
2. The writer writes the opening and the part of Spikes 2 and 2b first and hands them back. The
   parent session has them checked by two fresh agents, one against the sources and one as a
   viewer at master's level, and names to the builder the checked commit of `deck.md`.
3. The builder builds the slice from that commit and hands it back.
4. The author looks at the slice. Changes come back as rulings, to the writer for words and
   visuals and to the builder for the drawing.
5. The writer meanwhile writes the other parts, and applies the author's remarks on the slice to
   all of them before they are checked. The parent session has the whole checked and names its
   commit.
6. **The builder builds only from a commit the parent session has named as checked.** An entry
   that changes after its check is checked again before it is built.
7. The whole deck is checked as the brief says, and the parent session shows it to the author
   privately.
