# WP0.1202 — hand-off note

**Step:** Implement. Items 1 to 7 are done. Item 8 is handed back as a `WORKER` for `np-reviewer`.

**Done:** `docs: Dockview meets every mark of the trial (WP0.1202 item 7)`, and this note.

**Measured:**

- Item 7's second Outcome holds the second run. Its results name the patch's SHA-256 in full, which equals that of the
  committed `dockview.patch`.
- `trial.sh count`, run again on the patch as committed: U1 is 15,091 lines for Lumino (`dock.ts` 452, `workspace.ts` 694) and
  14,935 for Dockview (426 and 542). U3 is 11 class names (5 in TypeScript) and 12 (10). U4, gzip bytes, is 443,765 and
  490,541 of scripts, and 10,420 and 19,762 of sheets.
- U2, by the builder's reading and before item 8's recount: Lumino 10; Dockview 12, rows 1 to 7, 11, 12 and 16 to 18.
- K11 counts no close control on Lumino and good ones on Dockview, because Lumino's tabs draw none
  ([REV-0.1202-1](../../project/review/REV-0.1202-1.md)). The report says so beside K11.

**Decided:**

- P3's miss in the first run is not treated as a fault of the script, although no context was lost: the mark stays as
  registered, and D7 names `always` for this miss. The report says so.
- The two faults of today's workbench are not fixed in `BASE`, because no mark counts them. The report names both.
- The worker of item 8 changes neither the patch nor the second worktree. It reports a fault, and the build fixes it, because
  every mark must then be measured again (D4) and one round is left.
- The worker was not given the builder's U1 and U2 in its prompt and was asked to count before reading them in the plan.

**Open:** Nothing.

**Next:** Read the worker's reply, then `records/design/dock-trial/criteria.md`.

1. Check that the file holds 55 lines, 31 A and 24 AA, each pass, fail or not applicable, with evidence or "not reached by the
   dock". Compare the worker's U1 and U2 with those above, and settle each difference by the code, under D8's method.
2. If no criterion fails and no departure from D7 needs a change of the adapter: tick item 8 with an Outcome that gives the
   walk's totals, U1 and U2 as recounted and each departure, then start item 9.
3. If a fault of the adapter must be fixed: fix it in `/home/user/nanopnp-dock-trial/dockview`, run `trial.sh save`, commit the
   patch, and hand back `trial.sh measure dockview` as a `RUN` with `alone: no`. This is the last of D4's two rounds: a miss
   after it stands. The lines of `criteria.md` that the fix reaches are walked again.

A browser test in that worktree needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`.
