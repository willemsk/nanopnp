# Interactive notebooks

`nanopnp` ships six interactive [marimo](https://marimo.io) notebooks in the repository's
`notebooks/` directory. They require the `notebook` extra (which installs both `plot` and `marimo`)
and share a single artefact store at `notebooks/.store` unless `$NANOPNP_STORE` overrides it, so
stages computed in one notebook are reused automatically by later notebooks.

| Notebook | What it explores | README |
|---|---|---|
| `01-geometry` | Taking ClyA (`2WCD`) through the geometry pipeline with interactive sliders for contour isolevel and mesh size | [01-geometry](https://github.com/willemsk/nanopnp/blob/main/notebooks/01-geometry/README.md) |
| `02-charge` | Protonating `2WCD`, inspecting deposited fixed charges on the mesh, and visualising ePNP-NS correction curves | [02-charge](https://github.com/willemsk/nanopnp/blob/main/notebooks/02-charge/README.md) |
| `03-solve` | Building and solving a charged cylindrical pore with `Case.cylinder()`, inspecting 2D fields, cutlines, and outputs | [03-solve](https://github.com/willemsk/nanopnp/blob/main/notebooks/03-solve/README.md) |
| `04-sweep` | Running a multi-bias I–V sweep with `session.sweep()` and inspecting current rectification | [04-sweep](https://github.com/willemsk/nanopnp/blob/main/notebooks/04-sweep/README.md) |
| `05-cylinder` | End-to-end cylindrical pore workflow: meshing, single-point solve, spatial profiles, and I–V sweep | [05-cylinder](https://github.com/willemsk/nanopnp/blob/main/notebooks/05-cylinder/README.md) |
| `06-2wcd` | End-to-end ClyA (`2WCD`) workflow from PDB structure to charged ePNP-NS solve and field visualisations | [06-2wcd](https://github.com/willemsk/nanopnp/blob/main/notebooks/06-2wcd/README.md) |

## Running a notebook

From inside a notebook's directory (prefix with `uv run` in a git checkout):

```bash
python notebook.py       # run headless with default parameters
marimo edit notebook.py  # open interactively in your browser
```

Each notebook's README on GitHub describes its interactive controls and expected outputs in detail.

## A notebook of your own project

The workbench writes notebooks too: *Open in Marimo* on a plot group in Analysis saves a notebook that
reads that plot from your project as `notebooks/<group>.py` in the project folder, and opens it in
marimo in a new browser tab. It runs headless in the same way, from the project folder:

```bash
python notebooks/potential.py
marimo edit notebooks/potential.py
```

The notebook finds the project from its own place, two folders up, so it keeps working when you move
the project folder. The workbench never writes over a notebook you have saved, and exporting the project
copies the `notebooks/` folder. See [Python beside the workbench](workbench.md#python-beside-the-workbench).
