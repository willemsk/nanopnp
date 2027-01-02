# Figure style

This page specifies how the documentation's figures are drawn (QR-15, VER-45). It applies to the figures that
`docs/scripts/figures.py` writes into `docs/assets/figures/`. The same style module ships in the package as
`nanopnp.plot.style`, so that the result plots can adopt it later; they have not adopted it yet.

The style sits between that of [Willems (2021)][willems2021thesis] and the figures it replaced. It takes its
principles from Jean-luc Doumont's [*Effective graphical displays*](https://www.principiae.be/pdfs/TM&Th-4.0-summary.pdf): a figure shows its essential
information on the drawing, and nothing that does not carry information competes with it.

## The author's choices

The author chose these on 27 December 2026, from a set of proposals, and the axis ticks anew on 28 December
(RUL-p1142-1).

| Question | Choice | What it means |
|---|---|---|
| Scope | "Docs now, plots later" | Restyle the documentation's figures with a kit that `nanopnp.plot` can adopt. |
| Text | "On drawing + caption" | Labels, values and equations stand beside what they describe; the page gives one sentence under the figure. |
| Pore shape | "Real where it matters" | Geometry, mesh and charge figures use a real ClyA outline; concept sketches use a simple wall. |
| Direction | "A's colours, B's restraint" | The thesis's colour meanings on grey scaffolding, with one emphasis per figure. |
| Lettering | "Inter" | One open-licensed typeface, kept in the repository. |
| Axis ticks | "Round ticks everywhere", in place of "Meaningful values" | Ticks stand at round values, evenly apart, and at both ends of every axis (*Axes* below). |

## Rules

- A figure has no title, subtitle, legend or bullet panel. Each curve and part is labelled where it is, in its
  own colour.
- Panels carry a bold letter and, where it helps, a quiet title of a few words (`panel_label`).
- Grey is for everything that is not data: spines, leaders, zoom guides and notes. Data and the drawn model use
  ink or a colour that means something.
- A colour keeps its meaning in every figure. A second colour is never added only to tell two neighbours apart;
  line style or a direct label does that.
- A value that `nanopnp` can compute is read from `nanopnp`, never typed into the figure. This covers correction
  factors, stage order, mesh sizes, sweep parents and waves, tolerances and vocabularies.
- A drawing that claims to show a result shows a real one. Sketches are recognisable as sketches.
- An equation follows its specification clause symbol for symbol, and the caption links that clause's section.
- The caption is one sentence that states what the reader should take away, not what the figure contains.
- The alt text describes what is drawn.
- A drawing that is not to scale says so.

## Axes

These rules hold for every figure of the documentation (RUL-p1142-1). They began as the author's marks on the
interactive pages ([review](https://github.com/willemsk/nanopnp/blob/main/records/design/reviews/2026-12-28-explainers.md)).

- **An axis has regular ticks, and ends on a tick at both ends.** The ticks stand at round values, evenly apart, as
  close as their labels leave room for, and an end's value stands there where it has room beside them. The code
  computes them from the data (`docs/scripts/_figures/axes.py`), and no figure types them.
  - Where the drawing chooses a range, as for a current or a factor, it ends at the multiples of a round division of the
    step between its labels that leave the least room empty, with a short tick at each division.
  - Where the data fix a range, as for a colour bar, a map's height or the salt that a correction covers, the ticks at
    its ends carry their values where they collide with no regular label. A colour bar's end carries its value only where
    that is round, which is 0 or 1, 2, 2.5 or 5 times a power of ten, and may run it from its tick towards the middle. An
    end that is not round keeps its tick alone.
  - An axis of a sweep also has a short tick at each value that was solved.
  - A special value, such as the bulk's concentration or a limit, may be marked besides a regular tick and never in its
    place.
  - A logarithmic bar has a tick at each power of ten, and a square-root bar one round value more in its lower half,
    where the regular ticks leave none.
- **An axis is two detached spines** that span the ticked values (`range_axes`). A tick is part of its axis, drawn in the
  same colour and width, with a contrast of at least 3: both are in `second`.
- **An axis's unit stands in its title,** as in *Voltage, mV* or *Velocity, mm/s*, and no tick's label repeats it.
- **A current–voltage curve has the lines of zero current and zero voltage.** They are dashed, so that a curve of small
  currents is told apart from the line it nearly lies on.

## Palette

Each figure is drawn twice, for the light and the dark page. The values are those of `nanopnp.plot.style`.

| Name | Meaning | Light | Dark |
|---|---|---|---|
| `ink` | Data, text, the drawn model | `#1a1917` | `#eceae4` |
| `muted` | Notes, axis text and a second curve with its label | `#5c5951` | `#a3a098` |
| `second` | Axes with their ticks, zero lines, and an arrow or a line that leads from stage to stage | `#736e65` | `#6e717a` |
| `scaffold` | Guides and boxes | `#c8c3b8` | `#4c4e56` |
| `cis` | The cis side and its boundary | `#2f7ed8` | `#6db1ff` |
| `trans` | The trans side and its boundary | `#d62728` | `#ff7b72` |
| `wall` | No-slip walls and the membrane's outline | `#2e8b45` | `#5cc47a` |
| `cation` | Cations and positive charge | `#1f6fb4` | `#74b3ee` |
| `anion` | Anions and negative charge | `#c8322b` | `#ff857c` |
| `protein` | The pore's body | `#cbc7bd` | `#464952` |
| `membrane` | The bilayer | `#cfe8da` | `#24402f` |
| `fluid` | Electrolyte | `#f1f7f7` | `#232a31` |
| `flag` | What fails, stops or is not used | `#a85c00` | `#e0a040` |
| `term_1` to `term_6` | The terms of an ion's flux, in the order in which the equation writes them | `#0b7f68`, `#8759c2`, `#996103`, `#71385e`, `#085209`, `#1b3283` | `#52c599`, `#a082f5`, `#bb7b07`, `#f3adee`, `#e3d467`, `#299aa0` |

Positive charge is blue and negative charge red, as WB-39 has it in the workbench. A reader with red-green colour
blindness cannot tell `wall` from `anion` or `trans` by colour, so each of those marks also carries a label or a
sign.

The interactive figures' maps have a few colours of their own, set in `docs/javascripts/explainers/explainers.css`:

| Name | Meaning | Light | Dark |
|---|---|---|---|
| `paper` | An ion at its bulk concentration, no potential, or water at rest | `#ffffff` | `#101114` |
| `cation`, `cation-deep` | More Na⁺ than in the bulk; a positive potential | `#4c93cf`, `#0a2c4d` | `#3d83bf`, `#d4e8fb` |
| `anion`, `anion-deep` | More Cl⁻ than in the bulk; a negative potential | `#e0685f`, `#570f0b` | `#cf5a52`, `#ffdcd8` |
| `less`, `less-deep` | Less of either ion than in the bulk | `#b9a36a`, `#4d3f16` | `#8a7741`, `#f3e6bd` |
| `water`, `water-deep` | The water's speed | `#5b9fa8`, `#0f3940` | `#4a8f99`, `#d3f2f5` |
| `solid` | The pore's body and the membrane | `#cbc7bd` | `#464952` |
| `edge` | The outline of a control or a colour bar, an axis and a zero line | `#736e65` | `#6e717a` |

`edge` stands there in place of `scaffold`, because an outline that a reader operates or reads a value against needs a
contrast of 3.

The six colours of the terms were chosen by search: each has a contrast of at least 4.5 on the page and on a box, so a
name can be written in it, and the first four stay apart, and apart from `cation` and `anion`, for a reader with
red-green colour blindness. Each term is also labelled where it stands. A seventh is drawn in `ink` with a pattern.

## Interactive figures

The pages of `docs/explore/` hold figures that a reader operates (QR-15, VER-131, VER-132). Their viewer is
`docs/javascripts/explainers/`, plain modules with no build step. The rules above hold there too, with these additions.

- **One declaration.** A study file, `docs/explainers/<name>.yaml`, names what switches and what varies. No module
  names a term, a correction, a species or a switch; each reads them from the study's index. What is new in the model
  therefore appears by itself, and only a new kind of drawing needs code.
- **Computed numbers carry their label** (RUL-0.1127-1). *Illustration, not a prediction* stands beside the current
  with the mesh, the second mesh's effect and the version, and the viewer writes it from the index alone.
- **Equations come from the registry** (RUL-0.1127-2). A part's name is a button, at least 24 px high, over the place
  that the typeset name reserves. A part that cannot be switched is no button and says why.
- **The axes follow the rules above,** with what a live drawing adds. An axis that a study sweeps, the slider's scale
  included, has a tick at each value that was solved. The present state of a curve has a dotted line to each axis and its
  value there, and a regular label that it comes too near gives way. A map has an axis of the distance from the pore's
  axis, to both sides, titled as the axis of heights is. In the viewer and the README's figure an axis and its ticks fill
  whole pixels, because a line that falls between two pixels looks wider and paler than one that does not: a stroke is
  `crispEdges` and does not scale, and a tick drawn as a border has no transform.
- **Off and idle differ by more than colour.** A part that is off stays in place, struck through. A part that is on but
  has no effect, because another is off, has a dotted frame and the words *no effect* on its button, both in ink, since
  `flag` is close to the colour of a term. A sentence beside the switch that caused it says what it left without effect
  and why, and the status line says so to a screen reader. A factor that stands in a part that is off and in one that is
  on says which part it still acts on.
- **The words are those of a scientific text.** The pages and the viewer explain cause and effect in whole sentences and
  proper terms, without slogans or a teaching voice.
- **One scale per page.** The colours of the maps and the length of the bars do not move with a switch, so that what
  changes on the screen is the result. An ion's colours show its concentration relative to the bulk's, so where a study
  varies the salt, the values on its bar move and the note under the maps says so.
- **No result is shown as none.** A state that a check refused clears the maps, gives the reason and offers the nearest
  states that have a result. It never keeps the last state's picture.
- **A reading holds no more digits than its byte.** A difference that the maps' encoding cannot hold is not shown as
  one.
- **A direction needs a speed.** Water whose speed reads as zero is *at rest*, and no arrow is drawn below 0.35% of the
  page's greatest speed. That is the fastest flow at an arrow's place in the data without a voltage.
- **Nothing moves by itself,** and a reader who asks for reduced motion sees each change at once.
- **Without a script** the page shows a drawing of the same data, the label, a table and the links. The drawing comes
  from `docs/scripts/_figures/explainers.py`, once for a wide page and once for a phone (`-narrow`), and the table from
  `docs/scripts/explainer_pages.py`. Neither names a study.

**The validation page's figure** (RUL-12.04-9) is drawn by the same viewer, in `comparison.mjs`, and is no study: its data
are the numbers that were compared, which `docs/scripts/generate.py` writes from the committed record. A result's verdict
is told by the shape of its mark as well as its colour, and the buttons that choose a verdict are the key. What passes is
in `ink`, what misses in `flag`. A few numbers far beyond the rest stand at the edge of the scale as triangles.

How a page is added stands in [Contributing](../project/contributing.md#adding-an-interactive-page). The design's
review, with the outcome of each finding, is in `records/design/explainers/`.

## The README's animated figure

`voltage-sweep` stands in `README.md` and on the documentation's front page (RUL-0.1127-25). It shows the maps of the
*Voltage and salt* study beside the current–voltage curve over the solved voltages, up and back down, and follows these
rules besides those above:

- **It rests at each solved state and moves to the next** (RUL-0.1127-26). A rest lasts 1 s, the first and the last 2 s,
  and a move 0.6 s. During a move the next state's maps fade in over the present ones, which stay opaque beneath them, so
  that nothing flashes or dims half-way, and the marker goes along the curve's line.
- **A number is a solved state's.** A state's voltage and current, large and at the two axes, stand at full strength only
  while the figure rests at it. They fade out in the first half of a move and the next state's fade in in the second, so
  that nothing is counted between two states and no number is read over another state's maps. A label of an axis gives
  way, in the same manner, to the value of the state beside it.
- **Colours and scales are the pages'.** The ramps are read from `explainers.css` and the ranges from the index, over
  every state of the page. The bars have regular ticks, as close as their labels leave room for at this smaller size. The
  arrows stand 1.5 nm apart in place of 0.9 nm, and the contour lines of the potential are left out.
- **The label stands in the picture**, as *Illustration, not a prediction*, and opens the caption's last sentences, since
  a picture is copied without its caption.
- **It holds still for a reader who asks for reduced motion**, by a rule in the SVG itself. Chromium and Firefox apply
  the system's setting inside a picture. It then shows the first state, as the still drawings `voltage-sweep-still` do.
- **No text is cut off.** The generator measures each text by its font, and stops where one comes within 4 px of either
  side of the drawing, or runs over its top or foot.
- **Two drawings for each theme**, the wide one at 840 px and `-narrow` for a phone at 358 px. In the README the wide
  drawing of a theme is the first `<source>`: where a reader has chosen a theme on GitHub, its script takes that
  theme's first one whatever the width.
- **The maps are not in the repository.** The parts drawn from them stand in groups named after their file, whose name is
  a digest, and their place in it. `figures.py` draws them where `explainers.py fetch` has put the files, and takes them
  from the committed drawing otherwise. CI's `--check` therefore compares everything but the pixels, and fails where the
  index names other maps than the drawing holds, or where the colours, the ranges or the spacing of the arrows are not
  those that it was drawn with (`data-look`). A change to the code that draws the pictures is not noticed there. After
  such a change or a new computation, run `fetch` before `figures.py`.

## Type and size

Lettering is Inter, with `cmsy10` for script capitals in equations. The sizes are 11 pt for panel letters, 9.5 pt
for text, 8.5 pt for labels and ticks and 8 pt for notes. A figure is 7.8 in wide, which the site shows at about
0.9 of that size in its 688 px column. A figure is judged at that width, in both themes.

## The parts

| Part | Where | Holds |
|---|---|---|
| Palettes, lettering, axes, labels, saving | `src/nanopnp/plot/style.py` | `house_style`, `range_axes`, `label`, `leader`, `dimension`, `panel_label`, `save_svg` |
| Drawn parts | `src/nanopnp/plot/glyphs.py` | pore, membrane, axis, ions, arrows and flow nodes |
| Places of the ticks | `docs/scripts/_figures/axes.py` | the round steps, the ends of an axis and their labels, for every figure |
| Shared drawings | `docs/scripts/_figures/common.py` | the whole domain, the pore window, the mesh, charge colours |
| Figures | `docs/scripts/_figures/{physics,geometry,workflows}.py` | one `draw(palette)` function each |
| Interactive pages' static figures | `docs/scripts/_figures/explainers.py` | a wide and a narrow drawing for each index in `docs/explainers/` |
| The README's animated figure | `docs/scripts/_figures/sweep.py` | the moving and the still drawing, wide and narrow |
| Interactive figures | `docs/javascripts/explainers/` | the viewer: one module for each part, and its styles |
| Data from a run | `docs/scripts/_figures/data/clya-2wcd.npz` | PDB 2WCD through the pipeline, built by `make_data.py` |
| Fonts | `docs/scripts/_figures/fonts/` | Inter, subset, under the SIL Open Font Licence (`OFL.txt`) |

The outline in concept figures is the shipped `clya_reference_profile`. The mesh, charge and structure figures use
the outline that `nanopnp` traced from 2WCD, because they show that run.

## Adding or changing a figure

1. Write or edit a `draw(palette)` function, and register it in `REGISTRY` in `docs/scripts/figures.py`.
2. Run `uv run docs/scripts/figures.py --only <slug>`.
3. Render both SVGs to PNG and look at them at the page's width.
4. Embed the light and the dark file with `#only-light` and `#only-dark`, and put the caption under them with
   `{ .np-caption }`.
5. Run `uv run just docs`.

To rebuild the data after a change to the structure or meshing stages, run
`uv run docs/scripts/_figures/make_data.py`, which takes a few minutes.

## Reproducibility

An SVG holds no date and no random identifier, and its text is drawn as paths from the fonts in the repository.
Meshes, atoms and fields are stored as pictures at 200 dpi in 256 colours. CI runs `figures.py --check`, which
redraws every figure and compares the wording exactly, the numbers to 0.01 and the pictures by their mean
difference, so that another machine's last decimal does not fail the build.

<!-- bibliography-refs:start -->
[willems2021thesis]: ../reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
