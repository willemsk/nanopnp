# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18 and 20 December; WP8.01 to WP8.13,
WP8.20 to WP8.25 and WP8.30 delivered and merged; WP8.14 planned and reviewed, its plan awaiting one answer and merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next step is planned: the structure's layers and Molecular's second pass. A plus on Molecular
models makes an empty model, so a new project can take its first structure by browsing, by dropping a file on the
empty view, or by fetching it by PDB ID once you switch that on. Each model keeps one list of layers, saved in your
project and drawn alike in Molecular and Meso. Prepare shows the pore turning as you type; Ensemble gets a frame
slider; Charge edit finds a residue as you type and says how the net charge will change; Protonation draws the net
charge against pH; and permittivities take typed numbers again.

**Cost.** About 4 sessions, 16 to 27 agent hours and about 6 times you act: the plan's merge, the digest's marks
and the package's merge.

**What could go wrong.** The package is large; review may find more. A new model's point group is a guess from the
file's chains, and a wrong guess stops the build with a message. A fetch downloads the entry as deposited, which for
some pores holds only a part of the ring.

**Your call.** Merge the plan's pull request to approve it, once its review is done, or name the decision to
change.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md),
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md),
  [RUL-P8.4](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md) and
  [RUL-P8.5](../../../specification/history/phase-8.5-the-gui-tests-made-fast-and-steady.md)), `v0.9`.
- **Merged:** WP8.01 to WP8.13, WP8.20 to WP8.25 and WP8.30, the last
  [Python beside the workbench](wp8.25-python-beside-the-workbench.md) (PR #911;
  [its review](../../code_reviews/wp8.25-2.md)); Windows and macOS run at night (RUL-8.30-7). Open: REV-8.06-1 and
  REV-8.06-3 (WP8.16), REV-8.08-1 and REV-8.08-3 (WP8.17), REV-8.12-4 (WP8.16), REV-8.12-7 (its own package),
  REV-8.10-5 (WP8.28), REV-274's points 1 and 3 (WP8.14) and 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the
  author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.13-1 (the next
  change of each screen), REV-8.30-2 (Continuum's next change), REV-8.24-1 (a browser-suite problem, cause not
  found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the author's), REV-8.14-1 (an
  assembly's chains lost in Prepare; the project's re-plan).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.14, WP8.26 to WP8.29, WP8.15 to WP8.18, then WP8.19; the project re-plans
  after the close (RUL-P8.4-13).
- **WP8.14, planned:** [the structure's layers and Molecular's second pass](wp8.14-the-structures-layers-and-moleculars-second-pass.md),
  with [RUL-8.14-1 to RUL-8.14-5](../../../specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md),
  VER-116, WB-125 and WB-126; twenty-three items, serial; one package over its plan's caps (RUL-8.14-3). It
  depends on nothing unmerged.
- **Next:** the plan's review fixes landed ([the report](../../code_reviews/wp8.14.md)); the author's answer to its Q1
  recorded in the plan; then the plan's merge; then `/np-implement wp 8.14`.
- **Waiting on the author:** Q1 of WP8.14's plan, where the dielectric transition width is kept; then its merge.
