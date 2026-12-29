# Code review wp8.27-2: Continuum and Physics, a second pass, the package's review

2026-12-21 · PR #949, base `54d5fed`, head `9558a19` · scope: `git diff 54d5fed...9558a19`, against the plan
[`docs/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md`](../plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md),
VER-118 (a) to (p), VER-111 (a) and (b), VER-105 (e), VER-104 (b), FR-10, FR-16, FR-39, FR-45, PHY-10, CON-10, QR-12,
QR-13, QR-16, WB-130, WB-131, RUL-8.27-1 to RUL-8.27-3, RUL-8.22-4, REV-8.30-2 and REV-8.14-2 · reviewer:
`np-reviewer`, Opus 5.5, with the `/code-review` hunt's two leads · status: completed. The plan's review is
[`wp8.27.md`](wp8.27.md); REV-8.26-3's chore stays open for the author and is not repeated here.

Checks run: `mesh/quality.py:worst_elements` read against D3 and VER-118 (a); `plot/data.py`'s `_wall_parts`,
`correction_curves`' `wall_factor` and `muted_curves` read against PHY-10, D10 and `FittedCorrection.evaluate`, so
that a correction built with its concentration part off gives f^w(d̄) alone, floored at d = 0, and `none` gives 1;
`plane.py`'s `electrolyte_chart`, `quality_chart`, `quality_picks`, `band_key`, `parse_band`, `mesh_worst`,
`_mesh_layer`, `region_handles` and `handle_value` read against D2 to D4, D8 and D10, the bars' keys checked to come
from the same `arange(11) / 10` edges as `quality_histogram`'s, and the worst windows from `element_sizes_m`'s
longest edge; `suites/physics.py`'s parameter-set writes, presets, folding, picks, names and unverified marks,
`gui/web/physics.py`'s `unread`, `unread_section`, `own_sets` and `own_set`, `history.py`'s `tracked` and
`step_of`, `served.py`'s `Exposing`, `io/models.py`'s ranges, `app.py`'s tab header, `suites/continuum.py`, and the
page's `Form.tsx`, `server.ts` and `map/view.ts`, against D2 to D14 and the cited clauses; the guide's new
paragraphs against the live code and `.claude/rules/user-docs.md`; every new test against the test scope. Each lead
was reproduced: a range `[5, null]` on `charge.ph` (schema bounds 0 to 14) read back as 5 to 14, and `[14, null]`
and `[null, -1]` as the inverted 14 to 14 and 0 to -1, with no refusal. Tests run: `tests/tier1/gui/
test_gui_physics_side.py`, `tests/tier1/api/test_models.py`, `tests/tier1/gui/test_gui_history.py` and
`tests/tier1/validation/test_error_base.py` (136 passed with the fixes, 126 after the drops). No benchmark, no gate,
no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 and 2 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/physics.py:445, 457`; standards axis (QR-12's "never a plausible wrong answer" read for the server; WB-130) | The hunt's lead. `_add_set` read `source.read_bytes().decode("utf-8")` before any check, so a typed path that does not exist, or a file that is not UTF-8, raised `FileNotFoundError` or `UnicodeDecodeError`, which `_call` answers as HTTP 500 with the type's name alone; `inputs.add`'s "is not a file" refusal never ran. `_clone` read its source the same way. Confirmed by reading | Fixed in `0af13f9`: `_set_text` reads both, refusing an unreadable file or one that is not UTF-8 text at the field |
| 2 | Important | `src/nanopnp/io/models.py:287` (`_range`) and `:238` (`exposed_values`); specification axis (§5.3.1's NOTE on exposed values; VER-118 (l)) | The hunt's lead. `_range` checks `low < high` only where both ends are written, and `exposed_values` then fills the open end from the schema's bound, so an end written alone past the bound at the other end gave an inverted range. Item 5 made a single typed end a write, so a user reaches it by typing one end. Where the model holds a value it was refused as "outside its range 5 to 1"; where it holds none it was taken. Confirmed by a check | Fixed in `0af13f9`: the ends, the open one filled, are refused unless increasing, naming the range; the NOTE says so in `58bf73b` |
| 3 | Minor | `src/nanopnp/gui/workbench/suites/physics.py:459`; standards axis (WB-130) | `_clone` passed `f"name: {stem}"` to `re.sub` as a replacement template, so a stem holding a backslash would be read as a group reference; and the copy was written unchecked, so a stem YAML cannot hold after `name: ` (such as one with `: `) wrote, and chose, a set that does not read, which `own_sets` then leaves out of the choice and the history | Fixed in `0af13f9`: the name is replaced as a literal, and the copy is read by `parse_corrections` before it is written, refused in the reader's words |
| 4 | Minor | `web/plugins/views/map/view.ts:85`; standards axis (§8.4.2) | `isPickAnswer` and its doc comment were inserted between `hintOf` and its own doc comment, "The map's keys in words…", which then described nothing | Fixed in `0af13f9` |
| 5 | Minor | `tests/tier1/gui/test_gui_physics_side.py:383, 753`, `tests/gui/suites/test_gui_physics.py:764`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1) | `test_ver118_l_the_status_says_nothing_of_a_study_that_uses_the_model` tests a sentence removed; `test_ver118_g_a_shipped_set_shows_no_text_and_refuses_one` tests a field's absence and a refusal that enforces no numerical or physical gate, the shipped file being unreachable by the write in any case (`own_set` is None); `test_a_form_stands_its_labels_above_their_boxes_exactly_where_one_beside_would_be_cut` tests a layout that no clause states yet: REV-8.26-3's chore writes its WB row and extends the kit's `cut` mark to a label, which is the measure the walk owns. Neither VER-118 nor the plan's rows name them | Fixed in `764808d`, in its own commit |
| 6 | Doubt, low | `web/src/platform/server.ts:36`; specification axis (D13; VER-118 (l)) | A browser's *Duplicate tab* copies the tab's session storage, so a duplicated tab sends the same `X-Nanopnp-Tab` and shares its pick, shown study and *Show mesh* with the tab it came from. D13 chose session storage, and telling a duplicate apart needs a handshake between tabs (a `BroadcastChannel` claim on load), more than a small edit | Left to the author. *Recommendation:* accept it as the plan's choice and say it in the guide's line on tabs, or give a later package the handshake |
| 7 | Doubt, low | `src/nanopnp/gui/workbench/history.py:291`, `src/nanopnp/gui/web/physics.py` (`own_set`, `_own_sets`); physics and numerics axis (none; cost only) | `History.tracked` calls `own_sets`, which reads and validates every `inputs/*.yaml` at each snapshot, twice a write, and Electrolyte's form calls it twice a read. `_parse` caches by text, so the cost is each file's read and a model validation; a project holding large outline edits in `inputs/` pays it on every write | Left to the author. *Recommendation:* none now; key a cache by each file's size and time should a project's writes slow |

## Checked and found true

- **The worst elements (D3; VER-118 (a); QR-12).** `worst_elements` is `lexsort((arange, minimum(sicn, gamma)))[:n]`,
  so ties break by index and an n above the count gives every element. `mesh_worst`'s window is centred on the
  centroid with a half-side of three longest edges, at least 0.5 nm, r clipped at the axis, as D3 and item 2 give.
- **The wall factor (D10; PHY-10; VER-118 (b)).** `_wall_parts` builds each correction with its concentration part
  off, and `FittedCorrection.evaluate` then multiplies 1 by the wall form at the floored distance alone, so the factor
  reads no driver: the same bit for bit at any concentration. A wall part off, or `none`, gives 1, which the chart
  leaves out; equal curves are grouped by `array_equal` only within the applied or the faded set. The curves against
  the driver keep `model.evaluate(x, FAR_FROM_WALL_NM)`. Stage 8's figure keeps its product, as the plan leaves it.
- **The quality chart (D2; VER-118 (c)).** Both measures are drawn whatever the colouring, each bar a marker at its
  centre keyed `<measure>:<low>,<high>` from the histogram's own edges; `_mesh_layer` outlines the band's measure in
  any colouring and an element alone where no band is; the band and the element clear each other.
- **The centre's grip (D4; WB-87; VER-118 (d)).** `handle_value` gives the centre plus δ, to 0.01 nm, of any sign; the
  region is drawn in its own frame, so the membrane stays at z = 0; an idealised pore holds the value and has no
  grip. The page steps a relative grip from its drawn place (`HandleMark.relative`).
- **The mesher (D5; CON-10; VER-118 (e)).** `_option_held` calls `importlib.util.find_spec` alone, which imports
  nothing; the test drops `gmsh` from `sys.modules` before the read, so its absence after is the read's.
- **REV-8.30-2 (D5; VER-118 (f)).** The test reads each `RegionGateError`, `WallSizeGateError` and
  `MeshQualityError` call in `geometry/*.py` and `mesh/*.py` by `ast`, `shapes.py` included, placeholders as `x`, and
  matches both ways against those three classes' entries alone.
- **The parameter set (D6, D7; RUL-8.27-2; WB-130; VER-118 (g); VER-111 (a)).** A change of set moves each
  correction whose own model named the earlier set in the same `set_values`; a text is checked by
  `parse_corrections` and written whole, or refused with the file left; `tracked` adds the own sets alone, and
  `step_of` leaves out a file under `inputs/` absent before the write, so a clone stays through its undo.
- **Muting (D8; RUL-8.27-3; WB-131; VER-118 (i)).** `unread` counts a correction's leaf unread where its `model` is,
  so Steric flux folds under `pnp-ns`; `unread_section` reads an empty list as read; a part beside `none` is drawn
  off and held; a correction not applied is drawn from `for_model(parameter_file)` faded and named "not applied".
- **Picks, names, ranges, tabs, unverified terms (D11 to D14; FR-45; VER-118 (j) to (m)).** `solid:<name>` is kept
  only for a solid of the model, apart from the boundary `membrane`; `_picked_field` answers as D11 lists; the names'
  fallback builds the model from its own block at the stand-in salt with its own switches; a single end is written
  as `[low, null]` or `[null, high]`; `Context.tab` keys Physics' shown state; a block names its own and its joined
  terms whose `verified_by` is empty, and a hidden term in force is listed under *Terms not verified*.
- **REV-8.14-2 (VER-104 (b)).** `FieldRow` keeps a refusal and its text until the value's JSON text differs from the
  one refused at, or over the read of its own last write; `TypedControl` keeps typed text unsent, or while its commit
  is out or refused.
- **Prose.** The guide's new paragraphs name no identifier and match the code; every new public symbol has its
  docstring; the refusals name no identifier.
