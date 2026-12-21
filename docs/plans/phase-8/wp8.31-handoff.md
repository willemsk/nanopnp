# WP8.31 hand-off, items 1 to 4 built

- **Step:** Implement, at the first checkpoint: items 1 to 4 are ticked, items 5 to 10 remain. No pull request is open
  for the package yet; item 10's finish writes `np-pr-title` and `np-pr.md` for the main session to open.
- **Done:** `138b19ba` feat: a model file's version and origin, and the noted renames (item 1); `3d55794d` feat: who
  uses a model, what it is built on, and the tidy (item 2); `5ece176f` feat: forks of every kind, and the fork for a
  study (item 3); a fix: the model header's refusals begin as sentences (item 1); this commit, the checkpoint's tick.
- **Measured:** 19 passed, `tests/gui/suites/test_gui_molecular.py` with its browser required, 90 s; 168 passed,
  `test_project_forks.py`, `test_gui_molecular_side.py`, `test_gui_physics_side.py`, `test_gui_history.py` and
  `test_models.py`, 89 s.
- **Decided:**
  - `io/models.py` holds `Origin` (with `summary()`), `LibrarySource` and `LIBRARY_SOURCES`; `ModelFile.version` is 0
    where the file holds none.
  - `ProjectModels._namings(kinds)` reads every file once and `_users(namings, kind, name)` gives a model's users; reuse
    both rather than calling `used_by` in a loop. `_edited(kind, name, values, body=None)` returns a model's edited body
    and writes nothing: it is what `impact(…, values=)` needs. `_held` refuses a model the project lacks.
  - `tests/tier1/api/test_project_forks.py` has `_library`, `_tube`, `_forked_study`, `_body` and `_bytes` to reuse.
    Its `_library` molecular fork `tube-edited` does not resolve in a study, since the tube reads a PQR file; use
    `_forked_study` where a study must run.
  - The new names are not in `core/public.py:PUBLIC` or `cli/reference.py:API_SECTIONS` yet: item 7 adds them, with
    `ModelUsers`, `BuiltOn` and `Origin` among them.
  - On this host a browser test needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, because Playwright's
    own build (1255) is absent. Use that link, which is the host's sandbox wrapper, and never the
    `chrome-headless-shell.real` beside its target: one run used the `.real` file by mistake, was discarded, and was
    repeated through the wrapper.
- **Open:** The package's PR body names RUL-8.31-4 among its specification changes, because `main` does not hold it
  yet.
- **Next:** Item 5 of `docs/plans/phase-8/wp8.31-the-library-of-models.md`: read its *Item 5, the staleness read* and
  VER-119 (b), (c), then write `Staleness`, `staleness` and `stale` in `src/nanopnp/api/project/runs.py`, moving
  `_study`'s walk in from `src/nanopnp/api/project/scripts.py`.
