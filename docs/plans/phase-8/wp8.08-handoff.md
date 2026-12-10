# WP8.08 hand-off

**Step.** Implement, second helper: items 4 to 6 done and ticked; item 7 is next. The branch is
`claude/elegant-babbage-oofv8w`; no package PR is open yet.

**Done.**

- `8a79dfd` refactor: Molecular's logic in its model (item 4); `4e3804f` its tick.
- `984efd6` feat: Molecular's side and front end (item 5); `7052fa8` its tick; `6aa3493` item 6's tick.

**Measured.** None: the plan's measures are item 8's.

**Decided.**

- `gui/web/molecular.py` holds D1's logic. `readout(tool, text)` and `warnings(tool, text)` take the shell's
  number formatter (`Shown`, `(value, unit) -> str`, the degree as `°`); a readout row is `(name, shown, opens)`,
  `opens` one of `groups`, `unapplied`, `warnings` or None. `edits(staged=True)`; the staged edits are the model's,
  `staged()` and `stage(edits)`, held by project and model, and `build_held()` returns `STAGED_HELD` while any is
  staged. `unbuilt(tool)` is `PQR_REASON` for a building tool of a PQR model. `draft(model)` follows the prepared
  record until a value is typed; `estimate` returns `(tilt, azimuth, method)`; `save_prepared` returns the file and
  the caller names it. Also `residue_choices()`, `unapplied()`, `protonation_warnings()`, `not_built()`,
  `orientation_note()`, `leaflets(text)`, `charged(colour)`, `chains()`, and `membrane()` read once per
  `keyed_once`.
- The side's form ids beyond case paths: `prepare.{tilt,azimuth,registration,centre}`, `look.{representation,
  colour,background,charges,clip,frame,overlay,find}`, `edit.{residue,kind,state,number}`, `variant.{name,kind}`;
  actions `build`, `cancel`, `dismiss`, `dismiss-warning:<key>`, `estimate`, `flip`, `save-prepared`,
  `chain:<id>`, `pick:<key>`, `add-edit`, `remove-edit:<k>`, `save-variant` (answers `{select}`), `unexpose:<path>`.
  `look.background` and `look.charges` take `settings` to follow the setting. The look remembers the last tool
  read or written; in `edit` the scene's `picked` names every chain's copy.
- The molecule's background maps the setting `near-black` to `#0d0f13` (the token `--canvas-3d`), `white` to
  `#ffffff`, `theme` to `theme`.
- Molecular now lays out its molecule at the start, so: `workspace.keepingSelection` keeps a tab's own selection
  while its start lays out the shared arrangement (VER-102 (b)); VER-103 (a)'s test starts the page on Study
  (`_start_on`) and puts the suite back; VER-104 (a) and VER-105 (a) count a `blob:` of the page's own origin as
  inside it; `test_gui_plugins.py` lists `molecular`.
- `/np-gui render` was not run for item 5: only `charged-tube`'s PQR model exists until item 7's fixture. Item 8's
  renders cover Molecular's screens; read each before its commit.
- Outside the gate, `test_gui_views_map.py` (b), (c) and (i) error in this container: the `solved` state's runs hold
  no fields (`RunData.fields()` is None) without the trial's fixture variable, as before this package.

**Open.** None.

**Next.** Item 7 of `docs/plans/phase-8/wp8.08-molecular.md`: write `.claude/scripts/gui/pore.py:build(folder,
residues=None) -> Path` from *Implementation details*, "The fixture (item 7)", `gui_views.serve` taking a project's
folder, `tests/tier1/gui_molecular.py:served` and `tests/tier1/test_gui_molecular.py` for VER-106
(`uv run .claude/scripts/clause.py VER-106`); run that test with
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1`, commit
`test: VER-106 on the pore's project (WP8.08 item 7)`, tick item 7, then item 8.
