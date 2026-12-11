# WP8.09 hand-off

**Step**: implement, item 10, part way. `meso.states.json` is written and tried, piece by piece; the full
measure is handed back as `RUN`. Items 11 and 12 wait on it.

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
- K3 on residues 100 to 130: 23 of 24 actions in each theme, the miss *confirm-reset*'s check, since
  rewritten; six regions in 33 and 36 presses. K11 on the whole pore: met, 3 tabs, 2 separators, 50 to 58.
- P1 on residues 100 to 130: met; Residues' first draw 3,890 ms.
- P2 on the whole pore, with the two-line readout: vertex 62 dragged, median 30.2 ms, p95 30.6 ms, met. Not
  measured with the camera held in its place; the `RUN` measures it.
- Flaky, each passing alone and on a second run: `test_gui_views_map.py::test_ver103_j_…` (the edge grip not
  found, 2 of 4 runs of the file), `test_gui_meso.py::test_ver107_l_…` (a 120 s wait, 1 of 2).
- C1 on Charge map: 6,365, 3,815, 4,751, 9,554 and 8,776 ms: **missed**. The time runs from the row's press
  and holds three views loading at once, Mol* among them, and the server's map.
- C2: the zoom met at a median of 46 ms; the drag started outside the 190 px plot and moved nothing. Fixed in
  `frames.cjs` since, not measured again.

**Decided**

- `ChargeRequest.store`, the project's store, is read before the one the record names, as
  `gui/web/runs.py` reads a solve. `render.py:_state_path` and `RenderRequest` (Analysis) still read the
  named store alone: a moved project's solved run draws no field. Not fixed. File it as a review item, or fix
  it with a test as `test_meso_charge.py`'s moved-project test does.
- A map name stands on the side of its point with more room, wrapped to it. A density picture's bar says
  "fraction of space filled" in its title, and its ends give numbers alone.
- The map keeps its camera while a mark is held, and fits again once it is let go. A vertex chosen by a press
  made the readout grow, which refitted the map and moved the vertex from under the pointer. Reserving two
  lines for the readout fixed P2 too, but shrank every map; reverted.
- `kit.cjs`: the snapshot holds the form's `actions`. P1 takes `show`, and a molecule alone in its area
  is moved, hidden, shown, then split off. `frames.cjs`: a served `measures.map` (C1 from the row's press) and
  `measures.vertex` (P2 on a vertex no other lies within 8 px of). `shoot.cjs`: a write may be `unless`.
- *Structure* draws the pore 2.5 pore lengths away (`molview.py:SIDE_DISTANCE`), filling about half the
  view's height. Kept as it is, and put to the author as a change card in item 11.
- A loop of 156 vertices draws its squares over each other at the fitted zoom. That is a card, not a fault.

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
