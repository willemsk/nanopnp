# How the slides are built

**Status:** the builder's record under [brief-slides.md](../../brief-slides.md). Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

The writer's `slides/deck.md` holds every word of the deck and says what each picture shows. This
file says how the deck is made from it.

## How to rebuild

```bash
./rebuild.sh            # from slides/deck.md of the working tree
./rebuild.sh 40786f489  # from deck.md of a commit
```

`rebuild.sh` writes `page/index.html` and checks the deck at 1280 × 720 and at 1920 × 1080. It takes
about a minute and stops with an error where the deck has a fault. It needs `node`, which runs the
vendored KaTeX.

| Script | What it does |
|---|---|
| `deck.py` | Reads `deck.md`: one entry for each slide, with its nested fields |
| `visuals.py` | Holds the picture and the layout of each slide, and the places where a formula is cut into its terms |
| `build.py` | Writes `page/index.html`. It stops where a formula and its cuts differ |
| `check.py` | Opens every slide at both sizes and works every control. `--pictures <folder>` keeps a photograph of each state |
| `tiles.py` | Writes the maps, meshes and renderings of `page/pictures/`, without a word on them |

`tiles.py` runs as `uv run --frozen --with brotli python tiles.py [name ...]`. It reads the solved
fields of the report from `~/.cache/nanopnp-paper-figures`, which
[the report's solves](../../paper/scripts/README.md) fill, and the committed boxes of Spike 4. The
deck needed no new solve.

## What the pictures hold

- **The words** are those of `deck.md`. The labels stand in the modules of `page/modules/`, and
  `check.py` looks for each quoted label and control of `deck.md` in its slide.
- **The tables** in `page/data/` are copies of those in `paper/page/data/` or `pages/data/`, byte for
  byte. `check.py` compares their SHA-256 hashes.
- **The colours:** only Na⁺ is purple and only Cl⁻ is orange. `LOOKS` in `page/modules/shared/kit.js`
  gives each model of the electrolyte its colour and its shape for the whole deck.
- **Every pore** stands upright with its *cis* side on top.
- **A picture** is drawn in px of a slide of 1280 × 720 and scaled as a whole.

## What the check covers

`check.py` reports the following faults, in every state that a control can take:

- Text that overlaps, that is cut off or that runs under the bar of buttons.
- Slide text under 22 px, or a label under 16 px, on a slide of 1280 × 720.
- A picture that takes less than half of its slide. The conclusions and the closing slides are exempt.
- A key, a button, a panel, an address, a slider or a turning box that does nothing.
- A message on the console, and a request that fails or leaves the folder.
- A folder over 8 MB.

It cannot see a label that lies over a curve or a line, so look at the photographs after a change of
a picture.
