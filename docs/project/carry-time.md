# Why a carried work package takes so long

A closed study, measured on 11 December 2026 at `055cf6a` in a cloud container (4 CPUs, 15 GB,
Python 3.14, Chromium 1243 under SwiftShader). Its evidence is WP8.09's `/np-carry` session of the same
day (branch `claude/exciting-ritchie-er4aj9`): seven helpers took 185 min, and six lands with code
took 271 to 293 s in the push gate each. The study changed one instruction (change 3 below). The
author ruled on four of the others, and a later chore makes each one ruled in (*The author's rulings*).
At the author's request, it then measured a package's renders and made them faster (change 9).

## Where the time goes

### The land: about 5.3 min, and nothing else runs meanwhile

`just land` runs the push gate. When a documentation source changed, it also runs `just docs`
(28 s). In `/np-carry`, the next helper starts only after the push (§8.2.56 BF11; `np-carry/SKILL.md`'s
*Land first*).
RUL-p817-2 adds: "No land overlaps a helper yet". So each land sits on the package's critical path.

| Step of `gate.sh run` | Time |
|---|---|
| `uv lock --check`, ruff, format check, records' check | 1.0 s |
| `mypy --strict` | 28.4 s with no cache, 0.5 s warm |
| `just web` | 18.3 s on first install, 6.3 s warm |
| pytest, the push selection: 2,255 tests, `-n auto --dist loadfile` | 276 s and 264 s (two runs) |
| `nanopnp gui --selftest` | 7.7 s |
| **Total, warm caches** | **about 280 s** |

The pytest step is the gate. The test times add up to 983 s: 378 s in setup and 603 s in call.
Spread over 4 workers, that is 246 s at best, and the run took 264 s. So the parallel run is close
to the best it can be, and only running fewer tests makes it shorter. The session fixtures that
build the 2WCD pipeline are already built once per run behind a `FileLock` (`tests/conftest.py`).
The setup times below include the wait for that lock.

The slowest 20 test phases (second run):

| s | Phase | Test |
|---|---|---|
| 68.1 | setup | `tier1/test_models.py::test_fr39_a_model_built_alone_keys_as_its_study_walk` |
| 27.8 | setup | `tier1/test_project.py::test_fr39_a_continuum_model_built_alone_keys_as_a_study_at_its_salt` |
| 22.5 | setup | `tier2/test_sweep.py::test_ver37_a_warm_start_does_not_move_the_answer` |
| 21.3 | call | `tier1/test_backend_registries.py::test_ver66_forwarding_mesher_agrees_with_netgen_on_supplied_profile` |
| 17.5 | setup | `tier1/test_sweep_plan.py::test_ver36_the_reference_sweep_parses_and_enumerates_the_section_8_3_grid` |
| 17.3 | call | `tier1/test_study_runs.py::test_ver44_a_recorded_run_replays_the_convergence_its_solve_reported` |
| 15.4 | setup | `tier2/test_electrophoretic_mobility.py::test_ver21_the_mobility_follows_henrys_function_at_every_screening_ratio` |
| 15.4 | call | `tier2/test_mesh_backends.py::test_ver54_the_fixture_meshes_on_both_backends_to_one_vocabulary` |
| 14.2 | setup | `tier1/test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` |
| 12.9 | setup | `tier2/test_force_routes.py::test_ver22_the_routes_agree_with_a_charge_in_the_fluid_inside_the_shell` |
| 12.9 | setup | `tier2/test_force_routes.py::test_ver22_both_halves_of_the_force_are_large_and_opposed` |
| 11.6 | setup | `tier2/test_val06_ring.py::test_val06_ring_p2_is_within_half_the_tolerance_of_the_series` |
| 11.4 | call | `tier2/test_region_reference.py::test_ver53_the_wall_gate_passes_at_both_measured_sizes[3.0-0.03505]` |
| 10.9 | setup | `tier2/test_mms.py::test_ver18_second_order_fields_converge_at_third_order` |
| 10.9 | setup | `tier2/test_region_reference.py::test_ver52_the_derived_region_has_the_reference_topology` |
| 10.6 | call | `tier1/test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` |
| 10.6 | call | `tier1/test_gui_solver_process.py::test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread` |
| 10.1 | setup | `tier2/test_charge_conservation.py::test_ver29_the_producer_leg_reproduces_the_closed_form_charge` |
| 10.0 | call | `tier1/test_gui_detach.py::test_a_silent_background_server_is_refused_not_doubled_and_stop_still_ends_it` |
| 9.8 | call | `tier2/test_mesh_generators.py::test_ver32_mesh_reference_ingests_with_its_printed_groups` |

No file runs long alone: the longest, `test_models.py`, takes 69.5 s of the 264 s.

**CI runs everything the gate runs.** CI's `tests` job runs `-m "<shard> and not slow"` for Tier 1
and Tier 2 on every push to a pull request. That is a superset of the gate's selection. A narrower
gate therefore drops no check that CI's pull-request legs do not run. It changes only when a fault
is found: after the push, not before it (RUL-p822-2).

**Narrowing by changed paths.** Nothing maps a source path to the tests it can break. The tests
reach across stages, and the session fixtures run the whole pipeline. A test-impact plug-in
(pytest-testmon) is a new dependency, and it trusts coverage tracing for that map. **Caching.** The
gate already skips a tree state that passed. To cache a fixture's output across runs would hide a
fault in the code that builds it. Neither is proposed.

### The browser tests: one file sets the wall time

`-m "tier1 and ci"` runs 236 tests in 500 s on 4 workers. Their times add up to 1,218 s: setup
171 s, call 1,003 s, teardown 44 s.

| File | Tests | Total | Of it, call |
|---|---|---|---|
| `test_gui_screens.py` | 146 | 493 s | 458 s |
| `test_gui_molecular.py` | 13 | 275 s | 244 s |
| `test_gui_frame.py` | 20 | 123 s | 117 s |
| `test_gui_continuum.py` | 12 | 84 s | 58 s |
| `test_gui_views_map.py`, `_views_others.py`, `_physics.py`, `_views_linked.py`, `_plugins.py` | 45 | 244 s | 127 s |

`--dist loadfile` keeps a file on one worker. So `test_gui_screens.py` takes 493 of the run's 500 s,
and the other three workers sit idle for about half the run. VER-78's grid, every state by every screen,
is 132 of its tests and 391 s. With `--dist load`, which spreads a file's tests, the measurements
were as follows:

- `test_gui_screens.py`: 153 passed in 176 s, against 493 s.
- `test_gui_molecular.py`, `test_gui_frame.py` and `test_gui_continuum.py`: 46 passed in 121 s.
  Under `loadfile`, the longest of the three takes 275 s.

**One screen of the grid** (uncontended, one worker):

| Phase | Time |
|---|---|
| Browser launch, once per module | 0.43 s |
| Server start, once per module and state | 1.0 s (`empty`) to 2.0 s (`charged-tube`) |
| New page | 0.07 s |
| First `goto`, which sets the token's cookie by loading the landing page | 1.1 to 1.25 s |
| The screen's `goto` | 0.4 to 0.7 s |
| To `data-screen-ready`, a screen without Mol* | 0.14 to 0.31 s |
| To `data-screen-ready`, a Mol* screen | 1.0 to 1.7 s |

Under four busy workers, a Mol* screen takes 7.4 to 7.7 s and the others 1.6 s or more. SwiftShader
draws on the CPU, so the draw is the part that slows. **No fixture is rebuilt where a module one
would do.** The browser and the read-only servers are module-scoped. Servers are function-scoped only
in the tests that write settings or a project (`workbench` in `test_gui_screens.py`, `_serve` in
`test_gui_frame.py`), and those tests need their own. **Fixed waits** add up to about 25 s of the
1,218 s:

- `IDLE_S` = 10 s in `test_gui_frame.py` is the check itself: an idle page sends nothing.
- `SAVED_WAIT_S` = 2 s, three times. A poll of the written file would save about 5 s.
- About ten waits of 0.1 to 1 s prove that something did not happen.

Polls run at 0.05 to 0.1 s.

### The worktree, per helper

| Step in a fresh worktree | Time |
|---|---|
| `uv sync --all-extras --frozen` (uv's cache hard-links the wheels) | 1.1 s |
| `uv run just web`, first (`npm ci` in both folders) | 18.8 s |
| `uv run just web`, again | 6.6 s |
| The first commit's mypy, no cache | 26.9 s |
| The same with the main checkout's `.mypy_cache` copied | 0.7 s |

That is about 47 s per helper, 5.5 min for WP8.09's seven.

### The helpers' reading

A builder reads these before its first edit:

| What | Words |
|---|---|
| `np-builder.md` | 212 |
| `helper.md` | 1,008 |
| The skill | 109 |
| `core.md` | 759 |
| `np-implement/wp.md` | 881 |
| `package.md` | 522 |
| `CLAUDE.md` | 1,214 |
| The rules, by path | up to 1,216 |
| `knowledge/index.md` | 335 |
| The plan, read whole (WP8.09's) | 4,468 |
| The note | up to 600 |

That is up to about 11,300 words; the measures record holds 7,273 to 10,965 per builder. Every
builder repeats all of it but the note. The planners read 15,094 and 18,300. WP8.09's helper
transcripts are not on this host, so how long the reads took was not measured. They are a handful of
tool calls each, and the token cost (156 M cached tokens read) comes from the turns that follow, not
the reads. The hand-back contract needs the note, `helper.md` and the plan's binding decisions, and
no read could be cut without one of these. A helper boundary costs a land (5.3 min) and a start
(about 1 min measured, plus its reads). WP8.09's builders ended early by choice, to give the next
item a fresh context ("ended after item 9 to leave item 10 a fresh context").

### The renders: about 8.5 min, most of it waiting before each shot

A package that changes the frame renders its states for the digest and the measures:
`render_workbench.py --kit <r> --states <file> --shots <r>/shots`, `kit.cjs`'s frame phase (`np-gui`'s
`render.md`). WP8.09 had not reached its render (items 10 to 12), so WP8.08's `molecular.states.json`
stood in: 13 states, each light and dark, 26 shots of the whole 2WCD pore. Before change 9 it took
600 s: 92 s to build the pore's project once into the git directory, which every worktree then
shares, and 508 s for the shots, one state at a time, about 19 s each.

| Part of a shot, summed over the 26 | Time |
|---|---|
| The state's steps | 388 s |
| ↳ fixed waits: the states' `{wait}` steps (0.8 s after the reset, 0.5 s after the tree's click, 1.5 s after the draw; 12 s and 6 s on two builds) and 150 ms after each step | 174 s |
| ↳ the first click on the tree: its row shows 1.4 to 2.1 s after the suite's switch, then the click waits about 2 s on a busy page | about 100 s |
| ↳ the molecule and its table drawn: 2.5 to 5.5 s for the pore under software GL | about 60 s |
| K2's second density, compact, and back | 51 s |
| K1, axe-core | 29 s |
| The page opened | 13 s |
| The screenshot itself | 10 s (0.06 s each, 3 s on a busy page) |
| K2's contrast pass | 4 s |

The phase ran its states one at a time on one browser, and played each state's steps twice, once per
theme. Change 9 changes the three:

- **Dark without the replay.** Both shots are taken on one page: light, then dark once the browser's
  scheme is switched, and only then K1 and K2 in each theme, since K2 scrolls a form. The frame did
  not follow a change of the system's scheme until a setting changed, so its views stayed light; it
  now does (`web/src/platform/state.ts`).
- **The servers side by side.** A server's states still run in order, since its state carries from
  one to the next; the servers' run on `NANOPNP_SHOOT_JOBS` workers, as `shoot.cjs` runs them
  (default: the CPUs less one, at most 3). A page applying a setting is given 30 s, not 4 s.
- **A fixed wait ended once the page is still**: no DOM change, no view drawn, no animation, no read
  or write in flight, and no view whose probe is `busy` (the molecule's, while it reads, parses and
  draws a scene) for 0.5 s. It never waits longer than the step names. A page cannot see the
  server's own work after a write, and under three workers `view-clipped`'s 2.5 s wait shot the
  molecule mid-load: its write now names the view it `reloads`, and waits for the view to load again.

Measured on the same host, with every shot compared pixel by pixel against the old code's:

| States file | Before | After | Shots |
|---|---|---|---|
| `molecular.states.json` | 508 s | 259 s | 26 of 26; K1 and K2 clean in both |
| `frame.states.json` | 154 s | 117 s | 50 of 50 |
| `continuum.states.json` | 162 s | 82 s | 22 of 22 |

Two runs of the old code differ by up to 1 % of a shot's pixels where a molecule is drawn. Within that,
the light shots are the old ones. Three dark shots differ more, and the new one is the faithful one:
the old phase replayed the dark steps on a server the light pass had moved on, so `edit-staged`,
`prepare` and the frame's `uncharged` lost a tab or a selection their light shots show. A dialog that
names the render's folder differs by that name. Of the 249 s saved on the molecular states, ending
the waits early gives about 14 s (273 s with the other two changes alone); dropping the replay and
running the servers side by side give the rest, not measured apart.

### The done criteria

WP8.09's items 4 and 6 name the whole of `test_gui_screens.py`: 146 browser tests, 493 s under
`loadfile` and longer serially. Item 6's run, 171 tests in 438 s, is that criterion: no more than
its plan asked. The two items changed Meso, and VER-78's grid tests every suite's screens in four
states. Item 8 asks for `just web` and `test_gui_plugins.py`, and its builder ran 58 tests in 348 s,
beyond its criterion. Item 9 ran its own file, 15 tests in 312 s. Most of item 9's 52 min went into
a code fault in item 8, which failed one run in two; no step of the workflow would remove that cost.

## The changes, ranked by the wall time each saves on a package like WP8.09

The base case is 6 code lands, 5 builders, 2 planners and about 25 min of browser runs in the
builders.

| # | Change | Saves | Touches | Ruling |
|---|---|---|---|---|
| 1 | Start the next helper while the land runs. Its base is the committed head, and a failed land goes to the next hand-back | 25 to 32 min (6 × 5.3 min off the critical path, less what the 4 CPUs lose when shared) | `np-carry/SKILL.md` §4, `helper.md`; §8.4.4, §8.2.56 BF11, RUL-p817-2 | Yes: RUL-p817-2 rules that no land overlaps a helper |
| 2 | A light gate at a mid-package land: lint, types, front end, self-test, the `records` tests and the test files the branch changed. The full push selection at the last land before the review | about 21 min (5 × ~250 s); with 1 it frees the CPU a helper shares | `gate.sh`, `land.sh`; §7.6's per-push and timings NOTEs, RUL-p822-2 | Yes: the push gate's selection is ruled |
| 3 | Four browser test files spread with `--dist load` in a builder's own run | 10 to 15 min (493 → 176 s for `test_gui_screens.py`; 275 → 121 s for the three stateful files) | `np-implement/wp.md` | No. **Made here.** CI keeps `loadfile`, so nothing is checked less |
| 4 | A done criterion that names the screens its item changes (`-k meso`), not the whole of `test_gui_screens.py`; the land's CI still runs the file | 2 to 6 min per such item | `np-plan/write.md`'s done criteria | Yes: it changes what a plan asks of a builder |
| 5 | CI's Tier 1 leg: VER-78's grid split so that no worker holds it whole (by state into two or three files, or into one `xdist_group` per state under `--dist loadgroup`) | about 3 min per CI run, which the ship waits on | `tests/tier1/test_gui_screens.py`, `.github/workflows/ci.yml`; the traceability matrix's FR-31, FR-33 to FR-35 rows name the file | Yes: CI and the specification's matrix |
| 6 | A fresh worktree copies the main checkout's `.mypy_cache`, and `web/node_modules` where the lock matches | about 4.5 min (38 s × 7 helpers) | `np-carry/SKILL.md`'s worktree line | Yes: RUL-p817-2 rules that a worktree's ignored files "are rebuilt, not copied" |
| 7 | VER-78's grid sets the token's cookie by a request, not by loading the landing page | about 145 s of test time per run (1.1 s of each of the 132 grid tests' 1.7 to 3.4 s): about 40 s of a run spread over 4 workers, more under `loadfile` | `tests/tier1/test_gui_screens.py` | Yes: it drops the landing page's error check each grid test makes |
| 8 | `SAVED_WAIT_S` polls the written file | about 5 s per run | `tests/gui/frame/test_gui_frame.py` | No, but not worth a change |
| 9 | A package's renders: dark without the replay, the servers' states side by side, a fixed wait ended once the page is still | 4 to 9 min (508 → 259 s for `molecular.states.json`, once or twice a package) | `kit.cjs`'s frame phase, `shoot.cjs`'s write step, `molecular.states.json`; `web/src/platform/state.ts`, the molecule view's probe | Asked for by the author: RUL-p827-5. **Made here** |

Change 9 was measured after the others were ranked; by what it saves it stands between 3 and 4.
Changes 1 and 2 overlap. With 1 alone, the land leaves the critical path. With 2 alone, it shrinks
to about 40 s. Together, a light land overlaps a helper and takes little of its CPU. Change 3 is the
study's only edit to a builder's instructions, `np-implement/wp.md`'s *How the work lands*. It keeps
every check: the files and the tests are the same, and CI still runs them under `loadfile`. Only a
builder's own run is spread across workers.

## The author's rulings

On 11 December 2026 the author ruled on changes 1, 2 and 4 to 6
(`specification/history/pr827-the-carry-time.md`):

- Changes 1 and 2 are both to be made: RUL-p827-1.
- Change 4 is to be made: RUL-p827-3.
- Change 5 is to be made: RUL-p827-4.
- Change 6 is not: a worktree keeps rebuilding its ignored files (RUL-p827-2).

Each change ruled in is a later chore's. Change 7 was not put to the author: it would check less.
Change 9 the author asked for, after the study's renders were measured: RUL-p827-5.
