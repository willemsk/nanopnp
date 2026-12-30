# WP0.1202 — hand-off note

**Step:** Implement. Items 1 and 2 are done. Item 3's first run found one fault of a script, which is fixed; its second run,
at the new `BASE`, is handed back as a `RUN`. Item 4 does not wait for it.

**Done:** `b6d427c` `fix: Physics' key walk takes Advection out again (WP0.1202 item 3)`; then `docs: WP0.1202 hand-off,
item 3 measured again`, which moves `BASE` in `trial.sh` and holds the plan's Outcome under item 3 and this note.

**Measured:**

- The first run, at `b76f693`, in `<common git folder>/wp0.1202/lumino/b76f6938b00d/`: all 13 files, no page error; K1 0 of
  458 runs failing, K2 0 of 916, K3 met in eight of nine files, K11, K6, the saved form, P1 and P3 met. The 13 commands took
  47 minutes with nothing beside them.
- K3 over `physics` alone takes 2.5 minutes: 26 of 26 good in both themes with the fix, in this package's own worktree.
- `trial.sh make` at the new `BASE` took 65 s; `count` gives both trees the U1, U3 and U4 of the plan's *Grounding*.

**Decided:**

- `BASE` is `b6d427c` by its full SHA, so the branch must keep that commit: take it by fast-forward and not by cherry-pick.
- The results under `b76f6938b00d/` count for nothing now and are kept only until the report is written.
- Both worktrees stand built at `BASE` in `/home/user/nanopnp-dock-trial/`. The run uses `lumino/` and item 4 `dockview/`
  alone, so the two may go side by side. While the run goes, nobody calls `trial.sh make` or `clean`, which remove both.

**Open:** Nothing.

**Next:** Start item 4 in `/home/user/nanopnp-dock-trial/dockview/web/`, first with
`npm install --save-exact dockview-core@8.11.1 dockview@8.11.1` there, then `web/src/platform/dock.ts` and `workspace.ts`, kept
with `spikes/wp0.1202/trial.sh save`. Once `<common git folder>/wp0.1202/item3-2.log` ends with its `exit` line, read the
summary above it: 13 files in `<common git folder>/wp0.1202/lumino/b6d427c5c1a3/`, 9 named `<file>-k1-k2-k3-k11`, and
`views-k6-p1-p3`, `meso-p1`, `molecular-p1` and `analysis-p3`. With every mark and `form` met, tick item 3 in a commit of its
own; a miss is measured again with nothing else running, then looked into as item 3 says.
