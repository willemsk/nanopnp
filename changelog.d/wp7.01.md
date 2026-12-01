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
  `awalsh128/cache-apt-pkgs-action@v2`).
- **Changed** (packaging, §2.6; RUL-7.01-2): every lower bound in `pyproject.toml`, the extras and groups
  among them, is the version the package was tested on: NGSolve and Netgen 6.2.2608, NumPy 2.5.5, SciPy 1.18.1,
  Pydantic 2.14.4, Pint 0.26.2, MDAnalysis 2.11.0, Shapely 2.2.0 and NiceGUI 4.1.0 among them. An install into an
  environment that holds an older release upgrades it.
