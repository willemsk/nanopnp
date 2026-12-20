# WP8.14 hand-off, implement item 23 (the render)

- **Step:** Implement, item 23 (the digest, `/np-gui publish molecular`, round 3). Step 1 (group) is done and
  step 2 (describe) is handed back as `WORKER`; steps 3 to 6 and 9 are next. No package PR is open yet.
- **Done:** `1fab17e` *Frames' RMSD* ticks whole frames (it ticked 1.5 and 2.5); `4279926` a colour's box narrows
  within a narrow row (a layer's *One colour* box ran under the layer's edge); and this note. Both were found by eye
  in the render and are small findings, fixed.
- **Measured:** the seven states rendered with `render_workbench.py --kit <out> --states <file> --only k1 --json
  --state-ids <ids> --shots <out>/shots`: K1 0 violations in 14 runs, no page error; Molecular's five in 57 s
  on four servers, Meso's two in 33 s, one state alone 22 s. After the fixes, `view-layered` and
  `density-layered` again with `cut`: 0 listed in 4 runs each. `test_gui_molecular_side.py` 35 passed; the three
  browser tests of colours and layers passed.
- **Decided:**
  - The render is kept at `<git common dir>/wp8.14/render/` (14 PNGs and one `index.json`, light and dark), since
    the scratchpad is the session's. The kit's shots carry no `boxes`: every card's `region` is in pixels.
  - `protonation-frames-light` was shot again alone: in the four-server run its molecule had not drawn yet.
  - The earlier round is `docs/design/molecular/round-2/shots/` (its PNGs; `earlier.render` takes a directory).
  - Cards proposed, by eye (regions `[x, y, w, h]` at 1440 × 900; check each by eye before writing it):
    - feel: `frame-view-layered-light` (the layer list and the molecule), `frame-protonation-frames-light`.
    - detail `new-model`: the + and the empty model, tree and form `[55, 45, 420, 820]`; `drop-zone`: the empty
      molecule `[485, 45, 950, 800]` (D5, D6).
    - `frame-slider` `[245, 300, 230, 190]` and `rmsd-plot` `[485, 455, 950, 400]` of `ensemble-frames` (D8).
    - `layers` `[245, 320, 230, 510]` of `view-layered`, before round 2's `frame-view-light` (its form at x 325);
      `layer-drawn` `[493, 150, 455, 655]`, chain A a surface at 0.5 (D2, D3). The View note *For this model, until
      the workbench closes.* stands over the colours while the layers are saved in the project: ask whether that
      reads clearly.
    - `cut-switch` `[493, 90, 460, 60]`: *Cut* in the strip (D12), before round 2's `frame-view-clipped-light`.
    - `fetch` `[245, 420, 230, 150]` of `prepare-fetch` (D7).
    - `pka-range` `[965, 130, 470, 700]` of `protonation-frames`, before round 2's `frame-protonation-picked-light`
      `[1025, 45, 412, 815]` (D10).
    - `net-charge-plot` `[485, 455, 470, 400]`: the audit's second look (legend half the pane, *The case's pH* cut);
      also, by eye, the markers of 1,092 groups cover the curves (D10).
    - `meso-layers` `[245, 470, 230, 320]` and the molecule of `density-layered` (D2).
    - `dielectric` `[965, 130, 470, 700]` of `charge-dielectric`: the audit's first look (D11).
  - Unjudged: `*-dark` (measured by K1); Charge edit's search and net-charge change (D9) and Prepare's draft view
    (D4) have no new state, so the digest says so in `unjudged.why` or the lede.
- **Open:** none.
- **Next:** the next helper, on Opus 5.5 at high, continues `/np-gui publish molecular` at step 3 with the
  describers' rows in its prompt (or at `<git common dir>/wp8.14/describe/batch-1.jsonl`): it reads
  `.claude/skills/np-gui/publish.md`, writes `<s>/digest/molecular/picks.json` (round 3, `label` *Round 3, layers
  and Molecular's second pass*), builds with `uv run python .claude/scripts/gui/digest.py build <picks.json>
  <git common dir>/wp8.14/render/index.json <s>/gallery/molecular/`, hands back `WORKER` for step 6's crop checks,
  then commits step 9 under `docs/design/molecular/round-3/` and hands back `PUBLISH` (topic `molecular`, round 3,
  `url:` none unless the main session holds round 2's URL).
