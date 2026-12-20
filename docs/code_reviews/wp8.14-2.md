# Code review wp8.14-2: the structure's layers and Molecular's second pass, the package's review

2026-12-20 · PR #926, base `711c953`, head `7caf948` (reviewed at `069f7b8`, whose two later commits are a hand-off
note and `chore: log the measures`) · scope: `git diff 711c953...7caf948`, against the plan
[`docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md`](../plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md),
VER-116 (a) to (s), VER-104 (b), WB-49, WB-109, WB-125, WB-126, PHY-16 step 3's NOTE, PHY-20, FR-32, FR-37, FR-38,
FR-43, IF-04, QR-13, QR-16, CON-07, §5.3.1's owners, §5.3.5's NOTEs, RUL-8.14-1 to RUL-8.14-6, the ledger's 4.1-1 to
4.1-7, 4.1-9 and 4.1-10, REV-240, REV-242, REV-243, REV-265 and REV-274 · reviewer: `np-reviewer`, Opus 5.5 at
high, with the `/code-review` hunt's four leads · status: completed. The plan's review is [`wp8.14.md`](wp8.14.md).

Checks run: `structure/orient.py`'s split read against D4 and the old `orient_pore` (the shift
`target − R·c` against `(x − c)·Rᵀ + target`, the float32 write and the restored positions); a PDB of the deposited
2WCD with its element columns cut away prepared by `orient_pore` with a typed and with an estimated axis on the
base and on the head; `charge/titration.py` against PHY-16 step 3's NOTE (the acid's `−1/(1 + 10^(pK − pH))`, the
base's `1/(1 + 10^(pH − pK))`, `Q_fix` from `_group_state` at the header's pH, the groups left out);
`net_charge_change` against `_check_pins`, `apply_edits` and `check_edits`, with a state edit and a charge edit of a
LEU of the protonated fragment; `residue_rmsf_nm`, `structure/fetch.py`, `ProjectModels.set_values`, `layers` and
`set_layers`, the project file's `Layer`, `OWNERS`' move of `charge.dielectric_transition_nm` and §5.3.1's sentence,
Meso's `chi` drawing and its notes, `gui/web/layers.py`, Charge edit's `net_changes` and `_in_hand`, Prepare's
`_take`, `_source`, `_fetch` and `_unlinked`, Physics' `_material`, and the molecule view's kept blobs; every new
test read against the test scope; prose in code and user pages against §8.4.2 and `user-docs.md`
(`user_docs_lint.py`: no finding). Tests run: `tests/tier1/structure/test_structure_axis.py`,
`tests/tier1/structure/test_structure_fetch.py`, `tests/tier1/charge/test_charge_titration.py`,
`tests/tier1/charge/test_protonation.py`, `tests/tier1/gui/test_gui_molecular_side.py` and
`tests/tier1/cli/test_cli.py` (147 passed, 1 skipped, after `6a53375` and the drop), then the two charge files
and the side file after `ba7adb8` (77 passed). The browser suite was not run. No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 to 4 are the hunt's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/charge/edits.py:419`; specification axis (D9; VER-116 (l)) | The hunt's lead. `net_charge_change` indexed `_CHARGED_STATE_E[edit.parent]` for any state edit, so a state edit of a LYS or a LEU, which Charge edit's form offers and stages, raised `KeyError` past `net_changes` (which caught `EditError` alone), and the form failed to read until the edit was changed; a staged edit of that kind failed the list's rows too. Confirmed with a LEU of the protonated fragment | Fixed in `6a53375`: a state edit of a residue outside `STATE_RESIDUES` is an `EditError`, which the form says in place of the numbers |
| 2 | Important | `src/nanopnp/charge/edits.py:416`, `src/nanopnp/gui/web/molview.py:295`; specification and physics axes (a plausible wrong number; VER-116 (l); FR-38; §5.3.1) | The hunt's lead. The form foretold a change for edits the build refuses: a charge edit of a residue with no titratable group (`+12 e` for an ALA), an edit that repeats a kind the residue holds or mixes a state with a charge, and, found on review, a state edit on a protonation built from a PQR file, with `titration: none` or off CHARMM. Confirmed | Fixed in `6a53375` (the group, the residue's state and the clash, refused as `check_edits` refuses them) and `ba7adb8` (the protonation's settings, read from the table's header) |
| 3 | Important | `src/nanopnp/structure/orient.py:354`; specification axis (D4; VER-116 (a)) | The hunt's lead. `read_pore` read `protein.elements` at once, where the old `orient_pore` read them only for the channel's axis, so a PDB with no element columns, which prepared on the base with a typed or an estimated covariance axis, raised MDAnalysis's `NoDataError` in the library, the save and Prepare's view. Confirmed by running both | Fixed in `6a53375`: `PoreAtoms.heavy_a` is read on first use, by the channel's axis alone |
| 4 | Important | `src/nanopnp/gui/workbench/suites/molecular.py:433`; specification axis (D4) | The hunt's lead. `placed` caught only the library's errors around `draft_placement`, so a reader's `ValueError` (MDAnalysis's `NoDataError` among them), `OSError` or gemmi's `RuntimeError` failed *Orientation*'s scene where D4 says a refused draft shows its message. Confirmed by finding 3's file | Fixed in `6a53375`: those errors are the scene's reason too, as `MolecularModel.chains` already treats them |
| 5 | Minor | `src/nanopnp/gui/workbench/frame.py:976`, `src/nanopnp/gui/workbench/suites/molecular.py:1068`; standards axis (prose in code, §8.4.2; `.claude/rules/python.md`) | Two docstrings cited WB-126 in prose | Fixed in `b0c00db` |
| 6 | Minor | `tests/tier1/structure/test_structure_axis.py:925`, `tests/tier1/structure/test_structure_fetch.py:114`, `tests/tier1/gui/test_gui_molecular_side.py:508, 571, 856, 881`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1; N3) | Six tests test refusals that gate no number (a chain the file lacks, a bad end, another file under the fetched name, a draft's refused registration) or the workbench's wording and layout (*Cut* on the strip and none in View's form, *Built*'s lines, a PQR model's note); neither VER-116 nor the plan's verification rows name them. The cut itself stays gated by VER-106 (m) | Fixed in `a76ea9f`, in its own commit |

## Checked and found true

- **The placement (D4; VER-116 (a)).** `placement` returns `R = _onto_z(axis)` and `shift_a = target − R·c`, so
  `x·Rᵀ + shift_a` is the old `(x − c)·Rᵀ + target` in float64 before the float32 write; the registration anchor
  selects C-alphas by residue number as `select_atoms("resid a:b")` did; `orient_pore` restores the group's
  positions after writing, so a cached `PoreAtoms` is not moved by a save; the record equals the old one field by
  field. The view's `transform` is the rotation in column-major order with the shift in Å.
- **The averaged net charge (D10; PHY-16 step 3's NOTE; VER-116 (c)).** Each included group adds its fraction less
  `_group_state`'s whole charge at the header's pH, so the curve at `pH₀` rounded is `Q_net` and the fractional
  curve differs by the fractions alone; a group of an edited residue, an `unapplied` residue or a NaN pKa is held,
  frame by frame; a table with no group or no pH returns `q_net_e()` at every pH. The plot's markers stand on the
  frames' mean curve at each group's mean pKa; no solve reads the curve.
- **The net charge's change (D9; VER-116 (d)).** A state edit's held state is read as `_check_pins` reads it, both
  ring protons for a charged histidine and the patch's proton for a neutral acid; a charge edit counts each
  chain's copy; each listed edit counts after those before it.
- **The variation (D3; VER-116 (b)).** `residue_rmsf_nm` averages the squared distance over the residue's
  non-hydrogen atoms and the frames before the root, in float64, and the colours run on viridis from 0 to the
  largest.
- **The fetch (D7; VER-116 (e)).** The ID is checked before any request; a 404, an unreachable server and a body
  that is no whole gzip each leave no file; the download is staged and replaced whole; no new dependency.
- **The project file (D2, D5, D11; VER-116 (f), (g), (o)).** `set_values` applies `set_value`'s checks to each
  path and checks the model once; `layers` is carried by a rename and dropped by a deletion; `Layer` refuses an
  unknown part and an opacity outside 0.1 to 1. `charge.dielectric_transition_nm` is the continuum model's in
  `OWNERS` and in §5.3.1's owners sentence, in the same change.
- **Meso's dielectric (D11).** The `chi` drawing is keyed by record and quantity, starts nothing where the
  charge's record holds no `eps_r`, writes `chi.elements.npz` beside the charge's file, and draws on a fixed scale
  from 0 to 1.
- **The permittivities (D12; RUL-8.14-2; VER-104 (b)).** `_material` reads a text by `number_typed`, so `4` stands
  as 4.0 and `-2` meets the schema's refusal, which both tests now require by its words.
- **The holds file.** `wp8.14-….holds.yaml` still names WP8.14's items as open; WP8.24's record shows the same after
  its delivery, so this follows the project's practice and is not a finding here.
- **The tests kept.** No tolerance moved and no test was skipped; the other new tests test physics, numerics, a core
  mechanism of the workbench that VER-116 names, or are thin smoke tests of an entry point.
