# Code review wp8.03-2: the ground, the first review's fixes

2026-12-06 · PR #767, head `dd6a18e` on base `f3b836b` · scope: the first review's own commits,
`git diff f3b836b...dd6a18e` (`f65eecc`, `59c747a`, `9f46699`, `dd6a18e`), against the plan
[`docs/plans/phase-8/wp8.03-the-ground.md`](../plans/phase-8/wp8.03-the-ground.md), the first report
[`wp8.03.md`](wp8.03.md), VER-101, RUL-8.03-1, RUL-8.03-2, ADR-004's *Plugins* and packaging NOTEs, the NOTEs
of §2.7, §5.5 and §7.6, CON-07, CON-09, FR-25 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at medium
effort, asked by the author because no one had read `59c747a`'s diff; no `/code-review` hunt at medium effort
· status: completed.

Checks run: `tsc --noEmit` over `web/`; `uv run pytest` over `test_gui_solver_process.py`,
`test_gui_workbench.py` and `test_extensions.py`'s workbench-plugin test; `_unbound` driven directly on a
handler with a missing, an extra and a matching parameter; `Arrays.encode` with a NaN in its head (refused,
`ValueError`) and in its array (encoded). No benchmark, sweep, `gate.sh run` or `--nightly`.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `docs/guide/plugins.md:53`, `:97`, `:105` | Axis 1 (prose). `59c747a` appended its sentences to three paragraphs without rewrapping them, leaving lines of 128, 169 and 152 characters among a page wrapped near 104. Confirmed | Fixed (`4d6d4e7`): the three paragraphs are rewrapped, no word changed |

The fix commit is `4d6d4e7`. This report is its own commit. Open: none.

## Checked and found true

- **Finding 1, the release check.** `unzip -Z1` lists the wheel before `grep -qxF` reads it from a here-string,
  so no pipe is left for SIGPIPE to fail; the step runs under `shell: bash`, which the here-string needs, and
  the whole-line match cannot be met by a longer entry.
- **Finding 2, NaN.** `Arrays.encode` is called inside `_call`'s `try`, as `JSONResponse`'s rendering is, so a
  non-finite number in a head and in a JSON value both fail the read as `ValueError`, logged and 500; the arrays
  still carry NaN. The guide says both.
- **Finding 3, a plugin named as the workbench's own.** The guide now says what the code does: `gui --next`
  exits 3 naming the package, other commands run.
- **Finding 4, a write's values.** `json.loads` raises `JSONDecodeError` or `UnicodeDecodeError`, both
  `ValueError`, so any body that does not parse is 422 `{refusal}`, which `server.ts`'s `answer` turns into
  `Refused`. `_unbound` binds the context and the values to the handler's signature and refuses a mismatch with
  422 before the call; a handler whose signature cannot be read is called as before, so the check rejects
  nothing the call would have taken. Its message names Python's reason (`missing a required argument: 'study'`).
- **Finding 5, `token`.** The guide reserves it; `read` still drops it before `_call`.
- **Finding 6, the docstrings.** `WORKBENCH_PLUGINS`' "no run records one" holds: a run records the
  registrations its case selects and the installed stages it walked (`pipeline/case.py`'s `_extensions`,
  `pipeline/run.py`'s `_extension_records`), and no case key selects a plugin.
- **Finding 7, the view's id.** Nothing parses an id back into a subject (`viewId` is only compared and stored),
  so encoding each key and value changes no reader; a plain subject's id is unchanged, as VER-101 (a) expects.
- **Finding 8, a route name.** `split("/")` with more than two parts throws, naming the two forms; `tsc` passes
  with the repository's `strict` settings.
- **Finding 9, `--selftest --next`.** `args.next` is the `--next` flag's destination, and the refusal comes
  after `extensions.load()` as the other flags' does.
- **Finding 10, the dropped test.** The upper-case name's refusal is not in VER-101 (a) to (h), in RUL-8.03-1
  or -2, or in the plan's test table; the registration, its handlers and its digest stay checked by
  `test_fr40_a_workbench_plugin_is_recorded_keyed_by_its_handlers`. No requirement is left untested.
- **Finding 11, the helper.** `Iteration`, `Progress` and `exit_code` exist; the assertion names the child's exit
  status and its non-step events, and the FR-25 test passes.
- **The physics axis.** No form, flux, boundary condition, tolerance or physical number changes.
