# WP8.25 hand-off

**Step:** plan; the review's six findings, reported on `4e5ad43`, are fixed and committed with the review's report.
The plan waits for the land and the author's merge.

**Done:**

- `3ac39ac` docs: WP8.25 plan draft; `7ce840c` docs: WP8.25 implementation plan.
- `ec7fbb1` docs: WP8.25 implementation plan, review fixes: [the report](../../code_reviews/wp8.25.md);
  [the plan](wp8.25-python-beside-the-workbench.md)'s grounding D3 and D4, D3 to D7, items 2, 4 and 5 and the
  verification rows; VER-115's preamble and (d), (f) and (k); [the position page](current.md).

**Measured:**

- The plan: 3,715 words against 3,850; 1,025 in `### Grounding`; 1,042 in `### Implementation details` against 1,100;
  1,648 outside both against 1,650; the In brief 272 against 275.
- Marimo 0.26.0 with `--token-password-file -`, its token on standard input: `/health` healthy in 1.9 s; the token's
  address redirected to the notebook, none or another to the login; the token absent from `/proc/<pid>/cmdline`.

**Decided:**

- No ruling changed. The fixes are plan decisions: a run followed by its `run.json`; `settle(root, topics)` and
  `reading` take silently only what the server's own call wrote (the project file where it equals the server's
  copy in memory, another path where the write's topics cover its kind, a comparison file the server no longer
  indexes); the worker's `done` sent by its reader after a marker on descriptor 1; `prompt="python"` as the tests'
  way to the plain prompt; the notebook server's token on its standard input.
- The pull request's body lists the report and its six fixes under **Verification**; its *Fresh-context review*
  box is unticked, for the main session.

**Open:** nothing is with the author. No question blocks the build.

**Next:** the main session lands this commit and ticks the *Fresh-context review* box of pull request #908 on the
landed head. After the author's merge, `/np-implement wp 8.25` starts at item 1 of
`docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`.
