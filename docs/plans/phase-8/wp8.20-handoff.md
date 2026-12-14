# WP8.20 hand-off

**Step:** implement, item 15 (the digest, `/np-gui publish frame`, round 2): steps 1 to 6 and 9 done; the main
session publishes (steps 7 and 8). Then `/np-gui collect`, then the finish (`.claude/skills/np-implement/finish.md`).

**Done:**
- The round-2 commit, `docs: WP8.20 hand-off, item 15 digest built`: `docs/design/frame/round-2/` (`picks.json`,
  `digest.json`, the 10 shots the cards show) and this note.

**Measured:**
- The render: 208 shots (104 light), the kit2 sets renamed `<set>-<state>-<scheme>` under
  `<git common dir>/wp8.20/digest/render/<set>/`, none failed.
- The earlier render: 73 PNGs in `<git common dir>/wp8.20/digest/earlier/`, the frame's round-1 `workbench-*` shots
  and each suite's round-1 shots renamed `<suite>-<state>-<scheme>`.
- The build: 4 feel and 12 detail cards; the cards cover 32 of 208 shots, the other 176 unjudged.

**Decided:**
- The staging lives under `<git common dir>/wp8.20/digest/`, not the scratchpad, so the main session and a later
  helper can rebuild: `uv run python .claude/scripts/gui/digest.py build docs/design/frame/round-2/picks.json
  <render>/{frame,views,physics,continuum,molecular,meso,study}/index.json <git common dir>/wp8.20/digest/out/`.
- The cards were picked and the crops checked by eye, with no Haiku describers, as the previous note allowed.
  Every crop, the earlier crops and the palette's and refusal's thumbnails were inspected; three regions and
  three pads were adjusted after the first build.
- Feel cards: `feel-1280` (`frame-frame-1280`), `feel-1440` (`frame-layout-a`), `feel-2560`
  (`physics-conditions-2560`, standing for every `*-2560-light`), `feel-900` (`frame-drawer-900`, standing for
  `frame-stack-700` and `study-runs-600`).
- Change cards: `suite-bar`, `suite-bar-folded`, `tree-width` (D1); `pane-head`, `runs-pane`, `footer` (D2, D3);
  `refused` (D3); `tabs` (D5); `palette` (D5, D8); `tree-add` (D7); `queue`, `log` (D12, with D9 and D11 as
  record). Both looks are quoted in `tree-width`'s and `pane-head`'s hints.
- A defect confirmed by eye is put to the author on `refused`: at 230 px the refusal note's first line,
  `geometry.reservoir.radius_nm:`, runs past the note's right edge (`frame-problems-light`,
  `frame-rail-folded-light`). It is not fixed here; collect's disposition decides.
- No shot shows a model's `⋯` menu open or a tab bar's menu open, so `tree-add` and `palette` describe them in
  their hints.

**Open:** none.

**Next:** the main session publishes `<git common dir>/wp8.20/digest/out/` as round 2 of topic `frame` (`publish.md`
steps 7 and 8). The next helper, given the URL, hands back `MARKS` (`url:` that URL, `topic: frame`, `round: 2`,
`digest: docs/design/frame/round-2/digest.json`). With the rows, the helper after it runs `/np-gui collect` from
step 2 (`.claude/skills/np-gui/collect.md`), writing `docs/design/reviews/<date>-frame.md`, then ticks item 15 and
starts the finish.
