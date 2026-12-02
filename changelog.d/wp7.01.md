WP7.01: Python 3.12, the CI pipeline and the dependencies; tag `v0.8.0-alpha.1` once merged (QR-09; VER-62;
VER-80; §8.2.53 BC22; RUL-P7.1-9; RUL-7.01-1 to RUL-7.01-4). The
[plan](../docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md) records the work.

- **Removed** (QR-09; §8.2.53 BC22): Python 3.11. nanopnp needs Python 3.12 to 3.14; a user on 3.11 stays on
  `v0.7.0`, or moves to Python 3.12.
- **Changed** (code): the generic functions and classes take Python 3.12's type-parameter syntax (PEP 695); a type
  alias stays a `TypeAlias`, which `get_args` and Pydantic read at run time.
- **Changed** (CI, §7.6): the release matrix runs Python 3.12 to 3.14 on the three platforms, nine legs; the
  nightly legs of Python 3.12 and 3.13, six, run the installation's self-test after Tier 1; `ci.yml` is read-only
  by default; each action moves to its newest release (`actions/checkout@v7`, `astral-sh/setup-uv@v10.4.0`,
  `awalsh128/cache-apt-pkgs-action@v2.0.0`).
- **Changed** (packaging, §2.6; RUL-7.01-2): every lower bound in `pyproject.toml`, the extras and groups
  among them, is the version the package was tested on: NGSolve and Netgen 6.2.2608, NumPy 2.5.5, SciPy 1.18.1,
  Pydantic 2.14.4, Pint 0.26.2, MDAnalysis 2.11.0, Shapely 2.2.0 and NiceGUI 4.1.0 among them. An install into an
  environment that holds an older release upgrades it.
- **Changed** (dependencies; RUL-P7.1-9; RUL-7.01-1): every dependency at its newest release, a commit each, none held;
  a stored number an update moved is recorded again within 10⁻³ of its pin (VER-62):

| Package | From | To | Taken or held | Why |
|---|---|---|---|---|
| NGSolve, Netgen | 6.2.2606 | 6.2.2608 | Taken | Every walk's mesh moves, the largest drift 1.2 × 10⁻⁴ (2WCD charged), within 10⁻³; the guard of the nearest solid's permittivity reads the vertices, not the dropped `np` field |
| NumPy | 2.5.2 | 2.5.5 | Taken | No walk moves beyond round-off |
| SciPy | 1.18.0 | 1.18.1 | Taken | No walk moves beyond round-off |
| MDAnalysis | 2.10.0 | 2.11.0 | Taken | It now reads mmCIF through gemmi; nanopnp still reads mmCIF with gemmi itself |
| Shapely | 2.1.2 | 2.2.0 | Taken | No walk moves beyond round-off |
| Pint | 0.25.3 | 0.26.2 | Taken | Its bound `<0.26` held it only for Python 3.11 |
| Pydantic, PyYAML | 2.13.4, 6.0.3 | 2.14.4, 6.0.4 | Taken | Computes no number |
| NiceGUI | 3.18.0 | 4.1.0 | Taken | A pool call raises `CancelledError` at shutdown, so two `None` tests went; httpx gives way to httpx2 |
| FastAPI, uvicorn, Matplotlib, marimo | 0.162.0, 0.54.0, 3.11.1, 0.25.2 | 0.165.0, 0.55.0, 3.11.2, 0.26.0 | Taken | Computes no number |
| ruff, mypy, pytest, Playwright, types-PyYAML | 0.16.3, 2.3.1, 9.1.1, 1.64.1, 6.0.12.20260815 | 0.17.6, 2.4.1, 9.2.0, 1.65.2, 6.0.12.20261122 | Taken | No new finding; the workbench's browser tests pass |
| filelock, Markdown | 3.32.3, 3.10.3 | 4.3.2, 3.11.4 | Taken | Computes no number |
| Material for MkDocs, mkdocstrings | 9.7.7, 1.0.6 | 9.8.2, 1.0.8 | Taken | The strict documentation build passes; MkDocs stays below 2 |
| The transitive packages | 47 moved, 5 gone, 6 new | newest | Taken | Each a wheel (CON-07) under a licence CON-09 allows; httpx2, httpcore2, httpx2-jsfetch, truststore, cloudpickle and tzdata come, httpx, httpcore, loro, pyee and six go |
| `actions/checkout`, `astral-sh/setup-uv`, `awalsh128/cache-apt-pkgs-action` | v5, v7, v1.6.3 | v7, v10.4.0, v2.0.0 | Taken | Every input the workflows pass is there with its meaning |
