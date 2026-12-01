# WP7.01 — Python 3.12, the CI pipeline and the dependencies

**Status: draft, 1 December 2026: D5, D7 and D9 are ruled (RUL-7.01-1 to RUL-7.01-3), and the rule for a
moved number is asked again (D5, D6).** Written by Fable 5.2 at high
effort, on the code at `6f1bd6e`. Inherits §8.2.53 BC22, RUL-P7.1-9, the number-stability golden (VER-62;
VER-80) and the test scope (§8.2.13 N1). Its last commit on `main` takes `v0.8.0-alpha.1` (§8.4.1).

The [Phase 7 plan](phase-7-library-foundations.md)'s WP7.01 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

*Written with the rulings, by the helper that finishes this plan.*

## Execution brief

Scope: D1 to D9. It discharges BC22 and RUL-P7.1-9, and the Phase 7 plan's open decision 14 as far as it arises.
It amends QR-09, §2.5, §7.6, §8.4.2, IF-05's NOTE and ADR-001's grounds, and claims no new identifier. CON-07,
CON-09, CON-10, CON-12, VER-62 and VER-80 bind it. No `IF-`, no open `OPN-` but OPN-09, which stays.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The minimum** | `requires-python = ">=3.12,<3.15"`; the 3.11 classifier leaves; ruff's `target-version` is `py312`; `uv lock` drops the 3.11 fork. QR-09, §2.5, §7.6's nightly and release rows, §8.4.2, IF-05's NOTE and ADR-001's grounds say 3.12 in the same commit, and `changelog.d/wp7.01.md` lists the break under **Removed** with its migration: stay on `v0.7.0`, or move to Python 3.12 | BC22. Settled |
| **D2 Python 3.12's syntax** | The 13 generic functions and classes take PEP 695's form by ruff's fix (UP046, UP047). UP040 joins ruff's `ignore`, with its reason: the 53 aliases stay `TypeAlias`. A later package writes either form | `get_args` and Pydantic read an alias at run time, and a `type` statement hands them a `TypeAliasType`. Decided by the plan |
| **D3 What is updated, and in which order** | A dependency is a package that `pyproject.toml` or `uv.lock` names, or an action a workflow uses. Five steps, each its own commit: Pint; the tools and the `docs` group; the runtime that computes no number; the numeric libraries but NGSolve, one at a time; NGSolve with Netgen, alone (D5). An update is taken where the push gate passes, CON-07, CON-09, CON-10 and CON-12 hold and the thirteen walks hold. **Not** the three JavaScript libraries the workbench ships: Phase 8's rebuild owns them (§2.6's NOTE) | RUL-P7.1-9. The order isolates a cause: decided by the plan |
| **D4 An update that needs the program changed** | Adapted where the change is small: no screen, public name, case key or oracle changes, and it fits its step's commit. A test of a library's fact (`test_library_behaviour.py`) is rewritten to the new fact, with its knowledge note. Anything larger is held (D6) | The trial: every update but NGSolve passes Tier 1 and the workbench's browser tests as it is, two library facts aside. Decided by the plan |
| **D5 NGSolve 6.2.2608** | Taken, with Netgen, in its own commit: `materials/fields.py` reads a triangle's nodes from `nodes`, and the thirteen walks are recorded again on the meshes the reference environment then deploys. The pull request lists each walk's old and new mesh, their element counts and its largest drift. **Asked again:** whether a bound holds a moved number, in this package and in a later update | Ruled by the author: "Take them all, just report on the delta" (RUL-7.01-1), which amends RUL-P7.1-9's reading. The answer's question back is the rule asked |
| **D6 A held update** | Its upper bound in `pyproject.toml`, with a comment naming its item, as Pint's was; `REV-7.01-<k>` with the evidence; a row of item 8's table. A moved number is never re-recorded to fit | RUL-P7.1-9; G10. The form: decided by the plan |
| **D7 The declared minimums** | Every lower bound of `pyproject.toml`, in the runtime, the extras and the `dev` and `docs` groups, is the version `uv.lock` holds after the last update; an upper bound stays where its comment gives a reason (`mkdocs<2`, a held update), as does `apbs-binary`'s exact pin. §2.6's table names the same versions, and the note lists the raise under **Changed** | Ruled by the author (RUL-7.01-2) |
| **D8 The CI review** | Each job of the six workflows, the composite action and the four scripts gets a verdict in item 2's Outcome: kept, changed or removed, with its reason. Changed: `full-matrix` to nine legs and the recorded `nightly` legs to six; those legs run the self-test after Tier 1, as §7.6 asks of each leg that runs Tier 1; `ci.yml` gets a top-level `permissions: contents: read`; each action moves to its newest major; the comments say 3.12. Nothing §7.6 asks is dropped. A finding that would drop one is an item, not an edit | RUL-P7.1-9; §7.6. Decided by the plan, from its own reading of `ci.yml` and the action |
| **D9 The three platforms before the merge** | After its review the ship dispatches `ci.yml` with `full: true` on the package's head, once: nine legs. The pull request is a draft, and its In brief asks for no merge, until every leg is `success` on its head; a commit pushed after the run dispatches it again. A leg that fails on an unseen mesh prints its record, which is folded as VER-62 has it; a leg a library fails is fixed, or the update held (D6) | Ruled by the author (RUL-7.01-3). The hold is RUL-P7.1-5's, as `np-ship/phase.md` steps 3 and 4 run it: decided by the plan |

### Grounding

**D1**

- `pyproject.toml`: `requires-python = ">=3.11,<3.15"`; four `Programming Language :: Python :: 3.x` classifiers;
  `[tool.ruff] target-version = "py311"`; `[tool.mypy] python_version = "3.12"` already, under a comment that
  calls 3.11 the floor; the `structure` extra's comment names "3.11-3.14".
- `uv.lock` resolves in two forks, `python_full_version >= '3.12'` and `< '3.12'`. The second alone holds numpy
  2.4.6, scipy 1.17.1, tifffile 2026.3.3 and pyee 13.0.1. So `uv lock` at `>=3.12`, without `--upgrade`, changes
  no version that Python 3.12 to 3.14 install, and moves no number.
- 3.11 is named in: §2.5, QR-09, IF-05's NOTE (`specification/03-requirements.md`), ADR-001's grounds, §7.6's
  two rows, §8.4.2; `CLAUDE.md`'s first paragraph; `README.md`'s badge; `CONTRIBUTING.md` ("Python 3.11 to 3.13
  runs too"); `docs/getting-started.md`; `.claude/skills/steward/SKILL.md`, five places; `ci.yml`'s header, its
  dispatch description and two matrices; `release.yml`'s comment; `.github/scripts/mirror_items.py`'s inline
  `requires-python`; knowledge notes `07-software-stack/08-…` and `24-…`, the first by its title too, which
  `knowledge/07-software-stack/index.md` and `mkdocs.yml`'s navigation repeat. OPN-09 and the history stay.
- No test holds the declared range: VER-47's half on it is verified at review (Appendix A's QR-09 row).
  `tests/tier1/test_library_behaviour.py:test_mdanalysis_and_gemmi_wheel_and_format_facts` loops over `cp311` to
  `cp314` in gemmi's locked wheels.
- `specification/history/holds-now.yaml`: `BC22` ends "open: Phase 7's Python package (QR-09, §2.5, §8.4.2)";
  `B4` and `J6` already read as amended by BC22.

**D2**

- ruff 0.16.3 with `--target-version py312`: 66 findings, 53 UP040, 12 UP047 and 1 UP046, each with an unsafe
  fix; `ruff format --check` is unchanged on 1,438 files.
- Aliases read at run time: `post/outputs.py` calls `get_args(Need)`; `io/case_paths.py`, `io/variables.py`,
  `io/case.py` and `cli/reference.py` walk `get_args` of a model's annotations. `core/typing.py` holds nine of
  the 53.

**D3, D4: the trial.** A scratch tree at `6f1bd6e` with the minimum at 3.12, Pint's bound released and
`uv lock --upgrade`, on linux-x86_64/X86_V3, Python 3.14.6:

- The lock: 149 packages, no fork, no package without a wheel. Direct moves: ngsolve and netgen-mesher 6.2.2606 →
  6.2.2608; numpy 2.5.2 → 2.5.5; scipy 1.18.0 → 1.18.1; pint 0.25.3 → 0.26.2; pydantic 2.13.4 → 2.14.4; pyyaml
  6.0.3 → 6.0.4; MDAnalysis 2.10.0 → 2.11.0; shapely 2.1.2 → 2.2.0; nicegui 3.18.0 → 4.1.0; fastapi 0.162.0 →
  0.165.0; uvicorn 0.54.0 → 0.55.0; matplotlib 3.11.1 → 3.11.2; marimo 0.25.2 → 0.26.0; ruff 0.16.3 → 0.17.6;
  mypy 2.3.1 → 2.4.1; pytest 9.1.1 → 9.2.0; playwright 1.64.1 → 1.65.2; filelock 3.32.3 → 4.3.2; markdown
  3.10.3 → 3.11.4; mkdocs-material 9.7.7 → 9.8.2; mkdocstrings 1.0.6 → 1.0.8; types-pyyaml. Unmoved, already
  newest: h5py, meshio, sympy, gmsh, gemmi, GridDataFormats, pdb2pqr, scikit-image, pytest-xdist,
  pytest-timeout, rust-just, apbs-binary (exact pin). Held already, with its reason: `mkdocs<2` (knowledge
  note 13).
- Tier 1 (`-m tier1`, no browser): 1,692 passed, 10 failed, 142 skipped, 183 s. With NGSolve and Netgen put back
  at 6.2.2606: two fail, both in `test_library_behaviour.py`. MDAnalysis 2.11 registers a `CIF` parser, which
  `test_mdanalysis_and_gemmi_wheel_and_format_facts` asserts absent; and
  `test_shapely_and_skimage_contour_and_offset_facts` asserts Shapely `2.1.2` by name.
- The workbench in a browser: `tests/tier1/test_gui_screens.py` with `NANOPNP_REQUIRE_BROWSER=1` and the
  container's Chromium 1243: 149 passed in 416 s, on NiceGUI 4.1.0 and Playwright 1.65.2.
- Not tried: Tier 2, mypy 2.4.1, ruff 0.17.6, the documentation build, macOS and Windows.
- `gate.sh run` exports `NANOPNP_REQUIRE_BROWSER=1` and takes Chromium from
  `/opt/pw-browsers/chromium-*/chrome-linux*/chrome`: a Playwright that this build cannot drive fails the land.
- `io/variables.py:_registry` builds `pint.UnitRegistry(non_int_type=Fraction)`, its only use of Pint;
  `tests/tier1/test_variables.py` holds note 24's facts and passes on 0.26.2.
- `src/nanopnp/THIRD-PARTY-LICENSES.md` names PDB2PQR 3.8.0, PROPKA 3.5.1 and `webgui` 0.2.39 by version, and
  `tests/tier1/test_gui_selftest.py` asserts its rows; `test_mesh_gmsh.py:test_con12_the_lock_names_no_forbidden_mesher`
  reads `uv.lock`.

**D5**

- `materials/fields.py`, the nearest-solid permittivity, reads `elements["np"]` of
  `mesh.ngmesh.Elements2D().NumPy()`. Netgen 6.2.2608's array has the fields `nodes` (three), `index`, `type`,
  `refine` and `curved`, and no `np`: seven of the ten Tier 1 failures. `charge/deposit.py` and `gui/render.py`
  read `nodes` and `index`, which stay.
- Example 01's cylinder under 6.2.2608, on the reference environment: 215 vertices, 392 triangles and 75 edges,
  the connectivity equal; 141 vertices move, by at most 1.3 × 10⁻¹³ nm. Its hash is `11ec2860…`, not the
  golden's `546c34f4…`, and `11ec2860…` is already a recorded mesh of `example-03-charged`. With NumPy 2.5.5 and
  NGSolve 6.2.2606 the hash is unmoved: the move is Netgen's.
- With that one read made to tolerate the missing field, in the scratch tree: `example-01`,
  `example-02-classical` and `example-02-epnpns` on `11ec2860…` drift at most 1.3 × 10⁻¹³ from the reference
  mesh's values (`eof_m3_s`, example 01). The other ten walks are unmeasured, three of them on a contour's mesh.
- `validation/stability.py:compare` fails an unseen mesh on the reference environment whatever its values;
  `fold` makes a record from the reference environment its walk's `reference_mesh`, keeps the other meshes, and
  refuses a known mesh whose values differ beyond 10⁻⁸ without `--replace`.
  `tests/tier2/data/merge_number_stability.py <dir>` folds a directory of records, which a walk writes in place
  of asserting under `NANOPNP_RECORD_STABILITY=<dir>` (`tests/conftest.py:NumberStability`; refused under `CI`).
- `tests/tier2/data/number_stability.json`: VER-62's seven walks hold two or three meshes each; VER-80's six
  hold `546c34f4…` alone. `tests/tier1/test_idealised_pore.py:test_ver62_a_declared_cylinder_meshes_to_the_recorded_mesh`
  reads `example-01`'s `reference_mesh` from it.
- The thirteen walks are eight files and ran in 295 s at WP6.08, each printing its largest drift under
  `number stability on <environment>` (`tests/conftest.py:pytest_terminal_summary`).

**D8**

- `ci.yml`: `changes`, `lint`, `docs`, `tests` (a pull request's two shards), `ci-result`, `platforms` (3 legs),
  `full-matrix` (3 × 4), `nightly` (3 × 3, `continue-on-error`, Tier 1 from wheels under `UV_NO_BUILD`, no
  self-test step), `nightly-issue`, `tier3`. `platforms` and `full-matrix` run `.github/actions/tier12`, which
  ends with `nanopnp gui --selftest`; `tests` runs it on its `tier1` shard.
- `ci.yml` sets no top-level `permissions`; the other five workflows set `permissions: {}`. `changes`,
  `ci-result` and `nightly-issue` set their own. `release.yml:tests` grants the called `ci.yml` `contents: read`,
  `actions: read`, `pull-requests: read` and `issues: write`; this package leaves that list, which no run before
  the merge exercises.
- A dispatch of `ci.yml` with `full: true` takes mode `full`; without it, mode `main`, the three `platforms`
  legs. Mode `nightly` is the schedule's alone: an edit of the `nightly` job first runs the night after the
  merge. `tag.yml` dispatches `release.yml` with `test: true` at each alpha, so the full matrix runs after each
  package's merge.
- The last full run (Phase 6's report): twelve legs, 762 job minutes; the nine of Python 3.12 to 3.14 are 617,
  the longest 101 (macOS, 3.14).
- Actions in use: `actions/checkout@v5` (11), `astral-sh/setup-uv@v7` (8),
  `awalsh128/cache-apt-pkgs-action@v1.6.3` (4), `actions/upload-artifact@v7` (2). The planning session could
  not read their releases.
- No test reads `.github/`. `prose-only.sh` serves `gate.sh` and `changes`; `next_tag.sh` serves `tag.yml`;
  `fold_notes.py` a phase's close; `mirror_items.py` `mirror-items.yml`, under `uv run --no-project` on 3.14.

### Implementation details

*Written with the rulings.* Kept from the draft:

**The thirteen walks**, a `RUN` hand-back, the log under the git directory:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" \
uv run pytest -q -rsfE -n auto --dist loadfile \
  tests/tier2/test_examples_01_quickstart.py tests/tier2/test_examples_02_classical.py \
  tests/tier2/test_examples_02_epnpns.py tests/tier2/test_examples_03_iv_sweep.py \
  tests/tier2/test_examples_07_pdb_to_charged_run.py tests/tier2/test_pipeline_2wcd.py \
  tests/tier2/test_exclusion_2wcd_walk.py tests/tier2/test_guard_numbers.py \
  > "$(git rev-parse --git-dir)/wp7.01/walks.log" 2>&1
```

**One update:** `uv lock --upgrade-package <name>`, then `uv sync --all-extras`. After a numeric library, in the
foreground: `tests/tier2/test_examples_01_quickstart.py`, `tests/tier2/test_examples_02_classical.py` and
`tests/tier2/test_examples_02_epnpns.py`, 21 s together at `-n 4`, which print the drift.

### Work items

*Drafted; the helper that finishes the plan fixes them to the rulings.*

- [ ] 1. The minimum (D1, D2). **Executor:** main
- [ ] 2. The CI review (D8). **Executor:** main
- [ ] 3. Pint, the tools and the runtime that computes no number (D3, D4). **Executor:** main
- [ ] 4. The numeric libraries but NGSolve, one at a time (D3, D4). **Executor:** main
- [ ] 5. Compaction checkpoint. **Executor:** main
- [ ] 6. NGSolve, as D5 is ruled, with the thirteen walks. **Executor:** main
- [ ] 7. The minimums (D7): `pyproject.toml`'s lower bounds from `uv.lock`, `uv lock` moving no version, §2.6's
  table in `specification/02-product-overview.md`, `changelog.d/wp7.01.md`; done when the code and review say
  so. **Executor:** main
- [ ] 8. The records: the table of updates taken and held, the knowledge notes, the licence notice. **Executor:** main
- [ ] 9. The three platforms (D9), at the ship, after the review; done when the nine legs are `success` on the
  pull request's head. **Executor:** main

### Verification

*Written with the rulings.* No new test: the package adds no physics, numerics or core mechanism (§8.2.13 N1).
VER-62 and VER-80 are its oracle, on the thirteen walks.

### Out of scope

- The workbench's three JavaScript libraries: Phase 8's rebuild (§2.6's NOTE).
- Python 3.15: OPN-09.
- An action pinned by its commit; `release.yml`'s permissions: no ruling asks either.

### Open questions

D7 and D9 are ruled, and D5 as far as RUL-7.01-1 goes. One is asked again on 1 December 2026: the rule for a
moved number, here and in a later update (D5, D6), which the author's answer raised.
