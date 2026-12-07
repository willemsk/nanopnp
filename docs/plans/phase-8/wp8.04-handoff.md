# WP8.04 hand-off

**Step.** Implement, item 6: its compaction checkpoint passed (this hand-back ends the helper); the round waits on
the author's marks. Item 6 stays unticked until each pick has its verdict and each question its answer.

**Done.**

- `e704b54` docs: tick WP8.04 item 5, the digest published

**Measured.**

- Plan: 1 session, 2 sub-agents, 1.0 agent hours, 4 touches; claude-fable-5-2 0.13 M out, 22 M cached,
  claude-opus-5-5 0.05 M out, 8 M cached.
- Implement, items 1 to 4: 1 session, 1 sub-agent, 0.7 agent hours, 0 touches; claude-opus-5-5 0.11 M out, 27 M
  cached.
- Implement, item 5 to its block: 1 session, 8 sub-agents, 1.9 agent hours, 1 touch; claude-haiku-5-5 0.05 M
  out, 10 M cached, claude-opus-5-5 0.27 M out, 46 M cached, claude-sonnet-5-5 0.03 M out, 3 M cached.
- Reading, the first implement window: 10,962 words of project text before the first edit (instructions 3,636;
  records 5,370; CLAUDE.md 1,956); code 0; commands 2,851.
- The digest: 20 picks over 104 shots.

**Decided.**

- `<s>` = `/tmp/claude-0/s/363926503685/scratchpad`. The digest is `<s>/gallery/workbench/` (`digest.json` lists
  each pick's shots), its picks `<s>/digest/workbench/picks.json`; the render `<s>/gui-render/workbench-r6/`.
- Published by the main session on the author's word: private artifact "WP8.04 the frame: design round",
  `https://claude.ai/artifact/9eugc1hX8sHE4P8oCtnRhq` (slug `46141880-9a52-4ae5-9f86-6b5b857ba6b8`), the URL in
  `<s>/gallery/workbench/url`. It holds the 20 shots, the page to try under `try/`, and declares the capabilities
  db and user. Verdicts save to the `verdicts` collection keyed by pick id, `round` 1.
- The picks, in the page's order: `workbench-layout-{a,b,c}-light`, `workbench-layout-{a,b,c}-2560-light`,
  `workbench-start-first-light`, `-not-moved-light`, `-settings-light`, `-settings-keys-light`,
  `-palette-query-dark`, `-changes-light`, `-problems-light`, `-queue-light`, `-rail-folded-light`,
  `-open-project-light`, `-new-from-case-light`, `-export-light`, `-quit-light`, `-help-glossary-light`.
- A helper has no `ArtifactData` tool: the main session reads the `verdicts` rows and passes them.

**Open.** None.

**Next.** With the `verdicts` rows of round 1 in the prompt, verbatim: run `/np-gui collect` by
`.claude/skills/np-gui/collect.md` from its step 2, the rows given, writing
`docs/design/reviews/2026-12-07-wp8.04-frame.md` (the table per pick, *Stands for* from
`docs/design/frame/round-1/digest.json`); then, by `grill.md`'s *Grill* and `.claude/workflow/author.md`, hand
back `ASK` with at most three questions on REV-273's points 2 to 6, REV-235, REV-237 and REV-236's glossary
(`docs/project/review/`), informed by the verdicts; D2 allows two calls of questions in all.

Where the round's records live, the scratchpad being lost on a resume (the author's word: "Make sure the designs
are somewhere safe such that they are not lost when the session has to be resumed."):

- In the repository, `docs/design/frame/round-1/` (excluded from the site in `mkdocs.yml`, as `design/trial/`):
  the gui-reviewer's `review-4ceba7e.md` (of r4), r6's `critique.md` and `decisions.md`, `picks.json`,
  `digest.json` and the 20 picked shots in `shots/`. Read these, not `<s>`.
- In the artifact (URL and slug above), under `record/`: the whole render `workbench-r6` (104 PNGs, `index.json`,
  `manifest.json`, `change.diff`, `critique.md`, `decisions.md`); `record/render-r4/` (the r4 review, critique,
  decisions); `record/digest/workbench/` (`picks.json`, the describer's batches); and the gallery's
  `digest.json`. The verdicts are its `verdicts` collection, which the main session reads.
- The render can be redone from the committed script at this head: `uv run python
  .claude/scripts/gui/render_workbench.py <out>` (its docstring gives `--only` and `--try`).
