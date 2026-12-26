# Report-out of the future-directions spikes — stage 2, the figures, the page and the slides: brief

**Status:** approved by the author on 23 December 2026, as written, after an independent review of
the first draft and that reviewer's second pass (Opus 5.6 at high effort, the same day). The author
answered "Approve and launch" to the whole, "Report's words only" to the proposal under *The
slides*, and "Checkpoint first" to the proposal under *The checkpoint*. This commit precedes the
builder's first commit, and the file is not edited afterwards; later rulings go in `ruling-N.md`
beside it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

Stage 1 of the report-out produced the written report under [brief.md](brief.md) and its rulings 1
to 3, and the author approved its text ([check.md](check.md), *The author's approval*). This brief
covers what stage 1 left as captions: the figures, the four animations, an explorable page and a
set of HTML slides. It asks for no new prose and no new result.

## What is fixed

- **The author's decisions** of 23 December 2026, in the table of [brief.md](brief.md): the reader
  is the author, for the replan; the page and the slides share one set of figures; the animations
  are showcase cases solved anew and labelled as illustrations; Opus 5.6 at high effort builds; the
  page and the slides are published privately and their source is committed.
- **The text.** [report.md](https://github.com/willemsk/nanopnp/blob/98ec6da03dc9b0b67adad15023eac582acad7b6e/docs/plans/sessions/future-directions/report-out/report.md) as approved, the writer's commit `ed83736`, which is this
  branch's copy at `b34c2ac`. Stage 2 changes no word of it.
- **The figures.** [figures.md](figures.md) specifies 14 static figures, 8 interactive figures and
  4 animations. Each entry's data, axes, *What the reader must read off*, *What would mislead*,
  *A check*, caption and text alternative govern the figure. This brief adds how the figures are
  built and judged. It adds to the entries only what *What this brief adds to the entries* lists.
- **The slot.** Spike 4 has no figure yet. Stage 2 builds none for it, and its section reads
  *Result: not yet checked* on every surface until a ruling fills it (*The slot*, below).

## What stage 2 delivers

Everything goes in this folder, on the builder's own branch.

| Path | What it holds |
|---|---|
| `pages/data/` | One reduced table for each figure, with `manifest.json` |
| `pages/modules/` | One module for each identifier of `figures.md`, and the helpers they share |
| `pages/page.html` | The explorable page |
| `pages/slides.html` | The slides |
| `pages/vendor/` | Any library or font the pages load, each with its licence |
| `figures/` | The static exports: `<identifier>.svg` and `<identifier>.png` |
| `report-illustrated.md` | The report with each caption's figure above it, generated |
| `scripts/` | The scripts: extraction, the four showcases, the checks, the export, the pages |
| `build.md` | How to rebuild, the tables of checks, the labels, and *Departures from the brief* |

The repository's `.gitignore` drops folders named `site`, `build`, `lib` and `dist` at any depth,
and files that end in `.log`. The builder uses none of those names, writes a solver's log as a
`.txt` file, and confirms with `git check-ignore` that no file it writes is ignored.

**One set of figure components** means this: a figure is drawn by one module, and the static
export, the page and the slides all call that module. No figure is drawn twice in two tools. The
static export is the module's own drawing in its opening state, captured in a headless browser
with its controls hidden.

## The data

- **Each source is read with `git show <commit>:<path>`.** A spike's file comes from the spike's
  branch at the commit that `figures.md` names, fetched by name. Two kinds of source are on this
  branch instead: `report.md` at the approved commit, for I0-1, and a spike's `check.md`, for a
  value that an entry takes from the check. Nothing is changed on a spike's branch.
- **`scripts/extract.py` writes the reduced tables.** A table holds only the rows and columns its
  figure draws. `pages/data/manifest.json` names, for each table, every source with its branch,
  commit, path and the SHA-256 of its content.
- **Every number a figure shows is in a table.** Where `figures.md` asks stage 2 to compute a
  value (Spearman's ρ in each cell for S2-1 and S2b-1, the landscape of I3-1, a median or a ratio
  of I5b-1, a mark of I2-1 or I2b-1), the extraction computes it in Python by the rule the entry
  and the spike's brief give, for every setting of the figure's controls. For the marks of I2-1
  and I2b-1 it runs the spike's own `score.py`, read at the named commit, so that the bootstrap
  of M5 is the spike's. The browser's code places marks on axes and chooses rows by the controls.
  It computes no statistic, ratio, fit or integral.
- **Where a file supersedes another,** the entry says which, and the superseded one is not read.

## What this brief adds to the entries

`figures.md` is the writer's and is not edited. The review of this brief found five places where
an entry needs more, and the brief rules on them here.

- **I5b-1.** The entry's 3.7 and 6.4 are the independent check's own timings, in Spike 5b's
  `check.md` and in no table. The figure draws the ratios that the step times give, and prints the
  check's two extremes beside them, named as the check's. Its opening state shows both runs.
- **S2b-1.** The cells are computed from `results/reference.csv` and `results/rom.csv`, which
  return the entry's check to three decimals. `results/scores.md` has two decimals, and the cells
  must agree with it to those.
- **A5b-1, the run that stops.** The run without stabilisation shows its converged states. Its
  last frame shows the Newton iterate at which the positivity gate failed, set apart from the
  solutions in its drawing and labelled *Not a solution: the iterate at which the positivity gate
  failed*, with the gate's message. If that iterate cannot be exported without a change under
  `src/`, the frame shows the last converged state with the gate's message, and `build.md` says
  so.
- **A text alternative that names a table** (I0-1, I5a-1, I3-1, I2b-1 and others) is met by the
  table itself: the page renders the named rows for the chosen setting where a reader can open
  them.
- **A setting that was never run** is offered as disabled and reads *not run*. Examples are the
  flow against the uncorrected reference in I2b-1 and a condition Spike 3 did not run at a ratio.

## The illustrated report

`scripts/` generates `report-illustrated.md` from `report.md`. Each block quote that starts with a
figure's identifier gains one line above it, the image `figures/<identifier>.png`. For an
animation the image is a strip of three frames: the first, the last, and the one the entry's
*What must be said* or *How far each converges* turns on (for A5b-1, the frame at which the run
without stabilisation stops). The words *Illustration solved for the report* are drawn into the
strip. A first line says that the file is generated and names its source. Nothing else differs,
and `report.md` itself is not edited: the writer still owns it, and Spike 4's slot will change it.

## The four showcases

An animation is played by its module from committed frames, with play, pause, a step in each
direction and a slider. It is not a video file.

- **The frames are the solved states and nothing between.** The module shows one solved state at
  a time, in the order of the sweep, and draws no state between two frames.
- **The scales are fixed.** Every axis and colour scale of an animation is the same in all its
  frames. A frame whose values are small, such as A1-1's at zero bias, then looks small.
- **Every frame prints** the swept value and whether the spike ran that point or it is new, as
  the entry lists them.
- **Every frame records** the solver's own status, the Newton iterations and, where nanopnp's
  gates ran, their outcome. A state that did not converge is never drawn as a solution.
- **Every animation says what it is.** The words *Illustration solved for the report* stand on the
  animation itself on the page and the slides, and each sentence of the entry's *What must be
  said* stands beside it there.

**Where a showcase runs.** Each runs in a `git worktree` of the spike's branch at the commit that
`figures.md` names, with that commit's lock (`uv sync --frozen`), so that the solve is the spike's
own. Stage 2's wrapper lives in `scripts/showcase/` on the builder's branch and imports the
spike's scripts. Two rules keep a test from comparing a file with itself:

- The wrapper sends everything a spike's script writes to a folder of its own. `buffer.py limit`
  and `reported.py wall` write into the spike's `results/` whatever their options say, so the
  wrapper redirects that folder. After a run, `git status` in the worktree is clean.
- A reference value is read with `git show <commit>:<path>`, never from the worktree.

For A2-1 the worktree is Spike 2b's at `271764f`. Its folder holds `terms.py`, and under `spike2/`
the same `reference.py` and `rom.py` as Spike 2's branch at `9e12d25`. The wrapper loads
`spike2/reference.py` by its path, because Spike 2b's own `reference.py` has functions of the same
names.

**Each showcase reproduces the spike first.** Before any new frame is kept, the frames at points
the spike ran are compared with the spike's committed values. `scripts/check.py` holds the
comparison and can rerun it on the committed frames.

| Animation | The test of reproduction, registered here |
|---|---|
| A5c-1, pH through the pore | At −100 and +100 mV the new axis profiles of the three models differ from those of `results/buffer/limit-acetate-like-*.json` by at most 0.002 in pH, which is Q6's bound. The largest gap between the reacting species and the reduction is 0.152 |
| A1-1, sensitivity along the wall | At 0.1 M and ±100 mV, and at 1 M and +100 mV, each new value differs from the one in `results/reported-wall-<state>.json` by at most 10⁻⁶ of the median absolute value of its curve |
| A5b-1, stabilisation rescue | Without stabilisation the coupled law S stops at the positivity gate on the step to −0.08 C/m², and the gate's Cl⁻ value is within a relative 10⁻³ of the −7.25171 that `results/rescue.csv` records. With the streamline term S reaches +50 mV, and its current there is within a relative 10⁻³ of the file's 1.19254 × 10⁻¹⁰ A; the diagonal law's is 1.12164 × 10⁻¹⁰ A, so the test tells the two laws apart. The Newton iterations of each step are reported beside those of `results/runs.csv`, and a difference is stated |
| A2-1, ion cloud at the mouth | At all nine wall charges the new conductance differs from `conductance_S` of `results/reference.csv` by at most 0.5 %. At the four scored designs V3's conductance differs from `V3_G_S` of `results/rom.csv` by at most 10⁻⁶ of its value. In the exported field Na⁺ over its bulk value is within 1 % of 1 at the reservoir's far edge. Na⁺ on the axis at the mouths in the last frame is reported beside the check's 20 to 29 times bulk, as a guide and not a test. W2 has no committed value on this design, and `build.md` says so |

Where a test fails, that animation is not built. The builder reports the two values and corrects
nothing.

**The budget** is 6 core-hours for all showcase solves, retakes included, and at most 2 for one
animation. Core-hours are wall time multiplied by the cores in use. At either limit the builder
stops solving and reports.

## The explorable page

The page is the approved report made explorable, and holds no other prose.

- **Its prose is generated** from `report.md` by a script, with the `markdown` package the lock
  already holds. No sentence is typed into the page by hand. A link of the report to a file that
  the page does not hold is rendered as its words without the link.
- **Each caption's figure is live in its place,** with the caption beneath it. The interactive
  figure of a section follows that section's last static figure, with its caption, text
  alternative and, for an animation, *What must be said*, all from `figures.md`. I0-1 stands at
  the top and is the page's way in: its cards link to the sections.
- **A contents list** by wave stays in reach while reading, and each section has a plain name in
  the address (`#spike-2b`), so that a place can be bookmarked.
- **It reads on a phone.** At a width of 390 px no figure is cut off and no control is out of
  reach, and a wide table of the report scrolls sideways inside its own box.

## The slides

The Slides type of the artifact host runs no script on a slide, so live figures need a plain page.
The deck is therefore one HTML file that pages sideways.

- **The order is fixed:**
  1. a title slide;
  2. the opening paragraphs of *In brief*, which define the terms the verdicts use;
  3. I0-1, whole if it can be read so, otherwise one wave to a slide;
  4. *The author's rulings* and *Decisions open*;
  5. for each spike in the report's order, its rows of the front table as I0-1's opened cards
     (the item, the verdict as registered, the ruling beside it, what the replan may plan, the
     caveat that matters most, the decision open), then one slide for each of its figures with
     the caption and, for an animation, what must be said;
  6. *What no spike tested*, *What the spikes found beside their questions* and the costs of *How
     the spikes were run*.
- **A slide can be read.** At 1280 by 720 px no text is smaller than 16 px, none is cut off and
  none scrolls. A table or a list that does not fit continues on the next slide. The one thing
  that may scroll is the panel a reader opens for a figure's text alternative. The deck has at
  most 80 slides.
- **A proposal of the parent session, for the author to accept or refuse at approval: the deck's
  words are the report's.** Every sentence on a slide is a sentence, a list entry or a table cell of
  `report.md`, or a caption, a text alternative or a *What must be said* of `figures.md`, word for
  word, or a table that a text alternative names. The builder selects and does not rephrase. The
  only other words are labels: a slide's heading that names a spike, a wave or a part of the report,
  a figure's axis, legend, control and status, the navigation, and a line that names the section of
  the report that holds a spike's limits. If the author refuses, the builder may condense in its own
  words, and the author approves the deck's text before it is published.
- **A slide is 16:9** and is read at 1280 by 720 px and at 1920 by 1080 px. The arrow keys and two
  buttons page through it, and each slide has a name in the address (`#slide-12`).

## The look

- **The starting point is `DESIGN.md`** at the repository's root: its ink, panel and line colours,
  its single accent, and Inter with JetBrains Mono for numbers. The page and the slides are
  documents and not the workbench, so its spacing and type sizes do not bind. Both pages have the
  light theme alone and declare it (`color-scheme: light`).
- **A colour never carries a meaning alone.** A series differs by marker or line style as well, and
  is labelled at the line where there is room. A status has a word.
- **A verdict is not coloured by how good it is.** I0-1, its cards and every verdict take no
  semantic colour, and a failure is set in the same size and weight as a pass. The colours for
  *pass* and *fail* are allowed in three places alone, where a mark and not a spike is judged:
  S2b-2 and the marks of I2-1 and I2b-1.
- **Every figure shows its status,** *registered*, *exploratory* or *illustration*, as a word on
  the figure. A figure that mixes two marks which part is which, as its entry says.
- **An interactive figure opens on a registered setting,** never on an exploratory variant or a
  withdrawn run, and `build.md` records each opening state. I5b-1 is the one exception: it opens
  on both runs, each marked as its entry says.
- **A heat map prints its numbers,** and its scale is one on which 0.6 and 0.9 differ plainly.
- **Text meets a contrast of 4.5 to 1.** Every control is reached and worked by keyboard. With
  *reduce motion* set, no animation plays by itself.
- **Each figure carries its text alternative** from `figures.md`, as the figure's description for
  a screen reader and as a line a reader can open.

Where the session has the `dataviz` skill, it loads it before the first figure.

## The rules of the host

The parent session publishes the page and the slides as two private artifacts, each with its HTML
as `index.html` and the same `data/`, `modules/` and `vendor/` beside it. The builder publishes
nothing. Both pages must meet the host's rules:

- The file starts with `<!DOCTYPE html>`, has a `<title>`, and directly after it a
  `<meta name="claude:search" content="…">` of two to four plain sentences, under 600 characters,
  that say what the page is and how it is used. This tag is the one place where the builder writes
  a sentence of its own, and `build.md` quotes it.
- **A page loads only its own files,** by relative path. It makes no request to another host: a
  library or a font is a file under `pages/vendor/` at a pinned version, with its licence text
  beside it and its version and SHA-256 in `build.md`. Only permissive licences qualify (MIT, ISC,
  BSD, Apache-2.0, and OFL for a font). The libraries together stay under 600 KB.
- The code is plain scripts or modules, not bundled and not minified; a vendored library is the
  exception. The browser's code has no build step and no framework.
- Nothing calls `alert`, `confirm`, `prompt` or `window.print`, starts a download, or opens a
  frame of another site. Full screen is asked for only from a click, and a refusal is caught.
- The deck pages sideways as a native scroller: `overflow-x: auto` with
  `scroll-snap-type: x mandatory`, one snap child for each slide, and buttons and arrow keys that
  call `scrollIntoView`.
- Only a plain `#name` passes through the address. The names `settings`, `sidebar`, `customize`,
  `upgrade`, `downloads` and any that starts `comment-` are the host's and are not used. The page
  and the deck are separate artifacts, so neither links to the other.
- `localStorage` may hold a reader's convenience (the last slide, a chosen control) inside
  `try`/`catch`, and the page works without it.
- No image is in AVIF or HEIC. `pages/` as a whole stays under 8 MB.

## The marks

These are registered before the builder starts. The check of stage 2 reports against each.

| Mark | What is required |
|---|---|
| B1, traced data | Every value a figure draws is in a table under `pages/data/` that `scripts/extract.py` or a showcase wrote. The manifest names each source with its commit, path and SHA-256. A second run of the extraction gives every extracted table byte for byte. The browser's code places marks and chooses rows, and computes nothing else |
| B2, the checks | `scripts/check.py` computes, from the table a figure draws, each number of the entry's *A check* and of the table *The checks of the interactive figures* below, and each agrees with its source to the digits printed there. `build.md` lists each with both values. Where one disagrees, that figure is not built: the builder stops on it, reports and corrects nothing |
| B3, nothing misleading | For each item of each entry's *What would mislead*, `build.md` says in one sentence how the figure avoids it, and the built figure does |
| B4, what must be read off | For each static figure the parent session writes one question from *What the reader must read off*, with its key, before the reader starts, and holds both back. A fresh reader who has the figure's image and caption alone answers it, and the answer holds every element of the key. For an interactive figure, `build.md` gives the settings that show what must be read off, and the checker reaches it by them |
| B5, the text | `report.md` is unchanged. `report-illustrated.md` differs from it by the image lines and the first line alone, which a script confirms by removing them. Every caption on the page and the slides equals the entry's, and every figure has its text alternative |
| B6, no new claim | The page's prose is generated from `report.md`, and its captions, text alternatives and *What must be said* from `figures.md`. The slides meet the rule on their words that the author chose, which a script confirms against `report.md`, `figures.md` and the list of labels in `build.md`. Each verdict is in the words of the table of [brief.md](brief.md) and of [ruling-1.md](ruling-1.md); a ruling stands beside its verdict with its date and never in its place; the slot reads *Result: not yet checked* |
| B7, the illustrations | Each animation passes its test of reproduction. It meets the five rules at the head of *The four showcases*: solved states alone and in order, fixed scales, the printed value and origin of each frame, the recorded status, and the words that say what it is |
| B8, the rebuild | From a clean clone with the spikes' branches fetched, the commands of `build.md` rebuild the tables, `report-illustrated.md` and both pages, and each is the committed file byte for byte. The exports have their own command: with the Chromium version that `build.md` records, each SVG is the committed file byte for byte, and with another version the checker compares the images and reports any difference it can see. The showcases have their own command and are not part of either run; their frames are committed with the solver's log |
| B9, it works | In headless Chromium, with `pages/` served by a local static server: both pages load with no request outside the folder and no error in the console; every figure draws, at widths of 1280 and 390 px on the page and at both sizes of a slide; every option of every control changes the figure, or is disabled and reads *not run*; the keyboard reaches every control and pages the deck; the static export of a figure shows the same marks as the live figure in its opening state; the rules of *The slides*, *The look* and *The rules of the host* hold |
| B10, the budget | The showcases stay within 6 core-hours in all and 2 for one animation, and `build.md` gives each one's time |
| B11, form | Every change is under this folder, apart from the measures log that `just land` writes. `pyproject.toml`, `uv.lock` and `src/` are untouched. Markdown follows `.claude/rules/internal-docs.md`, and `uv run --frozen just land` passes |

### The checks of the interactive figures

`figures.md` gives a check for I3-1 alone among the interactive figures. These are registered here
for the others. Each is computed from the table the figure draws.

| Figure | The check |
|---|---|
| I0-1 | Every cell of every card equals its cell of the front table of `report.md`, as text |
| I5a-1 | 1.79 and 2.63, as for S5a-1, and for K2 the rest norms of `results/runs.csv` on its two levels |
| I5b-1 | Every median and ratio of the table *The cost of a step is a range* in the spike's report that the step times give; the check's 3.7 and 6.4 equal `check.md`'s |
| I5c-1 | The largest flux difference of the acetate-like buffer at −100 mV is 19 % at the published rate and 3 × 10⁻⁵ at a factor of 10⁶; the profiles are those of S5c-2 |
| I2-1 | The marks M1 to M5 of the index, V1, V2 and V3 in the two tables of marks of the spike's report, on both ranges, and the cells of S2-1; the exploratory variant's marks equal `results/after-check.txt` |
| I2b-1 | The marks M1 to M5, the cells' ρ and the block's ρ that `results/scores.md` prints, for each model, range and reference. The file's other values are not drawn; M6, a timing, is quoted as the spike's if it is shown at all |
| I1-1 | The shares within 0.5 nm of a rim equal those of the spike's report, *The sensitivity along the wall*, for each state, quantity and parameter |

## The checkpoint

**A proposal of the parent session, for the author to accept or refuse at approval.** The builder
first builds one slice on every surface: I0-1, the three figures of Spike 2b (S2b-1, S2b-2 and
I2b-1), the animation A5c-1 and the last frame of A2-1 as a still, which is the one field picture.
The slice stands in the illustrated report, on the page, and on these slides: items 1 to 3 of the
deck's order, Spike 2b's, and the figure slides of A5c-1 and A2-1. The builder hands the slice back,
and the parent session publishes it privately for the author's look.

While the author looks, the builder carries on with what the look cannot change: the extraction
and the checks of every other figure, and the showcases. It builds no further figure module until
the author's answer, which comes as a ruling. If the author refuses the checkpoint, the builder
builds everything and hands back once.

## Rules for the session

- **The branch** is `claude/report-out-figures`, cut from `claude/festive-allen-gqh2w1` at the
  commit that records this brief's approval. The builder fetches each spike's branch by name and
  changes nothing on any of them, nor on `claude/report-out`.
- **These files are not edited:** `report.md`, `figures.md`, `sources.md`, both briefs, the
  rulings and `check.md`.
- **A fault in `figures.md` is reported, not repaired.** Where a path or a column's name is plainly
  a slip and the right one is not in doubt, the builder uses the right one and records it under
  *Departures from the brief* in `build.md`. Where a number, an axis or a claim is in doubt, the
  figure waits for the parent session's answer.
- **No solve is run** but the four showcases, and no dependency is added to the project. No cloud
  credential is used, no Google or Colab service is called, nothing is published and no pull
  request is opened.
- **Every change is landed** with `uv run --frozen just land <log>`.
- **A doubt goes to the parent session** by message, and the builder carries on with what does not
  depend on the answer.
- **This brief is not edited** after its approval. Later rulings go in `ruling-N.md` beside it.

## The hand-back and the check

The builder sends the parent session one message with: the commit; a table of every identifier as
built, stopped or waiting; the tables of checks; each showcase's test and core-hours; the Chromium
version; the list of labels; and the departures. With the checkpoint accepted there are two
hand-backs, the slice and the whole.

The parent session then has stage 2 checked by two fresh agents, Opus 5.6 at high effort. The
first has every source open. It recomputes each check from the spikes' files by its own code,
compares the tables with their sources, tests the marks on the text by its own scripts and drives
both pages in a browser. The second is B4's reader and sees the images, the captions and the
questions alone. The check is recorded in `check.md`, the parent session publishes both pages
privately, and the author's changes come back to the builder as rulings.

## The slot

When Spike 4 is checked, the writer fills its section of `report.md` and adds its figures to
`figures.md`, by a ruling of stage 1. A ruling of stage 2 then names the two commits. The builder
merges nothing by hand: it takes the two files at those commits, builds the new figures under the
same marks, and reruns the scripts, which regenerate the illustrated report and both pages from
the new text. The check covers the new figures and every generated file.
