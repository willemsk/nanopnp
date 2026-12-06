# Code review wp8.03: the ground

2026-12-06 · PR #767, head `f3b836b` on base `3c58838` · scope: the package's diff, `git diff 3c58838...f3b836b`
(62 files), against the plan [`docs/plans/phase-8/wp8.03-the-ground.md`](../plans/phase-8/wp8.03-the-ground.md),
VER-101 (a) to (h), VER-78, RUL-8.03-1, RUL-8.03-2, ADR-004's *Plugins* and packaging NOTEs, the NOTEs of §2.7,
§5.5 and §7.6, CON-07, CON-09, FR-25 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the
session's `/code-review` hunt (10 findings) as input · status: completed.

Checks run: `uv run just web` after the fixes (the host's and the example's `tsc --noEmit` and build, and the
example's wheel); `uv run pytest` over `test_gui_plugins.py` and `test_gui_workbench.py` with
`NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by `NANOPNP_CHROMIUM` (10 passed),
`test_extensions.py` and `test_layering.py`, and `test_gui_solver_process.py`; `_call` driven directly on a
scratch plugin for a NaN in JSON, a NaN in an `Arrays` head and parameters a handler cannot take; `unzip -Z1` and
the release's new check on the example's wheel; six concurrent runs of
`test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread`. No benchmark, sweep, `gate.sh run` or
`--nightly`. Line numbers are the reviewed head's; the hunt's `app.py:622`, `:691`, `:727` and `:734` are lines of
the diff's output, and the lines below are the file's.

## Findings

1 to 10 are the hunt's findings, in its order; 11 and 12 are the two questions the session put.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `.github/workflows/release.yml:103` | Axis 2 (ADR-004's packaging NOTE: "a release SHALL fail where its wheel lacks them", not where it holds them). `unzip -l "$wheel" \| grep -q …` under `set -euo pipefail`: grep exits at its match, unzip's next write takes SIGPIPE, and pipefail turns the match into `if !`'s failure; the entry sits mid-listing, so the outcome is timing-dependent. `gate.sh:507` warns of the same pattern. Confirmed by reading | Fixed (`59c747a`): the listing is captured by `unzip -Z1` first, then `grep -qxF` matches the whole entry name from a here-string. Checked on the example's wheel |
| 2 | Important | `src/nanopnp/gui/workbench/interface.py:98`; `app.py:168` | Axis 3 (a channel that answers two ways for one value). Starlette's `JSONResponse` renders with `allow_nan=False`, so a NaN in a read's value is a `ValueError`, logged and sent as 500; `Arrays.encode` dumped its head with `allow_nan` on, so a NaN there went out as bare `NaN`, which `decodeArrays`' `JSON.parse` throws on as a `SyntaxError` far from its cause. Confirmed: driven directly, the first gave 500 `ValueError` | Fixed (`59c747a`): the head is dumped with `allow_nan=False`, so both paths fail the read the same way, logged with the traceback, as the guide says of any exception. The arrays themselves still carry NaN in their typed arrays. Mapping non-finite to `null` was not taken: it would turn a failure into a plausible value. The guide says so |
| 3 | Important | `src/nanopnp/gui/workbench/app.py:100` | Axis 2 (`docs/guide/plugins.md`, *The refusal*). An installed plugin named as one of the workbench's own (`about`) registers at extension load without a clash, since the own plugins are registered only by `install`; `register_own` then raises `InvalidValueError`, so `gui --next` exits 3 naming the package while every other command runs. The guide said such a name is refused as every extension is, every command exiting 3. Confirmed by reading. Moving the clash to extension load would need the door to know the own plugins' names, which live in the built `static/plugins/` that §5.5 says the door does not read | Fixed (`59c747a`), the guide brought to the code: such a name is found only as the workbench starts, `gui --next` exits 3 naming the package, and other commands run. The refusal is by name and with exit 3, as D4 asks of a Python side that fails |
| 4 | Nit | `src/nanopnp/gui/workbench/app.py:211`, `:165` | Axis 1. A write's body that is not JSON raised outside `_call`, a bare text 500; values a handler cannot take raised `TypeError` inside it, logged with a traceback as the plugin's failure. Confirmed by reading | Fixed (`59c747a`): a body that does not parse is 422 `{refusal}`; `_unbound` binds the values to the handler's signature first and refuses a mismatch with 422, naming why; a handler whose signature Python cannot read is called as before |
| 5 | Nit | `src/nanopnp/gui/workbench/app.py:204` | Axis 2 (the guide's *Python side*). A read's parameter named `token` is dropped, since the guard reads the launch token from the same query, and nothing said so. Confirmed | Fixed (`59c747a`): the guide says a read takes no parameter named `token`. Stripping it only where it equals the launch token was not taken: `install` does not hold the token, and the guard already reads it |
| 6 | Nit | `src/nanopnp/core/plugins.py:83` | Axis 1 (`Registry`'s docstring: `door` is None "where no door reaches the registry"). `Registrar.workbench_plugin` reaches it, and its reads do not load the extensions. The build chose no `door=` on purpose (the plan's Outcome, D4): a registry with a door must be read by the case check and the run's record, and no case selects a plugin (FR-25's test). `app.py` reads it only after `install` called `workbench_plugins()`. Confirmed as a docstring that did not hold; no wrong read | Fixed (`59c747a`): `WORKBENCH_PLUGINS`' docstring says why it has no door and that it is read after `workbench_plugins()`; `Registry`'s says `None` also where no case selects an entry and the reader loads the extensions itself. `door="workbench_plugin"` was not taken: it fails `test_fr25_every_registry_with_a_door_is_read_by_the_case_check_and_the_record` by design |
| 7 | Nit | `web/src/platform/workspace.ts:26` | Axis 2 (D3: "a view's subject is any record of strings"). `{a: "1&b=2"}` and `{a: "1", b: "2"}` gave one id, so `open()` showed the other view. Confirmed by reading | Fixed (`59c747a`): each key and value is URI-encoded; a plain subject's id is unchanged (`example:summary?study=a`), and the guide says so |
| 8 | Nit | `web/src/platform/server.ts:28` | Axis 1. `split("/", 2)` called `other`'s `a` for `other/a/b`. Confirmed | Fixed (`59c747a`): a name with more than one `/` throws, naming the two forms; a handler name cannot hold `/` (`_HANDLER_NAME`) |
| 9 | Nit | `src/nanopnp/cli/workbench.py:158` | Axis 1. `gui --selftest --next` ran the old self-test and ignored `--next`, where the other serving flags are refused. Confirmed | Fixed (`59c747a`): `--next` joins the refusal and its message |
| 10 | Nit | `tests/tier1/test_extensions.py:342` | Axis 1 (§8.2.13 N1; CLAUDE.md's *Testing*: a refusal is tested only where it is a numerical or physical gate). The upper-case name's refusal is neither. Confirmed | Fixed (`f65eecc`, `test: drop tests outside the test scope`): the block is dropped; the registration, the handlers and the digest stay checked |
| 11 | Doubt | `tests/tier1/test_gui_solver_process.py:119` | The session's question 1. The hook's Tier 1 under `-n auto` failed once on `test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread` (the gate log's 16:54:35 line, tree `cbd3266`, which passed at 16:57:18). Nothing of WP8.03 is on its path (`gui/solver.py`, the pipeline). The failure's output was not kept, and `[finished] = …` would have raised a bare `ValueError` that names nothing. Six concurrent runs here all passed, in 12.7 to 18.3 s each | Fixed as a small edit (`59c747a`): the helper asserts one `Finished` and otherwise names the child's exit status and every event but the steps, so a recurrence carries its cause; the test asserts what it did. No item: one unexplained failure, not reproduced, gives an item nothing to act on; a recurrence that names its cause is a finding of its own then |
| 12 | Note | The build's first window | The session's question 2. The first file change was a `sed` rename, which §8.2.50 AZ17 does not count: the window's reading is counted up to the first `Edit` or `Write`, so it reads high, never low, and no limit was evaded. It touches no code or record of the package | No finding |

The fix commits are `f65eecc` (finding 10) and `59c747a` (findings 1 to 9 and 11). This report is its own commit.
Open: none.

## Checked and found true

- **The scope (§8.2.13 N1).** `test_gui_plugins.py` holds VER-101 (a) to (h), each its own test over one module
  fixture, and one check that `about` lists every plugin in its named panel; `test_gui_workbench.py` is the
  entry point's smoke test, which the plan names; `test_extensions.py` gains the door's record and digest. No
  backend import, no `gmsh`, nothing on the end-user path that builds (CON-07): the wheel carries the built files
  through `[tool.hatch.build] artifacts`, and `gui --next` without them refuses naming `uv run just web`.
- **The licences (CON-09; D2).** `build.mjs` refuses a bundled package whose licence is off
  `web/licences/index.json` or whose text is missing; Lumino's thirteen packages are BSD-3-Clause, with
  `lumino.txt` and `packages.json` in `static/licences/` and a row in `THIRD-PARTY-LICENSES.md`.
- **The five routes (ADR-004's *Plugins*; D5).** Listing, files, read, write and events, all behind `Guard`; a
  plugin's file resolves inside its folder or is 404, a symlink out of it too; the project's own plugins list
  first by name, then the installed by package and name; `Events` closes every stream at shutdown, so a stop
  does not wait on an open `EventSource`.
- **The arrays' frame.** A little-endian uint32 length, the head, zero padding to 8, each array C-ordered and
  little-endian at an offset that is a multiple of 8, so every typed array of `decodeArrays` is aligned.
- **The host (D3, D6, D9).** A refused plugin's registrations are disposed in reverse and its object throws on
  every member, however reached; `api: 1` is refused from the listing before import and from the module after;
  activation is bounded at 10 s; a view command binds its keys by `[data-view-kind=…]`, and a bare key outside a
  view throws at `register`; each panel is the dock's `tabpanel`, named by its tab and described by a hidden
  element holding the kind's `keys`. The state is `sessionStorage` under `nanopnp/workbench/v0`.
- **The interface file (VER-101 (h); RUL-8.03-1).** `examples/plugin/src/workbench-api.d.ts` equals
  `web/src/workbench-api.d.ts` by bytes, and the example builds with the host's TypeScript and Vite.
- **The gate and CI (§7.6's NOTE).** `gate.sh` builds the front end before pytest in `run` and, in the hook,
  where `web/` or `examples/plugin/` changed; CI's `tier1` shard sets up Node 22 and runs `uv run just web`;
  `release.yml` builds where `web/package.json` exists, so a tag from before `web/` still releases.
- **The physics axis.** No form, flux, boundary condition, tolerance or physical number changes; the plugins
  compute none (QR-13).
