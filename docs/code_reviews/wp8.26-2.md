# Code review wp8.26-2: Meso's outline editor and charge probe, the package's review

2026-12-21 · PR #935, base `e85e28e`, head `cf4a47a` · scope: `git diff e85e28e...cf4a47a`, against the plan
[`docs/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md`](../plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md),
VER-117 (a) to (o), VER-107 (i), VER-103, QR-13, QR-16 and its NOTE, FR-07, FR-08, FR-13, §5.2.1 step 4 (criterion
18), WB-128, WB-129, RUL-8.26-1 to RUL-8.26-3 and the ledger's lines 4.2-1, 4.2-3 to 4.2-8 and 4.2-10 to 4.2-13 ·
reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt's three leads · status: completed. The plan's review
is [`wp8.26.md`](wp8.26.md); REV-8.26-1 to REV-8.26-3 stay open for the author and are not repeated here.

Checks run: `geometry/contour.py`'s `smooth_vertices`, `isolines` and `snap_to_lines`, `geometry/profile.py`'s
`vertices_from_text` and `plot/data.py`'s `ResidueCharges.probe` read against D3, D4, D7, D9 and VER-117 (a) to (e);
`suites/meso.py`'s `select`, `shift`, `tool`, `paste`, `_reasons`, `_reshape`, `_step`, `_hold_outline`, `_edited`,
`_poll_render` and `_MesoForm`'s View section, `gui/web/meso.py`'s `places`, `isolevel_lines`, `start_render` and
`cancel_render`, `gui/render.py`'s steps and `drain`, `scenes.py`, `plane.py` and the page's `gestures.ts`,
`view.ts`, `furniture.ts`, `chrome.ts`, `table/view.ts` and `frame/commands.ts` read against D2, D5, D6, D8, D10 to
D12; the umbrella's inverse-length weights checked to leave an unevenly spaced straight run fixed and to equal
`taubin`'s on an even loop; every new test read against the test scope. Each lead was reproduced where a test could:
a copy sorted by r read back scrambled on the reviewed head; a stopped drawing's View section listed no action.
Tests run: `tests/tier1/geometry/test_contour.py`, `tests/tier1/structure/test_meso.py`,
`tests/tier1/gui/test_gui_meso_side.py`, `test_meso_charge.py`, `test_gui_scenes.py` and `test_gui_history.py` (186
passed before the drops), and, after `uv run just web`, the browser tests of VER-117, VER-107 and VER-103 in
`tests/gui/views/test_gui_views_map.py` and `tests/gui/suites/test_gui_meso.py` (41 passed). No benchmark, no gate,
no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 to 3 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/plugins/views/map/gestures.ts:169`; specification axis (QR-16's NOTE; VER-117 (k)) | The hunt's lead. `keyAction` read the brackets by `event.code` before the zoom keys, so on German, Spanish and Italian layouts, where `BracketRight` types `+`, the + key chose the next vertex on every map instead of zooming, and Shift on it extended a run. Confirmed by reading | Fixed in `bf7c0d2`: `[` or `{` and `]` or `}` are read by `event.key`, Shift deciding between choosing and extending; the item's outcome says so. VER-117 (k)'s browser tests pass |
| 2 | Important | `src/nanopnp/geometry/profile.py:418`; specification axis (D7; VER-117 (d), (l); WB-128) | The hunt's lead. *Copy CSV* copies rows as shown, and a sort of *Vertices* is kept for the tab, so a sorted copy pasted back placed the vertices in r or z order, a self-crossing loop, breaking D7's "the table's own copy reads back". Confirmed by a test | Fixed in `bf7c0d2`: rows that all carry a vertex's number are placed in its order, ties as pasted; rows of two numbers keep their order. VER-117 (d)'s test reads a copy as listed and sorted by r; the guide, the changelog and item 1's outcome say so |
| 3 | Important | `src/nanopnp/gui/workbench/suites/meso.py:1282, 1842`; specification axis (D12; VER-117 (j)) | The hunt's lead. A drawing whose child died unanswered was said stopped, but *Cancel drawing* showed only while the child ran, and `start_render` kept the dead record, so the layer could not be drawn again until the server restarted. Confirmed by a check run against the module's fixture | Fixed in `bf7c0d2`: *Cancel drawing* also stands beside "The drawing stopped before it finished.", dropping the record, so the layer chosen again draws anew; nothing restarts it unasked, as D12 decides. Item 6's outcome and the changelog say so |
| 4 | Important | `tests/tier1/gui/test_meso_charge.py:358`; physics and numerics axis (a test passing for the wrong reason; VER-117 (j)) | `test_ver117_j_a_drawing_killed_after_a_step_is_said_stopped_and_not_restarted` called `start_render` only where no drawing was on disk, and the module's earlier tests write one, so "not started again" was asserted as `process == process`; and `start_render` keeps any record while the drawing exists, whatever its child did. Confirmed by reading | Fixed in `bf7c0d2`: the drawing is moved aside for the test and put back, `start_render` is called always, and a process it might start is ended |
| 5 | Minor | `docs/guide/plugins.md:267`, `changelog.d/wp8.26.md`; standards axis (`.claude/rules/user-docs.md`, verify against live code) | `ViewRef.beside` gained `tab` in the plugin interface (`workbench-api.d.ts`, item 9's outcome), but the plugins guide still listed `right` or `down` and the changelog's interface line left it out | Fixed in `bf7c0d2` |
| 6 | Minor | `src/nanopnp/gui/workbench/scenes.py:1682`; standards axis (§8.4.2) | `marks`' docstring gave a tool as `{id, label, icon, held}`, leaving out `clipboard`, which *Paste vertices* sends | Fixed in `bf7c0d2` |
| 7 | Minor | `src/nanopnp/geometry/contour.py:419`; specification axis (the plan's item 1) | Item 1 says a closed line of `isolines` does not repeat its first point; the code keeps the repeat, so the closing edge is drawn and snapped to, which the docstring and VER-117 (b)'s test state. The code is right; the plan was silent on the change | Fixed in `bf7c0d2`: item 1's outcome records it |
| 8 | Minor | the plan's Verification row for `tests/tier1/gui/test_meso_charge.py`; specification axis | The row names "the probe on the walked charge", which the file does not test; VER-117 (h)'s probe is tested on `pore`'s walked charge in `test_gui_meso_side.py`, so a second test would repeat it | Fixed in this commit: the Verification's outcome says where (h) is tested |
| 9 | Minor | `tests/gui/views/test_gui_views_map.py:1019`, `tests/tier1/gui/test_gui_meso_side.py:232, 323`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1) | `test_ver117_k_a_tools_tooltip_the_pointer_shows_hides_on_escape_with_the_focus_elsewhere` (the walk's WCAG 1.4.13 fix), `test_ver117_g_vertices_marks_the_selection_picked` and `test_ver117_f_align_is_held_with_one_vertex_selected` test the workbench's display or a refusal that enforces no numerical or physical gate; neither VER-117 nor the plan's rows name them | Fixed in `a22c68b`, in its own commit; the walk's record no longer names the first |

## Checked and found true

- **Smoothing (D3; VER-117 (a); §5.2.1 step 4).** `smooth_vertices` is `taubin`'s λ|μ loop with stage 4's constants,
  a Jacobi update over the selected vertices alone with each neighbour weighted by one over its edge's length, read
  again each half-pass; on an even loop the weights are equal and the update is `taubin`'s, and on a straight run the
  weighted mean is the vertex itself, so an uneven run stays where it stands. A zero edge at a selected vertex refuses
  before any division. The decay test's (1 − λ)(1 − μ) per pass is the operator's eigenvalue for an isolated vertex.
- **The isolines and the snap (D4, D10; VER-117 (b), (c), (i)).** `isolines` makes `extract_loops`' contour call with
  the same connectivity and placement and refuses nothing; `snap_to_lines` takes the second end of
  `shapely.shortest_line` to the lines' union and refuses none. *Snap to isolevel* reads stage 3's stored mean at the
  model's isolevel, held with "Build the density first." or "No contour at this isolevel."; the map's isolevel layer
  is the same lines' segments, cached by the artefact's hash and the level.
- **The probe (D9; RUL-8.26-3; WB-129; VER-117 (e), (h)).** `probe` sums `q_i volume_density` within `REACH_WIDTHS`
  at |r|, signed densities by residue; the shares are magnitudes over their sum, so they lie in 0 to 1 and sum to 1
  with *Others*; `at` is its first rows. The mark's `value` is None and its text the density in e nm⁻³; *Residues at
  the probe* lists five keyed rows and a keyless *Others*; linked, the first residue is picked.
- **The selection and the tools (D2, D5, D6; RUL-8.26-2; WB-128; VER-117 (f), (g)).** Spans go the shorter way round,
  ties forward; a box includes its edges; a write or step that changes the count leaves the chosen vertex alone
  selected, a paste its rows; every reshaping tool is one `ProfileEditor.replace`, one step of the history; *Delete*
  keeps three vertices; a run across the first vertex is pasted after the rest. The form keeps *Measure*, the name,
  *Discard edit*, *Save edit* and the typed r and z.
- **The places, the marks and the faults (D8, D11, D12; VER-117 (i), (j), (m)).** *Constriction*'s window runs from
  r = 0 to 2 nm past the edited loop's least-r vertex and 2 nm either side in z; a vertex's half-side is 0.35 times the
  median on-screen edge, within 2 to 5 px, its reach 3 px more; the drawing posts its four steps, `answered` is set by
  the answer alone, and *Cancel drawing* terminates and drops the record. The four labels read as D12 says.
- **The specification.** QR-16's NOTE and VER-107 (i) are amended with item 8, as RUL-8.26-2's holds name.
- **The tests kept.** No tolerance moved and no test was skipped. The other new tests test VER-117's oracles, the
  plan's D1 browser checks (ledger 4.2-1 and 4.2-7) or the plan's verification rows.
- **Physics and numerics.** The diff changes no form, flux, boundary condition or solver tolerance; its numbers are
  the library's geometry and the charge kernel's existing sum.

## Follow-up: the interface's `tab` fixes

2026-12-21 · head `9e0d2fbe` on base `6575c77f` · scope: `git diff 6575c77f...9e0d2fbe` (`9ee0c4e4` and
`1a1371a4`; `9e0d2fbe` logs the measures alone), VER-101 (h), WB-128 and the plan's item 9 · reviewer:
`np-reviewer`, Opus 5.5, effort medium, no hunt (§8.2.58 BH1) · status: completed.

Checks run: `cmp` of `web/src/workbench-api.d.ts` and `examples/plugin/src/workbench-api.d.ts` (equal by bytes, as
VER-101 (h)'s `test_ver101_h_the_examples_interface_file_is_the_workbenchs` asserts); `ViewRef(beside="tab")`
built and dumped, and `beside="up"` refused, through the library. No test run beyond these: the diff changes a type
copy and one `Literal`, and VER-101's browser suite needs the built front end. No benchmark, no gate, no `--nightly`.

No findings.

### Checked and found true

- **The example's copy (`9ee0c4e4`; VER-101 (h)).** The copy now carries `beside?: "right" | "down" | "tab"` and its
  sentence, byte for byte the workbench's file, so the example builds against the interface the workbench serves.
- **The Python view reference (`1a1371a4`; WB-128).** `ViewRef.beside` takes `tab`, matching the TypeScript
  interface and `openViews` in `web/src/frame/commands.ts`, which opens a `tab` view in the area of the view named
  before it and brings that view forward again; the docstring says the same. Nothing in `src/` builds a `ViewRef`
  with `beside`, so no caller changes; the plugins guide and the changelog already name `tab` (finding 5).
- **Physics and numerics.** The diff touches no form, flux, boundary condition, gate or tolerance.
