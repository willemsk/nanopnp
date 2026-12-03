# WP7.08 hand-off

## Step

Plan, finished: the plan, its ruling record, the specification's amendments and the Phase 7 plan's amendment are
committed; the self-check passed. The plan's pull request is not open: the helper's GitHub integration was refused
(403, "Resource not accessible by integration").

## Done

- `docs: WP7.08 implementation plan`: the plan for the four doors and the reproduction; RUL-7.08-1 to RUL-7.08-4
  in `specification/history/wp7.08-the-entry-points.md`; §5.3.1's NOTEs on the schema, `geometry.pore`, `inputs:`
  and `inputs.charge`; §5.5; IF-02's NOTE on generators; VER-94's row and NOTE in §7.3; Appendix A's FR-09,
  FR-25, FR-27, QR-08 and QR-14 rows; the Phase 7 plan's WP7.08 entry, open decision 12, supplies, verification
  row, criterion 6 and In brief, the old text in `phase-7-record.md`; `current.md`; this note.

## Measured

- The plan: 5,330 words; 1,330 in Grounding, 1,620 in Implementation details, 2,380 outside both; 273 in the In
  brief. The caps are waived by RUL-7.08-4.

## Decided

- The form's block is `io/case.py:ChargeForm` under `SuppliedCharge(SuppliedArtefact)`; `axis_cutoff_nm` unset
  takes the document's default, since `io` may not import `charge`'s constant.
- `CaseArtefact` deletes `inputs.charge.form` where None, so examples 02 and 03 keep their case hashes.
- `io/variables.py:_kind` reads no tuple as a number; `inputs.charge.form.parameters` joins `DIMENSIONLESS`, and a
  member of a mapping or an extra block takes its own suffix's unit first. `test_variables.py`'s refusal of
  `geometry.pore.width_um` moves to `geometry.membrane.width_um`.
- The record's question texts are verbatim from the notes at `496f62b` and `7ef481e`.

## Open

- The plan's pull request, `docs: plan WP7.08: The entry points`, head `ccr-e1a9338f-x3k1cm`, base `main`.

## Next

The main session opens the plan's pull request by `.claude/workflow/finish.md`'s *PR contract*, its In brief the
plan's, its specification changes this note's *Done*. After the author merges the plan's pull request, `docs: plan WP7.08: The entry points`: `/np-implement wp 7.08`
from `main`, reading `docs/plans/phase-7/wp7.08-the-entry-points.md`, item 1 first.
