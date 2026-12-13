# WP8.20 hand-off

**Step:** plan, done: the plan's fresh-context review (on `434611f`) has been run and its findings fixed
(`np-plan/review.md`, steps 3 to 5; RUL-p855-1). The author's merge of PR #858 comes next.

**Done:**
- `6ac258d` docs: WP8.20 implementation plan, review fixes
  ([the report](../../code_reviews/wp8.20.md); the plan, VER-110, VER-102 (q) and (r), WB-110, ADR-004's
  *Plugins* and the stream's page amended)

**Measured:**
- The plan: 3,850 words; 1,649 outside `### Grounding` and `### Implementation details` (cap 1,650); 1,100 in the
  details (cap 1,100); 233 in the In brief.
- `uv run just docs`, `decisions.py --check` and `pytest -m records` (3 passed) pass at `6ac258d`.

**Decided:**
- RUL-8.20-1's "pairing … names" is read as the pairing over the deleted model (a `built_with` value). A deletion
  clears the model's own pairing, so no continuum model is left over a missing file, as the ruling intends. It is not
  put to the author.
- D8's subclass, given through `DockPanel`'s `renderer` option and reading no prototype descriptor or private member,
  is the route RUL-P8.4-12 ruled ("by its options"), so it is cited, not asked.
- A rename or a deletion closes the model's views rather than re-keying them. The library drops them from
  `workspace.dock`, and the page's `workspace.forget(item)` closes them.
- VER-110 (a) and (b) move from `test_models.py` to `test_project.py`. VER-110 drops FR-31 from its heading.
- The PR body was updated over the REST API. Its *Fresh-context review* box is left unticked for the main session.

**Open:** none.

**Next:** the main session lands `6ac258d` and this note, ticks PR #858's *Fresh-context review* box (head and "19
findings fixed, report `docs/code_reviews/wp8.20.md`"), and waits for the author's merge; then `/np-carry wp 8.20`.
