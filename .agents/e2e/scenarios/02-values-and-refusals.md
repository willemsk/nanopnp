---
id: 02-values-and-refusals
title: Typed values, refusals, the problems list, undo and redo
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
states:
  - refused
  - charged-tube
---

# Scenario 02: values and refusals

## Goal

The workbench refuses an impossible value where it is typed and in the problems list, says why and how to fix it, and
recovers cleanly when the value is put right (WB-12, WB-25, WB-32).

## Journey

1. Start a server on `refused`. Find the problem the project lists for its continuum model, and judge whether its text
   names the rule, the value, the case path and the remedy.
2. Stop it, start a server on `charged-tube`, and change a valid value in Physics › Electrolyte (the concentration)
   and one in Continuum › Region (a radius). Check that each changed value carries its indicator and that the count
   rises.
3. Type, one at a time, a negative radius, a zero or negative concentration, and text where a number belongs. For
   each, read the refusal at the field and in the problems list, and try to start a run while it stands.
4. Undo the changes, then redo one, and check the values and the count follow.
5. Put every value right and check that each refusal clears and a run can start again.
6. File each unclear refusal, lost focus, silent acceptance or layout jump in Comment Mode.

## Rubric

- **Functional (`FAIL`):** valid edits persist; each invalid value is refused at its field and listed, never accepted
  silently and never a 5xx or a blank screen; undo and redo restore the values; correcting a value clears its refusal.
- **Physical sanity (`FAIL`):** no impossible geometry or electrolyte value reaches a run; units stay the same before
  and after an edit.
- **Look and use (`WARN`):** each refusal names the field and the valid range in plain words, and neither hides the
  field nor shifts the layout.
