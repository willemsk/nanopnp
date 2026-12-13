# Code review wp8.10: Study and the runs

2026-12-12 · PR #835, head `3d356e54` on base `2e6c7972` · scope: the package's diff, `git diff 2e6c7972...3d356e54`
(55 commits, 87 files), against the plan [`docs/plans/phase-8/wp8.10-study-and-the-runs.md`](../plans/phase-8/wp8.10-study-and-the-runs.md),
VER-108 (a) to (k), VER-102 (p), VER-44, VER-60, WB-98 to WB-102, WB-84 as amended, RUL-8.10-1 to RUL-8.10-5,
QR-16 (K1 to K4, K11, C3) and ADR-004's *Plugins* (a write's `tool`, `app:show-tool`, `app:ask`, a queue entry's
`tool`), with REV-8.10-1 and REV-8.10-2 open · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's
`/code-review` hunt (9 findings, on `abcbda63`) as input · status: completed.

Checks run, after the fixes: `uv run just web` (Biome clean, the front end built); `uv run pytest` over
`test_gui_study_side.py`, `test_gui_physics_side.py`, `test_meso.py`, `test_study_runs.py`, `test_layering.py` and
`test_written_architecture.py` (all pass); with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by
`NANOPNP_CHROMIUM`, `test_gui_study.py -k "ver108_f or ver108_j or ver108_b_a_model"` (4 passed),
`test_gui_frame.py -k ver102_p` (8 passed) and `test_gui_screens.py -k study` (4 passed). No benchmark, sweep,
`gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 9 are the hunt's findings, in its order; 10 and 11 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/runs.py:142` | Axis 2 (RUL-8.10-5, WB-102: a run's queue line and its *Runs* row name one place). `run_place` fixes the place in the entry's label when it is queued; `listed_runs` recounts at each read, records by write time, then entries not ended. They part where a run fails before writing a record, where runs end out of queue order (`solves_at_once` > 1), and where a sweep's or a rebuild's entries, counted while they wait, leave no record under `runs/<study>`; two entries can then share a number. Confirmed by reading both counts | Left to the author, who pulled it in: fixed (`e6393e47`) on RUL-8.10-6 as recommended, REV-8.10-3. RUL-8.10-5 states the place as a recount, so one set once moves the ruling, and either fix is more than a small edit. Recommended: the queue line's name read from `listed_runs` when the queue is sent (`FrameSide`'s `EntryView`), so one count names both, and a sweep's points and a rebuild left out of the count, as their records are |
| 2 | Important | `src/nanopnp/gui/web/study.py:763` | Axis 2 (WB-98: each run listed once; VER-108 (j): a run's line opens it). An ended entry with no record under the study, a run refused before its record or a sweep's point, leaves *Runs*; `StudySide.picked` turns its `entry:<n>` into None and falls back to the newest row, so its queue line opens another run's convergence, and the tree's state says the older record's *solved*. Confirmed | Left to the author, who pulled it in: fixed (`e6393e47`) on RUL-8.10-6 as recommended, REV-8.10-4. D8 and the plan's `listed_runs` list entries not ended and records only, so a row for an ended run without a record moves a decision, and its state, cause and place change the tree's state and finding 1's count. Recommended with finding 1: such an entry is its own row, *failed* or *stopped* with its cause, picked while its line names it |
| 3 | Nit | `src/nanopnp/gui/web/study.py:581` | Axis 2. The kept plan's signature holds the sweep's, study's and models' texts and the count of ended entries, not the store or the models' input files | Refuted: D7 keeps the plan "once a showing, for the files as they stand and the queue's ended runs", and `StudySide.shown` and the classic pane's Sweep drop it at each showing. The rebuilt workbench has no store clean; a clean or an input file rewritten elsewhere during a showing is read at the next |
| 4 | Nit | `src/nanopnp/gui/web/study.py:452` | Axis 2 (RUL-8.10-2: *Charge map* opens over the study's pairing). `_pairing` swallows a `molecular_for` failure as "no difference", so `pair_charge_map` paired nothing and both shells opened Meso's Charge map silently; the classic pane's notice of the failure (`study_tools.py:654`) was dead code. Confirmed; a regression from the base's `open_charge_map` | Fixed (`8e37aff0`): `pair_charge_map` reads the pairing itself and raises, writing only with `pair`; `StudySide.open` calls it for *Charge map* with `pair` where the box asked, inside `refused`, so the press is refused with the reason; the quiet read stays for drawing the graph |
| 5 | Nit | `web/src/frame/served.ts:41` | Axis 2 (ADR-004's *Plugins*: a write's `tool`). After a write the server took, `app:show-tool` throwing (a plugin not loaded or turned off) made the form show the write as refused; the queue's line with a `tool` caught the failure and did nothing, where it had selected the item. Confirmed | Fixed (`8e37aff0`): the write's answer and the queue's line fall back to selecting the item, `selectItem` and `openField` |
| 6 | Nit | `web/src/frame/commands.ts:257` | `app:ask` goes through `store.askFirst`, which the setting *Ask before resetting or quitting* turns off, with that line in the dialog | Refuted: the plan's item 2 gives "`app:ask` wraps `store.askFirst`", and every form's `confirm` (*Stop exposing*, *Remove axis*, *Remove variable*) already asks through it under that setting (the plan's *Grounding*, D7). One question that ignored the setting would be the odd one; a rename of the setting is not this package's |
| 7 | Nit | `src/nanopnp/gui/workbench/suites/study.py:182` | Axis 1 (§8.4.2: no docstring on private code). `_Held`, `_plain_value`, `_more_offered`, `_convergence`, `_run_cells`, and `_field` besides. Confirmed | Fixed (`8e37aff0`): each is a comment above its definition |
| 8 | Nit | `src/nanopnp/gui/workbench/suites/study.py:683` | Axis 1 (RUL-p801-1, `.claude/rules/python.md`, *Messages a user reads*: no `!r` of a list and no quoted key). Ten refusals of the side quoted a page-sent value by `!r`, `value` and `entry` of any JSON type. Confirmed | Fixed (`8e37aff0`): each says the value by `text_of`, unquoted |
| 9 | Nit | `src/nanopnp/gui/workbench/suites/study.py:641` | Axis 2. `remove-axis:<n>` past the last axis removed nothing, rewrote the sweep and reported success. Confirmed | Fixed (`8e37aff0`): `_remove_axis` refuses it, "The sweep has no axis 9.", as `_axis` does |
| 10 | Nit | `web/src/frame/Dialogs.tsx:345` | Axis 2 (VER-102 (p): the study made is selected by the tree). *New study* caught a failing `app:show-tool` and did nothing, so the study was made and not selected. Finding 5's cause, in a third place. Confirmed | Fixed (`8e37aff0`): it falls back to `selectItem` |
| 11 | Nit | `tests/tier1/test_gui_study_side.py:148`, `:169`, `:227`; `tests/tier1/test_gui_physics_side.py:248`, `:253`, `:257`, `:261` | Axis 1 (§8.2.13 N1: physics, numerics, core mechanisms and guards; a refusal only where it is a numerical or physical gate). More values' and Values' labels, Case's groups, a unit refused at its box and a row's unit symbol, *Stop exposing*'s question in three suites and the words "no limit set" are none of these; VER-108 (b), (c) and (e) verify Study's in the browser and review the rest (N3). Confirmed | Fixed (`1337f22d`, `test: drop tests outside the test scope`): the two Study tests and the four Physics side tests dropped, the variable's test kept to the unit written; the knowledge concept's label claim names VER-108 (c)'s test. The plan's *Verification* row for `test_gui_physics_side.py` now names no test of this package |

The fix commit is `8e37aff0` (4, 5, 7 to 10), the test commit `1337f22d` (11). Findings 1 and 2, left to the author,
were pulled in and fixed in `e6393e47` on RUL-8.10-6.

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition, tolerance or gate changes. `volume_density` keeps its
  arithmetic, `π^-3/2 w^-3 exp(-((r − r_i)² + Δz²)/w²) i0e(2 r r_i/w²)`, its atom's `r_i`, `z_i` and `width_nm`
  broadcast against the point; `ResidueCharges.at` zips the densities with `near` strictly, and VER-60's test holds the
  values equal before and after. `ticks` steps from the lowest decade by `ceil(n/limit)`, a stride of 1 at or under
  the limit; `_nice_step` gives 20 for 83 steps and 1 for none. `unit_symbol` keeps a unit with a power that is not
  whole as written and writes the study's file with the unit as typed.
- **D1, the move.** `gui/web/study.py` and `suites/study.py` import no NiceGUI; `study_tools.py` calls the shared
  logic, its Mermaid kept for WP8.13; the layering and written-architecture tests pass.
- **RUL-8.10-1 to RUL-8.10-5.** Runs opens *Convergence*, *Runs* beside it and *Rungs* under it; the side follows a
  run through `Opened.later` while an entry of the study has not ended; the graph's boxes are buttons described by
  their lines, *Charge map* asking through `app:ask`; *New variable* checks its unit by `known_unit` at the box; the
  eleven labels of `SAID_ALONE` are WB-101's; *Runs* names a run "Run n, d Mon hh:mm" with its identifier in the tip,
  and *Case* groups its rows by top-level key, a top-level value in none.
- **The host.** `app:show-tool` holds the entry until the tool's next `shown`, sending it at once where the tool is
  shown already; `app:ask` resolves false where the dialog closes unconfirmed, the confirm path clearing `asking`
  before its `run`; `new-study` is a project write and answers `select` and `tool`.
- **The tests.** VER-108's seventeen and VER-102 (p)'s seven are the clauses' assertions, each separate; VER-44's tick
  test and VER-60's call count are numerics; the side's kept tests are the plan's mechanisms. No tolerance moved and
  no kept test is weakened.
- **The records.** VER-108 and VER-102 (p) stand in the specification, WB-98 to WB-102 and WB-84's amendment in the
  design document, RUL-8.10-1 to RUL-8.10-5 in the package's history with their holds, and `changelog.d/wp8.10.md`
  lists the interface's additions.
