# Code review wp8.23-2: the plugin interface opened, the package's review

2026-12-17 · PR #896, head `41b9a42b` on base `b52dd6ab` · scope: `git diff b52dd6ab...41b9a42b` against the plan
[`docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`](../plans/phase-8/wp8.23-the-plugin-interface-opened.md),
VER-113 (a) to (j), VER-101 (i) to (m), QR-16 (K1 to K4, K11), FR-32, CON-07, CON-09, RUL-8.23-1 to RUL-8.23-3,
ADR-004, IF-09, §5.3.5 and §5.5 · reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt on `1ba1874f` as
leads · status: completed.

Checks run: `uv run just web`, then `uv run pytest tests/tier1/test_plugin_items.py tests/tier1/test_gui_plugin_side.py
tests/tier1/test_gui_history.py tests/tier1/test_gui_settings.py tests/tier1/test_gui_workbench.py
tests/tier1/test_gui_frame_side.py` (103 passed after the fixes), `tests/tier1/test_extensions.py
tests/tier1/test_project.py` (49 passed), and `test_plugin_items.py` after its dropped test (11 passed). A script
outside the tree checked each fix by hand with a probe plugin: four bad settings each refused at `WorkbenchPlugin`
by name; a renamed note's held values `{a, a:x}` moved to `{b, b:x}`, set back by the undo and forward by the redo;
a model raising `KeyError` listed as a problem; a broken YAML file read as a `ProjectError`; and a write with a
holder raising `KeyError` kept its step. No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the
reviewed head's.

## Findings

1 to 6 are the hunt's leads, in its order; 7 to 11 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `.claude/scripts/gui/analysis.states.json:169`, `:181`, `:193`, `:544`, `:545`, `:586` to `:588` | Axis 2 (D7; item 8). Analysis's tabs became `analysis:<noun>`, so React Aria's ids end `-tab-analysis:probes`; the states' selectors `[id$="-tab-probes"]` and the checks `bottom_tab === 'probes'` and `'cut-values'` matched nothing, and the walk and C3's tables would time out. Confirmed | Fixed in `15d08f16`: the selectors and the checks name the new ids; the `tabs` keys, which `kit.cjs` reads as Analysis's reads, stay |
| 2 | Important | `src/nanopnp/gui/web/settings.py:145`; `src/nanopnp/core/plugins.py:244` | Axis 2 (§5.5: an extension that fails to register is refused, naming its package and version). A plugin's setting was first checked in `install`, so a default outside its bounds, a choice with none or a name used twice stopped `nanopnp gui` with a bare `ValidationError` naming no package. Confirmed | Fixed in `15d08f16`: `WorkbenchPlugin._check_owned` refuses a suite, kind, setting or holder named twice and `_setting_refused` checks each setting's default against its kind, bounds and choices, so the extension is refused at the door by name; the guide says so (`0f5ccb85`) |
| 3 | Important | `src/nanopnp/gui/workbench/history.py:292`, `:525`; `src/nanopnp/api/project/plugins.py:176` | Axis 2 (D12; D2). The history reads every holder around every write, unguarded, so a plugin holder raising failed every write, Molecular's and Continuum's too, with HTTP 500; a kind's model raising `KeyError` escaped `problems()`. Confirmed | Fixed in `15d08f16`: `app.py:hold_plugins` wraps a plugin's `held` and `hold`, logging a failure and holding nothing; `refusal_of` lists any other exception of a model as the item's refusal, logged |
| 4 | Important | `src/nanopnp/api/project/plugins.py:141` | Axis 2 (RUL-8.23-1; the docstring's `ProjectError`). `read` caught `OSError` and `ValueError` only; `yaml.YAMLError` is neither, so a hand-broken item file answered a server error. Confirmed | Fixed in `15d08f16`: `yaml.YAMLError` joins the clause |
| 5 | Important | `src/nanopnp/gui/workbench/frame.py:994`, `:1013` | Axis 2 (D12). Renaming or deleting a plugin's item left its holders' values under the old name, which a new item of that name then showed; the own kinds move theirs in `_move`. Confirmed | Fixed in `15d08f16`: `FrameSide._move_plugin_held` moves each value of a holder of that kind keyed by the name or `<name>:<more>` to the new name, or drops it, inside the recording, so the step undoes it |
| 6 | Important | `src/nanopnp/api/project/plugins.py:176`; `src/nanopnp/core/plugins.py:87` | Axis 2 (§5.3.5's NOTE: `Project.plugin_items` "writes it once the kind's model takes it"). The lead proposed writing the model's output. Refuted as a defect: the clause writes the body checked, and a model's output (a Pydantic model's dump, its defaults and order) would rewrite a file the user did not change. The docstring's "returning it" misled | Docstring fixed in `15d08f16` and the guide in `0f5ccb85`: the body is written as given, what `model` returns is not kept. Writing the checked output would change §5.3.5; left to the author if wanted |
| 7 | Nit | `tests/tier1/test_plugin_items.py:122` | Axis 1 (§8.2.13 N1). `test_ver113_a_a_body_the_kinds_model_refuses_is_not_written` tests a refusal that gates no number, and VER-113 (a) states no such step. Confirmed | Fixed in `0fe0c07d`: dropped |
| 8 | Nit | `tests/tier1/test_gui_frame.py:1133` | Axis 1 (§8.2.13 N1). `test_each_new_field_kind_sends_its_value_and_its_reset_and_a_code_box_lets_tab_move_on` tests the form's controls, which no clause names; VER-101 (m) reads each new field back from the example's note. Confirmed | Fixed in `bfda7c7d`: dropped with its fixture's five fields |
| 9 | Nit | `tests/tier1/test_gui_frame.py:2793` | Axis 1 (§8.2.13 N1; §7.1 N3). `test_a_plugins_tab_menu_entry_row_command_bus_and_title_reach_the_frame` tests page behaviour (D7, D8) no clause names. Confirmed | Fixed in `9200f96c`: dropped with its fixture's board, commands and retitle |
| 10 | Nit | `tests/tier1/test_gui_meso.py:1069` | Axis 1 (§8.2.13 N1). The focus-uncovered check added to VER-107 (k)'s test asserts the footer's scrolling, which VER-107 (k) does not state; the audit's walk measured that fault. Confirmed | Fixed in `3a76ea2f`: the test is as on the base |
| 11 | Nit | `changelog.d/wp8.23.md:11` | Axis 1 (`.claude/rules/python.md`: a public symbol's break is listed). `suites.molecular.FILE_MOST_BYTES`, `changes.KINDS` and `frame.NEW_KINDS`, each in its module's `__all__`, went unlisted. Confirmed | Fixed in `0f5ccb85`: the changelog names them |

The fix commits are `15d08f16` and `0f5ccb85`, the dropped tests `0fe0c07d`, `bfda7c7d`, `9200f96c` and `3a76ea2f`;
this report is its own commit. Open: none.

## Checked and found true

- **The plugin's kind (D2; RUL-8.23-1).** `item_folder`, `ProjectFile.names` and `split_item` take `<plugin>:<noun>`;
  `Library.plugins` refuses another key and is unwritten while empty, so the schema stays `v0.9`. `index` appends a
  file found in any plugin folder, registered or not; `problems` lists only registered kinds' items; `_export_plan`
  copies every indexed plugin item as it is and gathers no input; `History.tracked` and `item_of` cover
  `plugins/*/*/*.yaml`. `core/plugins.py` imports nothing of `io`; `register_own` checks the own kinds.
- **Jobs and streams (D3, D4).** A job's entry is made under `LOCK`, so the pump cannot start it before `job.entry`
  is set; `_poll` ends a cancelled job dropped whatever its work did, a refusal blocked and any other failure failed,
  with no `again`. `Events._put` hands another thread's message to the bound loop by `call_soon_threadsafe`; a page
  with 1,000 events unsent drops stream messages only; the channel and the 1,048,576 bytes are checked before sending.
- **Uploads (D5; RUL-8.23-2).** `request.form(max_files=16, max_fields=1)` spools each part to disk; `Upload` refuses
  a read once closed, and `form.close()` runs in `finally` after the write; Molecular's 64 MB refusal and base64 are
  gone; `python-multipart` (Apache-2.0, CON-09) is pure Python and joins the `gui` extra (CON-07), and `nanopnp gui`
  names it where missing. The XHR upload reports `upload.onprogress` and aborts on the signal.
- **Settings and terms (D6).** `plugin_settings` drops and redeclares the plugins' sections, then `install` reloads the
  values; `_valid` keeps a user value `<a>.<b>` no plugin declares and `save` writes it back; `glossary` appends each
  plugin's terms after the own, the design document's table untouched.
- **Fields (D9; RUL-8.23-3).** `FormField` writes `min` and `max` by alias and refuses a slider or range with no
  `min < max`, a range not `low ≤ high`, a multi not a list of texts and a colour not `#rrggbb`; the code box is a
  plain `TextArea` with no new dependency.
- **The specification.** §5.3.5's project NOTE, §5.5's NOTE, ADR-004's NOTEs, VER-113 and Appendix A state the
  behaviour as built; the example's `workbench-api.d.ts` matches the host's.
- **Physics and numerics.** The package changes no form, flux, boundary condition, solver gate or tolerance.
