# WP8.03 hand-off

**Step.** Plan, second helper: the plan is finished and committed, its self-check run, and its pull request,
`docs: plan WP8.03: The ground`, open. The plan step is done; the author's merge of that pull request approves
it.

**Done.**

- `4beb0d5` docs: WP8.03 plan draft (the first helper)
- `94d7766` docs: WP8.03 implementation plan

**Measured.**

- The plan's words: 3,557 whole (cap 3,850); 1,648 outside *Grounding* and *Implementation details* (cap
  1,650); *Implementation details* 1,060 (cap 1,100); the In brief 272 (cap 275).
- The stream's page: 500 words (target 500), its In brief 234 (250).
- `npm ci` of TypeScript 7.0.2 and Vite 8.4.1 alone, the example's tools: 19 packages, 67 MB, 7 s cold, 1 s
  from npm's cache. The example's `tsc --noEmit` and `vite build`: 0.4 s. Its `uv build --wheel`: 0.4 s.
- `uv run just docs` on the plan's tree: 20 s, passes.
- Highest identifier after the plan: VER-101.

**Decided.**

- The author's answers, recorded as RUL-8.03-1 (the example in TypeScript, against the recommendation) and
  RUL-8.03-2 (the panel named by the workbench, the duty in the guide, as recommended). The author gave no
  word on the interface's version: it is 0 (RUL-7.07-3), where the Phase 8 plan's entry still reads
  "version 1" and `window.__trial`; the phase plan was not edited, and a later amendment may bring it in line.
- Details the plan chose under the rulings: the example carries its own `.gitignore` and `[tool.hatch.build]
  artifacts`, so that the folder can be copied whole; its view has a button *Read again* and states `keys`, so
  that VER-101 (b) reads a real description; the host adds only the description, since Lumino's dock already
  names a panel by its tab.
- The plan's Verification row for VER-101 points at the clause's letters instead of restating them: read
  them with `uv run .claude/scripts/clause.py VER-101`.
- The lanes' estimate was redone with the example 30 minutes longer: serial, 540 minutes.

**Open.** None.

**Next.** Nothing before the author merges the plan's pull request. After the merge, the build's first
helper reads `.claude/workflow/helper.md`, `.claude/skills/np-implement/SKILL.md` and its `wp.md`, then
`docs/plans/phase-8/wp8.03-the-ground.md` from `origin/main`, and restarts the session's branch from
`origin/main` as the core's *The package's PR and branch* says
(`git fetch origin main && git checkout -B <branch> origin/main`), its first land taking `--lease <the sha last
pushed>`. It starts at item 1, the build: `web/package.json` and its lock with Node at `/opt/node22/bin`
(`export PATH=/opt/node22/bin:$PATH`), `justfile`'s `web`, `gate.sh`, `ci.yml` and `release.yml`, as the plan's
*Implementation details* write them.
