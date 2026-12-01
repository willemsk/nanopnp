# WP7.01 — Python 3.12, the CI pipeline and the dependencies

**Status: delivered, 1 December 2026; item 10, the full run's Linux legs, is the ship's; macOS and Windows are parked for the nightly run (D9; RUL-7.01-6).**
nanopnp needs Python 3.12 to 3.14 (QR-09; §2.5; §8.4.2; BC22); the generics take PEP 695's form, the aliases stay
`TypeAlias`. Every dependency is at its newest release, none held (RUL-P7.1-9; RUL-7.01-1): NGSolve and Netgen
6.2.2608 moved every walk's mesh, and the fold's `--update` re-pinned the thirteen, the largest drift 1.179 × 10⁻⁴
(`2wcd-charged`) against 10⁻³ (VER-62; VER-80; RUL-7.01-4; item 7's table). Every lower bound of `pyproject.toml`
is the locked version (§2.6; RUL-7.01-2). CI runs nine release legs and six nightly ones with the self-test,
`ci.yml` read-only by default (§7.6; item 2's table). `CONTRIBUTING.md`'s *Updating a dependency* holds the
procedure. Live: an update re-pins by `merge_number_stability.py --update` within 10⁻³, its pull request listing
each walk's move; `2wcd-charged` holds one mesh, so an unseen mesh of it elsewhere fails until folded (D9).
Planned 1 December 2026, written by Fable 5.2 at high effort on the code at `6f1bd6e`.
Inherits §8.2.53 BC22, RUL-P7.1-9, RUL-7.01-1 to RUL-7.01-4
([the record](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md)) and the
number-stability golden (VER-62; VER-80).

The [Phase 7 plan](phase-7-library-foundations.md)'s WP7.01 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** The program needs Python 3.12 or newer. Python 3.11 is dropped, and a user on it stays on
version 0.7. Every library the program uses moves to its newest release, the solver library among them, and the
oldest version of each that the program accepts becomes the one it was tested on. The test pipeline is reviewed
job by job and tests nine combinations of platform and Python, not twelve. A rule now stands for every
later update: when one moves any of the thirteen stored reference runs, its numbers are recorded again if each
stays within a tenth of a percent of its old value, and the pull request lists what moved.

**Cost.** One carried session, 1 to 4 agent hours and 6 touches, as Phase 6's carried packages measured; one run
on the platforms, about 10 machine hours and 1 h 45 min of waiting; the author then parked the macOS and Windows legs for the nightly run (RUL-7.01-6). For a user, an
install into an environment that holds older libraries upgrades them.

**What could go wrong.** The new solver library builds its meshes with round-off differences. In a trial three
stored runs moved by one part in ten trillion; ten are not yet measured. A run that moves by more than a tenth
of a percent keeps its library at the old version and comes to you. Recordings could add up over
updates: the analytic benchmarks, which hold exact answers, must pass at each. An update may break macOS or
Windows: the nightly run after the merge shows it (RUL-7.01-6).

**Your call.** Merge this plan's pull request? *Recommendation:* yes; it holds your four rulings, and the build starts from the merge.

## Execution brief

Scope: D1 to D9; it waits on nothing. It discharges BC22 and RUL-P7.1-9 and lands RUL-7.01-1 to RUL-7.01-4. This plan's commit writes D5's rule into VER-62,
VER-80, §8.1, §2.7 and §8.4.4. The build amends QR-09, §2.5, §2.6, §7.6, §8.4.2, IF-05's NOTE and ADR-001's
grounds, and claims no new identifier. CON-07, CON-09, CON-10 and CON-12 bind it; OPN-09 stays open.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The minimum** | `requires-python = ">=3.12,<3.15"`; ruff targets `py312`; `uv lock` drops the 3.11 fork. The clauses that name 3.11 say 3.12 in the same commit, and `changelog.d/wp7.01.md` lists the break under **Removed**: stay on `v0.7.0`, or move to Python 3.12 | BC22. Settled |
| **D2 Python 3.12's syntax** | The 13 generic functions and classes take PEP 695's form by ruff's fix (UP046, UP047). UP040 joins ruff's `ignore`, with its reason: the 53 aliases stay `TypeAlias` | `get_args` and Pydantic read an alias at run time; a `type` statement hands them a `TypeAliasType`. Decided by the plan |
| **D3 What is updated, and in which order** | A dependency is a package that `pyproject.toml` or `uv.lock` names, or an action a workflow uses. Each update is its own commit, in order: Pint; the tools and the `docs` group; the runtime that computes no number, with the transitive packages; NumPy, SciPy, MDAnalysis and Shapely; NGSolve with Netgen. One is taken where the push gate passes, CON-07, CON-09, CON-10 and CON-12 hold, and the thirteen walks hold their pins or are re-pinned by D5. | RUL-P7.1-9; RUL-7.01-1. The order isolates a cause: decided by the plan |
| **D4 An update that needs the program changed** | Adapted where the change is small: no screen, public name, case key or oracle changes. A test of a library's fact (`test_library_behaviour.py`) is rewritten to the new fact, with its knowledge note. Anything larger is held (D6) | The trial: every update but NGSolve passes Tier 1 and the browser tests, two library facts aside. Decided by the plan |
| **D5 An update that moves a stored number** | Re-pinned in a commit of its own when: on the commit before the update each of the thirteen walks holds its pin to 10⁻⁸; each quantity recorded with the update in the reference environment is within 10⁻³ of its old pin; VER-12 to VER-22, VER-31, VER-42 and VER-77 pass unchanged. No element count is compared. `merge_number_stability.py --update` applies the bound: the record becomes the walk's reference mesh, and an older mesh leaves the file only where it would derive a tolerance above the ceiling. The pull request lists each walk's meshes, element counts and largest drift | Ruled by the author (RUL-7.01-1, RUL-7.01-4). The fold's part is decided by the plan: a second mesh holds another platform's unseen mesh to a measured spread, and `fold` refuses two over 10⁻⁴ apart |
| **D6 A held update** | An update that fails the gate or a constraint, needs more than D4 allows, or misses one of D5's three: its upper bound in `pyproject.toml`, with a comment naming its item; `REV-7.01-<k>` with the evidence; a row of item 9's table. It goes to the author. No number beyond D5's bound is recorded | RUL-P7.1-9; RUL-7.01-4. The form: decided by the plan |
| **D7 The declared minimums** | Every lower bound of `pyproject.toml`, the extras and groups among them, is the version `uv.lock` holds after the last update; an upper bound with a reason stays (`mkdocs<2`, a held update), as does `apbs-binary`'s exact pin. §2.6's table follows | Ruled by the author (RUL-7.01-2) |
| **D8 The CI review** | Each job of the six workflows, the composite action and the four scripts gets a verdict in item 2's Outcome. Changed: `full-matrix` to nine legs and `nightly` to six, which run the self-test after Tier 1 (§7.6); `ci.yml` gets a top-level `permissions: contents: read`; each action moves to its newest release. A finding that would drop what §7.6 asks is an item, not an edit | RUL-P7.1-9; §7.6. Decided by the plan |
| **D9 The platforms** | After its review the ship dispatches `ci.yml` with `full: true` on the package's head, once. Under RUL-7.01-3 the pull request was to be a draft until all nine legs passed; the author then parked the macOS and Windows legs for the nightly run (RUL-7.01-6). The pull request is lifted from draft when its Linux run and the three Linux legs of that full run are `success`; macOS and Windows run on `main` after the merge and nightly (§7.6), as AZ8 has it. A mesh a leg there finds unseen prints its record, which is folded as VER-62 has it, and a leg a library fails is fixed, or the update held (D6), in a later package or chore | Ruled by the author (RUL-7.01-3, amended by RUL-7.01-6). The hold of a draft is RUL-P7.1-5's shape (`np-ship/phase.md`, steps 3 and 4): decided by the plan |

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
- `uv lock --upgrade-package 'numpy==2.5.2'` is read as a constraint on that version: a dry run at this head, which
  resolves only once the minimum is 3.12.
- `gate.sh run` exports `NANOPNP_REQUIRE_BROWSER=1` and takes Chromium from
  `/opt/pw-browsers/chromium-*/chrome-linux*/chrome`: a Playwright that this build cannot drive fails the land.
- `io/variables.py:_registry` builds `pint.UnitRegistry(non_int_type=Fraction)`, its only use of Pint;
  `tests/tier1/test_variables.py` holds note 24's facts and passes on 0.26.2.
- `src/nanopnp/THIRD-PARTY-LICENSES.md` names PDB2PQR 3.8.0, PROPKA 3.5.1 and `webgui` 0.2.39 by version, and
  `tests/tier1/test_gui_selftest.py` asserts its rows; `test_mesh_gmsh.py:test_con12_the_lock_names_no_forbidden_mesher`
  reads `uv.lock`.

**D5**

- `materials/fields.py:nearest_solid_permittivity` reads `elements["np"]` of
  `mesh.ngmesh.Elements2D().NumPy()`, for its triangles-only guard alone; its vertices are `nodes[:, :3]`, eight
  wide and zero-padded under 6.2.2606. Netgen 6.2.2608's array has the fields `nodes` (three), `index`, `type`,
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
  `number stability on <environment>` (`tests/conftest.py:pytest_terminal_summary`). With `-rP --log-level=INFO` a
  passed walk also prints `ingested mesh.msh: 392 elements, 215 vertices` (`mesh/ingest.py`), under xdist too:
  `test_examples_01_quickstart.py`, 20 s at this head.
- `fold` holds no old pin. It derives `moved_tolerance`, `safety_factor` × the largest drift of any mesh of the
  walk from its reference mesh and at least 10⁻⁸, and raises `FoldError` above `ceiling`: two meshes over 10⁻⁴
  apart cannot share a walk. The tolerance is 10⁻⁸ for six of VER-62's seven walks and 5.2 × 10⁻⁴ for
  `2wcd-shell`, whose two meshes differ by 5.2 × 10⁻⁵; an unseen mesh outside the reference environment is held to
  it, and fails a walk of one mesh.
- `tests/tier1/test_stability_golden.py` holds the fold's tests on `_record`, `_golden`, `MESH_A` to `MESH_C`
  and `ELSEWHERE`; `tests/tier1/test_number_stability_file.py` holds the file's checks.
- VER-12 to VER-22, VER-31, VER-42 and VER-77 are twelve files of `tests/tier2/` in the push gate's selection, two
  `slow` tests of VER-42 aside. The gate walks `example-01` and `example-02-epnpns`; six of the eight walk files
  are `nightly`, and a file named on the command line runs without the flag.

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
  `awalsh128/cache-apt-pkgs-action@v1.6.3` (4), `actions/upload-artifact@v7` (2). Their tags on 1 December 2026,
  by `git ls-remote --tags --refs https://github.com/<owner>/<repo>`: checkout `v7`; upload-artifact `v7`,
  current; cache-apt-pkgs-action `v2`; setup-uv `v10.4.0`, with no moving major tag after `v7`. `gh api` and the
  release pages are closed to a session.
- `full-matrix` runs Python 3.11 to 3.14 and `nightly` 3.11 to 3.13.
- No test reads `.github/`. `prose-only.sh` serves `gate.sh` and `changes`; `next_tag.sh` serves `tag.yml`;
  `fold_notes.py` a phase's close; `mirror_items.py` `mirror-items.yml`, under `uv run --no-project` on 3.14.

### Implementation details

**Item 1.** `pyproject.toml`: `requires-python`, the classifier, `target-version`, `"UP040"` in ruff's `ignore`
with D2's reason, and the two comments that name 3.11 (`[tool.mypy]`, the `structure` extra). Then `uv lock`,
`uv sync --all-extras`, `uv run ruff check --fix --unsafe-fixes --select UP046,UP047 .` and `uv run ruff format .`.
`rg -n '3\.11'` outside `specification/history/`, `docs/plans/`, `docs/code_reviews/`, `docs/_generated/` and
`CHANGELOG.md`: each hit that names the Python version says 3.12, the workflows' aside (item 2). Knowledge note
`07-software-stack/08-…` keeps its path; its title, description and text state the 3.12 floor, and the folder's
`index.md` and `mkdocs.yml` follow. `test_mdanalysis_and_gemmi_wheel_and_format_facts` loops over `cp312` to
`cp314`. `holds-now.yaml`: `BC22: 'QR-09; §2.5; §8.4.2; §2.7''s v0.8 row; §8.1''s Phase 7 row'`.

**Item 2.** The Outcome's table is `Job or file | Verdict | Reason`. `full-matrix` and `nightly` take
`["3.12", "3.13", "3.14"]` and `["3.12", "3.13"]`. An action moves to `actions/checkout@v7`,
`awalsh128/cache-apt-pkgs-action@v2` and `astral-sh/setup-uv@v10.4.0`, or a newer tag that `git ls-remote` then
shows. First read its `action.yml` at that tag (`git clone --depth 1 --branch <tag>` into the scratchpad): where
an input the workflows pass is gone or renamed and the new one is not its equal, the action stays, as D6 holds a
library.

**Items 3 and 6: one update.** `uv lock --upgrade-package <name>`, then `uv sync --all-extras`. Item 3 first
drops Pint's `<0.26`. It then names ruff, mypy, pytest, pytest-xdist, pytest-timeout, playwright, types-pyyaml,
rust-just and the `docs` group's three; a new finding of ruff or mypy is fixed in that tool's commit. Last it runs
`uv lock --upgrade`, then puts the six numeric packages back at the versions `git show HEAD:uv.lock` holds:
`uv lock --upgrade-package 'numpy==<v>'`, and so for scipy, mdanalysis, shapely, ngsolve and netgen-mesher. Item
6, after each library: `tests/tier2/test_examples_01_quickstart.py`, `tests/tier2/test_examples_02_classical.py`
and `tests/tier2/test_examples_02_epnpns.py`, 21 s together at `-n 4`, which print the drift.

**Item 5: the fold.** `validation/stability.py` gains `pin_drift(golden, record) -> tuple[float, str]`, the
largest relative drift of the record's values from its walk's reference mesh and that quantity's name, and
`fold` gains `update: bool = False`. With it:

1. `FoldError` unless the record's environment is `golden.reference_environment`, the golden holds its walk, and
   the record's quantities are the reference mesh's.
2. `FoldError` unless `pin_drift` ≤ `golden.ceiling`; the message names the walk, the quantity and the drift,
   and says that the update is held.
3. A record on a mesh the walk holds, within `same_mesh_tolerance` of that mesh's values, folds as today. Any
   other record's values are stored for its mesh, as `replace` stores them.
4. The record's mesh is the reference. Each other mesh whose largest drift from it, times `safety_factor`,
   exceeds `ceiling` is removed; the tolerance is then derived as today.

`merge_number_stability.py --update` passes it and logs, before each fold, `<walk>: <old reference, 12
characters> -> <new>, largest drift <%.3e> (<quantity>)`, and after it each mesh removed.

**Item 7: NGSolve.** In order:

1. `materials/fields.py:nearest_solid_permittivity`'s triangles-only guard stops reading `np`, on the old lock: it
   requires `nodes[:, 3:]` to be zero. Its own commit. Once step 2's tree stands, read there what 6.2.2608's array
   holds for `unit_square.GenerateMesh(quad_dominated=True)`: the guard refuses it on both locks.
2. A recording tree, so that no hand-back leaves the checkout dirty:

   ```bash
   W="$(git rev-parse --absolute-git-dir)/wp7.01"; mkdir -p "$W"; git worktree add --detach "$W/tree" HEAD
   (cd "$W/tree" && uv lock --upgrade-package ngsolve --upgrade-package netgen-mesher && uv sync --all-extras)
   ```

3. A `RUN` hand-back of both runs, the first in the checkout, the second in `$W/tree` with
   `NANOPNP_RECORD_STABILITY="$W/records"`, to `$W/before.log` and `$W/after.log`:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" \
   uv run pytest -q -rP --log-level=INFO -n auto --dist loadfile \
     tests/tier2/test_examples_01_quickstart.py tests/tier2/test_examples_02_classical.py \
     tests/tier2/test_examples_02_epnpns.py tests/tier2/test_examples_03_iv_sweep.py \
     tests/tier2/test_examples_07_pdb_to_charged_run.py tests/tier2/test_pipeline_2wcd.py \
     tests/tier2/test_exclusion_2wcd_walk.py tests/tier2/test_guard_numbers.py
   ```

4. `before.log` passes: D5's first condition, and items 3 to 6's check of the thirteen. A walk that fails there
   is traced by its file on each of item 6's commits; the first that fails names the update, and D5 applies to
   it in a commit after the four.
5. Copy `$W/tree/uv.lock` over the checkout's, `uv sync --all-extras`, then
   `uv run python tests/tier2/data/merge_number_stability.py --update "$W/records"`. A refusal holds NGSolve (D6):
   `git checkout uv.lock`, the bound, the item.
6. In the foreground: `tests/tier1/test_stability_golden.py`, `tests/tier1/test_number_stability_file.py`,
   `tests/tier1/test_idealised_pore.py` and item 6's three walks. One commit: the lock, the golden, and the guard where step 1's
   reading changed it. The land's push gate is D5's third condition; a benchmark that fails there holds NGSolve by a revert.
7. The pull request's table, `Walk | Old mesh | New mesh | Elements, old and new | Largest drift | Quantity`,
   from the fold's lines and each log's `ingested mesh.msh` line under the walk's test. Then
   `git worktree remove --force "$W/tree"`.

**Item 9.** `CONTRIBUTING.md` gains `## Updating a dependency` after *The gate*: steps 2 to 7 as commands, and
D5's rule by pointer to VER-62. The table of updates is `Package | From | To | Taken or held | Why`, in the item's
Outcome and under **Changed** in `changelog.d/wp7.01.md`.
`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` gains Netgen's `np` field, marked
`[tested: test_ver30_the_solid_branch_off_the_solids_is_the_nearest_solids_eps_p]` (`tests/tier1/test_dielectric_field.py`); the two library facts of item 6 go
to their notes; one line in `knowledge/log.d/`. `src/nanopnp/THIRD-PARTY-LICENSES.md` names the versions `uv.lock`
then holds. The `holds` lines of RUL-P7.1-9, RUL-7.01-1, RUL-7.01-2 (`§2.6`) and RUL-7.01-4 lose their `open:`
part; RUL-7.01-3's is superseded by RUL-7.01-6.

### Work items

- [x] 1. The minimum (D1, D2): `pyproject.toml`, `uv.lock`, the 13 generics, the clauses and files that name
  3.11, `changelog.d/wp7.01.md`; done when `tests/tier1/test_library_behaviour.py` and the land's push gate pass.
  **Executor:** main
- [x] 2. The CI review (D8): `.github/workflows/`, `.github/actions/tier12/action.yml`, `.github/scripts/`,
  §7.6; done when the code and review say so. **Executor:** main

  > **Outcome — nine release legs, six nightly legs with the self-test, `ci.yml` read-only by default, each
  > action at its newest tag.** Each action's `action.yml` was read at the new tag (1 December 2026): every input
  > the workflows pass is there with its meaning. `checkout@v7` refuses a fork's code under
  > `pull_request_target`, which no workflow checks out; `cache-apt-pkgs-action@v2.0.0`, the release its moving `v2` names, pinned exactly as v1.6.3 was, is a TypeScript rewrite whose
  > inputs are v1's, its maintainer calling it early, so the nine release legs are its first trial (D9).
  >
  > | Job or file | Verdict | Reason |
  > |---|---|---|
  > | `ci.yml`, the workflow | Changed: `permissions: contents: read` | It set none, so a job without its own took the repository's default token; the jobs that need more name it |
  > | `ci.yml:changes` | Kept | The mode and the prose-only test; its own `pull-requests: read` |
  > | `ci.yml:lint` | Kept | Ruff on every change, mypy on code (§7.6) |
  > | `ci.yml:docs` | Kept | VER-45 and the records' and links' checks on every push (§7.6) |
  > | `ci.yml:tests` | Kept | A pull request's per-push selection in two shards, the self-test on Tier 1's (§7.6) |
  > | `ci.yml:ci-result` | Kept | The one required check; a skipped job fails it |
  > | `ci.yml:platforms` | Kept | The per-push selection, and nightly the full Tiers 1 and 2, on the three platforms (§7.6) |
  > | `ci.yml:full-matrix` | Changed: Python 3.12 to 3.14, nine legs | 3.11 is dropped (D1); the 617 job minutes of these nine at Phase 6 |
  > | `ci.yml:nightly` | Changed: 3.12 and 3.13, six legs; the self-test after Tier 1 | §7.6 asks each leg that runs Tier 1 for the self-test, and these legs ran none |
  > | `ci.yml:nightly-issue` | Kept | A failed night's issue; the recorded legs stay out of it (§8.2.13 N4) |
  > | `ci.yml:tier3` | Kept | Recorded, not gated (§7.1, §7.6) |
  > | `conflicts.yml:conflicts` | Kept | Checks out nothing; `pull-requests: write` alone |
  > | `guard.yml:guard` | Kept | `pull_request_target`, checks out nothing (§7.6) |
  > | `mirror-items.yml:mirror` | Kept, its actions moved | Checks out the base branch without credentials, which `checkout@v7` allows |
  > | `release.yml:tests` | Kept | Its permissions are the most `ci.yml`'s jobs ask; the top-level read narrows none of them (out of scope) |
  > | `release.yml:release` | Kept, its actions moved | Builds and releases a tag |
  > | `tag.yml:tag` | Kept, its checkout moved | Tags a merge, dispatches the release (§8.4.1) |
  > | `.github/actions/tier12/action.yml` | Kept, its actions moved | The `platforms` and `full-matrix` steps, the self-test last |
  > | `.github/scripts/prose-only.sh` | Kept | The gate's and `changes`' one rule |
  > | `.github/scripts/next_tag.sh` | Kept | `tag.yml`'s tag |
  > | `.github/scripts/fold_notes.py` | Kept | A phase's close |
  > | `.github/scripts/mirror_items.py` | Changed: its inline `requires-python` to 3.12 | D1 |
- [x] 3. The updates that compute no number, a commit each (D3, D4): Pint, with knowledge note
  `07-software-stack/24-…`; the tools and the `docs` group; the runtime, with the transitive packages; done when
  `tests/tier1/test_variables.py`, `tests/tier1/test_gui_selftest.py`, `uv run just docs` and the land's push
  gate pass. **Executor:** main

  > **Outcome — every update taken, one adapted (D4).** Pint 0.25.3 → 0.26.2; the tools and the `docs` group,
  > with no new finding of ruff 0.17.6 or mypy 2.4.1; the runtime as the trial found it, but that NiceGUI 4.1.0's
  > `run.io_bound` raises `CancelledError` where 3.18 returned `None`, so mypy found two `None` tests of
  > `gui/web/tools.py` unreachable and they went
  > ([knowledge note 5](../../../knowledge/07-software-stack/05-gui-and-packaging.md#from-nicegui-40-a-pool-call-raises-cancellederror-at-shutdown-and-never-returns-none)).
  > httpx gives way to httpx2 under NiceGUI; every new package is permissive (CON-09) and a wheel (CON-07).
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The fold's `--update` (D5): `src/nanopnp/validation/stability.py`,
  `tests/tier2/data/merge_number_stability.py`; done when `tests/tier1/test_stability_golden.py` passes.
  **Executor:** main
- [x] 6. NumPy, SciPy, MDAnalysis and Shapely, a commit each (D3 to D5): `uv.lock`, the two library facts with
  their notes; done when `tests/tier1/test_library_behaviour.py` and *Implementation details*' three walks pass
  after each. **Executor:** main
- [x] 7. NGSolve with Netgen (D5): `src/nanopnp/materials/fields.py`, `uv.lock`,
  `tests/tier2/data/number_stability.json`; done when `before.log` passes, the fold accepts every record, and
  step 6's files and the land's push gate pass; or the update is held (D6). **Executor:** main

  > **Outcome — taken: NGSolve and Netgen 6.2.2606 → 6.2.2608, the thirteen walks re-pinned.** The guard reads
  > `nodes[:, 3:]`, as step 1 found 6.2.2606's eight-wide and 6.2.2608's four-wide quads and refused both. The two
  > runs, one after the other, `-n auto`: before, 43 passed in 267 s, each walk within 2.9 × 10⁻¹² of its pin;
  > after, 43 passed in 269 s, recording. The fold's `--update` took every record; step 6's files passed. Every
  > mesh hash moves; one element count does. 2wcd-charged's two older meshes are more than 10⁻⁴ from the new one
  > and leave, so the walk holds one mesh, with no mesh-moved tolerance.
  >
  > | Walk | Old mesh | New mesh | Elements, old and new | Largest drift | Quantity |
  > |---|---|---|---|---|---|
  > | `example-01` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 1.315e-13 | `eof_m3_s` |
  > | `example-02-classical` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 1.348e-15 | `currents_A[Cl-]` |
  > | `example-02-epnpns` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 1.011e-15 | `currents_A[Cl-]` |
  > | `example-03-charged` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 2.042e-15 | `point-1.currents_A[Cl-]` |
  > | `example-07` | `fbe4c04c0351` | `a8a02eeeffb5` | 6059, 6059 | 1.205e-14 | `currents_A[Na+]` |
  > | `2wcd-charged` | `cf215dadd492` | `b1b8e5089f7f` | 6185, 6171 | 1.179e-04 | `currents_A[Na+]` |
  > | `2wcd-shell` | `6e5d6e071724` | `d27c03ab8e70` | 14028, 14028 | 1.184e-06 | `currents_A[Na+]` |
  > | `guard-constant-density` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 8.986e-16 | `currents_A[Cl-]` |
  > | `guard-dielectric` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 6.174e-16 | `current_A` |
  > | `guard-log` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 3.566e-16 | `eof_m3_s` |
  > | `guard-no-inertia` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 1.137e-15 | `currents_A[Na+]` |
  > | `guard-reference` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 1.052e-15 | `eof_m3_s` |
  > | `guard-supg` | `546c34f4fb4b` | `11ec286086b6` | 392, 392 | 8.280e-16 | `conductance_S` |
- [x] 8. The minimums (D7): `pyproject.toml`'s lower bounds from `uv.lock`, `uv lock` moving no version, §2.6's
  table in `specification/02-product-overview.md`, `changelog.d/wp7.01.md`; done when the code and review say
  so. **Executor:** main

  > **Outcome — every lower bound is the locked version, and `uv lock` moved none.** The floor NGSolve 6.2.2608
  > is also stated by CON-06, ADR-001's decision and stage 10's row, which follow §2.6; the measurements that name
  > 6.2.2606 stay, as the version they ran on.
- [x] 9. The records (D5, D6): `CONTRIBUTING.md`, the table of updates, the knowledge notes,
  `src/nanopnp/THIRD-PARTY-LICENSES.md`, the `holds` lines; done when `tests/tier1/test_gui_selftest.py` and a
  `RUN` of item 7's command pass on this tree. **Executor:** main

  > **Outcome — every update taken, none held (D6 unused).** `CONTRIBUTING.md` gains *Updating a dependency*;
  > the notes, the log note and the `holds` lines follow; the licences file's versions are the lock's already.
  >
  > | Package | From | To | Taken or held | Why |
  > |---|---|---|---|---|
  > | NGSolve, Netgen | 6.2.2606 | 6.2.2608 | Taken | Every walk's mesh moves, the largest drift 1.2 × 10⁻⁴ (2WCD charged), within 10⁻³; the guard of the nearest solid's permittivity reads the vertices, not the dropped `np` field |
  > | NumPy | 2.5.2 | 2.5.5 | Taken | No walk moves beyond round-off |
  > | SciPy | 1.18.0 | 1.18.1 | Taken | No walk moves beyond round-off |
  > | MDAnalysis | 2.10.0 | 2.11.0 | Taken | It now reads mmCIF through gemmi; nanopnp still reads mmCIF with gemmi itself |
  > | Shapely | 2.1.2 | 2.2.0 | Taken | No walk moves beyond round-off |
  > | Pint | 0.25.3 | 0.26.2 | Taken | Its bound `<0.26` held it only for Python 3.11 |
  > | Pydantic, PyYAML | 2.13.4, 6.0.3 | 2.14.4, 6.0.4 | Taken | Computes no number |
  > | NiceGUI | 3.18.0 | 4.1.0 | Taken | A pool call raises `CancelledError` at shutdown, so two `None` tests went; httpx gives way to httpx2 |
  > | FastAPI, uvicorn, Matplotlib, marimo | 0.162.0, 0.54.0, 3.11.1, 0.25.2 | 0.165.0, 0.55.0, 3.11.2, 0.26.0 | Taken | Computes no number |
  > | ruff, mypy, pytest, Playwright, types-PyYAML | 0.16.3, 2.3.1, 9.1.1, 1.64.1, 6.0.12.20260815 | 0.17.6, 2.4.1, 9.2.0, 1.65.2, 6.0.12.20261122 | Taken | No new finding; the workbench's browser tests pass |
  > | filelock, Markdown | 3.32.3, 3.10.3 | 4.3.2, 3.11.4 | Taken | Computes no number |
  > | Material for MkDocs, mkdocstrings | 9.7.7, 1.0.6 | 9.8.2, 1.0.8 | Taken | The strict documentation build passes; MkDocs stays below 2 |
  > | The transitive packages | 47 moved, 5 gone, 6 new | newest | Taken | Each a wheel (CON-07) under a licence CON-09 allows; httpx2, httpcore2, httpx2-jsfetch, truststore, cloudpickle and tzdata come, httpx, httpcore, loro, pyee and six go |
  > | `actions/checkout`, `astral-sh/setup-uv`, `awalsh128/cache-apt-pkgs-action` | v5, v7, v1.6.3 | v7, v10.4.0, v2.0.0 | Taken | Every input the workflows pass is there with its meaning |
- [x] 10. The platforms (D9), at the ship; done when the pull request's Linux run and the three Linux legs of the
  full run are `success` on its head; the six macOS and Windows legs are parked for the nightly run (RUL-7.01-6).
  **Executor:** main

  > **Outcome, the review and the cost so far.** The review (`docs/code_reviews/wp7.01.md`, head `ce32753`) confirmed
  > the hunt's six nits and fixed them in `7a70628`: the fold's `seen_on` on a held mesh, the zero check before the
  > drift, the update procedure in `CONTRIBUTING.md`, two comments and notes, and `cache-apt-pkgs-action` pinned at
  > `v2.0.0`. It left no review item. Item 10 follows, on a head that holds `7a70628`.
  >
  > Cost against the In brief's estimate (1 to 4 agent hours, 6 touches), the carry's whole so far: 1 session,
  > 10 sub-agents, 3.7 agent hours, 4 touches; claude-fable-5-2 0.24 M out, 21 M cached, claude-opus-5-5
  > 0.21 M out, 40 M cached, claude-sonnet-5-5 0.00 M out. By step: plan 1.2 agent hours, 4 touches; implement
  > 1.8 agent hours, 0 touches. Reading before the first edit, per implement helper: 7,578; 8,241; 10,166 and
  > 10,950 words, the last two over the limit of 10,000, the plan file the largest part of each.
  >
  > **Outcome, the region's grid and the full run.** The first full run (46665377426) showed the new Netgen's
  > round-off moves reaching the mesh on every platform; the author ruled the region rounded to a 1e-9 nm grid
  > (RUL-7.01-5, D9). The change and the two VAL-05 comparisons it moved (`2e20ecab`) were reviewed at medium
  > effort (`docs/code_reviews/wp7.01-3.md`, head `f04b05fe`; no finding). `2wcd-charged` was re-pinned on the new
  > mesh (110510a3e6b1, with the windows 6bf19ce7ba7d and the macOS a48ee1d4926d folded); `example-07` and
  > `2wcd-shell` are folded from linux. Cost, the carry's whole before the last
  > stretch: 1 session, 28 sub-agents, 5.7 agent hours, 6 touches.
  >
  > **Outcome, item 10.** The pull_request run on `c9ddf466` finished with no failed suite. The full run 46704010960
  > on `af22b11c` has its three Linux legs (`ubuntu-latest`, py3.12, 3.13, 3.14) `success`. The macOS and Windows
  > legs are parked for the nightly run (RUL-7.01-6): when this was written macOS py3.12 and py3.14 were cancelled
  > for want of a hosted runner, and macOS py3.13 and Windows py3.12 to py3.14 were still running. The Windows
  > self-test fix `af22b11c` is unverified on Windows until the first night after the merge. Cost, the carry's whole:
  > 1 session, 28 sub-agents, 5.7 agent hours and 6 touches before the last stretch, plus the ship's closing stretch
  > (one shipper helper, under 0.1 agent hour, no touch).

### Verification

| Test | Tier | Identifier | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_stability_golden.py`, new cases with `update=True` on `_golden` and `_record` | 1 | VER-62 | A record within 10⁻³ of the pin becomes the reference and keeps the older mesh; one beyond raises `FoldError`; an older mesh over 10⁻⁴ away leaves; a record from `ELSEWHERE`, or of an unknown walk, raises; one within 10⁻⁸ on a held mesh keeps the stored values | `CEILING`, `SAFETY_FACTOR` (RUL-7.01-4) |
| The eight walk files, item 7's command | 2 | VER-62, VER-80 | `number_stability.json` through the `number_stability` fixture: the old pins before the update, the folded file after it | 10⁻⁸; 10⁻³ at the fold |
| `tests/tier1/test_number_stability_file.py`, `tests/tier1/test_idealised_pore.py` | 1 | VER-62 | The folded file's checks; example 01's cylinder meshes to its reference | exact |

VER-12 to VER-22, VER-31, VER-42 and VER-77 run unchanged in the land's push gate: D5's third condition. D1, D7
and D8: the code and review (§8.2.13 N1).

### Out of scope

- The workbench's three JavaScript libraries: Phase 8's rebuild (§2.6's NOTE).
- Python 3.15: OPN-09.
- An action pinned by its commit; `release.yml`'s permissions: no ruling asks either; a chore, if the author wants one.

### Open questions

None: the plan's four questions are ruled.
