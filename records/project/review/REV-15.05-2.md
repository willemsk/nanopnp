---
id: REV-15.05-2
title: "The question before a study or a model is deleted does not say that Undo brings it back"
area: interface
severity: low
status: fixed
ruling: 'none; found by the review of the screens of WP15.05'
---

# REV-15.05-2: the question before a deletion says nothing of Undo

Owner: Phase 15, at WP15.06.

The dialog that asks before a study or a model is deleted says which files go and which runs stay
(`web/src/frame/commands.ts:deleteStudy` and `deleteModel`). It does not say that the deletion is a step of the history,
which *Undo* takes back until the workbench stops (WB-107). The card on which the assistant asks the same says so since
WP15.05, as its marked board does, and the question before a conversation is deleted says *This cannot be undone.* So the
dialog's silence can be read either way. The dialog is older than WP15.05, which did not change it (RUL-p988-4).

*Recommendation.* Add *Undo brings it back until the workbench stops.* to both texts, in the words of
`gui/workbench/suites/assistant.py:_undone`. It would change if WB-107's rule, that what the history reverses asks no
question, is extended to deletions, since the dialog then goes.

**Fixed** on 31 December 2026, in WP15.06. Both questions end with *You can undo this until the workbench stops.*, the
words of the assistant's card (`gui/workbench/suites/assistant.py:_UNDONE`).
