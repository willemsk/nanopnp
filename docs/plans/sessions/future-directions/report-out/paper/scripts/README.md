# How the paper's figures and page are built

**Status:** the builder's record under [brief-paper.md](../../brief-paper.md). Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

The writer's `figures.md` says what each figure must show. This file says how each one is made,
which numbers its solve returned, and what a reader of the scripts has to know.

## How to rebuild

Every command runs in this folder. `brotli` reads the page's font and is not a dependency of the
project.

```bash
draw() { uv run --frozen --with brotli python "$@"; }
draw boxes.py               # 4-a, 4-b, 4-c and the atoms of the turning box
draw md_figures.py          # 4-d, 4-e
draw base_figures.py        # G1, G2, G3
draw shape_figures.py       # 1-a
draw screening_figures.py   # 2-a, 2-b
draw sphere_figures.py      # 3-a, 3-b
draw consistent_figures.py  # 5a-a, 5a-b, 5b-a, 5b-b, 5c-a
draw data_figures.py        # the 21 figures and animations of the present report
./rebuild.sh                # page/index.html from the writer's latest text, and its check
```

`rebuild.sh` is the one command after a change of `report.md`. It fetches `claude/report-paper`, or the
branch it is given, runs `page.py` and `check_page.py`, and stops with an error where the page has a
fault. It takes about a minute.

- A script takes the names of single figures as arguments.
- `page.py` without `--ref` reads `report.md` of the working tree. It names each mention that has no
  target and each figure that the text leaves out. It needs `node`.
- `check_page.py` opens the page at 1440 px and at 390 px, and prints a line for each fault: a message
  on the console, a request that leaves the folder, a link without a target, a picture that does not
  load, or a page wider than its window.
- G2, G3, 1-a, 3-a, 3-b, 5a-a, 5a-b and 5b-a read solved fields from
  `~/.cache/nanopnp-paper-figures`, which the solves below fill.

## The solves

Each script in `solves/` runs in a `git worktree` of its spike's commit, outside the repository's
folder, after `uv sync --frozen --all-extras` there, with `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`
and `MKL_NUM_THREADS` at 1. The head of each script gives its command. It writes nothing into the
worktree.

| Script | Commit | Figures | What it returned, and what the record holds |
|---|---|---|---|
| `base_pore.py` | `b7869d9` | G2, G3 | At +50 mV, 0.0771 nA and 0.460 nm³/ns at 0.1 M, and 0.514 nA and 0.399 nm³/ns at 1 M. The record holds the same |
| `spike1_mesh.py` | `3dbeea8` | 1-a | No solve of the model. The mesh follows a constriction of 0.6 nm and passes the spike's quality gate |
| `spike3_pore.py` | `87110b6` | 3-a, 3-b | 443.185 pA open. With the sphere 436.108 pA, −1.7135 pN of electrical and 1.5257 pN of viscous force. `reference.csv` holds the same |
| `spike5a_rim.py` | `b7869d9` | 5a-a, 5a-b | Norms of 0.936697 and 0.271107, and shares of 98.4616 % and 14.9886 % within 0.05 nm of a rim. `after-check-source.csv` holds the same |
| `spike5b_wall.py` | `08427d0` | 5b-a | The least Cl⁻ of the refused iterate is −7.25171 mol/m³, as in the present report's A5b-1 |

They took 0.22 of the 6 core-hours. [core-hours.csv](solves/core-hours.csv) lists each one, two
first solves of the base pore at +100 mV included, which no figure uses. The imports are not
counted.

## What the figures hold

- **The boxes** are the committed ends of the equilibrations at `9d404b2`, each molecule wrapped as a
  whole. `atoms.py` draws them: spheres and sticks in parallel projection, so that a scale bar holds
  everywhere. An ion shows through the water in front of it, more faintly the deeper it lies. In 4-a
  only the water within 1.6 nm of a visible face is drawn.
- **The first shells of 4-b** reach to the first minimum of the ion–oxygen distribution over the
  200 ns of production, 0.29 and 0.355 nm. The enlarged ions have the commonest number of waters in
  this frame, 4 and 5. The averages over production are 4.4 and 5.3.
- **4-c** is moved along the periodic plane, so that no charged site stands on the drawing's edge.
- **4-d:** the circles touch where the Lennard-Jones energy of an ion and water's oxygen is zero.
  Madrid-Transport gives that distance for each pair. For OPC it is the mean of the two diameters.
- **4-e** returns the recorded diffusivity of Na⁺ at 1 mol/kg, 1.3165 × 10⁻⁹ m²/s, from the 100
  blocks.
- **2-b** takes the pore of A2-1. `screening_figures.py --resistances`, run in Spike 2b's folder at
  `271764f`, prints its resistances again.
- **5a-a:** the blended permittivity has a small step at 2 nm. On the membrane's side the program
  blends towards ion-free water, at 78.15, and on the electrolyte's side towards about 72.

## What changed in the present figures

The modules in `page/modules/` are copies of the deck's, and the tables in `page/data/` are the
deck's own, byte for byte. The labels have the plain names, and the line with a figure's identifier
and its status is gone, because the caption says both. Purple and orange now mean Na⁺ and Cl⁻ alone.
The models take teal, grey, magenta and ochre, and the ranks a teal scale. No drawn value changed.

## The page

`page/` stands on its own: the page, its modules, tables and pictures, Inter and JetBrains Mono, and
the style sheet and fonts of KaTeX 0.19.1. Each vendored part has its licence beside it. The
equations are set when the page is built, by the copy of KaTeX in `vendor/katex/`. Under each
chapter's heading stand links to its sections and to its parts of the appendices, and under each of
those parts a link back. A browser without
scripts still shows every equation and a still image of every figure. On a phone a wide figure, table
or equation scrolls inside its own frame.
