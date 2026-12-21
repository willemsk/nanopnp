# WP8.26 hand-off, items 1 to 3

- **Step:** Implement, at the first compaction checkpoint: items 1, 2 and 3 are built and ticked; item 4 is next.
- **Done:** `f215216` feat: smoothing, isolines, snapping and pasted vertices in the library (WP8.26 item 1);
  `74fd734` docs: tick WP8.26 item 1; `d5c142a` feat: the charge probe's density, ranked residues and shares
  (WP8.26 item 2); `2f8eaff` docs: tick WP8.26 item 2; `ed50741` docs: tick WP8.26 item 3, compaction checkpoint;
  `docs: WP8.26 hand-off, items 1 to 3` (this commit).
- **Measured:** `tests/tier1/geometry/test_contour.py` 32 passed; `tests/tier1/structure/test_meso.py` 19 passed;
  the fast static Tier 1 checks (VER-88, VER-61, VER-45) 38 passed in 43 s. In the cancelling case of VER-117 (e),
  −1 e and +1 e 0.05 nm apart probed at their midpoint, the density is under 5 % of the residues' summed
  magnitude.
- **Decided:**
  - `isolines` returns a closed line ending on its first point, unlike `extract_loops`' loops, so that the
    preview draws the closing edge and `snap_to_lines` snaps to it; the plan's item 1 details are corrected.
  - `geometry/contour.py` and `geometry/profile.py` hold no `__all__`, so none was added (plan corrected).
  - `snap_to_lines([])` raises `InvalidValueError` with "No contour at this isolevel.", the held reason D4 names,
    so the server can show the library's own words.
  - `vertices_from_text` splits on commas and whitespace together (`[,\s]+`), strips double quotes from a field,
    takes only the first content line as a header (a line none of whose fields is a number), and treats NaN and
    infinity as not numbers.
  - `ResidueCharges.at` now returns `probe(...)`'s first rows, so it too reads a point at negative r as at |r|
    (it filtered atoms by the signed r before). `ChargeProbe` is exported from `plot.data`.
  - `smooth_vertices` takes `lam`, `mu` and `passes` keywords as `taubin` does, defaulting to stage 4's, and
    refuses an index outside the loop.
- **Open:** None.
- **Next:** The main session lands these commits. The next helper (Opus 5.5 at high) starts
  `/np-implement wp 8.26` at item 4: read `src/nanopnp/gui/workbench/suites/meso.py` (`_Held`, `MesoSide.vertex`,
  `choose`, `insert`, `remove`, `_edited`, `_hold_outline`, `marks`), `src/nanopnp/gui/geometry.py:ProfileEditor`
  and `src/nanopnp/gui/workbench/scenes.py` (`Vertices`, `Marks`, `Writes`), then add `ProfileEditor.replace`, the
  selection and the writes `select`, `shift`, `tool` and `paste`, with the new
  `tests/tier1/gui/test_gui_meso_side.py` built on `tests/tier1/gui/test_gui_history.py`'s `pore_bench` and
  `_meso`.
