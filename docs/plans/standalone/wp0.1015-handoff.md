# WP0.1015 hand-off

- **Step:** Implement, part 2 of 3, item 13: the author is asked about the component stage's time. Nothing of item 13
  is built, and part 2 has no pull request yet.
- **Done:** `docs: WP0.1015 hand-off, the component stage's time put to the author`, the commit that holds this note.
- **Measured:** At the head `c660e10`, on the 4-core session host with nothing else running; the plan's Grounding, D3,
  holds the measurements and the estimate for part 3. Beside them:
  - The gate of that land: 396 s, of it 167 s the component tests and 202 s pytest.
  - The 36 tests over 3 s hold 330 s of the 453 s: the six walks 175 s; of the rest most are Mol*'s, Undo's and the
    maps'. The other 144 passed in 55 s.
  - Of the last 70 merges to `main` (four weeks), 23 reached the workbench and 22 of those its shared code, so running
    only the tests of the suite that changed would save almost nothing.
- **Decided:** Nothing beyond the records. Splitting the long files and a fourth worker were ruled out by measurement.
- **Open:** One question, handed back with this note: "Which of the new screen tests should run before a push that
  changes the workbench? …", its options "Only the quick ones (Recommended)", "All of them" and "None of them".
- **Next:** Take the author's answer from the prompt and record it as `RUL-0.1015-4` in
  `specification/history/wp0.1015-browser-tests-to-component-tests.md` and its holds file. Then build it as item 13's
  own commit:
  - *Only the quick ones:* `tags: [{ name: "ci" }]` in `web/vitest.config.mjs`; `{ tags: ["ci"] }` on each test over
    3 s, found by `uv run just web-test --reporter=json --outputFile=<file>`; `--tags-filter='!ci'` in
    `.claude/hooks/gate.sh`, with a line where the stage passes 120 s; the self-tests of the gate; §7.1, §7.6, D3, the
    In brief, `.claude/rules/tests.md`, `tests/README.md` and `CLAUDE.md`'s gate paragraph. Items 14 to 20 then tag
    their own tests over 3 s, which the lanes' prompts must say.
  - *All of them:* D3's limit and the In brief say about five minutes; nothing else changes.
  - *None of them:* the stage leaves `gate.sh`, and §7.6, D3, criterion 4, the In brief and the texts of item 4 follow.

  Then write part 2's pull request, `np-pr-title`, `np-pr.md` and `np-pr-base`, as `.claude/workflow/stack.md` says,
  over part 1's, 1027, tick item 13 and hand back `DONE`.
