# WP8.25 hand-off

**Step:** implement; item 1 built and ticked, item 2 built and committed, unticked: its done-criterion waits on the
browser suite, handed back as a `RUN`.

**Done:**

- `578dfbc` feat: a plot group's script and Marimo notebook (WP8.25 item 1); `90e9c57` docs: tick WP8.25 item 1.
- `0344a68` feat: the workbench follows a project's files (WP8.25 item 2).

**Measured:**

- `tests/tier1/api/test_project_scripts.py` and the export test of `test_project.py`: 16 passed in 61 s; the two
  files with `test_project_exports.py`: 36 passed in 73 s (4 workers).
- `tests/tier1/gui/test_gui_follow.py`: 30 passed in 21 s; all of `tests/tier1/gui/`: 321 passed in 65 s (4 workers).
- The fast static checks (VER-88, VER-61, VER-45) and `test_written_architecture.py`: 45 passed.

**Decided:**

- `ProjectResults.script` and `.notebook` live in `api/project/scripts.py`; the notebook names its run's study by
  `ProjectRuns.of` and the sweeps' members. `exports.drawn_runs` is new beside `data`, `figure` and `group_of`.
- `Follow.settle` and `Follow.reading` take `opened`, not `root`; `Project.reads_back()` is new and compares the
  project file on disk with the server's copy. `history.forget` is the module-level forgetting the history and the
  catch-up share. `app.py`'s `_read` and `_write_followed` hold the follower's calls.
- The frame's item writes (new, clone, rename, delete, new study, import) now name `follow.TOPICS_OF` of the kinds
  they write; the plan's *Implementation details* hold this as an Outcome.
- A catch-up for a project first seen, or open again after another, takes its files silently.

**Open:** nothing is with the author.

**Next:** read the `RUN`'s log, `/home/user/nanopnp/.git/wp8.25-gui-item2.log`. If its `exit` line is `exit 0`,
tick item 2 in `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md` in its own commit (`docs: tick WP8.25
item 2`), then do item 3, the compaction checkpoint (`.claude/skills/np-implement/finish.md`), and go on with item 4.
If it fails, fix the failure (a spurious `changed` event or a stale page after another process's change points at
`src/nanopnp/gui/workbench/follow.py` or `app.py`'s `_write_followed`), commit, and run the failing browser files
again under `NANOPNP_REQUIRE_BROWSER=1`.
