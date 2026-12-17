# Code review wp8.30-3: the GUI tests made fast and steady, the package's review

2026-12-17 · PR #899, base `4713783`, head `debdccc` (reviewed at `0db3283`, whose two later commits are a hand-off
note and `chore: log the measures`) · scope: `git diff 4713783...debdccc`, against the plan
[`docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md`](../plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md),
criterion 21 of the Phase 8 plan, RUL-P8.5-1 to RUL-P8.5-4, RUL-8.30-1 to RUL-8.30-9, CON-13, VER-62, VER-78,
VER-79 (d), VER-101 to VER-108, §7.1, §7.6 and §8.4.4 · reviewer: `np-reviewer`, Opus 5.5 at medium, with the
`/code-review` hunt's two leads · status: completed. The plan's reviews are [`wp8.30.md`](wp8.30.md) and
[`wp8.30-2.md`](wp8.30-2.md).

Checks run: `src/nanopnp/gui/web/background.py:process_alive` probed on this host with the `/proc` read hidden, for
a live child, its zombie, and a live child under a `ps` that writes an error and exits 1; a comparison of every
`test_gui_*` test's `assert` and `expect(...).to_…` calls between base and head (412 tests at the base, 413 at the
head); a comparison of the test functions defined under `tests/` (five added, none removed); the added lines of
`tests/` for `skip`, `xfail`, `approx` and tolerances; every `until(` call with a timeout under `tests/gui/` and
`tests/tier1/gui/`, against the unit its `until` takes; `ci.yml`, `pyproject.toml` and the clauses of §7.1, §7's
index, §7.6 and §8.4.4 against one another. Tests run: `tests/tier1/gui/test_gui_detach.py` and
`test_gui_server.py` (15 passed), `tests/gui/suites/test_gui_study.py` under `NANOPNP_REQUIRE_BROWSER=1` (18
passed), `tests/tier1/architecture/` with `test_number_stability_file.py` (54 passed), and `-m records` (6
passed). No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/background.py:296`; physics and numerics axis (a gate's plausible wrong answer); CON-13, D7 | The hunt's lead. Without `/proc`, `process_alive` read empty stdout as ended whatever `ps` said on stderr, so a `ps` that fails (procps without `/proc`, a restricted or busybox `ps`) made a live server read as ended; `find` then forgets its record and a second server starts beside it. The base returned true there. Confirmed by the probe: a live child under a failing `ps` read as ended | Fixed in `3fff443`: an empty reply with nothing on stderr still reads as ended, and a leading `Z`; an error alone reads as running, as the branch's `OSError` and timeout do. The probe then read the live child as running, its zombie as ended. The zombie's knowledge note and item 10's detail say so. `test_a_child_ended_and_not_reaped_reads_as_ended` no longer passes for the wrong reason where `ps` fails |
| 2 | Important | `tests/gui/suites/test_gui_study.py:213, 773`; standards axis (*Determinism and speed*; RUL-P8.5-4) | The hunt's lead. The file's own `until` took milliseconds; `gui_server.until`, which replaced it, takes seconds, and both calls still passed `RUN_WAIT_MS` (180,000), so a stalled run waits for pytest-timeout's 600 s instead of failing at 180 s naming "a run ended" or "the run's record". Confirmed; the other `_MS` arguments to `until` go to `gui_continuum.until` and `gui_molecular.until`, which divide by 1,000 | Fixed in `3fff443`: `RUN_WAIT_MS / 1000`; the file's 18 tests pass |
| 3 | Minor | `.github/workflows/ci.yml:55`; standards axis (prose in code) | The `env` comment said worksteal runs on the pull request's Tier 1 shard; since item 17 it runs on the browser legs and Tier 1 keeps loadfile (D11). Confirmed | Fixed in `3fff443` |
| 4 | Minor | `tests/tier1/architecture/test_written_architecture.py:20`; standards axis (`.claude/rules/tests.md`) | VER-79 (d)'s tests defined their own `TESTS` from `nanopnp.validation.findings.REPOSITORY`, beside `tests.TESTS`, which the rule names as the way a test reaches the folder (RUL-8.30-5). Confirmed | Fixed in `91e33cd`: `from tests import TESTS`; the file's seven tests pass |

**The steady runs restart.** Fixes 1 to 4 change files that `.github/scripts/prose-only.sh` does not pass, so by
D10 and item 23 the five steady runs of criterion 21 start again at the head that carries them, and item 23's
Outcome takes their medians.

## Checked and found true

- **The PR body's two unticked boxes.** The five added tests are in the test scope: the zombie's test guards
  process liveness on every platform (CON-13), the fixed-wait guard is the guard the author ruled (RUL-P8.5-4), and
  the three VER-79 (d) tests are VER-79's architecture guard (RUL-8.30-5). Each name states what it catches. No
  test was removed, skipped or marked `xfail`: the only `skip` added is the session `browser`'s, which keeps the
  removed `_launch`'s skip or fail under `NANOPNP_REQUIRE_BROWSER`. No tolerance moved: the three `approx(…, abs=2)`
  of the frame's layout test stand as at the base.
- **The assertions kept.** Of 412 browser and GUI tests, 13 differ in their assertion text: renames (`_pane` to
  `pane`, `state` to `held`, `writes` to `sets`, `shown` to `alone` on Study's own server), two deadline loops
  turned into `until`, `test_stop_ends_…`'s `left` check turned into an `until` on the same condition, an added
  `expect(box).to_have_value('12.5')` in `test_ver103_m_…`, an added check in `test_a_record_whose_process_id_…`,
  and `test_ver102_a_…`'s and `test_ver103_b_…`'s origin filters, which now admit a blob of the page's own origin
  alone and in `test_ver103_b_…` add the origin's slash (`9e13f44`).
- **The hook.** `server.pending()` counts `listing`, `read`, `arrays` and `send` from their entry, and `upload` from
  before its promise to its `.finally`; `write` and the store's writes reach `send` synchronously. `saveArmed` covers
  the save's timer; the reload on another project's opening leaves it set, but the page is replaced. Reads that a
  write's events start after its response are not counted, as RUL-8.30-1 specifies.
- **The suite's place.** `addopts` selects `gui`; the push gate's `-m "(tier1 or tier2) and not ci"` runs none of
  it; Tier 1's `conftest.py` refuses a test taking `browser`, which `page` and `context` pull in; the nightly Tier 1
  job's `-m "tier1 and not slow"` and the `tier12` legs install no browser, so nothing ran a browser test there
  before either. §7.1's NOTE, §7's index, §7.6 and §8.4.4 read as `ci.yml` runs.
- **VER-62's reader.** `_asserted_walks` reads `tests/tier2/` by `rglob`, and `test_ver62_…` passes.
