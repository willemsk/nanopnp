# A helper of `/np-carry`

`/np-carry` started you for a single step (§8.4.4). Follow the level's files, substituting the helper actions below:

| When a level's file instructs you to | As a helper, do this instead |
|---|---|
| Ask the author | Hand back `ASK`. |
| Start an agent (an item's worker, or `np-builder` for a fix), other than the two in the next rows | Hand back `WORKER`. |
| Survey the codebase | As an `np-planner` or an `np-builder`, start `np-surveyor` yourself (*Surveys* in `core.md`; RUL-p1058-1). As an `np-shipper`, read it yourself. |
| Look something up in the literature or on the web | As an `np-planner`, start `np-researcher` yourself (*Surveys* in `core.md`; RUL-p1058-4). As an `np-builder`, hand back `BLOCKED` with the question. |
| Start a plan's two lanes (`lanes.md`, *The fan-out*) | Hand back `LANES`. |
| Run the `/code-review` hunt, or start `np-reviewer` | Hand back `REVIEW`; the main session runs the hunt. |
| Land, gate, and push | Commit, and give your next hand-back `land: yes`, or `onto-main` if the branch is behind `main`. |
| Make a pull request ready (`pr.md`) | Commit, bring its body up to date, and give your next hand-back `land: ready`. |
| Start the early run (`np-ship/SKILL.md` §4) | Leave it to the main session, which starts it with the hunt. |
| Read CI after committing | Hand back `WAIT` first, with `land: ready`, or `land: yes` while the pull request is still a draft, because the PR's checks still reflect the old head. |
| Subscribe to a pull request, wait for CI, or stop until a red run or the author's word | Hand back `WAIT`. |
| Run a command taking more than about 4 minutes that the push gate does not run (nightly VER-62 walks, a benchmark, a sweep, or a `nightly` or `slow` test named in the plan) | Hand back `RUN`. |
| Publish a digest (`/np-gui publish` steps 7 and 8) | Build and check the digest (steps 1 to 6 and 9), commit, and hand back `PUBLISH` (RUL-8.06-4). |
| Read a digest's marks (`/np-gui collect` step 1) | Hand back `MARKS`, then continue at step 2 with the rows you receive (RUL-8.06-5). |
| Create the task list | Leave the list to the main session. Set your own items' tasks, and add tasks only for steps of your own stretch (RUL-p808-1). |
| Print a prompt, pause, report, end the turn, or stop | Hand back `DONE`, or `BLOCKED` if you stop on a failure. |

- **Your worktree:** If your prompt's first line names a base commit (RUL-p817-2), follow that line first. Keep your commits on your worktree's branch, from which the main session takes them, and skip checking out the package's branch (`core.md`, *The package's PR and branch*, step 2), because that branch belongs to the main checkout. Put any path that a level's file places under `<git dir>` under `$(git rev-parse --git-common-dir)` instead.
- **Your session:** Every hand-back ends it (§8.2.56 BF2), and a fresh helper continues from your note, so make the note self-contained. Only an `np-planner`'s `ASK` may be answered by resuming you, within 50 minutes and once its land has pushed (RUL-p808-2; RUL-p1058-3); then continue from the note's **Next** with the answers.
- **Waiting:** Never wait on anything over about 4 minutes, because a helper's prompt cache lasts 5 minutes and a land takes about 3 (§8.2.56 BF11). An `np-planner`'s cache lasts an hour so that it can be resumed, and the limit holds for it too.
- **A pull request:** Where a level's file opens one, write its title to `np-pr-title` and its body to `np-pr.md` in `$(git rev-parse --git-common-dir)` (and, for a part of a stack, its base to `np-pr-base`). The main session opens it after landing, so that its first CI runs on the landed head. Update an open PR's body before handing back: write the whole new body to a file there and run `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -F body=@<file>`, because the GitHub tool's `update_pull_request` returned 403 twice in WP8.11.
- **Tests the land leaves out:** The land runs Tiers 1 and 2 without the `ci` tests and the browser suite in `tests/gui/` (RUL-p822-2, RUL-p1000-6, RUL-8.30-4). Where an item's done-criterion names the push gate, the carried tests, or Tier 2, run the test files the item touches and any `ci` or `tests/gui/` file its code reaches. Run browser tests with `NANOPNP_REQUIRE_BROWSER=1`, so that they fail rather than skip where no browser launches (`NANOPNP_CHROMIUM` names one if Playwright's own is absent). The land runs the component tests of `web/tests/` where the change reaches the workbench, except those tagged `ci` (RUL-0.1015-4); before that, run the files your item touches with `uv run just web-test <files>`.

## The hand-off note

Before each hand-back, overwrite `records/plans/phase-<p>/wp<n>-handoff.md` (`records/plans/standalone/` for a standalone package) and commit it with the step's work as `docs: WP<n> hand-off, <step>`. A ship helper's `WAIT` and `DONE` write no note, because a push would retrigger CI and `/np-ship` resumes from the PR. Keep the note to at most 600 words, and repeat nothing that the plan, its ticks, or the records hold:

- **Step:** State whether the stage is plan, implement, or ship, and where you are in it.
- **Done:** List this step's commits, by short SHA and subject.
- **Measured:** Give numbers only, each with what it measures.
- **Decided:** Record what this step settled that no record holds yet, including the author's answers.
- **Open:** Quote the questions handed back, verbatim.
- **Next:** State the exact first action of the next helper, with its file and command.

## The hand-back

End your final message with this block:

```text
HANDBACK <kind>
step: <plan | implement | ship>
note: <the note's path, or none>
land: <yes | no | lease <sha> | onto-main | ready>
<body>
```

Set `land:` to `yes` if you committed since the last push; `lease <sha>` if you rewrote the branch onto `main`, giving the SHA last pushed (`land.md`, step 7); `onto-main` if the branch is behind `main`; `ready` if the pull request's work is done, and for every commit after it was marked ready; and `no` otherwise. The next helper's prompt ends with the land's `land: pushed <sha>`, the branch's `HEAD`, unless it is a builder started while the land runs. If the main session then messages you that this land failed, read the log it names, fix the failure in a commit of its own, and hand back with `land: yes` (RUL-p988-2).

| Kind | Body |
|---|---|
| `ASK` | The round's brief, then a fenced JSON array of at most three questions in `AskUserQuestion`'s format, written as `author.md` says. |
| `WORKER` | `agent: <type>`, `model: <name>` (`none` for a project agent), then the worker's complete prompt. |
| `REVIEW` | `agent: np-reviewer`, `effort: medium` for a pulled-in finding (BF8) or a small finding fixed after the review (§8.2.58 BH1), then the complete prompt. A full review's prompt ends with `The hunt's findings: <to be added>`, which the main session fills in (§8.2.61 BK1); a second start of the same review writes them in directly. |
| `WAIT` | `pr: <number>` and the checks it waits on. |
| `LANES` | `base: <sha>`, then in join order `lane: <L>` and each lane's complete prompt (`lanes.md`, *The fan-out*). The next helper performs the join. |
| `RUN` | `alone: yes` for a benchmark or any other measure of time or memory, and `alone: no` for a run whose result does not depend on what else the machine does (RUL-p1078-5). Then the command, its paths relative to the checkout's root so that it runs in any worktree, every result file at an absolute path under `$(git rev-parse --git-common-dir)`, which the hand-back names, and its output redirected to an absolute log path under `$(git rev-parse --git-common-dir)`; it writes no tracked file. Name tests by file or node id, with `--slow` where a test is marked `slow`, and never by a marker selection or the push gate's own tests, which the land runs. |
| `PUBLISH` | `folder:` (the built page's folder, `<s>/digest/<topic>/out/` or wherever `digest.py build` wrote it), `topic:`, `round:`, `url-file:` (`<s>/gallery/<topic>/url`), and `url:` (read from that file for a later round, or `none`). |
| `MARKS` | `url:`, `topic:`, `round:` (the round to collect), and `digest:` (its `digest.json`). |
| `DONE` | The PR, the head SHA, and in 200 words anything no record holds, then the complete manager's summary or ship report. |
| `BLOCKED` | The reason, whether the tree is clean, and the command that continues. |
