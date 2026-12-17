# WP8.30 hand-off, implement item 6

- **Step:** Implement. Items 4, 5 and 6 are ticked; item 6's compaction checkpoint ends this stretch. Item 7 is next.
- **Done:** `9056b2d feat: the page's test hook counts its requests in flight (WP8.30 item 4)`; `a0757c5 docs: tick
  WP8.30 item 4`; `0b4aa10 test: one browser and one server per state per worker, with a reset (WP8.30 item 5)`;
  `a5140ff docs: tick WP8.30 item 5`; `d405e0e docs: tick WP8.30 item 6, compaction checkpoint`.
- **Measured:** `state().pending` on a live `charged-tube` page reads 0 at rest, rises to 2 during a suite switch,
  and settles at 0 within about 80 ms. Item 5's six files: 64 passed in 37.9 s (`-n 4 --dist load`) and in 85.8 s
  in one process. A first server's setup: `solved` with the gallery 13.1 s, the pore 12.4 s. The static Tier 1
  checks: 38 passed in 31 s.
- **Decided:**
  - Item 12 adds the `# noqa: TID251 - …` to `gui_server.until`'s sleep, because RUF100 refuses that `noqa` until
    TID251 is selected; a plain comment carries the reason until then.
  - A fixture plugin is a `gui_server.Site(name, write)`, and `GALLERY_SITE` lives in `gui_server`. For item 7,
    `gui_frame.py` defines `PANES_SITE = Site("panes", …)`, writing the folder with
    `tests.conftest.write_extension_distribution` and `PANES_MODULE`, and calls
    `servers.get("charged-tube", PANES_SITE, own=…)`.
  - `script`, `gallery`, `pore`, `require_views`, `PORE` and `RESIDUES` move to `gui_server`, and
    `gui_molecular` re-exports what the tests import. `gui_server` imports `tests.conftest.shared_directory`, so
    it loads only under `tests/`.
  - `reset` puts the configuration folder back before and after its `theme` write, because the write saves a
    `{}` file where none stood. A scratch check confirmed that `reset` restores a changed, an added and a deleted
    project file and empties the queue.
  - `served_at(url, config)` builds a `Served` with its cookie, root and snapshot. `test_gui_frame.py:_serve`
    uses it until item 7 replaces `_serve`.
  - The VER-78 walk resets its server, `refused` included. It passes, because the refused item's problem comes
    from its schema rather than from the boot's refusal.
  - Continuum's and Meso's servers already take `own="continuum"` and `own="meso"`, so items 8 to 10 add only
    each test's `reset` and suite reset, and convert the waits.
  - Left out, outside the plan: `test_gui_analysis_side.py` and `test_gui_study_side.py` each still boot `solved`
    in process, about 12 s each.
  - On this host Playwright's own Chromium (1255) is absent, so set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Open:** None.
- **Next:** Start item 7 from the plan's *Items 7 to 10, the conversions*: create `tests/tier1/gui_frame.py` (the
  helpers, constants, `PANES_SOURCE`, `PANES_MODULE`, `PANES_SITE`, and the panes plugin's write `reset` emptying
  `VALUES` and `SHOWN`), then split `tests/tier1/test_gui_frame.py` into `test_gui_frame_layout.py` (`q`),
  `test_gui_frame_robust.py` (`r`) and `test_gui_frame_undo.py` (`t`, `u`). Then run
  `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_frame*.py -n 4 --dist load`, handing back `RUN`
  for any file over about 4 minutes. The next stretch runs on Opus 5.5 at high.
