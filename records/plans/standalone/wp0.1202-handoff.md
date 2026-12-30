# WP0.1202 — hand-off note

**Step:** Implement. Items 1, 2, 4, 5 and 6 are done. Item 3's second run ended with `exit 0` and every mark met, and the
item is left for the next helper to tick. Item 7 follows it.

**Done:** `feat: Dockview under a copy of today's workbench (WP0.1202 item 4)`; `feat: the trial's look and selectors
(WP0.1202 item 5)`, which also holds the plan's Outcomes, REV-0.1202-1 and REV-0.1202-2, item 6's tick and this note.

**Measured** (`trial.sh count`, both trees at `BASE`):

- U1: Lumino 15,091 lines (`dock.ts` 452, `workspace.ts` 694); Dockview 14,907 (401 and 549).
- U2, by the builder's reading and before item 8's recount: Lumino 10; Dockview 12, rows 2 to 7 and 11 to 16.
- U3: 11 class names each, in TypeScript 5 for Lumino and 9 for Dockview. No private member on either.
- U4, gzip bytes: scripts 443,765 and 490,466; sheets 10,420 and 19,739.
- U6 is in item 5's Outcome.

**Decided:**

- A sash is moved by its own drag, played as pointer events, and not by `setSize` (the plan's *Grounding* says why).
- Two options leave their defaults, `disableTabsOverflowList` and `messages` (*The adapter*).
- The two faults of today's workbench are not fixed in `BASE`, because no mark counts them. The report names both.
- The full component run came before two last changes to `dock.ts`: Escape also ends the drag of a whole area, and a theme
  option tried for the drag's distance and taken out again. The build, the walk, K6 and K11 ran after them.

**Open:** Nothing.

**Next:**

1. Tick item 3 in a commit of its own, with an Outcome from `<common git folder>/wp0.1202/item3-2.log`: 13 files in
   `<common git folder>/wp0.1202/lumino/b6d427c5c1a3/`, K1 0 of 458 runs failing, K2 0 of 916, K3 met in both themes over all
   nine files, K11, K6, `form`, P1 and P3 met, and no page error.
2. Hand back item 7 as a `RUN` with `alone: no`: `spikes/wp0.1202/trial.sh measure dockview`, its output in
   `<common git folder>/wp0.1202/item7-1.log`. The second worktree stands built with the patch as committed; no `make` is
   needed. A browser test there needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`.
