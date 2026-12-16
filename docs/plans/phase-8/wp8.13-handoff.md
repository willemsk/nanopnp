# WP8.13 hand-off, item 15's digest built, describers out

- **Step:** Implement, item 15 (the digest, `/np-gui publish frame`, round 4). Steps 1, 3, 4 and 5 of
  `.claude/skills/np-gui/publish.md` are done and every crop inspected by eye; steps 2 and 6 (Haiku describers and
  crop check) are out as one `WORKER`. Steps 7 and 8 are the main session's `PUBLISH`; step 9 is not committed yet.
- **Done:** This note only. Nothing outside the scratchpad changed; the inputs are kept in
  `/home/user/nanopnp/.git/wp8.13/digest/` (the git common dir):
  - `render/`: the shots and `index.json` of `render_workbench.py --kit <r> --json --only k1 --state-ids
    layout-a,settings,settings-modified,settings-colours,theme-shipped,theme-yours,settings-store,store-ask,help
    --shots <r>/shots` at `122d2e2`, plus four shots from `extra_shots.py` (beside it): `frame-help-about-*` (Help,
    About) and `frame-no-tools-*` (Meso with its plugin's `index.js` aborted, as VER-102 (w)'s test does). The kit
    shots carry no `boxes`, so every card's region is in pixels.
  - `picks.json`: 1 feel card and 8 detail cards; `out/`: the built page (`index.html`, `digest.json`, `shots/`,
    `cards/`).
  - `describe/light.txt`: the ten light shots for brief 1.
- **Measured:** K1 over the nine kit states: 16 runs, 0 failing, no page error. Extra shots: no page error.
  `digest.py similar`: one group (`settings-colours`, `settings`). The build: 9 cards cover 10 of 20 shots.
- **Decided:**
  - Round 4 of the topic `frame`, `earlier` the frame's round 1 (`docs/design/frame/round-1/shots`): three cards
    (`modified-only`, `colours-button`; `before` of `workbench-settings-light`) compare against it.
  - No state was added to `frame.states.json`: About and the failed plugin are shot by the scratch script, as the
    kit cannot abort a route.
  - A theme of your own taking any colour (K4's *looks* in `docs/design/audit/wp8.13.json`) is the `your-theme`
    card's hint, as the author ruled it already.
  - The earlier rounds' published URL is in no record; `url: none` unless the main session holds it.
- **Open:** None.
- **Next:**
  1. Read the worker's two files, `/home/user/nanopnp/.git/wp8.13/digest/describe/shots.jsonl` (brief 1) and
     `crops.jsonl` (brief 2). Verify any `visible_defects` by eye before acting; for a crop row with `shows` other
     than `yes`, adjust that card's `region` in `picks.json` and rebuild with `uv run python
     .claude/scripts/gui/digest.py build /home/user/nanopnp/.git/wp8.13/digest/picks.json
     /home/user/nanopnp/.git/wp8.13/digest/render/index.json /home/user/nanopnp/.git/wp8.13/digest/out/`.
  2. Step 9: copy `picks.json`, `out/digest.json` and `out/shots/` to `docs/design/frame/round-4/`, commit as
     `docs: WP8.13's digest, round 4 of the frame (WP8.13 item 15)`, rewrite this note, and hand back `PUBLISH` with
     `folder: /home/user/nanopnp/.git/wp8.13/digest/out/`, `topic: frame`, `round: 4`, `url-file:` and `url: none`.
  3. After the marks (`MARKS`, then `collect.md` step 2), tick item 15 and continue at `finish.md`.
