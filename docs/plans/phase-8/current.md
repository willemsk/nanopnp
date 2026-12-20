# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5, 6, 13, 14, 15, 16, 17, 18 and 20 December; WP8.01 to WP8.13,
WP8.20 to WP8.25 and WP8.30 delivered and merged; WP8.14 built and reviewed, its pull request (#926) awaiting the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 8's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The structure's layers and Molecular's second pass are built, reviewed and described in the guides. A
plus on Molecular models makes an empty model that takes its first structure by browsing, dropping or fetching it.
Each model keeps one list of layers, saved in your project and drawn alike in Molecular and Meso. Prepare turns the
pore as you type; Ensemble has a frame slider; Charge edit foretells the net charge; Protonation draws the net charge
against pH; Charge map draws the dielectric; and permittivities take typed numbers again.

**Cost.** The build took 1 session, 19 helpers and about 6 agent hours, and you acted 10 times. The review fixed six
findings and left none open. Only your merge remains.

**What could go wrong.** A project this release saves cannot be opened by an earlier one. The layer list's use of space
waits for you, as you asked.

**Your call.** Merge pull request #926 once CI is green.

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
  REV-8.10-5 (WP8.28), REV-274's point 5 (WP8.16), REV-8.05-2 (Phase 10), REV-8.20-1 (the
  author's nit), REV-8.21-1 and REV-8.21-2 (WP8.16), REV-8.22-1 and REV-8.22-2 (the author's), REV-8.13-1 (the next
  change of each screen), REV-8.30-2 (Continuum's next change), REV-8.24-1 (a browser-suite problem, cause not
  found), REV-8.24-2 and REV-8.24-3 (the author's), REV-8.25-1 and REV-8.25-2 (the author's), REV-8.14-1 (an
  assembly's chains lost in Prepare; the project's re-plan), REV-8.14-2 (the next change of `Form.tsx`), REV-8.14-3
  (the layer list's space; the author's).
- **The order** ([RUL-P8.4-11](../../../specification/history/phase-8.4-the-workbench-audit-folded-in.md);
  [the ledger](audit-ledger.md)): WP8.14, WP8.26 to WP8.29, WP8.15 to WP8.18, then WP8.19; the project re-plans
  after the close (RUL-P8.4-13).
- **WP8.14, reviewed:** [the structure's layers and Molecular's second pass](wp8.14-the-structures-layers-and-moleculars-second-pass.md),
  with [RUL-8.14-1 to RUL-8.14-6](../../../specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md),
  VER-116, WB-125 and WB-126; all twenty-three items built, serial, the digest's round 3 collected
  ([its record](../../design/reviews/2026-12-20-molecular.md)); the ledger's 4.1-1 to 4.1-7, 4.1-9 and
  4.1-10 fixed, REV-243 and REV-265 fixed, and REV-240, REV-242 and REV-274 fixed in part; its review, [`wp8.14-2.md`](../../code_reviews/wp8.14-2.md), fixed six findings and left none
  open; its merge tagged `v0.9.0-alpha.19` if first.
- **Next:** the merge of PR #926 (the author's); then REV-8.24-2's language polishing
  chore for the rule on keys and names (RUL-p801-5), and WP8.26.
- **Waiting on the author:** nothing.
