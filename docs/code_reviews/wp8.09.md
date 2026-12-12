# Code review wp8.09: Meso

2026-12-12 · PR #829, head `37c5aba8` on base `47321281` · scope: the package's diff, `git diff 47321281...37c5aba8`
(83 commits, 109 files), against the plan [`docs/plans/phase-8/wp8.09-meso.md`](../plans/phase-8/wp8.09-meso.md),
VER-107 (a) to (n), VER-102 (n), (o), VER-103 (n) to (p), VER-106 (m), VER-51, VER-58, VER-59, VER-60, QR-13, QR-16
and its NOTE and Appendix A row, ADR-004's *Plugins*, IF-09, FR-31, FR-33, FR-34, WB-93 to WB-97, RUL-8.09-1 to
RUL-8.09-5, REV-266, REV-8.08-2, REV-8.09-2, REV-8.09-3 and REV-274's points 2 and 4 · reviewer: `np-reviewer`,
Opus 5.5 at high effort, with the session's `/code-review` hunt (8 findings) as input · status: completed.

Checks run: `uv run pytest -n 4 --dist loadfile` over `test_contour.py`, `test_charge_deposit.py`,
`test_charge_kernel.py`, `test_derived_dielectric.py`, `test_meso.py`, `test_meso_charge.py`, `test_gui_assess.py`
and `test_gui_screens.py` after the fixes (96 passed, the browser tests skipped there), then `test_gui_meso.py` and
`test_gui_screens.py -k "meso or Meso or charge"` with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243
by `NANOPNP_CHROMIUM`, on the front end built by `uv run just web` (86 passed in 228 s); `ruff` and `mypy` over the
files changed. No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 8 are the hunt's findings, in its order; 9 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/meso_tools.py:989` | Axis 2 (WB-44: the classic pane keeps *One subunit* until WP8.13, RUL-P8.3-4). `_MesoPane.scene_url`, moved onto `meso.MesoLook`, dropped `query["subunit"] = "0"` for a ring; `bridge.js:offer()` shows the button only where the address carries `subunit`, so the classic Charge map lost it. Confirmed by reading the base's `scene_url` and `offer()` | Fixed (`96cc442f`): the address carries `subunit=0` where `study_side_view` of `meso.held_atoms` names a chain. No test added: the classic pane's wiring is outside the test scope (§8.2.13 N1), and WP8.13 removes it |
| 2 | Important | `src/nanopnp/gui/workbench/suites/meso.py:587` | Axis 2 (RUL-8.09-3, WB-95: a failure *Measure* finds is marked at its place on the edited outline). `_edited` cleared the answer only with no measure running, and *Discard edit…*, *Edit outline* and *Save edit* cleared it but left the measure running, so `_poll_assess` stored the old loop's failures and `failed_places` marked points the held loop no longer has, with "Move the outline at the mark.". Confirmed | Fixed (`96cc442f`): `_Held` counts the edit's changes and a measure records the count it started at; an answer for a loop since left is "The outline changed while it was measured. Measure it again.", which marks no place |
| 3 | Important | `src/nanopnp/plot/data.py:486` | Axis 2 (RUL-8.09-1, WB-93: a residue picked in one view marks its row; D13). `ResidueCopies.among` names a residue by its first copy present in each reader's atoms: `DensityAtoms` reads stage 1's ensemble where the density smears `structure` atoms, `ResidueAtoms` and `ResidueCharges` the protonation. Where the protonation lacks a copy the ensemble holds, Density's rows took one key and `meso.group(…, "density", …)`, the pick and the map's rings another. A doubt as to frequency (PDB2PQR must drop a residue from one chain alone), confirmed as to the code | Fixed (`96cc442f`): `meso.near` names each residue through `residue_atoms().group`, the naming the pick, the rings and the molecule use, in both shells; `among` and its VER-60 test stand |
| 4 | Important | `src/nanopnp/gui/web/meso_tools.py:812` | Axis 1 (the pane's own rule: the first read of the ensemble runs off the loop). `show_near` recomputed the nearest residues through `meso.residues` → `near` → `density_atoms()` on the event loop at each redraw and pick, and `kept` holds 12 reads, so an evicted read parsed the ensemble on the loop. Confirmed | Fixed (`96cc442f`): the pane keeps the list `run.io_bound` read, as before the package, and draws from it |
| 5 | Nit | `src/nanopnp/gui/workbench/suites/meso.py:1452` | Axis 1 (FR-35's NOTE: a refusal names the value). `_float` took `nan` and `inf`: a vertex at r = NaN, an infinite map range, a NaN level. Confirmed | Fixed (`96cc442f`): a value that is not finite is refused, "… is a finite number, not nan." |
| 6 | Nit | `src/nanopnp/gui/web/checks.py:180` | Axis 2 (RUL-8.09-3: what is wrong, with the measured numbers). `extract_loops` carries the first closed span alone, and `_closed_over` said "from z = a to b" where the library names several. Confirmed | Fixed (`96cc442f`): with two spans or more the line says "in N places, the first from z = a to b", from `closed_spans`, which the error already carries; the mark stays at the first span. Carrying every span needs a list in `numbers`, which holds floats: not a small edit, and the count suffices |
| 7 | Nit | `src/nanopnp/gui/web/checks.py:767` | Axis 3 (sign). The atoms take `z ← z − shift_z_nm`, and the words said "moved {shift} down" for either sign: a negative shift read "moved −1.5 nm down". `_positive_spacing`'s `if value` was always true. Confirmed | Fixed (`96cc442f`): `_shifted` words the shift's size, down for a positive shift and up for a negative; the dead branch is gone |
| 8 | Nit | `docs/plans/phase-8/wp8.09-handoff.md:1` | Axis 1 (`CLAUDE.md`, *Git*: the identifier in the body). `47dfff28` and `91cd3a61` carry only the trailers | Refuted: `.claude/workflow/helper.md`, *The hand-off note*, gives the hand-off note's commit as `docs: WP<n> hand-off, <step>`, and both subjects name WP8.09; a workflow record implements no clause. Rewording them would rewrite a pushed branch |
| 9 | Nit | `src/nanopnp/gui/web/molview.py:606`, `plane.py:296`, `suites/meso.py:131`, `:697`, `:748`, `:1399` | Axis 1 (§8.4.2: no docstring on private code). `_cut`, `_failed_layers`, `_Held`, `_poll_assess`, `_poll_render` and `_grids` carried docstrings. Confirmed | Fixed (`96cc442f`): `_cut`'s reason stands as a comment, `_Held`'s as one on its new counts; the rest dropped |

The fix commit is `96cc442f` (1 to 7, 9). No test was outside the test scope, so no test commit. This report is its
own commit. Open: none.

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition, tolerance or gate comparison changes. The outline's
  13 raises and the charge's 14 on a build keep their messages and comparisons, and gain `criterion` and `numbers`
  in the units their names state: `close_and_open`'s island its centroid, already in its message, as `location_nm`;
  the quadrature's three orders and the lattice extent's six widths as the messages state them; the net charge's
  `q_net_e` is `reference_C`, the size `|Q_net|` the gate compares. `wedge_planes` gives `cut_deg` and
  `2·chain_deg − cut_deg`, half a subunit's angle each side of the chain; `_wedge_cuts` keeps for each plane the
  side holding the chain's centre, a 360°/n wedge, and for two chains one half space. `_cut` gives +y with `invert`,
  as the knowledge note records the viewer's turn of its own normal. `grid_of` puts the edges half a spacing outside
  the pixel centres, `ImageModel.extent_nm`'s, either sign of spacing. `CLIP_PERCENTILE` is 90 for the lattice and
  the deployed charge (RUL-8.09-5), `MAP_PERCENTILE` stays 99 for Analysis. The glossary's kernel width is
  `sharpness · radius`, as `density/stage.py` and `charge/kernel.py` compute it.
- **RUL-8.09-3.** `said` takes a case by its criterion and, where cases share one, by the number only it
  `carries`; a raise lacking a number its words need keeps the library's message. The charge's twelve checks link
  no form field; the lattice spacing names `charge.smearing.grid_spacing_nm` in the file.
- **RUL-8.09-1, RUL-8.09-2, RUL-8.09-4, RUL-8.09-5.** *Residues* is one `views:table` per tool, its note where it
  has no row; the wedge's line stands under the overlay's rows while *One subunit* and an overlay are on; the
  properties pane's one status and `BESIDE_MIN_PX` hold in `Properties.tsx` and `commands.ts`; the map range's
  hint names the percentile.
- **D1, the move.** `gui/web/meso.py` holds the shared logic and imports no NiceGUI; `meso_tools.py` and `pages.py`
  call it. The moved `representation`, `plane_note`, `conservation_rows` and the figures keep their behaviour, the
  figures widened to every one of `ConservationView.figures` (D9). `render.ChargeRequest.store` reads a moved
  project's store first, the record's after.
- **The layering.** `suites/meso.py` imports no NiceGUI and no backend; `physics/` is untouched; `Opened.later`'s
  calls return their topics, which `pump` publishes.
- **The tests.** VER-107's fourteen, VER-102 (n), (o), VER-103 (n) to (p) and VER-106 (m) are the clauses'
  assertions, each separate; the gate tests of `test_contour.py`, `test_charge_deposit.py`, `test_charge_kernel.py`,
  `test_derived_dielectric.py` and `test_gui_assess.py` raise each place and hold its numbers to the record's; the
  edits of existing tests add assertions and weaken none. `test_ver102_m_a_view_named_beside_opens_in_a_second_area`
  is kept on the three-area fixture.
- **The records.** VER-107, VER-102 (n), (o), VER-103 (n) to (p) and VER-106 (m) stand in the specification;
  WB-93 to WB-97 in the design document, WB-49's percentile amended; RUL-8.09-4 and RUL-8.09-5 have their lines in
  the holds file; QR-16's NOTE says all three gaps closed in the rebuilt workbench, its Appendix A row names Meso.
