# WP8.19 hand-off, implement, the finish: every item is ticked and the ship is next

- **Step:** Implement, finished. All 60 items of the plan are ticked.
- **Done,** on `3ae9443`: `fix: a box found by typing takes the choice typed as it is drawn` (item 60);
  `docs: Phase 8's end-of-phase report` (item 57); `docs: the close's changelog note, knowledge notes and records`
  (item 58); this one.
- **Measured:** every number is in [the audit](../../design/audit/wp8.19.json) and
  [the report](phase-8-the-workbench-rebuilt.md#end-of-phase-report). K3 and K11 were taken again on Molecular and Study
  with item 60's fix: 114 actions of 114, both themes. No markup, style or word changed, so K1, K2, `cut` and `words` were
  not taken again.
- **Decided,** for every helper until the author returns: they are away since the evening of 26 December and wrote: "I
  will go to bed now. Work autonomously. Take decisions using your best judgement, and in the long-term usability and
  maintainability of the program." The main session answers an `ASK`, recorded as its choice on that delegation, never as
  the author's ruling. Merging remains the author's alone.
- **To tell the author:**
  - REV-8.19-7 (medium) is fixed. K3 once took a residue wrongly, in one run of twelve: *Charge edit* kept LYS 8, which
    it held, where GLU 129 was typed. The box had the focus before its value was written into it, so the keys were added
    to that value and matched nothing. It was a fault of the workbench, and not a slip of a busy machine. The keys alone
    did not repeat the miss in 201 tries on the old code; with the focus given in the draw that brings the box, 6 of 12
    did, and none of 38 after the fix.
  - The guard that the item recommended was not built: Enter took no wrong option, so it would have changed nothing.
  - One limit stays, by React Aria's design: a scroll of the form while a text is typed puts the held choice back.
  - Decisions made in their place: the three screens of pull request 1105, and item 60 (the two NOTEs of
    [the record](../../../specification/history/wp8.19-the-close.md)).
- **Results,** in `<git common dir>/wp8.19/`, untracked: `audit/`, `audit-keys-final/`, `audit-keys-item60/`, `speed/`,
  `card/`, `card-2/`.
- **Tools:** browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Run `uv run just web` after a change under
  `web/`.
- **Open:** nothing.
- **Next:**
  1. The land of these commits, then part 4's draft pull request.
  2. `/np-ship phase 8`, by `np-ship/phase.md`. Beside its own steps:
     - `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md` still install v0.8.0's wheel. The commit that
       folds the notes names v0.9.0's in all three (RUL-8.04-3).
     - QR-07's `whole` on this machine also works out `pardiso.against_umfpack` in `docs/project/speed-up.json` again; the
       file's two runs are of two machines now, and the report says so. Bring that line up to date with it.
     - The report's cost row for WP8.19 ends at item 56.
