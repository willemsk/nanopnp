# WP8.27 hand-off

**Step.** Implement: items 1 to 9 built and ticked; next is item 10 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), the measures.

**Done.**

- `6a6e6b3a` feat: Continuum's and Physics' second pass in the browser (WP8.27 item 8).
- `5584d6fe` docs: tick WP8.27 item 8.
- `0f785ea0` docs: tick WP8.27 item 9.

**Measured.**

- `tests/gui/suites/test_gui_continuum.py` and `test_gui_physics.py`, `-n 4 --dist load`, browser required: 31 passed
  in 70 s, twice in a row.
- `tests/gui/views/test_gui_views_map.py` with both suites: passed. `tests/gui/suites/test_gui_meso.py`: 28 passed;
  in one earlier run of the file, `test_ver117_k_shift_click_and_shift_drag_select_and_ctrl_z_on_the_map_undoes_a_step`
  failed once and then passed alone and in a second full run. It is not investigated and does not touch this
  package's change; watch it in CI.
- `tests/tier1/gui/test_gui_continuum_side.py` and the static VER-88, VER-61 and VER-45 files: 56 passed.
- *Zoom to* before the fix: the scale 10.63 against the window's fit 9.98, a 6 % crop.

**Decided.**

- Two faults that the browser found are fixed in item 8, with the plan's Outcome under item 8. `HandleMark.relative`
  is new (`scenes.py`, `scenes.d.ts`), set on the centre's grip, and the map steps a relative grip from its drawn
  place. The map also keeps a *Zoom to* place's window (`zoomed`) while the camera is its fit, and fits it again on
  a resize.
- A solid's row in Conditions has no toggle, so its pressed state is `data-pressed` on the row and not
  `aria-pressed`. The protein is a thin strip about 9 px wide, so the test zooms in with the wheel before it clicks
  (`CLEAR_OF_LINES_PX`). VER-105 (e) does the same for the membrane at z = t/4, because the centre's grip spans
  the membrane's middle at z = 0 and ends on the reservoir's edge.
- VER-104 (h): before another study is shown, the status note is now absent.
- The continuum fixture's teardown now outlines and un-outlines element 0, so no band or element stays picked
  between tests.

**Open.** None.

**Next.** The main session lands these commits. The next helper, on Opus 5.5 at high, does item 10, the measures.
It adds the states `mesh-quality`, `region-places`, `electrolyte-own`, `electrolyte-folded` and `conditions-solid`
to `.claude/scripts/gui/continuum.states.json` and `physics.states.json`. It also updates `band:0.7,0.8` to
`band:sicn:0.7,0.8` and `parts-boundaries` to `parts` in `continuum.states.json` (near lines 309 and 562). The kit
needs `npm ci` in `.claude/scripts/gui/` and every server named by its states file's `dock`, `keys` and `measures`.
The `electrolyte-folded` state was already drawn once at item 7 (pnp-ns, then `@electrolyte`). A `conditions-solid`
state that clicks the protein must zoom in first, as `test_gui_physics.py`'s protein test does. Hand back `RUN` for
the kit's run if it takes longer than about 4 minutes.

Item 11 must:

- fix `docs/guide/workbench.md` line 155, which still lists "a range typed at one end" among held values;
- set REV-8.14-2's `status` to `fixed`;
- name `HandleMark.relative` in `docs/guide/plugins.md` and in `changelog.d/wp8.27.md`, beside the plan's list.
