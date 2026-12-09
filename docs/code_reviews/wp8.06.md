# Code review wp8.06: Physics

2026-12-09 · PR #796, head `56db877` on base `876f886` (the landed head `afc7c5e`, whose commit after it is `just
land`'s own) · scope: the package's diff, `git diff 876f886...56db877` (41 commits, 106 files), against the plan
[`docs/plans/phase-8/wp8.06-physics.md`](../plans/phase-8/wp8.06-physics.md), VER-104 (a) to (i), VER-102 (j) and
(k), QR-13, QR-16, ADR-004's *Plugins* and *Renderers*, IF-09, FR-31, FR-34, FR-35, WB-75 to WB-79, RUL-8.06-1 to
RUL-8.06-5, REV-255, REV-8.04-1 and REV-8.05-3 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the
session's `/code-review` hunt (8 findings, at high effort on `afc7c5e`) as input · status: completed.

Checks run: `uv run just web` after the fixes (Biome, `tsc --noEmit`, the host's, the plugins' and the example's
builds, 35 bundled packages as before); `uv run pytest` over `test_gui_physics_side.py`, `test_gui_physics.py` and
`test_gui_frame.py` (32 passed), and over `test_gui_viewmodels.py`, `test_gui_scenes.py`, `test_gui_views_others.py`
and `test_gui_screens.py` (167 passed), each with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by
`NANOPNP_CHROMIUM`; `mypy` over `src/nanopnp/gui`; H2's case run on the charged tube's project, a file holding
`electrolyte.trans_concentration_M: -1` and Bias set. No benchmark, sweep, `gate.sh run` or `--nightly`. Line
numbers are the reviewed head's.

## Findings

1 to 8 are the hunt's findings, in its order; 9 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/src/frame/Form.tsx:172` | Axis 2 (VER-102 (j): "a committed value … reaches the plugin's write"; D1). The text box was controlled by `field.value` and called `commit` at each key; a served write lands only when the form is read again, so the box snapped back and wrote each prefix (`wa`, `wal`, … to Wall boundaries, each refused; a blank exposed name refused at once). Confirmed by reading `served.ts`: the form changes only on the next read | Fixed (`187b1a9`): `TextControl` keeps what is typed and commits on Enter or on leaving the box, as a number's box does; the changelog's break of `Field.set` says so |
| 2 | Important | `src/nanopnp/gui/workbench/suites/physics.py:1067` | Axis 2 (WB-78: "a value the schema refuses is said as what it asks"; the refusal shows at its field). `_asked` read every schema error in the context and ignored which value it was about; `_checked_write` checks every leaf of the file. Confirmed on the fixture: a file holding a refused `trans_concentration_M`, Bias set, gave *Value > 0.* at Bias | Fixed (`187b1a9`): `_asked` is used only where the refusal's `case_paths` are the written field or its parent; else the refusal keeps its words, which name the other value |
| 3 | Pre-existing | `src/nanopnp/gui/web/physics.py:618`; `plane.py:1340` | Axis 1 (D8: an empty map says why). `named_fields` and `_conditions_plane` called `case_model` and `role_conditions` unguarded, while `roles()` and `_equations` catch the same failure; the package adds the served `names` read, the Names form and the `conditions` read as callers, which answered a bare 500. Confirmed by reading | Fixed (`187b1a9`): `named_fields` returns no fields, so the read and the form say the study cannot run; the map says "The roles cannot be read" with the reason |
| 4 | Nit | `src/nanopnp/gui/workbench/frame.py:236` | Axis 2 (D7: `target` is the model whose form holds the path). `_named_model` matched the study's model file by its stem alone, where `PhysicsModel._named` compares resolved paths; a study naming `../shared/physics/pnp.yaml` sent its links to the project's own `pnp`. Confirmed | Fixed (`187b1a9`): the target is the project's item whose file resolves to the one the study names, else none |
| 5 | Nit | `src/nanopnp/gui/workbench/frame.py:264`; `fields.py:127` | Axis 2 (`ProblemView.label`: "the path's field as the forms label it"). `label_of` gave *Protein* for `physics.solid_permittivities.protein` and *C Na* for `physics.names.c_Na`, where the forms say *Solid permittivities, protein* and *Name of c_Na*. Confirmed | Fixed (`187b1a9`): `label_of` labels a key of a `materials` field and of `physics.names` as their rows' boxes are labelled |
| 6 | Nit | `src/nanopnp/gui/web/fields.py:146` | Axis 2 (WB-78 leaves out the specification's identifiers, not a plugin's words). `_IDENTIFIER`'s `[A-Z]{2,4}-…\d+` took `(ISO-8601)` and `(UTF-8)`, and `app._call` applies `plain` to every plugin's refusal. Confirmed by running `plain` | Fixed (`187b1a9`): the prefix is one of the specification's and its records' (ADR, AUD, CON, FR, GU, IF, MOD, NUM, OPN, PHY, QR, REV, RSK, RUL, VAL, VER, WB); a bracket of them, and `§` and *section*, still go |
| 7 | Nit | `web/plugins/views/sentence.ts:8` | Axis 2. `sentence()` set an unpaired last `$` as the start of a formula, where the host's `Sentence` keeps it as a sign. Confirmed for the pairing. Refuted for the scenario: an exposed value's name (`[A-Za-z][A-Za-z0-9_]*`, §5.3.1) and a variable's name (`_names_are_names`) are identifiers the schema holds, so no user's name carries a `$` into a cell | Fixed in part (`187b1a9`): `sentence()` pairs as `Sentence` does; the names need no other path |
| 8 | Nit | `web/src/frame/Rail.tsx:125` | Axis 2. A tool row's key `<kind>/<name>#<tool>` split on `#` would misread an item named with `#` | Refuted: an item's name is its file stem, `ITEM_NAME = ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$` (`io/project.py`), which admits no `#` |
| 9 | Nit | `src/nanopnp/gui/workbench/suites/physics.py:441`, `:912`, `:1024`, `:1067`, `:1097`, `:1120`, `:1136`; `plane.py:1319`, `:1389` | Axis 1 (§8.4.2: no docstring on private code). `_Form`, `_equations`, `_refused`, `_asked`, `_symbol_line`, `_typed`, `_exposed`, `_lines_extent` and `_region_alone`, new in the diff, had docstrings. Confirmed | Fixed (`187b1a9`): comments above each |

The fix commit is `187b1a9` (findings 1 to 7 and 9). This report is its own commit. Open: none.

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition, gate or tolerance changes. `terms.py` changes two
  symbols' words and one note's, no LaTeX of a form: `\mathbf{D}` still reads `ε₀ ε_r ∇φ` as PHY-09's row writes
  it. VER-104 (e) compares the plot's table with `plane.electrolyte_chart` at 10⁻¹² relative, a fresh call of the
  library, not the page's own numbers. The Conditions map frames the bounds of its role lines (`_lines_extent`),
  the whole region the roles bound, as D8 asks; a refused study's region is its continuum model built alone.
- **What the tests could pass for.** VER-104 (b) reads the model's file, not the form; (c) holds the file byte for
  byte after *Undo*; (f) counts the map's triangles against the stored mesh; (g) counts MathML per block and per
  condition and an error source as a failure. The side's test counts each `resolve` that `gui/web/physics.py` makes in a read,
  where the shown case and its region are resolved, so a second resolve of the shown case fails it.
- **The test scope (§8.2.13 N1).** `test_gui_physics.py` holds VER-104 (a) to (i) and `test_gui_frame.py`'s new
  tests VER-102 (j) and (k), rows the specification states as tests. `test_gui_physics_side.py` is the plan's
  *Verification* row, approved with the plan, and guards values written to the wrong place in the model's file or
  shown other than the library's; no test is dropped.
- **The layering.** `suites/physics.py` imports `gui/web`'s NiceGUI-free modules, `io`, `physics.registry`,
  `pipeline.checks` and `post.definitions`, and no backend; `physics/` gains no GUI import. `gui/web/physics.py`
  holds the logic both shells call (D5), and `physics_tools.py` draws it.
- **D6 and the writes.** *Shown in*, the pick and *Show mesh* are held by project and model under one lock;
  every write checks `root` against the open project, the map's through `Marks.context`. A range typed at one end
  is held until the other, then written whole.
- **The records.** RUL-8.06-1 to RUL-8.06-5 have their lines in the holds file; WB-75 to WB-79 stand in the design
  document; REV-255 and REV-8.05-3 read `status: fixed`; REV-8.06-1 to REV-8.06-3 read `status: deferred`, to
  WP8.16; the changelog lists each break of the interface, version 0.
