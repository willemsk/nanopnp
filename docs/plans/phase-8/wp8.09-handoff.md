# WP8.09 hand-off

**Step**: implement, item 10, part way: `meso.states.json` tried piece by piece, the full measure handed back
as `RUN`.

**Done**

- `ab58f38` fix: a moved project's deployed charge is read from its own store
- `464068c` fix: the map's names and probe texts keep to the plot; a fraction's bar names its words once
- `08acfe2` fix: the map keeps its camera while a mark is held
- `dc40937` chore: Meso's states and the served views' measures

**Measured** (the pore's whole project, Chromium 158 on SwiftShader, 1440 × 900)

- `pore.py` without `--residues`: 2 min 13 s, into `<git dir>/wp8.08/pore`, `render_workbench.py`'s cache.
- Outline: 156 vertices, narrowest 1.609 nm at z = −7.075 nm. 74 charged residues of 12 copies.
- Lattice: 132,867 charged cells; 99th percentile 175.0 C/m², 80.1 % of cells under a tenth of it; 90th
  30.7 C/m², 52.8 %; largest 726 C/m².
- The deployed charge draws in about 6 s on a copied project, after `ab58f38`.
- K1, 7 writing states, both themes: 0 of 14 runs failing.
- K3 on residues 100 to 130: 23 of 24 in each theme, *confirm-reset*'s check since rewritten. K11: met.
- P1 on residues 100 to 130: met; Residues' first draw 3,890 ms.
- P2, with the two-line readout since reverted: median 30.2 ms, p95 30.6 ms, met.
- Flaky, passing on a rerun: `test_gui_views_map.py`'s `test_ver103_j_…` (2 of 4 runs), `test_gui_meso.py`'s
  `test_ver107_l_…` (1 of 2).
- C1 on Charge map: 3.8 to 9.6 s, **missed**, timed from the row's press with Mol* loading beside it.
- C2: zoom median 46 ms; the drag began outside the 190 px plot, fixed since.

**Decided**

- `ChargeRequest.store` is read before the record's store. `render.py:_state_path` and `RenderRequest`
  (Analysis) still read the record's alone: a moved project's solve draws no field. Fix it, with a test as
  `test_meso_charge.py`'s, or file it.
- A map name stands on the side of its point with more room, wrapped to it. A density picture's bar says
  "fraction of space filled" in its title, and its ends give numbers alone.
- The map keeps its camera while a mark is held: a press growing the readout had refitted the map.
- P1 moves a molecule alone in its area before it splits it off.
- Change cards for item 11: *Structure* draws the pore at 2.5 pore lengths (`SIDE_DISTANCE`), half the
  view's height; 156 vertices' squares overlap at the fitted zoom.

**Open**

None.

**Next**

1. Read the `RUN`'s log, named in the prompt, and its JSON under `<git dir>/wp8.09/`: `kit.json` (K1, K2,
   K3, K11, P1; `kit/shots/`) and `frames.json` (C1, C2, P2). Look at each `frame-<state>-<theme>.png`. A
   browser here needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` and the
   SwiftShader flags in `NANOPNP_CHROMIUM_ARGS`; `kit.cjs` needs `npm ci` in `.claude/scripts/gui/`.
2. Investigate C1: time `meso/map`'s read and the map's draw apart from Mol*'s load. A cause in Meso's
   code is fixed. A cause in the line's protocol, which counts the other views' load, goes to the author as
   RUL-P7.1-8 says.
3. Fix each fault found. Re-measure the marks the fix touches.
4. Check REV-266's ten points on the shots and record each.
5. Write `docs/design/audit/wp8.09.json` in `wp8.08.json`'s form.
6. Hand back `WORKER` for K4: an `np-reviewer` that walks WCAG 2.2 A and AA over what Meso adds, into
   `docs/design/audit/wp8.09-criteria.md`, as `wp8.08-criteria.md` does.
