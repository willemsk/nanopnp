# WP8.08 hand-off

**Step.** Implement, third helper: item 7 done and ticked; item 8 is next. The branch is
`claude/elegant-babbage-oofv8w`; no package PR is open yet.

**Done.**

- `6709940` test: VER-106 on the pore's project (WP8.08 item 7); `fa6645f` its tick.

**Measured.**

- `tests/tier1/test_gui_molecular.py`: 13 tests pass in 189 s in this container, the slowest (e) at 35 s (its
  clicks search the canvas for a residue).
- `pore.py:build` of residues 100 to 130, both models, `pore-prepared` built to its protonation: 3.9 s.

**Decided.**

- The pore's project holds two molecular models and no study, so `boot_project` walks nothing at the server's
  start. A model file is written whole after `models.new`: `set_value` refuses a first `structure.source.path`
  alone (REV-242).
- `gui_views.serve(..., project=<folder>)` passes the folder to `nanopnp gui`; `gui_views.script(path, name)`
  loads a kept script. `gui_molecular.served(tmp, "pore")` builds and serves the project; another name is a state.
- `render_workbench.start` takes a server `{"project": "pore", "recent": …}` in place of `state`, through
  `project_folder`: built once into `<git common dir>/wp8.08/pore` (the whole chains, about 90 s the first time,
  not yet run), then copied fresh to `<out>/projects/pore`, and started with `--project`.
- The test servers show numbers with 4 figures, the `significant_figures` setting's default, not `Look()`'s 3.
- Fixed in item 7: a number field's `step` snaps the value React Aria shows, so Prepare's tilt, azimuth and centre
  and the radius scale take none; the frame and a charge change keep step 1.
- A linked variant's `variant_of.model` is the parent's file name, `pore-prepared.yaml`.

**Open.** None.

**Next.** Item 8 of `docs/plans/phase-8/wp8.08-molecular.md`: write `.claude/scripts/gui/molecular.states.json`
from *Implementation details*, "The measures and the digest", with its server `{"project": "pore"}` and one on
`charged-tube`, after `physics.states.json` and `continuum.states.json`; extend `kit.cjs:viewsP1` to take
`measures.molecule`; run `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states
.claude/scripts/gui/molecular.states.json` (the first run builds the whole pore, about 90 s), read each render,
fix each fault, hand back `WORKER` for K4's walk by `np-reviewer`, check REV-241's points, and write the marks
into `docs/design/audit/wp8.08.json`.
