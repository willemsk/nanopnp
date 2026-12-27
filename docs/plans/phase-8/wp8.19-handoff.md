# WP8.19 hand-off, ship: the screen reviews are sorted; the builder's fixes are next

- **Step:** Ship of Phase 8 (`np-ship/phase.md`). Part 4 (#1108, `claude/loving-ride-9az0rw-part4`), before its hunt.
  Parts 1 to 3 (#1104, #1105, #1107) are reviewed. All four are drafts.
- **Done:** `docs: WP8.19, the screen reviews' findings recorded` (REV-8.19-8 to REV-8.19-12, this note).
- **Measured:** `gui-reviewer`: 28 findings, 0 blocking, 6 major. `critique`: 66 findings, no P0 or P1. Both replies are
  in `R`, `<git common dir>/wp8.19/screens-ship`, as `review.md` and `critique.md`. The detector found nothing.
- **Decided:** by the main session on the author's delegation, open to their change:
  - Fixed before the hunt, by `np-builder`: what the stack caused or made worse where the fix is small, and an older
    fault that misinforms on a screen the stack changed. Every other fault is in REV-8.19-8 to REV-8.19-12, deferred to
    the re-plan.
  - Refuted: the *PDB ID* section keeps its name (RUL-p932-1, WB-109); the form's head stays one line, and a tool with no
    verdict shows its row's `–` (WB-103); the charge map's clipped range keeps its reason in *Map range*'s hint (WB-97).
  - Live page: Analysis' blank view area stands after 8 s with no plot group opened, so it is no timing artefact
    (REV-8.19-8). *Go to Outline* with Outline open is confirmed from `suites/meso.py`, and fixed.
- **Open:** nothing.
- **Next:**
  1. Take the builder's commits, then render the changed states again (`R/render.sh`, after `uv run just web` and
     `npm ci` in `.claude/scripts/gui`, with `NODE_PATH=$(npm root -g)`), and read the shots against the fixes:
     `meso outline,charge,charge-90`, `analysis comparison,differences,relative,streamlines,quantities` and the
     builder's new state, `molecular prepare-fetch`.
  2. The digest (`np-gui/publish.md`, steps 1 to 6 and 9; topic `close`, round 1), commit, hand back `PUBLISH`. Screens
     changed by the stack: the map's column, Analysis's tree and its forms of a difference, a long list in a table's
     cell, *Prepare structure*'s fetch, and the narrow layouts. No state renders 200 % or text spacing.
  3. The platforms: the main session watches run 52098745916 on `f2501e23f`; claim none as passed that it has not
     reported. They run again on the grouped head before the PR is made ready.
  4. Record under #1108's **Verification** the base `9ab777ed771331dc486af49d115ba9564fe61118` and the landed head, then
     hand back `REVIEW`. Look hardest at the redraw's order of reads (`gui/web/turn.py`, `molecule/view.ts`), the
     correction of how the card's control is timed in `frames.cjs` (it changed whether the zoom's line gates), the
     exactness script's correction, `SearchControl` (REV-8.19-7), and `opened_universe` (`structure/read.py`).
  5. After the review, `SKILL.md` §4 steps 3 to 5: the report's cost row for WP8.19 ends at item 56; the sizes are of
     `26e127d`.
