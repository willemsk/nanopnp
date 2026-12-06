# WP8.04 hand-off

**Step.** Implement, item 5: `workbench-r6` checked and its picks written; the describers (publish step 2) handed
back as a `WORKER`. Item 5 stays unticked until its digest is published.

**Done.**

- `e070aeb` feat: the boards as the gui-reviewer's findings ask, at 1440 and 2560 (WP8.04 item 5)
- `fb72712` feat: the boards as the impeccable critique asks (WP8.04 item 5)

**Measured.**

- `workbench-r6`: 104 shots, exit 0; `index.json` lists no console error, page error, contrast, non-text or target
  finding.
- `digest.py similar`: 52 light shots in 38 groups.
- The trial build: 20 picks cover 104 shots.

**Decided.**

- `<s>` = `/tmp/claude-0/s/363926503685/scratchpad`, `<r6>` = `<s>/gui-render/workbench-r6/`. `settings-keys-light`,
  `layout-a-light` and `open-project-light` show nothing to fix; `<r6>` holds `critique.md`, `decisions.md` and
  `change.diff` (`git diff origin/main...HEAD` at `a0ea70f`).
- `<s>/digest/workbench/picks.json` is written, every pick looked at: 20 picks, the limit, verdicts `prefer`,
  `borrow`, `reject`; the six layouts (A, B, C at 1440 with `live` to `try/index.html?layout=<a|b|c>`, and at 2560);
  `palette-query-dark` is the one dark pick. Each card's `look` names the findings it shows and the REV-8.04-1
  points the author can answer from it (2 to 5, 7 to 11).
- A defect the describers report goes into the matching card's `look` once confirmed by eye; no pick is added.
- `<s>/gallery/workbench/` holds the trial build (`index.html`, `digest.json`, `shots/`) and `try/`, a copy of
  `<s>/try/workbench/`, which the layout cards' `live` paths reach. Its files are `.html`, `.js`, `.css`, `.json`,
  `.txt` and `.png`; no `%` in a path.
- The describers: one Haiku worker over four batch lists, `<s>/digest/workbench/describe/batch-0{0..3}.txt`, 13
  shots each, writing `batch-0<k>.jsonl` beside each; the `WORKER` block names one agent, so one describes all four.
- Publish steps 6 and 7 need the Artifact tool, which a helper lacks: the main session publishes, or the helper
  hands back `BLOCKED` naming `<s>/gallery/workbench/`.

**Open.** None.

**Next.** With the describer's reply: read `<s>/digest/workbench/describe/batch-0*.jsonl`, check by eye each
`visible_defects` entry on a picked screen and add a confirmed one to its card's `look` in
`<s>/digest/workbench/picks.json`; then rebuild, `uv run python .claude/scripts/gui/digest.py build
<s>/digest/workbench/picks.json <r6>/index.json <s>/gallery/workbench/`, and hand back `BLOCKED` for publish steps 6
and 7 on `<s>/gallery/workbench/` (`np-gui/publish.md`), first time, no `url` yet; the URL goes to
`<s>/gallery/workbench/url`. Tick item 5 once the main session reports the URL.
