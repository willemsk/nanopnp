# WP0.1202 — hand-off note

**Step:** Plan. [The plan](wp0.1202-dockview-trial.md) is reviewed, and the review's nine findings are fixed in it.

**Done:** `5cea082` `docs: WP0.1202 plan draft`; `d9144b4` `docs: WP0.1202 implementation plan`; then
`docs: WP0.1202 implementation plan, review fixes`, which holds this note, the plan's fixes and
[the report](../../code_reviews/wp0.1202.md).

**Measured:** On a copy of `web/`'s two package files, the line of `just web-install` exits 1 with no `patches/` and 0 with a
README there. No build with Dockview has been run.

**Decided:**

- No ruling of the author's moved, and no clause of the specification.
- The adapter uses Dockview's own maximise (D7), and *The needs* gives maximising no row, so U1 alone counts it.
- K4 is walked on Dockview alone; Lumino's result is WP8.19's walk (D4).
- A fix of a script moves `BASE` and repeats both docks, outside D4's limit of two rounds.

**Open:** Nothing for the author but the plan's approval.

**Next:** Once the fixes have landed, the main session ticks the *Fresh-context review* box of pull request 1202 and makes it
ready. After the merge, `/np-implement wp 0.1202` starts at item 1: K6 and the saved form in `.claude/scripts/gui/kit.cjs`, and
`_asked` in `.claude/scripts/gui/render_workbench.py`.
