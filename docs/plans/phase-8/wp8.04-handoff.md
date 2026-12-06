# WP8.04 hand-off

**Step.** Implement, item 5: the describers' reports checked by eye and the digest rebuilt; publish steps 6 and 7
handed back as `BLOCKED` to the main session. Item 5 stays unticked until its digest is published.

**Done.**

- `e070aeb` feat: the boards as the gui-reviewer's findings ask, at 1440 and 2560 (WP8.04 item 5)
- `fb72712` feat: the boards as the impeccable critique asks (WP8.04 item 5)

**Measured.**

- `workbench-r6`: 104 shots, exit 0; `index.json` lists no console error, page error, contrast, non-text or target
  finding.
- `digest.py similar`: 52 light shots in 38 groups.
- The describers: 52 shots described in 4 batches of 13; 25 of them report a `visible_defects` entry.
- The rebuild: 20 picks cover 104 shots.

**Decided.**

- `<s>` = `/tmp/claude-0/s/363926503685/scratchpad`, `<r6>` = `<s>/gui-render/workbench-r6/`. `<r6>` holds
  `critique.md`, `decisions.md` and `change.diff` (`git diff origin/main...HEAD` at `a0ea70f`).
- `<s>/digest/workbench/picks.json`: 20 picks, verdicts `prefer`, `borrow`, `reject`; the six layouts (A, B, C at
  1440 with `live` to `try/index.html?layout=<a|b|c>`, and at 2560); `palette-query-dark` the one dark pick.
- The describers' defects, checked by eye on each picked screen:
  - Confirmed: a folder or case-file field shows the path's tail with its start cut mid-glyph, where Open's recent
    rows write `…/`. Already in the `look` of `open-project` and `export`; added to `new-from-case`'s.
  - Not a defect, noted: "refused" in the breadcrumb and tree is the render project's folder name; added to
    `problems`'s `look`.
  - Not defects: a list or table cut at a dialog's or the panel's bottom edge is a scroll region (settings,
    settings-keys, help-glossary, changes, changes-table, palette); a dialog covering the start page behind it is
    the modal.
- `<s>/gallery/workbench/` holds the rebuilt digest (`index.html`, `digest.json`, `shots/`) and `try/`, which the
  layout cards' `live` paths reach. Its files are `.html`, `.js`, `.css`, `.json`, `.txt` and `.png`; no `%` in a
  path.
- Publish steps 6 and 7 need the Artifact tool, which a helper lacks: the main session publishes, first time, no
  `url` yet, and writes the URL to `<s>/gallery/workbench/url`.

**Open.** None.

**Next.** With the main session's reply, the URL: check `<s>/gallery/workbench/url` holds it (write it there if
not), tick item 5 in `docs/plans/phase-8/wp8.04-the-frame.md`, and go on to item 6 (`np-implement`'s checkpoint, then the
round: verdicts and questions), reading the verdicts from the published page's `verdicts` collection.
