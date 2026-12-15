# WP8.22 hand-off

**Step:** plan. The draft is committed, and its three author's decisions are handed back as `ASK`. Written by
Fable 5.2 at high.

**Done:**

- `a5ad8e9` docs: WP8.22 plan draft
- This commit: *Implementation details* drafted by part, and this note.

**Measured:**

- 2,326 words: the draft plan (cap 3,850).
- 1,072 words: its *Grounding*; 523: its *Implementation details* (cap 1,100).
- 731 words: outside those two, before the In brief, the work items, *Verification* and *Out of scope* (cap 1,650;
  WP8.21's four came to about 940, so the Decisions' cells need about 30 words trimmed).
- 10: decision rows, more than six; the report says why (the mechanism, its reach, its limits and its three faces
  on screen are each a builder's choice otherwise).

**Decided:**

- The close calls the plan decided, told to the author in the round's brief: an input file stays after its undo
  (D2); a file changed outside the history refuses the undo and empties the history (D4); 1,000 steps and one write
  at a time (D8); Meso's *Undo* and *Redo* buttons stay and run the shared history (D5).
- The records the completion owes: WB-107's row amended; VER-111, new, with its Appendix A row; VER-102's new
  letters from (t); ADR-004's *Plugins* for `Command.outsideText` and the frame's `history`; the ruling record
  `specification/history/wp8.22-undo-and-redo.md` with its `.holds.yaml` (RUL-8.22-1 to RUL-8.22-3); criterion 17's
  scope in the Phase 8 plan (the project file, the results file, each item's and each sweep's file; an input stays);
  the setting `confirm`'s description; the refusals' words for D4.
- The package ends with the frame's measures (`render_workbench.py --kit` over `frame.states.json`, a `RUN`) and a
  digest, as WP8.21's items 12 to 14.

**Open:**

1. "How far into unsaved work should undo reach? Undo will take back every value saved to the project, every model
   or study made, renamed or deleted, and every edit of an outline (you ruled this on 13 December). Some tools also
   hold values that are not saved to the project until you press a button: Prepare structure's orientation (tilt,
   azimuth, centre, registration, Flip and Estimate), the charge edits staged before Save as variant, and a range
   typed at one end only. Neither your ruling nor the design's row on undo (WB-107) says whether Ctrl+Z reaches
   those." Options: "Every value a tool holds (Recommended)"; "Saved values and the outline only".
2. "Which confirmation questions should stop, now that the action can be undone? You ruled that a value's Reset
   needs no question once undo exists (13 December), and that deleting a model always asks (at WP8.20's plan). Four
   other actions ask today and become undoable in this package: Stop exposing (a model's value listed for its
   studies), Remove variable and Remove axis (Study), and Discard edit (Meso's outline). Nothing decides whether
   those four keep asking." Options: "Stop asking wherever undo works (Recommended)"; "All but Discard edit"; "Reset
   only".
3. "What should you see when you undo? The project has one history (ruled on 13 December), so Ctrl+Z pressed in one
   suite can take back an edit made in another, where you cannot watch it change. Today nothing exists to show it,
   and the design's row on undo (WB-107) does not say what the workbench shows." Options: "Say what was undone, with
   a link (Recommended)"; "Jump to what changed"; "Quiet".

**Next:** The completion helper reads `docs/plans/phase-8/wp8.22-undo-and-redo.md`, records the three answers as
`.claude/skills/np-plan/rulings.md` says in `specification/history/wp8.22-undo-and-redo.md`, sets D3, D6 and D7
with their grounding and details, then follows `.claude/skills/np-plan/write.md` from *Work items*, with
`.claude/workflow/lanes.md` for D10 ("Lanes where they pay").
