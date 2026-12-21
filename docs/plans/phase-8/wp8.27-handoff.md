# WP8.27 hand-off

**Step.** Implement: items 1 to 4 built and ticked, with the checkpoint (item 3); next is item 5 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), Physics' rest on the server.

**Done.**

- `d52e78f4` feat: Electrolyte's parameter set, folded sections and wall factor on the server (WP8.27 item 4).
- `bb94e20c` docs: tick WP8.27 item 4.

**Measured.**

- `tests/tier1/gui`, `tests/tier1/plot`, `tests/tier1/materials` and the static VER-88, VER-61 and VER-45 files
  under `-n auto --dist loadfile -m "not ci"`: 548 passed and 28 skipped in 95 s. The one failure, a literal
  `borukhov` in the suite (IF-09's guard), was fixed before the commit by `VALIDATED_STERIC_MODEL`.

**Decided.**

- `parse_corrections` turns a YAML error, or a text that is not a mapping, into `InvalidValueError`; a refused value
  stays pydantic's `ValidationError`, which `suites/physics.py:_read_set` words as "<source>: <dotted loc>: <said>".
- The field ids are `parameters-file` (kind `file`, label "Add a parameter set") and `parameters-text` (kind `code`).
  The *Parameter set* section holds the choice (label "Parameter set"), the file field, the text where the set is
  the project's own (`PhysicsModel.own_set()`), and the action `clone`. A clone's step is named "Clone of parameter
  set <stem>", a text's "Text of parameter set <stem>", and a preset's "<All|No> corrections in <model>".
- `PhysicsModel.own_sets()` maps the path a model names a set by (`../../inputs/<stem>.yaml`) to its stem, which
  labels it in the set's choice and in each correction's *Model*; shipped names keep their old labels.
- The summary table `parameter-set` (columns *Part* and *Values*, `folds` and `folded`) stands in the *Electrolyte*
  section. Its rows are `species-<ion>`, `solvent` (label *Water*), `temperature`, `range` and `solids`.
- A preset writes a value equal to its schema default as a removal. *All corrections* moves each read correction
  to the chosen set with both parts on, and steric flux to `borukhov`.
- A folded section's note has the id `unread-<title slug>` and stands first among its notes. Only ids in `FIELDS`
  count towards folding, and a section with none never folds.
- The chart's muted curves stand in both graphs. Equal wall curves are joined within the applied group or within
  the muted group, never across them, and their labels are joined by "; ". Series ids are `curve-0-<name>` and
  `curve-1-<first name>`. Without a concentration the lower graph still draws, and the old note is gone.
- `History.step_of` leaves out any tracked file under `inputs/` that was absent before the write.
- The pore's project holds no physics model, so the VER-111 (a) set tests use `bench`; the plan's verification row
  now says so.
- No `/np-gui render` was run, because the host does not yet draw `FormSection.folds` or `Series.muted` (item 7);
  item 10 measures the screens.

**Open.** None.

**Next.** The main session lands these commits. The next helper, on Opus 5.5 at high, reads the plan's D11 to D14
and item 5's details, then starts item 5 at `src/nanopnp/gui/workbench/suites/physics.py` (`PhysicsSide._pick`,
`names`; `PhysicsModel.status` in `src/nanopnp/gui/web/physics.py`), checking with
`uv run pytest tests/tier1/gui/test_gui_physics_side.py`. Items 7 and 8 must update the browser tests that name
the old ids: `tests/gui/suites/test_gui_continuum.py` lines 462 (`parts-boundaries` is now `parts`) and 486 (the
bands' rows' ids now carry the measure). Item 10 must update the state `band:0.7,0.8` and `parts-boundaries` in
`.claude/scripts/gui/continuum.states.json` (lines 309 and 562). Item 7 adds `muted` to `web/src/scenes.d.ts`'s
series and `folds`/`folded` to the host's section type.
