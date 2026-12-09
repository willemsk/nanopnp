# WP8.07 hand-off

## Step

plan, the first helper's half: the draft is committed, and two questions go to the author. The rulings, the
specification's clauses, the stream's page, the self-check and the plan's PR are the next helper's.

## Done

- `docs: WP8.07 plan draft`, this commit: `docs/plans/phase-8/wp8.07-continuum.md` and this note.

## Measured

- The draft's words, less its temporary *Drafted clauses*: 3,580 (cap 3,850); outside *Grounding* and the
  details 1,671 (cap 1,650; the finish drops the two "The author's. Drafted:" marks and the open question,
  about 20 words); *Implementation details* 1,021 (cap 1,100); *In brief* 274 (cap 275).
- Lanes: serial 370 minutes, lanes 340; 30 saved, 8 % of serial.
- On `states.boot("charged-tube")`: *Build region* 2.1 s, *Build mesh* 2.1 s; the membrane drawn by
  `plane.py:domain_shapes` 75.32 nm², recorded 71.37 nm².

## Decided

- The author chose Fable 5.2 at high for the plan and "Lanes where they pay"; the split does not pay, so the
  build is serial (D13).
- The draft's text after *Grounding* is written on the recommended option of D3 and of D7. If the author takes
  both, no item moves.
- If D3 is "Drag, and rebuild on release": the write `handle` also starts `build("region")`, the side waiting
  for the keys to pause and cancelling a build the next move overtakes; D5 holds until that build ends; the
  side's test and VER-105 (d) add that Region's row ends *built*; about one agent hour more.
- If D3 is "No grips: type at the place": D4's handle, VER-103 (j)'s first half, `region_handles`,
  `handle_value` and P2 leave; a label stands at what it measures and opens a typed box, written through the
  tool's `set`; D5 stays; QR-16's NOTE still closes for Continuum, nothing being pointer-only.
- If D7 is "One box, for the picked part": the rows hold no field, the picked part's field is a section under
  the tables, and `app:show-field` passes its path to the form's read, `pane(item, tool, show=<path>)`, so that
  the side picks that part; VER-102 (k) gains that case.
- REV-8.05-2 goes to WP8.09 by its own ruling (D11): the finish edits its `ruling:` line and adds a **Placed**
  line.
- The stream's page is untouched. WP8.06's PR #796 is merged; the finish replaces the page's In brief and
  Position.

## Open

1. "How should Region's grips behave in the rebuilt workbench?" Options: "Drag, save on release, outline until
   built (Recommended)"; "Drag, and rebuild on release"; "No grips: type at the place". Feeds D3, D4, D5.
2. "Where does a mesh part's size box stand in Mesh's form?" Options: "A size box in every row (Recommended)";
   "One box, for the picked part". Feeds D7.

## Next

A fresh plan helper, with the author's answers in its prompt. Read this note, the draft, then
`.claude/skills/np-plan/wp.md`'s *Finishing*, `rulings.md` and `review.md`'s *The self-check*. Then:

1. Record RUL-8.07-1 (D3) and RUL-8.07-2 (D7) in `specification/history/wp8.07-continuum.md`, each with its
   `holds-now.yaml` entry, and the design document's rows WB-80 and WB-81; set D3's and D7's rows to the ruled
   choice, and move what *Decided* lists for an answer that is not the recommended one.
2. Move the draft's *Drafted clauses* into `specification/07-verification/02-tier-1.md` (VER-105 after VER-104;
   VER-102's (l); VER-103's (j) and (k)) and Appendix A, amend ADR-004's *Plugins* for a served tool's `states`
   and a map's handles, and remove that section from the plan.
3. Set the status line, count the words again, write the stream's page, run the self-check, commit
   `docs: WP8.07 implementation plan`, open the PR `docs: plan WP8.07: Continuum`, and hand back `DONE`.

First command: `git log --oneline -3 && uv run .claude/scripts/clause.py VER-104 | head -4`.
