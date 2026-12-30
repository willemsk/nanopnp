# WP0.1202 — hand-off note

**Step:** Implement. Items 1 to 6 are done. Item 7's first run on Dockview is handed back as a `RUN`.

**Done:** `docs: Lumino meets every mark of the trial (WP0.1202 item 3)`, and this note.

**Measured** (`trial.sh count`, both trees at `BASE`):

- U1: Lumino 15,091 lines (`dock.ts` 452, `workspace.ts` 694); Dockview 14,907 (401 and 549).
- U2, by the builder's reading and before item 8's recount: Lumino 10; Dockview 12, rows 2 to 7 and 11 to 16.
- U3: 11 class names each, in TypeScript 5 for Lumino and 9 for Dockview. No private member on either.
- U4, gzip bytes: scripts 443,765 and 490,466; sheets 10,420 and 19,739.
- U6 is in item 5's Outcome. Lumino's marks are in item 3's.
- The committed `dockview.patch` equals the second worktree's change; its SHA-256 starts `d699fd422e29`.

**Decided:**

- A sash is moved by its own drag, played as pointer events, and not by `setSize` (the plan's *Grounding* says why).
- Two options leave their defaults, `disableTabsOverflowList` and `messages` (*The adapter*).
- The two faults of today's workbench are not fixed in `BASE`, because no mark counts them. The report names both.
- The full component run came before two last changes to `dock.ts`: Escape also ends the drag of a whole area, and a theme
  option tried for the drag's distance and taken out again. The build, the walk, K6 and K11 ran after them.
- A mark that fails is measured again with nothing else running before any code changes for it (the main session's word).

**Open:** Nothing.

**Next:** Read `<common git folder>/wp0.1202/item7-1.log`, whose results stand in
`<common git folder>/wp0.1202/dockview/b6d427c5c1a3-d699fd422e29/`.

1. If every line of the summary is met, `form` included, with no page error and `exit 0`: tick item 7 with an Outcome, then hand
   back item 8 as a `WORKER` for `np-reviewer`, with D7, D8, D9, *The needs* and *The counts* in its prompt.
2. If a mark misses: measure that mark again alone, by its own command from *The marks*, in
   `/home/user/nanopnp-dock-trial/dockview`, its output outside `$G/dockview/`. A miss that stays is a fault of the script (a new
   `BASE`, both docks again) or of the adapter (fixed there, `trial.sh save`, committed, and every mark again: the first of D4's
   two rounds). `always` is tried only on a miss of P1 or P3.

A browser test in that worktree needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`.
