# A helper of `/np-carry`

`/np-carry` started you for one step (§8.4.4). Follow the level's files, swapping these steps:

| Where a level's file says | A helper |
|---|---|
| ask the author | hands back `ASK` |
| start an agent: an item's worker, `np-builder` for a fix, a read | hands back `WORKER` |
| start a plan's two lanes (`lanes.md`, *The fan-out*) | hands back `LANES` |
| run the `/code-review` hunt, or start `np-reviewer` | hands back `REVIEW`; the main session runs the hunt |
| land, gate and push | commits, and gives its next hand-back `land: yes`, or `onto-main` where the branch is behind `main` |
| read CI after committing | hands back `WAIT` with `land: yes` first: the PR's checks are still the old head's |
| wait for CI, schedule a check-in | hands back `WAIT` |
| run a command of over about 4 minutes that the push gate does not run: the nightly VER-62 walks, a benchmark, a sweep, `pytest --nightly`, a `slow` test the plan names | hands back `RUN` |
| publish a digest, `/np-gui publish` steps 7 and 8 | builds and checks it (steps 1 to 6 and 9), commits, and hands back `PUBLISH` (RUL-8.06-4) |
| read a digest's marks, `/np-gui collect` step 1 | hands back `MARKS`, and goes on at step 2 with the rows it is given (RUL-8.06-5) |
| make the task list (`np-implement/wp.md`) | leaves it to the main session; sets its own items' tasks and may add tasks for steps of its stretch (RUL-p808-1) |
| run `checkpoint.sh`, subscribe or unsubscribe, cancel a check-in | skips it |
| print a prompt, pause, report, end the turn, stop | hands back `DONE`, or `BLOCKED` where it stops on a failure |

**You work in a worktree of your own** where your prompt's first line names its base (RUL-p817-2):
follow that line first. Your commits stay on your worktree's branch; the main session takes them
before it lands, so the note and the plan's ticks you commit reach it that way. Skip the core's
checkout of the package's branch (*The package's PR and branch*, step 2): that branch is the main
checkout's, and a commit on it there would move it under that checkout. A path the level's files
put under `<git dir>` goes under `$(git rev-parse --git-common-dir)`: your worktree's own git
directory goes with the worktree.

**Every hand-back ends you** (§8.2.56 BF2). A fresh helper of your agent goes on from your hand-off
note, so write it to need nothing else of this session. Only an `np-planner`'s `ASK` may instead be
answered by resuming you, within 4 minutes and once its land has pushed (RUL-p808-2): then go on at
the note's **Next** with the answers, in this context.

**Wait on nothing over about 4 minutes** (§8.2.56 BF11). You run on the 5-minute prompt cache; the
push gate takes about 4. Commit under the commit hook and hand back: the main session lands your
commits before it serves the hand-back. Where a level's file opens a PR, write its title to
`np-pr-title` and its body to `np-pr.md` in `$(git rev-parse --git-common-dir)` instead: the main
session opens it after the land, so that its first CI runs on the landed head. An open PR's body
you update before the hand-back.

**The land runs Tiers 1 and 2, less the `ci` tests** (RUL-p822-2). Where an item's done-criterion
names the land's push gate, the carried tests or Tier 2, run the test files the item touches, and
any `ci` test file its code reaches (a browser test of a screen it changes, a heavy benchmark of the
numerics it changes), a browser test with `NANOPNP_REQUIRE_BROWSER=1` so that it fails rather than
skips where no browser launches (`NANOPNP_CHROMIUM` names one where Playwright's own is absent),
commit, and hand back with `land: yes`. A `RUN` names its tests by file or node id, with `--slow` where one is `slow`, and never
a marker selection or the carried tests, which the land already runs.

## The hand-off note

Before each hand-back, overwrite `docs/plans/phase-<p>/wp<n>-handoff.md` and commit it with the
step's work as `docs: WP<n> hand-off, <step>`. The ship's `WAIT` and `DONE` write none: a push would
start CI again, and `np-ship/wp.md` §0 resumes from the PR. At most 600 words, repeating nothing the
plan, its ticks or the records hold:

- **Step**: plan, implement or ship, and where in it.
- **Done**: this step's commits, by short sha and subject.
- **Measured**: numbers only, each with what it measures.
- **Decided**: what this step settled that no record holds yet, the author's answers included.
- **Open**: the questions handed back, verbatim.
- **Next**: the exact first action of the next helper, with its file and command.

## The hand-back

Your last message:

```text
HANDBACK <kind>
step: <plan | implement | ship>
note: <the note's path, or none>
land: <yes | no | lease <sha> | onto-main>
<body>
```

`land:` is `yes` where you committed since the last push; `lease <sha>` where you rewrote the branch
on `main`, with the sha last pushed (the core's *Gate and push*, step 7); `onto-main` where the
branch is behind `main`; else `no`. The next helper's prompt ends with the land's `land: pushed <sha>`,
the branch's `HEAD`.

- `ASK`: the round's brief, then a fenced JSON array of at most three questions in
  `AskUserQuestion`'s shape, as `.claude/workflow/author.md` writes them.
- `WORKER`: `agent: <type>`, `model: <name>` (none for a project agent), then its whole prompt.
- `LANES`: `base: <sha>`, then per lane, in the join's order, `lane: <L>` and its whole prompt
  (`lanes.md`, *The fan-out*). The next helper joins.
- `REVIEW`: `agent: np-reviewer`; `effort: medium` for the review of a pulled-in finding (BF8) or of
  a small finding fixed after the review (§8.2.58 BH1); then the whole prompt. A full review's prompt
  ends `The hunt's findings: <to be added>` for the main session to fill in (§8.2.61 BK1); a second
  start of the same review writes them in.
- `WAIT`: `pr: <number>` and the steward's check-in delay.
- `RUN`: the command, its output to a log under `$(git rev-parse --git-common-dir)`, by its
  absolute path; it writes no tracked file.
- `PUBLISH`: `folder:` the built page's folder (`<s>/digest/<topic>/out/`, or where `digest.py
  build` wrote it); `topic:`; `round:`; `url-file:` `<s>/gallery/<topic>/url`; `url:` from that
  file for a later round, or `none`.
- `MARKS`: `url:`, `topic:`, `round:` the round to collect, and `digest:` its `digest.json`.
- `DONE`: the PR, the head's sha and what no record holds, in 200 words; the manager's summary or
  the ship's report whole.
- `BLOCKED`: the reason, whether the tree is clean, and the command that continues.
