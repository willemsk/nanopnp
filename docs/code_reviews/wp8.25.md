# Code review wp8.25: Python beside the workbench, the plan's review

2026-12-18 · PR #908, head `4e5ad43` · scope: the plan
[`docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`](../plans/phase-8/wp8.25-python-beside-the-workbench.md)
and its amendments (VER-115, Appendix A, WB-121 to WB-123, the ruling record), against `SPECIFICATION.md`,
RUL-8.25-1 to RUL-8.25-3, the inherited plans of WP8.22 to WP8.24, and `np-plan/wp.md` · reviewer: the main
session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a
fresh `np-planner`, Opus 5.5 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `4e5ad43` (`api/project/results.py:ProjectResults`'s
`read`, `_move_comparisons`, `_reserve_shown`, `_forget`, `fields` and `defaults`; `post/fields.py:FIELDS_FILENAME`;
`io/runs.py:RUN_RECORD_FILENAME`; `api/project/folder.py:ProjectFolder.write`; `gui/workbench/app.py`'s `_call`,
`read` and `_write`; `history.py`'s `Recording`, `tracked` and `snapshot`; `frame.py:UNRECORDED`;
`tests/tier1/api/test_project_exports.py:grouped`); `python -m marimo edit --help` on 0.26.0, and a server started
with `--token-password-file -` and its token on standard input, which answered `/health` in 1.9 s, redirected the
token's address to the notebook and another token's to the login, and whose `/proc/<pid>/cmdline` held no token;
the plan's words counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 6 are the review's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Grounding D4; item 2 | A served read writes more than the results file: `_forget` writes the project file and the comparison files read in are removed, and `ProjectResults.fields` writes `fields.npz` into the run's folder, which moves the folder's time; `reading` took the results file alone, so the next poll published topics no change caused | Fixed: the grounding lists each write a read makes; the follower stamps a run by its `run.json`, so a fields file written beside it moves nothing; `reading` takes silently the results file's stamp, the project file's where it reads back equal to the server's `ProjectFolder.file`, and a comparison file's removal where the server's project no longer indexes it. VER-115 (d) adds a read that reads a comparison file in and writes a run's fields file, on a copy of the solved fixture project |
| 2 | Important | Item 2 | `settle` took every stamp silently after a served write, so a change another process made during the write was absorbed: a model indexed by the console was neither reloaded nor shown, and the server's next write dropped it | Fixed: `settle(root, topics)` takes silently the project file's stamp only where it reads back equal to the server's project in memory, and another path's only where the write's topics hold every topic of its kind, which every page reads again; any other stays for the next catch-up. VER-115 (d) and its row add a change made by another process between `_write`'s catch-up and settle |
| 3 | Important | Item 5 | The worker sent `("done",)` with `sys.stdout` block-buffered over the pipe and the reader not drained, so printed output could arrive late or after the next source | Fixed: the worker reconfigures both streams with `line_buffering=True`, flushes them after each source and writes a marker line to descriptor 1; the reader sends `("done",)` once the marker comes through, so all a source wrote precedes it; sends from both threads take one lock. VER-115 (f) asks that output, printed and raised, arrive before the source is done |
| 4 | Important | Verification, VER-115 (f) | Blocking IPython's import in the test process cannot reach the spawned worker, and CI installs every extra, so the plain prompt would never run | Fixed: `console_worker.main` takes `prompt`, `"auto"` or `"python"`, which never imports IPython, and `Console(..., prompt=)` passes it; the row asks for `prompt="python"`; VER-115 (f) reads "on the plain prompt, as run where IPython does not import" |
| 5 | Important | Verification, VER-115 (a) | The solved fixture project with its defaults written holds no section or point group, so the script and `data` were never run on them | Fixed: the row takes a copy of `test_project_exports.py`'s `grouped`, which holds a group of each kind; VER-115's preamble to (a) and (b) names a project holding a map, a line, a section, a point and a global group |
| 6 | Important (security) | Grounding D3; item 4 | Marimo's token stood on its command line, readable by any local user from the process list, and it gives a kernel that runs code as the workbench's user | Fixed: grounded on 0.26.0, the token is written to the server's standard input under `--token-password-file -` and never stands on its command line; D3 says so; VER-115 (k) checks that no command line holds it |

The fixes are one commit; this report is part of it. Open: none.

## Checked and found true

- **The rulings.** No fix changes RUL-8.25-1 to RUL-8.25-3: the short script, the plots of Analysis and IPython's
  prompt where it is installed stand. The `prompt` argument is how the tests reach the plain prompt that RUL-8.25-3
  keeps; it adds no setting.
- **What stays unordered.** Another process's write to the results file during a served read is taken with the
  read's, and two programs writing one file at once are not ordered, as the In brief says; no lock between
  processes is built (RUL-P8.4-13).
- **The caps.** After the fixes the plan holds 3,715 words against 3,850; 1,025 in `### Grounding`; 1,042 in
  `### Implementation details` against 1,100; 1,648 outside both against 1,650, trimmed from 1,658 at the head
  reviewed; the In brief 272 against 275.
