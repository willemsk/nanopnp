# Getting started

## Install

nanopnp needs Python 3.12 to 3.14 on Linux, macOS or Windows. Every dependency ships as a binary
wheel, including the NGSolve finite-element library, so no compiler is needed. It is not yet on
PyPI. Install a release's package, which carries the built workbench, with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.9.0-alpha.2/nanopnp-0.9.0a2-py3-none-any.whl"
```

Where that release's page lists no wheel, install from the repository:

```bash
pip install "nanopnp @ git+https://github.com/willemsk/nanopnp"
```

An install from the repository builds no front end, so its workbench opens with `nanopnp gui --classic`
alone; [From a checkout](#from-a-checkout) builds it.

Six optional extras:

- `structure`, for building a geometry from a protein structure (stages 1 to 4:
  [Structures and trajectories](guide/structures.md));
- `gui`, for the browser workbench ([The workbench](guide/workbench.md));
- `gmsh`, the optional mesher backend, which is GPL-licensed and never needed;
- `plot`, for the figures of a run ([Outputs and quantities](guide/outputs.md#figures));
- `notebook`, for the [interactive notebooks](guide/notebooks.md), which adds marimo to `plot`;
- `examples`, for the worked examples' plots.

For example, `pip install "nanopnp[structure,gui] @ git+https://github.com/willemsk/nanopnp"`.

### From a checkout

A development checkout uses [uv](https://docs.astral.sh/uv/), which installs exactly the locked
versions the test suite runs against:

```bash
git clone https://github.com/willemsk/nanopnp
cd nanopnp
uv sync --all-extras
uv run just web
uv run nanopnp env
```

`uv run just web` builds the workbench's front end and needs [Node](https://nodejs.org) 22.12 or later,
with its `npm`.

The `gmsh` mesher backend remains in its optional extra (`nanopnp[gmsh]`, included by `uv sync --all-extras`)
and is never a default end-user dependency (CON-10). On Linux it needs system packages that `uv` cannot
install; [Choosing the mesher of a generated mesh](guide/meshes.md#choosing-the-mesher-of-a-generated-mesh)
lists them.

In a checkout, put `uv run` in front of every command in this documentation: `uv run nanopnp run
case.yaml`.

## Check the installation

```bash
nanopnp env
```

`nanopnp env` prints the version and the Python interpreter. It also prints where the correction
data files are, and where artefacts will be stored: the directory `$NANOPNP_STORE` names, or
`nanopnp-store/` in the working directory. `nanopnp --env` is an alias of the same command.

## Your first run

[Example 01](_generated/examples/01-quickstart.md) is three commands: run a case, inspect the run,
and reproduce it. The case declares its own pore, so the run generates the mesh. Copy
`examples/01-quickstart/` from the repository and run them from inside it. Then read
[Concepts](guide/concepts.md) for what those three commands did.

## Where results go

A run writes two kinds of output:

- **The store**, `--store` or `$NANOPNP_STORE`, holds every stage's artefact under its content hash.
  It is a cache: a second run of the same case, or of a case that shares its upstream stages, is
  served from it.
- **The run directory**, `--run-dir`, or `runs/<name>-<hash>/` inside the store, holds the three
  files that describe one run: `manifest.json`, `case.yaml` and `run.json`. The hash covers the
  case and the contents of every input file, so a regenerated mesh at the same path gets a new
  directory.

`nanopnp inspect <run directory>` reads a run back, and `nanopnp reproduce <run directory>`
re-solves it and checks that every number comes back.

To write a pore or a mesh of your own, `nanopnp geometry cylinder --help` lists the flags that size the
pore, and `nanopnp mesh --help` lists the flags that size the mesh; the two sets are separate
([Meshes](guide/meshes.md)).
