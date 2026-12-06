# WP8.03 hand-off

**Step.** Implement, finished: items 1 to 9 done and ticked, both Status lines and the stream's page updated, the
package's PR opened, [#767](https://github.com/willemsk/nanopnp/pull/767). The review is next.

**Done.**

- Items 1 to 7: landed at `163235a`.
- `87247ce` docs: the plugins guide, and the kept scripts read window.__nanopnp (item 8); `d0ade71` its tick
- `b620ade` docs: the records of WP8.03: its changelog note, the build's knowledge note and what it found
  (item 9); `d113cf6` its tick
- `980c81c` docs: WP8.03 delivered: the plans' status lines and the stream's page

**Measured.**

- The PR's Measured holds every line so far; this helper's usage line (implement, items 8 and 9) is the main
  session's to add.
- `tests/tier1/test_gui_plugins.py` and `test_gui_workbench.py` under `NANOPNP_REQUIRE_BROWSER=1`: 10 passed,
  4.8 s. `uv run just docs`: exit 0, twice.
- The commit hook's Tier 1 failed once in 3 runs on
  `tests/tier1/test_gui_solver_process.py::test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread`
  under `-n auto`, on a Markdown and `.cjs` change; it passed alone in 3.8 s and in the hook's next run. No record
  holds it yet: the review decides whether it is a flake worth an item.

**Decided.**

- The guide's page is `docs/guide/plugins.md`, after *Extensions* in the nav; `extensions.md`'s door row links it.
  It states the interface members by table, the Python side's strings-from-the-query rule, D9's three duties, and
  the loader's refusals as `web/src/platform/loader.ts` and the commands' `register` raise them.
- `window.__trial` is renamed in `kit.cjs`, `frames.cjs` and `.claude/skills/np-gui/render.md`, nothing else:
  the trial's protocols (`route`, `cut`, `runs`) stay in the scripts, waiting for the views of WP8.05.
- The plan's Outcome sits under its Decisions table; the phase plan's WP8.03 bullet is now a row of *Delivered*.
- The PR's Verification leaves the gate's box unticked until the land of these commits.

**Open.** None.

**Next.** The ship: `/np-ship wp 8.03` on PR #767, on Sonnet 5.5 at medium; its review deletes this note.
