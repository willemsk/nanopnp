# WP8.08 hand-off

**Step.** Implement: item 8, the measures met and recorded; K4's walk by `np-reviewer` handed back as `WORKER`,
with REV-241's points. Not ticked. The branch is `claude/elegant-babbage-oofv8w`; no package PR is open yet.

**Done.**

- `21fadad` fix: a table with no row shows no filter box. `c8798e6` hid it by the `hidden` attribute, which the
  strip's `display: flex` outdid: the PQR model's groups showed a box over "0 rows". Checked on the charged tube's
  View with the container's Chromium: the box hidden, `display: none`.
- `docs/design/audit/wp8.08.json`: K1, K2, K3, K11, P1 and C3, the run at `225afb8`, and the ten faults fixed;
  K4 and REV-241's points not yet in it.

**Measured** (Chromium 158 on SwiftShader, 1440 × 900, the whole pore; the RUN at `225afb8`, `kit.log`).

- K1: 0 of 26 runs failing. K2: 0 of 52. K3: 22 of 22 actions in each theme; the six regions in 35 presses of Tab
  and 35 of Shift+Tab (light), 35 and 21 (dark). K11: 3 of 3 tabs wired, 1 separator, 50 to 58. P1 met: 1 build,
  1 canvas, 1 mount, draws 31 hidden and 39 shown, the groups table's first draw 3,200 ms (2,912 ms the first run).
  No page error.
- The shots: the groups table's head whole ("Group"), the degree against its number (22.926°), *Chains in the
  file* folded, a picked row's bar.
- REV-241's dialog backdrop: the file dialog dims the canvas as the page, a pixel of the molecule 184 to 138 in
  both themes, the tree's light panel 255 to 191.

**Decided.** None beyond the records.

**Open.** None.

**Next.** Read the walker's report. Where it fixed faults, check its commits and that it measured again
(`.git/wp8.08/kit-walk`). Add to `docs/design/audit/wp8.08.json`'s `marks` the K4 entry, in `wp8.07.json`'s shape
(criteria, pass, fail, not_applicable, by level, faults_fixed, fixed_at, walk `wp8.08-criteria.md`), a `REV-241`
entry with each point met or fixed, each walk fault in `faults_fixed`, and the about's sentence on K4 and any
measure again. Then tick item 8 with its outcome (`np-implement/wp.md`), commit, and go on at item 9.
