# WP8.27 hand-off

**Step.** Implement: items 1 to 10 built and ticked; next is item 11 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), the records.

**Done.**

- `425b2c16` test: Continuum's and Physics' measures and walk (WP8.27 item 10).
- `0f400530` docs: tick WP8.27 item 10.

**Measured.** The numbers stand in `docs/design/audit/wp8.27.json`, and the walk in `wp8.27-criteria.md`, which
reads 38 pass, 0 fail and 17 not applicable. Each kit run took about 2 minutes.

**Decided.**

- `shoot.cjs`'s `{write}` now sends the page's `X-Nanopnp-Tab`, which it reads from session storage. Without it,
  `conditions-picked`'s pick and *Show mesh* landed on the empty tab (D13). The new step `{select, value}` chooses a
  *Zoom to* place by its id (`worst-1`, `whole`).
- Continuum's `dock` drops `workspace:split-right`, which no longer applies because `@mesh` opens *Mesh quality* in an
  area of its own.
- `charged-tube`'s physics model is `pnp-ns`, so the plain `electrolyte` state is already folded. `electrolyte-folded`
  therefore unfolds *Corrections* by Enter: a click left a hover fill at 1.07:1, which K2 counts. `electrolyte-own`
  chooses `epnp-ns` and *All corrections* before *Clone*, so the chart is drawn unmuted.
- `conditions-solid` picks the protein by keys alone: `[` three times reaches it, because the solids are the map's last
  picks (Protein, Membrane, Electrolyte), and Enter picks it. No zoom is needed.
- The kit ran over copies of the states files with `measures` removed, because the `fixture` server needs
  `fixture.sh`'s run, which the frame's marks do not read.

**Open.** None.

**Next.** The main session lands these commits. The next helper, on Opus 5.5 at high, does item 11, the records, as
the plan lists them. Item 11 must also:

- fix `docs/guide/workbench.md` line 155, which still lists "a range typed at one end" among held values;
- set REV-8.14-2's `status` to `fixed`;
- name `HandleMark.relative` in `docs/guide/plugins.md` and in `changelog.d/wp8.27.md`, beside the plan's list;
- add the `{select, value}` step and the write's tab header to `.claude/skills/np-gui/render.md`'s list of steps, if
  it lists them.

Item 12's digest takes the four looks in `wp8.27.json`'s `looks`:

- *Edges* read twice on Mesh's map;
- the set's name cut in *Parameter set*'s chooser;
- the 132 px *Text* box;
- the centre grip's text drawn over the cis face's line at *Whole region*.
