# WP8.05 hand-off

## Step

Implement, item 8: every mark measured again after K4's walk and recorded; K4 fails one criterion, 1.4.1, put to
the author (`ASK`). Item 8 is not ticked.

## Done

- `b89bcc2` fix: the shared views' faults K4's walk found (WP8.05 item 8), by `np-reviewer`
- `77ef824` docs: K4's walk of the shared views, WCAG 2.2 A and AA (WP8.05 item 8), by `np-reviewer`
- This note's commit, `docs: WP8.05 hand-off, item 8's K4 to the author`: `marks.K4` and the marks measured again in
  `docs/design/audit/wp8.05.json`, the plan's Outcome.

## Measured

- After `b89bcc2`, `render_workbench.py --kit` and `--frames` over `views.states.json`: K1 0 of 24 failing; K2 0 of
  48; K3 19 of 19 in each theme, the regions in 16 Tabs and 18 Shift+Tabs; K11 met; P1, P3 met; no page error.
- C1 1077 to 2308 ms over five pages; C2 median 29.4 ms, p95 46.8 ms; K7 median 93.6 ms, p95 123.5 ms, none lost;
  P2 29.5 and 30.3 ms, none missed; C3 relative difference 0 at 20 probes and three cuts of 400 rows.
- K4: 39 pass, 1 fail, 15 not applicable of 55 (A 22, 1, 8; AA 17, 0, 7).

## Decided

- The outputs under `.git/wp8.05/` are now this run's (`kit.json`, `frames.json`, `c3.json`, `exact.json`, `kit/shots/`);
  the first run's are in `before-walk/`. The clips in `clips/` predate `b89bcc2`: item 9 shoots them again
  (`clips.py`) where a digest card shows the map's strip or readout.

## Open

The question handed back, verbatim: "How should the map of the mesh tell protein from membrane for a reader who
cannot see colour well?", with the options "Name each material on the map (Recommended)", "Name the material under
the pointer and the probe" and "Carry it to the Physics package as an open item".

## Next

Read the author's answer in your prompt.

- **Name each material on the map:** in `src/nanopnp/gui/web/plane.py`, have `physics_plane` add, where the plane
  draws its mesh, a `labels` layer with each material's name at a point inside its region (beside `_labels`); add the
  assertion to `tests/tier1/test_gui_scenes.py` or the map's test; run `uv run pytest tests/tier1/test_gui_scenes.py
  tests/tier1/test_gui_views_map.py`; read the mesh map with `/np-gui render`; set REV-8.05-1 `fixed`, row 1.4.1 of
  `docs/design/audit/wp8.05-criteria.md` to pass (40 pass, 0 fail) and `marks.K4.met` true; tick item 8; commit as
  `fix: name the mesh map's materials (WP8.05 item 8)`; hand back `REVIEW` with `effort: medium` on that diff
  (§8.2.58 BH1), `land: yes`.
- **Name the material under the pointer and the probe:** the same, with the search in `web/plugins/views/map/view.ts`'s
  `hover` and the probe's readout as REV-8.05-1 says, and the map's test.
- **Carry it:** set REV-8.05-1's `ruling` to the author's word and the package WP8.06; tick item 8 with K4 recorded
  as not met; go on to item 9.
