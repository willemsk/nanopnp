# Report-out of the future-directions spikes — stage 2, the figures, the page and the slides: brief

**Status:** draft of 23 December 2026, not yet reviewed and not yet approved. No work starts from
it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

Stage 1 of the report-out produced the written report under [brief.md](brief.md) and its rulings 1
to 3, and the author approved its text ([check.md](check.md), *The author's approval*). This brief
covers what stage 1 left as captions: the figures, the four animations, an explorable page and a
set of HTML slides. It asks for no new text and no new result.

## What is fixed

- **The author's decisions** of 23 December 2026, in the table of [brief.md](brief.md): the reader
  is the author, for the replan; the page and the slides share one set of figures; the animations
  are showcase cases solved anew and labelled as illustrations; Opus 5.6 at high effort builds; the
  page and the slides are published privately and their source is committed.
- **The text.** [report.md](report.md) as approved, the writer's commit `ed83736`, which is this
  branch's copy at `b34c2ac`. Stage 2 changes no word of it.
- **The figures.** [figures.md](figures.md) specifies 14 static figures, 8 interactive figures and
  4 animations. Each entry's data, axes, *What the reader must read off*, *What would mislead*,
  *A check*, caption and text alternative govern the figure. This brief adds how they are built and
  judged, and changes no entry.
- **The slot.** Spike 4 has no figure yet. Stage 2 builds none for it, and its section reads
  *Result: not yet checked* on every surface until a ruling fills it (*The slot*, below).

## What stage 2 delivers

Everything goes in this folder, on the builder's own branch.

| Path | What it holds |
|---|---|
| `site/data/` | One reduced table for each figure, with `manifest.json` |
| `site/figures/` | One module for each identifier of `figures.md`, and the helpers they share |
| `site/page.html` | The explorable page |
| `site/slides.html` | The slides |
| `site/vendor/` | Any library or font the pages load, each with its licence |
| `figures/` | The static exports: `<identifier>.svg` and `<identifier>.png` |
| `report-illustrated.md` | The report with each caption's figure above it, generated |
| `build/` | The scripts: extraction, the four showcases, the checks, the export, the pages |
| `build.md` | How to rebuild, the table of checks, the labels, and *Departures from the brief* |

**One set of figure components** means this: a figure is drawn by one module, and the static
export, the page and the slides all call that module. No figure is drawn twice in two tools. The
static export is the module's own drawing, captured in a headless browser, with its controls
hidden.

## The data

- **Each source is read with `git show <commit>:<path>`** from the spike's branch at the commit
  that `figures.md` names, fetched by name. Nothing is changed on a spike's branch.
- **`build/extract.py` writes the reduced tables.** A table holds only the rows and columns its
  figure draws. `site/data/manifest.json` names, for each table, every source with its branch,
  commit, path and the SHA-256 of its content.
- **Every number a figure shows is in a table.** Where `figures.md` asks stage 2 to compute a
  value (Spearman's ρ in each cell for S2-1 and S2b-1, the landscape of I3-1, a median or a ratio
  of I5b-1), the extraction computes it in Python by the rule the entry and the spike's brief give,
  for every setting of the figure's controls. The browser's code places points on axes and filters
  rows. It computes no statistic, ratio, fit or integral.
- **Where a file supersedes another,** the entry says which, and the superseded one is not read.

## The illustrated report

`build/` generates `report-illustrated.md` from `report.md`. Each block quote that starts with a
figure's identifier gains one line above it, the image `figures/<identifier>.png`. For an
animation the image is a strip of three frames: the first, the last, and the one the entry's
*What must be said* or *How far each converges* turns on (for A5b-1, the frame at which the run
without stabilisation stops). A first line says that the file is generated and names its source.
Nothing else differs, and `report.md` itself is not edited: the writer still owns it, and Spike
4's slot will change it.

## The four showcases

An animation is played by its module from committed frames, with play, pause, a step in each
direction and a slider. It is not a video file.

**Where a showcase runs.** Each runs in a `git worktree` of the spike's branch at the commit that
`figures.md` names, with that commit's lock (`uv sync --frozen`), so that the solve is the spike's
own. Stage 2's wrapper lives in `build/showcase/` on the builder's branch and imports the spike's
scripts. It writes the frames to `site/data/` and commits nothing on the spike's branch. For A2-1
the worktree is Spike 2b's at `271764f`: its folder holds `terms.py`, and under `spike2/` the same
`reference.py` and `rom.py` as Spike 2's branch at `9e12d25`.

**Every frame records** the solver's own status, the Newton iterations and, where nanopnp's gates
ran, their outcome. A state that did not converge is never drawn as a solution: the animation
stops there and says so on the frame, as the entries of A5b-1 require.

**Each showcase reproduces the spike first.** Before any new frame is kept, the frames at points
the spike ran are compared with the spike's committed values.

| Animation | The test of reproduction, registered here |
|---|---|
| A5c-1, pH through the pore | At −100 and +100 mV the new axis profiles of the three models differ from those of `results/buffer/limit-acetate-like-*.json` by at most 0.002 in pH, which is Q6's bound. The largest gap between the reacting species and the reduction is 0.152 |
| A1-1, sensitivity along the wall | At 0.1 M and ±100 mV, and at 1 M and +100 mV, each new curve differs from the one in `results/reported-wall-<state>.json` by at most 0.1 % of that curve's largest absolute value |
| A5b-1, stabilisation rescue | The coupled law without stabilisation stops at the positivity gate on the step that `results/rescue.csv` records, and with the streamline term it reaches +50 mV. The total of Newton iterations is reported beside the file's 92, and a difference is stated |
| A2-1, ion cloud at the mouth | At the four scored designs the new conductance differs from `conductance_S` of `results/reference.csv` by at most 0.5 %, and V3's conductance from `V3_G_S` of `results/rom.csv` by at most 10⁻⁶ of its value. Na⁺ on the axis at the mouths in the last frame is reported beside the check's 20 to 29 times bulk, as a guide and not a test. W2 has no committed value on this design, and `build.md` says so |

Where a test fails, that animation is not built. The builder reports the two values and corrects
nothing.

**The budget** is 6 core-hours for all showcase solves, retakes included, and at most 2 for one
animation. Core-hours are wall time multiplied by the cores in use. At either limit the builder
stops solving and reports.

**Every animation says what it is.** The words *Illustration solved for the report* stand on the
animation itself on every surface, not in the caption alone, and each sentence of the entry's
*What must be said* stands beside it.

## The explorable page

The page is the approved report made explorable, and holds no other prose.

- **Its text is generated** from `report.md` by the build, with the `markdown` package the lock
  already holds. No sentence is typed into the page by hand.
- **Each caption's figure is live in its place,** with the caption beneath it. The interactive
  figure of a section follows that section's last static figure. I0-1 stands at the top and is the
  page's way in: its cards link to the sections.
- **A contents list** by wave stays in reach while reading, and each section has a plain name in
  the address (`#spike-2b`), so that a place can be bookmarked.
- **It reads on a phone:** at a width of 390 px no figure is cut off and no control is out of
  reach.

## The slides

The Slides type of the artifact host runs no script on a slide, so live figures need a plain page.
The deck is therefore one HTML file that pages sideways.

- **The order is fixed:** a title slide; I0-1 whole; one slide for each wave with its rows of the
  front table; *Decisions open*; then, for each spike in the report's order, one slide with the
  spike's rows of the front table (the item, the verdict as registered, the ruling beside it, what
  the replan may plan, the caveat that matters most, the decision open), and one slide for each of
  its figures with the caption and, for an animation, what must be said; then *What no spike
  tested*, *What the spikes found beside their questions* and the costs of *How the spikes were
  run*. The deck has at most 60 slides.
- **A proposal of the parent session, for the author to accept or refuse at approval: the deck's
  words are the report's.** Every sentence on a slide is a sentence, a list entry or a table cell
  of `report.md`, or a caption or a *What must be said* of `figures.md`, word for word. The builder
  selects and does not rephrase. The only other words are labels: a slide's heading that names a
  spike, a wave or a part of the report, a figure's axis, legend, control and status, the
  navigation, and the line that sends the reader to a section of the report for its limits. If the
  author refuses, the builder may condense in its own words, and the author approves the deck's
  text before it is published.
- **A slide is 16:9** and is read at 1280 by 720 px and at 1920 by 1080 px. The arrow keys and two
  buttons page through it, and each slide has a name in the address (`#slide-12`).

## The look

- **The starting point is `DESIGN.md`** at the repository's root: its ink, panel and line colours,
  its single accent, and Inter with JetBrains Mono for numbers. The page and the slides are
  documents and not the workbench, so its spacing and type sizes do not bind.
- **A colour never carries a meaning alone.** A series differs by marker or line style as well, and
  is labelled at the line where there is room. A status has a word.
- **A verdict is not coloured by how good it is.** `figures.md` forbids a colour or a mark that
  ranks a verdict beyond its words. *pass* and *fail* may take the semantic colours only where the
  registered class is literally one of those words, and a failure is set in the same size and
  weight as a pass.
- **Every figure shows its status,** *registered*, *exploratory* or *illustration*, as a word on
  the figure. A figure that mixes two marks which part is which, as its entry says.
- **A heat map prints its numbers,** and its scale is one on which 0.6 and 0.9 differ plainly.
- **Text meets a contrast of 4.5 to 1.** Every control is reached and worked by keyboard. With
  *reduce motion* set, no animation plays by itself.
- **Each figure carries its text alternative** from `figures.md`, as the figure's description for
  a screen reader and as a line a reader can open.

Where the session has the `dataviz` skill, it loads it before the first figure.

## The rules of the host

The parent session publishes the page and the slides as two private artifacts, each with its HTML
as `index.html` and the same `data/`, `figures/` and `vendor/` beside it. The builder publishes
nothing. Both pages must meet the host's rules:

- The file starts with `<!DOCTYPE html>`, has a `<title>`, and directly after it a
  `<meta name="claude:search" content="…">` of two to four plain sentences, under 600 characters,
  that say what the page is and how it is used.
- **A page loads only its own files,** by relative path. It makes no request to another host: a
  library or a font is a file under `site/vendor/` at a pinned version, with its licence text
  beside it and its version and SHA-256 in `build.md`. Only permissive licences qualify (MIT, ISC,
  BSD, Apache-2.0, and OFL for a font). The libraries together stay under 600 KB.
- The code is plain scripts or modules, not bundled and not minified; a vendored library is the
  exception. There is no build step in the browser's code and no framework.
- Nothing calls `alert`, `confirm`, `prompt` or `window.print`, starts a download, or opens a
  frame of another site. Full screen is asked for only from a click, and a refusal is caught.
- The deck pages sideways as a native scroller: `overflow-x: auto` with
  `scroll-snap-type: x mandatory`, one snap child for each slide, and buttons and arrow keys that
  call `scrollIntoView`.
- Only a plain `#name` passes through the address. The names `settings`, `sidebar`, `customize`,
  `upgrade`, `downloads` and any that starts `comment-` are the host's and are not used.
- `localStorage` may hold a reader's convenience (the last slide, a chosen control) inside
  `try`/`catch`, and the page works without it.
- No image is in AVIF or HEIC. `site/` as a whole stays under 8 MB.

## The marks

These are registered before the builder starts. The check of stage 2 reports against each.

| Mark | What is required |
|---|---|
| B1, traced data | Every value a figure draws is in a table under `site/data/` that `build/extract.py` or a showcase wrote. The manifest names each source with its commit, path and SHA-256. A second run of the extraction gives every extracted table byte for byte. The browser's code computes nothing but positions and filters |
| B2, the checks | For each entry of `figures.md` with *A check*, `build/check.py` computes the number from the table the figure draws, and it agrees with the entry to the digits printed there. `build.md` lists each with both values. Where one disagrees, that figure is not built: the builder stops on it, reports and corrects nothing |
| B3, nothing misleading | For each item of each entry's *What would mislead*, `build.md` says in one sentence how the figure avoids it, and the built figure does |
| B4, what must be read off | A fresh reader who has a static figure's image and caption alone answers a question that the parent session draws from *What the reader must read off* and holds back. For an interactive figure, `build.md` gives the settings that show it, and the checker reaches it by them |
| B5, the text | `report.md` is unchanged. `report-illustrated.md` differs from it by the image lines and the first line alone, which a script confirms by removing them. Every caption on the page and the slides equals the entry's, and every figure has its text alternative |
| B6, no new claim | The page's prose is generated from `report.md`. The slides meet the rule on their words that the author chose, which a script confirms against `report.md`, `figures.md` and the list of labels in `build.md`. Each verdict is in the words of the table of [brief.md](brief.md) and of [ruling-1.md](ruling-1.md); a ruling stands beside its verdict with its date and never in its place; the slot reads *Result: not yet checked* |
| B7, the illustrations | Each animation passes its test of reproduction. Every frame records the solver's status, and none that did not converge is drawn as a solution. The words *Illustration solved for the report* and each sentence of *What must be said* stand with the animation on every surface |
| B8, the rebuild | From a clean clone with the spikes' branches fetched, the commands of `build.md` rebuild the tables, the SVG exports, `report-illustrated.md` and both pages, and each is the committed file byte for byte. The showcases have their own command and are not part of this run; their frames are committed with the solver's log |
| B9, it works | In headless Chromium, from the folder alone: both pages load with no request outside the folder and no error in the console; every figure draws, at widths of 1280 and 390 px on the page and at both sizes of a slide; every option of every control changes the figure; the keyboard reaches every control and pages the deck; the rules of *The look* and of *The rules of the host* hold |
| B10, the budget | The showcases stay within 6 core-hours in all and 2 for one animation, and `build.md` gives each one's time |
| B11, form | Every change is under this folder. `pyproject.toml`, `uv.lock` and `src/` are untouched. Markdown follows `.claude/rules/internal-docs.md`, and `uv run --frozen just land` passes |

## The checkpoint

**A proposal of the parent session, for the author to accept or refuse at approval.** The builder
first builds one slice on every surface: I0-1, the three figures of Spike 2b (S2b-1, S2b-2 and
I2b-1) and the animation A5c-1, in the illustrated report, the page and the slides. It hands the
slice back, and the parent session publishes it privately for the author's look.

While the author looks, the builder carries on with what the look cannot change: the extraction
and the checks of every other figure, and the other three showcases. It builds no further figure
module until the author's answer, which comes as a ruling. If the author refuses the checkpoint,
the builder builds everything and hands back once.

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

The builder sends the parent session one message with the commit; a table of every identifier as
built, stopped or waiting; the table of checks; each showcase's test and core-hours; and the
departures. With the checkpoint accepted there are two hand-backs, the slice and the whole.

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
same marks, and reruns the build, which regenerates the illustrated report and both pages from the
new text. The check covers the new figures and every generated file.
