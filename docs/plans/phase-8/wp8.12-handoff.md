# WP8.12 hand-off, the plan amended in flight

- **Step:** Implement. Items 1 to 12 are done and ticked. The plan was amended in flight before the records: items
  13 to 16 are new, item 17 is a compaction checkpoint, and the records and verdicts are now items 18 and 19. Item 13
  is next. Opus 5.5 at high.
- **Done:**
  - `06905d1` docs: amend the WP8.12 plan, four pieces pulled in before the records (RUL-8.12-7 to RUL-8.12-11):
    the plan's D15 to D18, their grounding at `e3cce92`, implementation details, work items 13 to 19 and
    verification rows; the record's rulings and holds; REV-8.12-3; the phase plan's entry with its record; the
    position page.
  - this note's commit.
- **Measured:** None.
- **Decided:**
  - The author's answers, 16 December 2026: REV-8.12-2, "Editable number cell", so that WB-59 holds as written
    (item 13); REV-8.12-1, "Fix it in this PR" (item 14); K4's "Comparison redraw" (item 15) and "Feedback on a
    picked point" (item 16), each as the walk recommends; "Every Analysis step has the same name" not chosen and
    filed as REV-8.12-3. The rulings are RUL-8.12-7 to RUL-8.12-11.
  - The table's contract is in `scenes.d.ts` and `scenes.py`, not `workbench-api.d.ts`, so item 13 leaves both
    copies of the latter alone. Item 15 changes them both, because a plugin can close no view: it adds the hidden
    host command `app:reopen-views`.
  - Item 14 rewrites the copy's case in `case.yaml` and in the manifest's embedded case together, because
    `read_run` refuses a `case.yaml` that differs from the manifest's case text. The manifest's hash covers neither,
    so it is unchanged. The reader maps an input only where the file stands in the moved folder, so that a loose run
    whose folder moved without its inputs still reads them where they are.
  - Each item amends its own clauses (REV-8.11-3): ADR-004's interface paragraph in items 13, 15 and 16; §5.3.3 and
    §5.3.5 in item 14; and VER-112 (e), (h), (j), (k), (l) and VER-103 (m) as the work items list.
  - The plan now runs to about 6,600 words against a cap of 3,850 outside its Outcomes. The amendment added about
    1,800 of them, mostly grounding.
- **Open:** None.
- **Next:** A fresh helper starts item 13 of `docs/plans/phase-8/wp8.12-the-tree-of-results.md`, the table's
  number cell. Its first action is to read the plan's D15, its grounding under **D15 to D18** and the item 13
  paragraph (`grep -n "Item 13, the table" docs/plans/phase-8/wp8.12-the-tree-of-results.md`), then
  `web/plugins/views/table/view.ts` and `src/nanopnp/gui/workbench/scenes.py:table`.
