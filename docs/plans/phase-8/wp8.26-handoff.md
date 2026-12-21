# WP8.26 hand-off, items 10 and 11

- **Step:** Implement: items 1 to 11 are built and ticked; item 12, the measures, is next, then items 13 and 14.
- **Done:** `ffc9537` feat: Charge map's probe, the isolevel's colour and Cancel drawing in the browser (WP8.26
  item 10); `cccab4f` docs: tick WP8.26 item 10; `52a593b` docs: tick WP8.26 item 11; `docs: WP8.26 hand-off, items
  10 and 11` (this commit).
- **Measured:** `test_gui_meso.py` with `test_gui_meso_side.py` and `test_meso_charge.py`, 86 passed in 143 s on
  4 workers; `test_gui_views_map.py` with the fast static checks and `test_fixed_waits.py`, 69 passed in 75 s; the
  deployed drawing of `pore` in-process, 0.66 s over 32 328 elements, its file 1.56 MB.
- **Decided:**
  - The isolevel's line takes a new token, `--canvas-plot-isolevel` (`#c2185b` light, `#ff7ab6` dark; 5.9:1 and
    6.8:1 on `--canvas-plot`), titled "Plot: isolevel line" in the theme's colours; `DESIGN.md` is regenerated.
  - A fault found: `_poll_render` named no topic while the child lived, so the browser's form never showed a
    drawing's steps. It now names `LOOK` on each step drained (the plan's Outcome under item 6).
  - VER-117 (o)'s *Cancel drawing* test holds the drawing at its fourth step by a pipe (`os.mkfifo`) in place of
    `viewer/charge.elements.partial.npz`: `np.savez` opens it for reading and writing and blocks once 64 KiB fill
    it. The mesh and the run's files cannot hold it, since each is read after an `is_file` check.
  - VER-107 (f)'s end: unlinked, the molecule's scene has no `pick` write; a probe placed unlinked leaves the
    molecule's pick as it was. `_restore` also presses `clear-probe`.
  - VER-117 (n)'s *Focus picked* check takes the residue farthest along the axis from the residues' median height,
    and asserts the camera's target, in Å over 10, within the residue's z range and its largest r of the axis, and
    the target before outside it.
  - D1's live item *Move* in Meso is `test_ver117_k_move_…`: `]`, M, a click puts vertex 0 at the click's
    hundredths, and a click on empty canvas clears the selection and moves nothing. Ctrl+Z is item 8's (k), *Focus
    picked* (n); the ledger's 4.2-1 and 4.2-7 close with item 13.
  - `/np-gui render` was not run for item 10; item 12's states and item 14's digest show the isolevel's colour.
- **Open:** None.
- **Next:** The main session lands these commits. The next helper (Opus 5.5 at high) starts `/np-implement wp 8.26`
  at item 12: run `uv run just web`, set `NANOPNP_CHROMIUM` to
  `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` where
  Playwright's own browser is absent, then add the states `outline-selected`, `outline-vertices` and `charge-probed`
  to `.claude/scripts/gui/meso.states.json` and hand back `RUN` for
  `.claude/scripts/gui/render_workbench.py --kit`'s K1 to K4 and K11 into `docs/design/audit/wp8.26.json`.
