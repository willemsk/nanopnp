# WP8.19 hand-off, ship: the screen faults are fixed; the digest is built

- **Step:** Ship of Phase 8 (`np-ship/phase.md`). Part 4 (#1108, `claude/loving-ride-9az0rw-part4`), before its hunt.
  Parts 1 to 3 (#1104, #1105, #1107) are reviewed. All four are drafts.
- **Done:** The twelve fixes that the main session chose from the reviews:
  - `8d13cfbe2` fix: a deep run's name in Analysis's tree breaks inside no word (WP8.19)
  - `2937dc050` fix: a worst plane's label names its side and covers neither frame nor charge (WP8.19)
  - `bc7da3cd9` fix: a difference and its runs say what they show, and small faults of the forms (WP8.19)
  - `cb7909bbc` fix: a low map's notes scroll, and no button of Meso leads to the tool shown (WP8.19), the two loose
    ends of those fixes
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
  - `to_build` leads to Outline itself where the outline is not built, so with Outline shown its button reads *Go to
    Build*, which it focuses; built or supplied, there is no button.
  - `difference-arrows` has a server of its own, since the measures draw the comparison without arrows.
  - A low map's notes scroll, by the keys too, and its saved picture grows to hold them (WB-159, amended). At 1440 x 900
    `relative` and `difference-arrows` differ from their shots in the runs' clock times alone, so the shots stay.
- **Digest:** topic `close`, round 1, in `docs/design/close/round-1/`; the built page is in
  `<git common dir>/wp8.19/gallery/close/`. Six cards: the three choices between two variants, the named worst-plane
  lines, the notes on a difference map, and the name of the *PDB ID* section. Crops checked by eye. The page's URL goes to `<git common dir>/wp8.19/gallery/close/url` (publish.md, step 8).
- **Platforms:** run 52098745916 on `f2501e23f` ended with every job `success`: macOS, Windows, Ubuntu, lint, the
  documentation build and the COMSOL comparison, so both platform fixes are confirmed on their own platforms. The
  screen fixes came after that head.
- **Open:** nothing for the builder; the digest's six marks are the author's.
- **Next:**
  4. (The platforms run again on the grouped head; the marks are collected before the merge.) Record under #1108's **Verification** the base `9ab777ed771331dc486af49d115ba9564fe61118` and the landed head, then
     hand back `REVIEW`. Look hardest at the redraw's order of reads (`gui/web/turn.py`, `molecule/view.ts`), the
     correction of how the card's control is timed in `frames.cjs` (it changed whether the zoom's line gates), the
     exactness script's correction, `SearchControl` (REV-8.19-7), `opened_universe` (`structure/read.py`), and the last
     screen fixes (`23d93a7fc` to `cb7909bbc`).
  5. After the review, `SKILL.md` §4 steps 3 to 5: the report's cost row for WP8.19 ends at item 56; the sizes are of
     `26e127d`.
