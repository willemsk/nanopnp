# Code review wp8.20-2: the frame tightened and made robust, the package's review

2026-12-14 · PR #860, head `c67e1e5d` on base `0e6f5ee9` · scope: `git diff 0e6f5ee9...c67e1e5d` against the plan
[`docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md`](../plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md),
VER-110 (a) to (f), VER-102 (q) and (r), VER-107 (g), WB-103, WB-104, WB-110, RUL-P8.4-4 to RUL-P8.4-6, RUL-8.20-1 to
RUL-8.20-3, REV-8.07-2, REV-8.10-2, ADR-004's *Plugins*, FR-31, FR-34, FR-35, QR-13 and QR-16 · reviewer:
`np-reviewer`, Opus 5.5, with the `/code-review` hunt at high on `c67e1e5d` as leads · status: completed.

Checks run: `uv run pytest tests/tier1/test_project.py tests/tier1/test_variables.py tests/tier1/test_gui_frame_side.py
tests/tier1/test_gui_physics_side.py` (40 passed); `uv run just web` (biome clean, `tsc` and the build pass);
eight browser tests of `tests/tier1/test_gui_frame.py` over the dock, the models' dialogs and the stream
(`NANOPNP_REQUIRE_BROWSER=1`, 8 passed); `uv run pytest -m records` (3 passed); `typed_number` on `1e400`,
`1e-99999999`, `1e99999999`, a 5,001-digit integer and `1e300 km` by hand. No benchmark, sweep, `gate.sh run` or
`--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 12 are the hunt's leads, in its order; 13 and 14 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project/models.py:635` | Axis 2 (RUL-8.20-1, RUL-8.20-2; WB-110). `_naming` reads each study's `models.<kind>` and each variant's `variant_of`, never `sweeps/<study>.sweep.yaml`, whose axes over `models.<kind>` name model files (`../continuum/<name>.yaml`, `gui/web/runs.py:write_sweep`). A rename leaves the sweep naming a missing file, and a model a sweep alone names is deleted unrefused, against RUL-8.20-1's reason that no study is left pointing at a missing file. Confirmed | Fixed in `0ba1ebdf` by the builder, as recommended; reviewed in the follow-up below |
| 2 | Important | `web/src/platform/workspace.ts:660` | Axis 2 (VER-102 (q), (r); the file's "never builds it again"). While an area is maximised, `forget` called `prune`, which disposed every view neither in the dock nor in `kept`: the hidden areas' views, which were rebuilt and lost their state on restore. Confirmed | Fixed in `ba2fb10a`: `prune` also keeps the ids of `maximised.tree` |
| 3 | Important | `src/nanopnp/gui/web/builds.py:586` | Axis 2 (WB-110). A failed build's *Retry* after its model was renamed or deleted built the old name: `replace(self)` reads a missing file, refuses, and leaves a stale `_MODELS` entry. Confirmed (a refusal, not a wrong build) | Fixed in `ba2fb10a`: `FrameSide._move` takes `again` from every entry of the moved model, under `LOCK`, so its rows lose *Retry* |
| 4 | Important | `src/nanopnp/gui/workbench/frame.py:793` | Axis 2 (WB-110; plan item 2's in-memory keys). `_move` moved builds, drafts and outline edits but not `gui/web/physics.py:_CHOSEN`, keyed by `(root, name)`: a renamed physics model lost its pending *Undo*, and a new model of a deleted one's name offered the old *Undo*, writing the deleted model's values into it. Confirmed | Fixed in `ba2fb10a`: `physics.move_chosen`, called from `_move` for a physics model |
| 5 | Important | `src/nanopnp/gui/workbench/suites/served.py:190` | Axis 3 (FR-35; VER-110 (c)). `typed_number` returned an exact `Fraction` the callers turned to `float`, so `1e400` raised `OverflowError`, answered 500 instead of a refusal at the field (`FrameSide.set_setting` too), and `1e-99999999` or `1e99999999` built an integer of 100 million digits on a server thread. Confirmed | Fixed in `ba2fb10a`: `typed_number` refuses with `InvalidValueError`, naming the path, a power of ten of four or more digits or a number past a float's range, before the exact number is made, and a converted number past it (`1e300 km` in nm) |
| 6 | Important | `src/nanopnp/gui/workbench/frame.py:352` | Axis 2 (D10). `_once`'s key stamps the project file and the item files only; `problems()` also reads the structure files under `inputs/`, linked files outside the project and the run folders comparisons name. A read with no event between, such as a page reloaded after a structure file was replaced outside the workbench, now answers the old problems, where before every read walked them. Confirmed, for reads that no event precedes | Fixed in `7cb84879` by the builder, as recommended (`_KEPT_S` of 3 s); reviewed in the follow-up below, VER-110 (e)'s wording tightened in its fix commit |
| 7 | Nit | `src/nanopnp/gui/web/queue.py:266` | Axis 2 (VER-110 (f)). A double press of *Retry*, or one before the queue's read landed, queued the work twice. Confirmed | Fixed in `ba2fb10a`: `retry` takes `again` under `LOCK` before it runs, so a second call is refused, and gives it back where queuing it raised |
| 8 | Nit | `src/nanopnp/gui/web/queue.py:185` | Axis 2. `Queue.set` calls `then`, a sweep's `gather` and its `collect`, under `LOCK` | Refuted: `Queue.tick` runs on the server's loop (`opened.pump`), and a sweep's collection ran inside it on the loop before this package; with the loop held no request is dispatched, so the lock adds no wait a page sees. The loop held by a large collection predates WP8.20 |
| 9 | Nit | `src/nanopnp/api/project/models.py:318` | Axis 1. `rename` and `delete` wrote the new model, each study and each variant by `write_text`, so a stop within a write could cut a study short | Fixed in `ba2fb10a`: each through `io/store.py:atomic_write_bytes`. Refuted in part: no comment is lost that was kept before, as every item file is the library's dump (`_checked_write`, `write_item`) |
| 10 | Nit | `web/src/platform/workspace.ts:245` | Axis 2 (VER-110 (a), (b)). `graft` showed an area's first tab where its shown tab was taken out, while `api/project/models.py:_without_views` shows the tab that took its place, so the tab shown after a reload depended on which side saved last. Confirmed | Fixed in `ba2fb10a`: `graft` counts the kept tabs before the shown one, as `_without_views` does |
| 11 | Nit | `src/nanopnp/gui/workbench/suites/served.py:172` | Axis 1 (§8.4.2). `number_typed`'s docstring named `InvalidValueError` for text that is no number or an unknown unit, where `UnknownNameError` is raised and Study's `_typed` relies on it | The failure scenario is refuted: `UnknownNameError` subclasses `InvalidValueError`, so a plugin catching the latter takes it. The docstring now names `UnknownNameError` for those cases, in `ba2fb10a` |
| 12 | Nit | `web/src/frame/store.ts:259` | Axis 2 (D10). `latest` dropped an answer a later read overtook, so a later read that failed left the older answer unshown until the next event. Confirmed | Fixed in `ba2fb10a`: an answer is taken unless a newer one was, so the newest answer received stands |
| 13 | Important | `tests/tier1/test_gui_frame.py:1276`, `:1569`, `:1844`, `:2063` | Axis 1 (§8.2.13 N1; `.claude/rules/tests.md`). Four browser tests check behaviour no VER clause names: the panes' growth at 2560 px (WB-103 states it; VER-102 (q) does not), a pressed tab turning current on its release (under VER-102 (c), which covers splits and moves after a reload), the settings' own search by a keyword ((r) names the palette's), and the + making a physics model ((r) names the + held). Confirmed | Fixed in `5811976f`: the four dropped; the knowledge note's pressed-tab claim is `[verified]` by the plan's D8 grounding, its header no longer naming the test |
| 14 | Nit | `docs/design/reviews/2026-12-14-frame.md:33` | Axis 1. The digest's record says `test_ver102_q_at_2560_the_panes_grow_by_their_shares_of_the_window` holds the growth, which 13 dropped. A dated record | Left to the author. *Recommendation:* if the growth should be held by a test, amend VER-102 (q) with WB-103's 334 and 409 px at 2560 px and restore the test from `c67e1e5d`; else leave the record as of its date |

The fix commits are `ba2fb10a` and `5811976f`; this report is its own commit. Open: 14, for the author (1 and 6 closed by the follow-up below).

## Checked and found true

- **VER-110 (a), (b).** `rename` checks the new name, reads every body before any write, writes the new file first
  and removes the old last, and rewrites each study's `models.<kind>` resolving to the old file, each variant's
  `variant_of.model`, `built_with`'s key or value by kind, `open`, `current` and the saved dock. `delete` refuses
  naming each study, linked variant and continuum model paired over a molecular one, writes nothing when refused,
  and otherwise drops a copied variant's `variant_of`, the model's own `built_with` key, `open`, `current` and its
  views; `check` refuses as the deletion would. The refusal joins names in words (`_and`), with no identifier.
- **VER-110 (c).** `typed_number` reads the number exactly as a `Fraction` and converts it through the exact pint
  registry, so `2 Å` in nm is 1/5 and `100 mM` in M is 1/10; an integer field refuses a fraction; a unit of another
  dimension is refused naming the field's unit; text that is no number raises `UnknownNameError`, which Study reads
  as an expression. The test would fail on a dropped unit, a float's rounding or a fraction on an integer path.
- **VER-110 (d) to (f); REV-8.07-2.** `LOCK` is re-entrant and taken by `Queue`'s changes, `BuiltModel.poll` and
  `refusals`' copy; `Opened` keeps a queue per project under its lock, and `tick` gives each what the others'
  running entries leave of *Solves at once*. `_once` keys on the events' count and the files' stamps, so one write's
  three reads walk the problems once (with finding 6's limit). *Clear finished* hides ended entries from the queue's
  list alone.
- **WB-103, WB-104; RUL-8.20-3.** The footer takes a note marked `verdict`, the passed gate, Meso's verdict and
  measure in `ok`; refusals keep their actions. The drawer and the stack follow the two media queries.
- **The layers and the backends.** `api/project/models.py` imports `io` alone; `gui/workbench/frame.py`'s new edge to
  `gui/web/physics.py` already existed through `suites/physics.py`; no `gmsh` import and no new front-end library
  (CON-09, CON-10).
- **Physics and numerics.** The package changes no form, flux, boundary condition, gate or tolerance; its one
  numerical path is `typed_number`'s exact reading, checked above.

## Follow-up: the small-finding fixes

2026-12-14 · head `7cb84879` on base `3912c364` · scope: `git diff 3912c364..7cb84879` (`0ba1ebdf` for finding 1,
`7cb84879` for finding 6), VER-110 (a), (b), (e), WB-110, RUL-8.20-1, RUL-8.20-2 and the plan's D10 · reviewer:
`np-reviewer`, Opus 5.5, effort medium (§8.2.58 BH1) · status: completed.

Checks run: `uv run pytest tests/tier1/test_project.py tests/tier1/test_gui_frame_side.py` with
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` at 1 (18 passed). No `gate.sh run` or `--nightly`.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 15 | Nit | `specification/07-verification/02-tier-1.md:90` | Axis 1 (VER-110 (e)). The amendment's "with no event or project file changed between" reads as *the project file*, a defined term (`PROJECT_FILENAME`), where the kept answer's key stamps every item file too. Confirmed | Fixed in this report's commit: "with no event sent and no file of the project changed between" |

### Checked and found true

- **Finding 1, both forms.** `_sweep_names` takes every string of `values` under `path: models.<kind>` and every
  assignment's `models.<kind>`, which are the two forms `sweep/document.py:Axis` accepts. Each value resolves from
  the folder of the sweep's `base`, as `SweepDocument.base_path` and `api/sweep.py` read a `models.` value beside
  the study; an absolute base or value resolves as itself. With the workbench's own `write_sweep` (`base`
  `../studies/<study>.yaml`, values `../models/<kind>/<name>.yaml`) this is the study's folder, the one
  `folder.resolved("study", …)` reads the study's own `models` from, so a sweep and its study agree on what a value
  names. `_renamed` keeps each value's folder and swaps its file name.
- **Finding 1, the refusal writes nothing.** `delete` collects every user, the sweep among them, and raises before
  any write; `check=True` returns at the same point. The test's byte snapshot is taken after the sweep exists and
  compares every file of the project after ten refused calls and one checked call. The refusal names "the sweep of
  the study …" once per study, however many axes name the model.
- **Finding 1, one write a file.** `followers` is now a mapping by file: a sweep naming the model in both an axis's
  `values` and an assignment, or in two axes, is rewritten in place in one body and written once, after the new
  model file and before the old one's removal, through `atomic_write_bytes` with the library's `_text`, as
  `write_sweep` writes it. A broken sweep refuses a rename or a deletion through `_read`, as a broken study does.
  Sweep folders' plans and `base.case.yaml` are records of past runs and are rightly not rewritten.
- **Finding 1, the tests.** (a) asserts both forms' rewritten values and an unrenamed assignment kept, and `_names`
  now includes `sweeps/*.yaml`, so the old names' absence covers the sweep. (b) adds the sweep's words to three
  refusals; the continuum refusal holds a study and the sweep, and pore-copy's the sweep and a pairing, so dropping
  the sweep's detection fails each message.
- **Point 4, the narrowed assertion.** `_names(project).replace("molecular/pore-copy", "")` removes only the exact
  text of the kept copied variant, which the sweep's assignment and `open` legitimately name. Any leftover reference
  to the deleted model in the forms the original covered (`molecular/pore.yaml`, `molecular/pore\n` in `open` or
  `current`, a dock view's `molecular/pore`) still contains `molecular/pore` after the replacement, and
  `pore-d21n` is deleted before it, so no other `molecular/pore…` text is masked. The assertion keeps its strength;
  a bare `pore.yaml` in a `variant_of` was never covered by it and is asserted separately.
- **Finding 6, the time bound.** `_once` serves a kept answer only while its key matches and it is under `_KEPT_S`
  (3 s) old by `time.monotonic`, the age measured from before the work, so a slow walk errs towards walking again.
  A structure under `inputs/`, a linked file outside the project or a run folder changed with no event is now read
  again by any read more than 3 s after the kept one; the one walk for a write's three reads (VER-110 (e)) holds.
  The residue is a read within those 3 s, such as a reload straight after another read, which answers the kept
  problems until the next event or read; this is the bound the recommendation accepted, and before WP8.20 the page
  likewise kept its problems until its next read. The test's clock is the module's `_clock`, stepped to half the
  window (kept) and past it (walked again), so it fails on no bound and on a zero bound.
- **Point 3, the VER-110 (e) amendment stays.** The bound is specified behaviour that the test now asserts, so the
  clause must state it (CLAUDE.md; §8.2.13 N1 for the test's scope); dropping it would leave the two new assertions
  outside any clause. The plan's D10 fixes no lifetime, so no plan amendment is needed.
- **The layers.** `api/project/models.py` imports `SWEEPS_FOLDER` from `io/project.py` and keeps its own
  `.sweep.yaml` suffix, since `api/` cannot import `gui/web/runs.py:sweep_file`; no new edge.
