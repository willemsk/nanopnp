# Getting started

## Installation

`nanopnp` supports Python 3.12 to 3.14 on Linux, macOS, and Windows. Every dependency—including
the NGSolve/Netgen finite-element solver—ships as a prebuilt binary wheel, so you do not need a C++
compiler.

`nanopnp` is not yet published on PyPI. Until then, install the latest release wheel from
[GitHub Releases](https://github.com/willemsk/nanopnp/releases) using
[uv](https://docs.astral.sh/uv/):

```bash
uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.8.0/nanopnp-0.8.0-py3-none-any.whl"
```

You can also install directly from the repository with `pip`:

```bash
pip install "nanopnp @ git+https://github.com/willemsk/nanopnp"
```

Note that installing directly from git does not build the workbench's front end, so `nanopnp gui`
stops with a message saying that the front end is not built. To use the workbench, install a release
wheel or build the front end from a local checkout (see [From a checkout](#from-a-checkout) below).

### Optional extras

The default installation provides the solver core. Add any combination of optional extras depending
on your workflow:

- `structure`: build geometries and charge fields from protein structures or MD trajectories
  ([Structures and trajectories](guide/structures.md))
- `gui`: launch the local browser workbench ([The workbench](guide/workbench.md))
- `plot`: generate Matplotlib figures with `nanopnp plot` and the Python API
  ([Outputs and quantities](guide/outputs.md#figures))
- `notebook`: run the [interactive marimo notebooks](guide/notebooks.md) and the workbench's
  *Open in Marimo* (includes `plot`)
- `console`: run IPython's prompt in the workbench's
  [Python console](guide/workbench/python.md#the-console), which otherwise runs a plain prompt
- `examples`: generate plots for the worked examples (includes `plot`)
- `gmsh`: optional GPL-2+ Gmsh mesher backend (never needed on the default path)

For example:

```bash
pip install "nanopnp[structure,gui] @ git+https://github.com/willemsk/nanopnp"
```

### From a checkout

For development or to run the latest workbench from source, clone the repository with its
full git history (so `hatch-vcs` can resolve the version tag) and install with
[uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/willemsk/nanopnp
cd nanopnp
uv sync --all-extras
uv run just web
uv run nanopnp env
```

`uv run just web` compiles the workbench front end and requires [Node.js](https://nodejs.org) 22.12
or later with `npm` on `PATH`.

`uv sync --all-extras` includes the optional `gmsh` extra, which remains unused unless explicitly
selected. On Linux, Gmsh requires additional system X11/OpenGL libraries; see
[Choosing the mesher of a generated mesh](guide/meshes.md#choosing-the-mesher-of-a-generated-mesh).

When running from a git checkout, prefix commands with `uv run` (for example,
`uv run nanopnp run case.yaml`).

## Verify your installation

Run:

```bash
nanopnp env
```

This prints the installed `nanopnp` version, Python interpreter, location of the bundled electrolyte
correction files, licence notice, and the active artefact store directory (`$NANOPNP_STORE`, or
`nanopnp-store/` in your current working directory). `nanopnp --env` is an alias for the same
command.

## Your first simulation

There are two ways to start:

- **In your browser:** run `nanopnp gui` and press *From a structure to a conductance…* on the start
  page. [The guided route](guide/workbench/route.md) then leads you through a first run, from your
  own structure or from an example pore.
- **On the command line:** follow Example 01.

[Example 01](_generated/examples/01-quickstart.md) walks through three commands: running a case,
inspecting its provenance, and verifying that it reproduces. Because the case defines an idealised
cylindrical pore directly, `nanopnp` builds the mesh automatically. Copy `examples/01-quickstart/`
from the repository and run the commands from inside that directory, then read
[Concepts](guide/concepts.md) to see how the pipeline fits together.

## Understanding the outputs

Every run produces two sets of files:

- **The artefact store** (`--store` or `$NANOPNP_STORE`) caches each pipeline stage's output under
  its content hash. Re-running the same case—or a new case that shares upstream stages such as a
  mesh or charge map—reuses cached stages automatically.
- **The run directory** (`--run-dir`, defaulting to `runs/<name>-<hash>/` inside the store) holds
  three self-contained files describing the run: `manifest.json`, `case.yaml`, and `run.json`. The
  hash covers both the case file and the contents of all referenced inputs, so regenerating a mesh
  at the same path creates a distinct run directory rather than overwriting an older result.

Use `nanopnp inspect <run-dir>` to review a completed run, and `nanopnp reproduce <run-dir>` to
re-solve it from scratch and verify every reported quantity.

To create standalone idealised pores or meshes from the command line, run
`nanopnp geometry cylinder --help` and `nanopnp mesh --help` (see [Meshes](guide/meshes.md)).
