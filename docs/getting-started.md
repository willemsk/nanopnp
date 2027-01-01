# Getting started

`nanopnp` supports Python 3.12 to 3.14 on Linux, macOS, and Windows. Every dependency—including the
NGSolve/Netgen finite-element solver—ships as a prebuilt binary wheel, so you do not need a C++
compiler.

## Installation

`nanopnp` is not yet published on PyPI. Choose the installation method that fits your workflow:

=== "Release wheel (`uv`, recommended)"

    Install the latest release wheel from
    [GitHub Releases](https://github.com/willemsk/nanopnp/releases) using
    [uv](https://docs.astral.sh/uv/). Release wheels include the prebuilt browser workbench front
    end:

    ```bash
    uv tool install "nanopnp[gui,structure] @ https://github.com/willemsk/nanopnp/releases/download/v0.10.0/nanopnp-0.10.0-py3-none-any.whl"
    ```

=== "From Git (`pip`)"

    Install the solver core (or add optional extras) directly from GitHub:

    ```bash
    pip install "nanopnp @ git+https://github.com/willemsk/nanopnp"
    # With structure and plotting support:
    pip install "nanopnp[structure,plot] @ git+https://github.com/willemsk/nanopnp"
    ```

    !!! note "Workbench front end requires a release wheel or source build"
        Installing directly from Git does not compile the workbench's front end, so `nanopnp gui`
        exits with a message saying the front end is not built. To use the workbench, install a
        release wheel or build from a local checkout below.

=== "From a checkout"

    Clone the full git history—do not use `--depth 1`, because `hatch-vcs` derives the package
    version from git tags—and sync with [uv](https://docs.astral.sh/uv/):

    ```bash
    git clone https://github.com/willemsk/nanopnp
    cd nanopnp
    uv sync --all-extras
    uv run just web
    uv run nanopnp env
    ```

    `uv run just web` compiles the workbench front end and requires
    [Node.js](https://nodejs.org) 22.12 or later with `npm` on `PATH`. When running from a
    checkout, prefix commands with `uv run` (for example, `uv run nanopnp run case.yaml`).

    `uv sync --all-extras` includes the optional `gmsh` extra, which remains unused unless
    explicitly selected. On Linux, Gmsh requires additional system X11/OpenGL libraries; see
    [Choosing the mesher of a generated mesh](guide/meshes.md#choosing-the-mesher-of-a-generated-mesh).

=== "Codespaces / Dev Container"

    Open the repository in [GitHub Codespaces](https://codespaces.new/willemsk/nanopnp), or in a
    VS Code Dev Container (which needs Docker). Both set up the environment from `.devcontainer/`,
    so prefix commands with `uv run`. Neither builds the workbench front end.

### Optional extras

The default installation provides the solver core. Add any combination of optional extras depending
on your workflow:

| Extra | What it adds |
|---|---|
| `structure` | Build geometries and charge fields from PDB/mmCIF structures, optionally with MD trajectories ([Structures and trajectories](guide/structures.md)) |
| `gui` | Launch the local browser workbench (`nanopnp gui`; [The workbench](guide/workbench.md)) |
| `plot` | Generate Matplotlib figures with `nanopnp plot` and the Python API ([Outputs and quantities](guide/outputs.md#figures)) |
| `notebook` | Run the [interactive marimo notebooks](guide/notebooks.md) and the workbench's *Open in Marimo* (includes `plot`) |
| `console` | Run IPython's prompt in the workbench's [Python console](guide/workbench/python.md#the-console), which otherwise runs a plain prompt |
| `mcp` | Let an AI assistant read and change a project through `nanopnp agent serve` ([AI assistants](guide/assistants.md)) |
| `examples` | Generate plots for the worked examples (includes `plot`) |
| `gmsh` | Optional GPL-2+ Gmsh mesher backend (never needed on the default path) |

## Verify your installation

Run:

```bash
nanopnp env
```

This prints the installed `nanopnp` version, Python interpreter, location of the bundled electrolyte
correction files, licence notice, and the active artefact store directory (`$NANOPNP_STORE`, or
`nanopnp-store/` in your current working directory). `nanopnp --env` is an alias for the same
command.

If you installed `gui` and `structure`, you can also verify all native dependencies with
`nanopnp gui --selftest`.

## First simulation

Every interface—the browser workbench, the command line, and the Python API—drives the same solver
core and uses the same case schema, store format, and provenance manifest:

![The workbench, the command line and Python sharing one engine, case file, artefact store and manifest](assets/figures/entry-points-light.svg#only-light)
![The workbench, the command line and Python sharing one engine, case file, artefact store and manifest](assets/figures/entry-points-dark.svg#only-dark)

The workbench, the command line and Python drive the same solver through the same case file, so you can start in one and continue in another.
{ .np-caption }

<div class="grid cards" markdown>

-   :material-monitor-dashboard:{ .lg .middle } **In your browser**

    ---

    Run `nanopnp gui` and press *From a structure to a conductance…* on the start page to walk
    through a first run from an example pore or your own structure.

    [:octicons-arrow-right-24: Follow the step-by-step guide](guide/workbench/route.md)

-   :material-console:{ .lg .middle } **On the command line**

    ---

    Copy `examples/01-quickstart/` from the repository and, from inside that directory, run three
    commands (`run`, `inspect`, `reproduce`) on an idealised cylindrical pore.

    [:octicons-arrow-right-24: Run Example 01](_generated/examples/01-quickstart.md)

-   :material-language-python:{ .lg .middle } **In Python or marimo**

    ---

    Construct a `Case`, run it through a `Session`, and inspect quantities, fields, and Matplotlib
    figures programmatically.

    [:octicons-arrow-right-24: Try Example 04](_generated/examples/04-python-api.md)

</div>

Once your first run completes, read [Concepts](guide/concepts.md) to see how cases, stages, and the
artefact store fit together.

## Outputs

Every run produces two sets of files:

- **The artefact store** (`--store` or `$NANOPNP_STORE`) caches each pipeline stage's output under
  its content hash. Re-running the same case—or a new case that shares upstream stages such as a
  mesh or charge map—reuses cached stages automatically.
- **The run directory** (`--run-dir`, defaulting to `runs/<name>-<hash>/` inside the store) holds
  `manifest.json`, `case.yaml`, and `run.json`, plus copies of any custom correction files. Other
  inputs are recorded by path and hash, not copied. The `<hash>` covers both the case file and the
  contents of all referenced inputs, so regenerating a mesh at the same path creates a distinct run
  directory rather than overwriting an older result.

Use `nanopnp inspect <run-dir>` to review a completed run, and `nanopnp reproduce <run-dir>` to
re-solve it from scratch and verify every reported quantity. `reproduce` refuses to run if an input
file has moved or changed.

To create standalone idealised pores or meshes from the command line, run
`nanopnp geometry cylinder --help` and `nanopnp mesh --help` (see [Meshes](guide/meshes.md)).
