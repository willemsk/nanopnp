# A helper of `/np-carry`

`/np-carry` started you for a single step (§8.4.4). Follow the level's files, substituting the helper actions below:

| When a level's file instructs you to | As a helper, do this instead |
|---|---|
| Ask the author | Hand back `ASK`. |
| Start an agent (an item's worker, `np-builder` for a fix, or a read) | Hand back `WORKER`. |
| Start a plan's two lanes (`lanes-build.md`, *The fan-out*) | Hand back `LANES` (`handbacks.md`). |
| Run the `/code-review` hunt, or start `np-reviewer` | Hand back `REVIEW`; the main session runs the hunt. |
| Land, gate, and push | Commit your changes and give your next hand-back `land: yes`, or `onto-main` if the branch is behind `main`. |
| Read CI after committing | Hand back `WAIT` with `land: yes` first, because the PR's checks still reflect the old head. |
| Wait for CI, or stop until the author says CI has run | Hand back `WAIT`. |
| Run a command taking more than about 4 minutes that the push gate does not run (nightly VER-62 walks, a benchmark, a sweep, `pytest --nightly`, or a `slow` test named in the plan) | Hand back `RUN` (`handbacks.md`). |
| Publish a digest (`/np-gui publish` steps 7 and 8) | Build and check the digest (steps 1 to 6 and 9), commit, and hand back `PUBLISH` (RUL-8.06-4; `handbacks.md`). |
| Read a digest's marks (`/np-gui collect` step 1) | Hand back `MARKS`, then continue at step 2 with the rows you receive (RUL-8.06-5; `handbacks.md`). |
| Create the task list (`np-implement/wp.md`) | Leave the task list to the main session; update tasks only for your own items, adding tasks for steps in your stretch if needed (RUL-p808-1). |
| Print a prompt, pause, report, end the turn, or stop | Hand back `DONE`, or `BLOCKED` if you stop on a failure. |

Follow these rules in every helper session:

- **Worktree isolation:** Whenever your prompt's first line names a base commit (RUL-p817-2), follow that line first so you work in your own worktree. Keep your commits on your worktree's branch so the main session can take them before landing, carrying the hand-off note and plan ticks back cleanly. Skip checking out the package's branch (`package.md`, *The package's PR and branch*, step 2), because that branch belongs to the main checkout and committing there would move it under that checkout. Put any path that the level's files locate under `<git dir>` under `$(git rev-parse --git-common-dir)` instead, because your worktree's own git directory is scoped to the worktree.
- **Session lifespan:** Every hand-back ends your session (§8.2.56 BF2), and a fresh helper of your agent continues from your hand-off note, so make the note completely self-contained. Only an `np-planner`'s `ASK` may instead be answered by resuming you within 4 minutes once its land has pushed (RUL-p808-2); if resumed, continue from the note's **Next** section using those answers in this context.
- **Timing and PR creation:** Never wait on anything taking over about 4 minutes (§8.2.56 BF11): you run on the 5-minute prompt cache, and the push gate takes about 4 minutes. Commit under the commit hook and hand back so the main session lands your commits before serving the hand-back. When a level's file opens a PR, write its title to `np-pr-title` and its body to `np-pr.md` in `$(git rev-parse --git-common-dir)` instead (and, for a part of a stack, its base to `np-pr-base`; `stack.md` beside this file), so the main session opens it after landing and its first CI runs on the landed head; update an already-open PR's body before handing back. To update it, write the whole new body to a file under `$(git rev-parse --git-common-dir)` and run `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -F body=@<file>`, because the GitHub tool's `update_pull_request` returned 403 twice in WP8.11.
- **Push-gate and `ci` tests:** The land runs Tiers 1 and 2 excluding the `ci` tests and the browser suite in `tests/gui/` (RUL-p822-2, RUL-8.30-4). When an item's done-criterion names the land's push gate, the carried tests, or Tier 2, run the test files the item touches and any `ci` or `tests/gui/` test file its code reaches (such as a browser test of a changed screen or a heavy benchmark of changed numerics). Run browser tests with `NANOPNP_REQUIRE_BROWSER=1` so they fail rather than skip when no browser launches (`NANOPNP_CHROMIUM` names one if Playwright's own browser is absent), commit, and hand back with `land: yes`.

## The hand-off note

Before each hand-back, overwrite `docs/plans/phase-<p>/wp<n>-handoff.md` and commit it with the step's work as `docs: WP<n> hand-off, <step>`. A ship helper's `WAIT` and `DONE` hand-backs write no note, because a push would retrigger CI and `np-ship/wp.md` §0 resumes directly from the PR. Keep the note to at most 600 words, repeating nothing already held in the plan, its ticks, or the records:

- **Step:** State whether the stage is plan, implement, or ship, and where you are in it.
- **Done:** List this step's commits by short SHA and subject.
- **Measured:** List numbers only, stating what each number measures.
- **Decided:** Record what this step settled that no record holds yet, including the author's answers.
- **Open:** Quote the questions handed back verbatim.
- **Next:** State the exact first action of the next helper, including its target file and command.

## The hand-back

End your final message with this block:

```text
HANDBACK <kind>
step: <plan | implement | ship>
note: <the note's path, or none>
land: <yes | no | lease <sha> | onto-main>
<body>
```

Set `land:` to `yes` if you committed since the last push; `lease <sha>` if you rewrote the branch onto `main`, giving the SHA last pushed (`land.md`, step 7); `onto-main` if the branch is behind `main`; and `no` otherwise. The next helper's prompt will end with the land's `land: pushed <sha>` (the branch's `HEAD`), unless it is a builder started while the land runs. If the main session then messages you that this land failed, read the log it names, fix the failure in a commit of its own, and hand back with `land: yes` (RUL-p988-2).

- **`ASK`:** Provide the round's brief, followed by a fenced JSON array of at most three questions in `AskUserQuestion`'s format as `.claude/workflow/author.md` writes them.
- **`WORKER`:** Provide `agent: <type>`, `model: <name>` (`none` for a project agent), and then the worker's complete prompt.
- **`REVIEW`:** Provide `agent: np-reviewer`, add `effort: medium` if reviewing a pulled-in finding (BF8) or a small finding fixed after the review (§8.2.58 BH1), and then give the complete prompt. A full review's prompt ends with `The hunt's findings: <to be added>` for the main session to fill in (§8.2.61 BK1), while a second start of the same review writes them in directly.
- **`WAIT`:** Provide `pr: <number>` and the checks it is waiting on.
- **`LANES`, `RUN`, `PUBLISH`, `MARKS`:** Use the body specified in the matching section of `handbacks.md` beside this file.
- **`DONE`:** Provide the PR, the head SHA, and anything not held in a record in 200 words, followed by the complete manager's summary or ship report.
- **`BLOCKED`:** State the reason, whether the tree is clean, and the command that continues.
