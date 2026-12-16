# WP8.13 hand-off, implement after item 12

- **Step:** Implement. Items 1 to 12 are built and ticked; item 12, the compaction checkpoint, is ticked here and
  handed back as `DONE` with `land: yes`. Item 13, the measures, is next (executor main). No package PR is open yet:
  `finish.md` opens it at the package's end.
- **Done:** `c949da0` the old workbench's render scripts and `--classic` text retired (item 11, by its worker);
  `2bc7d72` its tick; the checkpoint's tick and this note.
- **Measured:** Item 11, checked again by this helper: `node --check` passes on `kit.cjs`, `frames.cjs` and
  `shoot.cjs`; `frames.cjs` loads with 13 exports, `percentile`, `summary`, `gpuOf` and `VIEWPORT` among them;
  `shoot.cjs --self-check` passed (exit 0) on Playwright's own browser. The checkpoint's static checks
  (`test_error_base.py`, `test_layering.py`, `test_public_api.py`): 38 passed in 34 s.
- **Decided:**
  - On this host Playwright's pinned headless shell (`chromium_headless_shell-1255`) is absent, so the pytest browser
    tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`; without it every browser test
    errors. `shoot.cjs` takes no override and ran on Playwright's own browser.
  - Item 11's review passed: the `np-gui/render.md` and `CONTRIBUTING.md` diffs are correct. `README.md:99` still names
    `nanopnp gui --classic`; it is item 14's, with `docs/design/workbench.md`'s `redraw.cjs` paragraph. Plans of earlier
    packages, `CHANGELOG.md`, `changelog.d/wp8.0*.md`, `docs/code_reviews/`, `docs/design/reviews/`,
    `docs/design/spike/` and `docs/design/generators/` stay as records.
- **Open:** None.
- **Next:** The main session lands these commits and, as the checkpoint asks, lets the author compact (resume with
  `/np-implement wp 8.13`, Opus 5.5 at high). A fresh helper then starts item 13: it reads item 13 and D2 to D4 of
  `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md` and `.claude/skills/np-gui/render.md` (`--kit`), adds
  Settings states to `frame.states.json`, runs `uv run just web`, and hands back `RUN` for `uv run python
  .claude/scripts/gui/render_workbench.py --kit <r> --json --only k1,k2,k3,k11` if it takes over about 4 minutes,
  then records the results in `docs/design/audit/wp8.13.json`. `--kit`'s `--only` names no `k4`, so that helper
  finds how an earlier package's audit file (such as `docs/design/audit/wp8.04-criteria.md`) measured K4 before running it.
