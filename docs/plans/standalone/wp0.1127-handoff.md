# WP0.1127 hand-off

**Step.** Ship, part 5 of 5 (#1138). Three drawing faults found before round 3 of the digest was published are mended,
and the round is built again and ready to publish. Nothing else of the package is open before the author's marks.

**Done.** The commit of this note, `fix: draw the membrane as the model has it, and axes on whole pixels`.

**Measured.** In the plan's as-built notes of item 25, *Mended before round 3 was published*. The digest was built from a
new render of the README, the front page and all pages of `docs/explore/` that have a script. The renders under
`<git dir>/wp0.1127/screens/` are those of before, and the shots of the pages without a script still hold but for the
drawing on the section's front page.

**Decided.** Under the delegation, all clear: the viewer's ticks are placed without a transform; a text that runs over the
edge of the README's figure stops its build.

**Seen and not changed.** Panel a of `axisymmetric-domain`, a sketch *not to scale*, draws the membrane at mid-height of
the pore, 3 nm above its place in the model and in panel b. The connecting lines rest on that offset.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`, `NODE_PATH` at the global modules; the three thread
variables at 1 in every test call. After `docs/scripts/generate.py` run `uv run docs/scripts/explainers.py fetch`, or the
pages have no maps. `docs/explainers/*.yaml` and `*.json` must not change. A README figure is drawn again with `fetch`,
then `uv run docs/scripts/figures.py --only voltage-sweep`, and so for `-narrow`, `-still` and `-still-narrow`.

**Open.** Nothing but the marks.

**Next.**

1. **The author's marks on round 3**, once published: `/np-gui collect`, topic `explainers`, round 3, into
   [the review record](../../design/reviews/2026-12-28-explainers.md). Should the author choose `still`, swap
   `voltage-sweep` for `voltage-sweep-still` in the nine addresses of `README.md` and `docs/index.md`, take the moving
   drawings out of `written()` in `docs/scripts/_figures/sweep.py` and out of the test, delete their files, and shorten
   *The README's animated figure* in `docs/design/figures.md`, the changelog note and VER-132 (s).
2. **Then** `/np-ship wp 0.1127` at `np-ship/SKILL.md` §4, step 1. Still to do there: the bodies of #1137 and #1138;
   `usage.py --summary`; delete this note; `docs: WP0.1127 review recorded`; the early run; the titles of #1129, #1130,
   #1136 and #1137 end in a line break; the update onto `main`; and the follow-up chore that folds the axis rules into
   the general figure style, for the closing report.
