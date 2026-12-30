# WP0.1202 — hand-off note

**Step:** Implement. Items 1 and 2 are done; item 3, the instrument on Lumino, is handed back as a `RUN`.

**Done:** `b76f693` `chore: measure the arrangement kept over a reload, and the saved form (WP0.1202 item 1)`; `2f1939a`
`chore: the trial's script, two worktrees of one commit (WP0.1202 item 2)`; then `docs: WP0.1202 hand-off, item 3`.

**Measured:**

- K6 alone on Lumino, over a copy of `gallery/views.states.json` with its measures on the server `solved` in place of the
  fixture: met, three areas, the separator's drag 64 px, worst box 0 px off after the reload. The saved form: both trees as
  the plan lists them.
- `trial.sh make`, run twice, took 42 s and 48 s and left both worktrees built. A probe change in the second went through
  `save` and `make` and came back. `count` gives the plan's U1 and U3 for Lumino.

- The pore's project is built, in `<common git folder>/wp8.08/`, so item 3 does not build it again. P1 of `meso` on Lumino,
  tried apart from the results: met.

**Decided:**

- `BASE` in `trial.sh` is item 1's commit, `b76f693`, by its full SHA. The branch must keep that commit: take it by
  fast-forward and not by cherry-pick. If the commits are grouped before the pull request is made ready, the report still
  names `BASE`, which the two worktrees and GitHub hold.
- `trial.sh save` refuses to empty a patch that holds something, and writes the file only where it differs, so a measure of
  the committed patch changes no tracked file.
- Both worktrees stand built in `/home/user/nanopnp-dock-trial/`.

**Open:** Nothing.

**Next:** Read `trial.sh`'s summary at the end of `<common git folder>/wp0.1202/item3.log` and the JSON files in
`<common git folder>/wp0.1202/lumino/b76f6938b00d/`. Every one of the 13 files must be there: 9 named `<file>-k1-k2-k3-k11`,
and `views-k6-p1-p3`, `meso-p1`, `molecular-p1` and `analysis-p3`. Look into any mark that Lumino misses, or a `form` not met,
as item 3 says; else tick item 3 and start item 4 in `/home/user/nanopnp-dock-trial/dockview/web/`, first with
`npm install --save-exact dockview-core@8.11.1 dockview@8.11.1` there, then `web/src/platform/dock.ts` and `workspace.ts`.
