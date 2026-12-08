# WP8.06 hand-off

## Step

implement, at the fan-out: item 1 is done and ticked; lanes A (items 2, 3) and B (items 4 to 6) are handed back as
`LANES`, their base this note's commit.

## Done

- `cdcf741` feat: the served tool's seam (WP8.06 item 1)
- `70bf6f4` docs: tick WP8.06 item 1

## Measured

- Item 1's checks: `uv run just web` passes; `test_gui_plugins.py` and `test_gui_viewmodels.py`, 12 passed in 9.5 s;
  `test_gui_frame.py`, `test_gui_scenes.py`, `test_gui_views_map.py` and `test_gui_views_others.py`, 30 passed in
  59 s with `-n 4`.

## Decided

- The browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium` (Playwright asks for build 1255, the
  container holds 1243); `gate.sh run` sets it itself.
- Item 1 left these for the lanes to replace. Lane A: `platform/workbench.ts:source` draws `workbench.math` as its
  source until item 2 sets KaTeX; `Properties.tsx:paneOf` draws a tool's `pane` only where it returns at once, and
  no served form; `commands.ts:layOutDefault` opens `tool.views(null)`, which item 3 makes per item. Lane B:
  `suites/physics.py:PhysicsSide` lists its tools for real (`tools`), and each other read and both writes refuse
  with "Physics' … is not served yet."; no `web/plugins/physics/` folder exists, so nothing reaches them.
- `forms.py` names its models `FormField`, `Choice`, `Action`, `FormNote`, `TableRow`, `FormTable`, `FormSection`,
  `ServedForm`, `ViewRef` and `ToolEntry`; a form is dumped with `model_dump(mode="json")` and never with
  `exclude_none`, since an unset value reaches the page as `null`. `FormNote.list` is annotated with
  `builtins.list`, the field shadowing the name.
- `gui/web/fields.py` holds `Field`, `FIELDS` and a new `label_of(path)`, the label item 3's `ProblemView.label`
  falls back to; `tools.py`, `physics_tools.py` and `study_tools.py` import them from it.
- `register_own(static, opened)` builds a side from `suites.SIDES` again at each call, and with no `opened` registers
  the folder with none.
- `scenes.marks` takes `context`; `Marks.context` defaults to `{}`, optional in `scenes.d.ts`.
- `.claude/scripts/gui/boards/index.js` gives its tools' `views` as a function.

## Open

None.

## Next

The join (`.claude/workflow/lanes.md`, *The join*), with the two lanes' replies the main session passes: in
`/home/user/nanopnp`, `git cherry-pick <base>..<lane A's branch>`, then lane B's, then the lanes' test files once,
then `docs: join lanes A and B (WP8.06 item 7)` ticking items 2 to 7. Without both replies, or with one that is
neither `LANE` nor `NO WORKTREE`, run *The fan-out* again from step 1: `git worktree list`.
