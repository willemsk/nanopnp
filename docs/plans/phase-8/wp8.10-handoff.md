# WP8.10 hand-off

**Step**: implement, item 7: the marks K1 to K3, K11 and C3 measured and met, REV-261's and REV-275's points
checked, `docs/design/audit/wp8.10.json` written; K4's walk handed back as `WORKER`.

**Done**

- `e79b59d` fix: a choice's long list scrolls within its popover, its held option barred
- `57cdfbc` fix: a table keeps a short cell on one line, a plot's crowded rung labels thinned
- `52aa8e4` fix: Study's names read as words: removals, More values' paths, outputs
- `bc65e98` fix: a study's value says who sets it apart from the case's default
- `9a695ab` chore: Study's states, keys and dock for the measures
- `40d017a` docs: WP8.10's marks and REV-261's and REV-275's points, K4 to come

**Measured**

- K1 and K2 over the 13 states (`--only k1,k2`, 2 min on 4 cores, five servers): 26 and 52 runs, none failing, no
  page error. K3 (`--only k3,k11 --state-ids none`, 2 min): 22 of 22 in each theme, the six regions in 23 presses
  of Tab and 25 of Shift+Tab; K11 4 tabs, 2 separators, 50 to 58.
- A run of the solved study through the queue: 7 s at 0.1 V; 27 s at size scale 1.5; 80 s at 0.6. The `running`
  state runs at 0.5 and 0.13 V and is still running at its dark shot (rung 7 of 21).
- `test_gui_study.py`, `test_gui_study_side.py`, `test_gui_views_others.py`: 42 pass in 85 s; `test_gui_frame.py`
  and `test_gui_physics.py`: 48 pass in 57 s; all with the browser required, after the fixes.

**Decided**

- A plain table cell of 40 characters or fewer stays on one line (`ONE_LINE_CHARS`); a longer text wraps.
- `fields.NAMED` labels the 16 case paths no tool's field sets whose leaf read poorly; `fields.output_label` the
  outputs (*Electro-osmotic flow rate*).
- A running entry's *State* in Runs is the word alone; its stage and rung stand in the form and the queue's line.
- A frame's state, seen and left for the walk: back in Study after another suite, the tree selects the item row
  and the form shows Overview, the item's first tool; `state().tool` keeps the other suite's tool (a test hook).

**Open**

None for the author. For the walk to judge, seen and not fixed:

- The convergence plot's y title, *residual and relative update*, is cut to *…relative upd* where the plot is short
  (the `log` state, the bottom panel open).
- The log's line "charged-tube run: running /tmp/…/studies/charged-tube.yaml" names an absolute path (the frame's
  log, older than this package).
- A headless shot hides the scrollbar a table scrolls by; a browser shows it (REV-275's point 5).

**Next**

1. Hand back `WORKER` for K4: `agent: np-reviewer`, the walk of WCAG 2.2's A and AA criteria over what Study adds
   into `docs/design/audit/wp8.10-criteria.md`, as `wp8.09-criteria.md` does, fixing each small fault it finds,
   each walked again after its fix, and committing. Its states are `study.states.json`'s; a browser here needs
   `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`,
   `NANOPNP_CHROMIUM_ARGS="--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader"` and
   `PATH=/opt/node22/bin:$PATH`.
2. With the walk's reply: add `K4` to `docs/design/audit/wp8.10.json`'s `marks` in `wp8.09.json`'s form, each fault
   it fixed to `faults_fixed`; where its fixes change a screen, run the test files they touch with
   `NANOPNP_REQUIRE_BROWSER=1`. Then add item 7's Outcome to the plan, tick it in its own commit, and go on at
   item 8.
