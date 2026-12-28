# WP0.1127 hand-off

**Step.** Ship, part 5 of 5 (#1138). The author's marks on round 3 are acted on and recorded. Nothing else of the package
is open.

**Done.** The commit of this note and the commits before it since `46e5195`: the README's figure interpolates
(RUL-0.1127-26), every axis ends on a tick at both ends and the maps have a distance axis, and COMSOL and the dramatic
words are out of the user-facing pages.

**Measured.** In the plan's as-built notes, *As built after round 3's marks*. Component tests of `web/tests/explainers/`:
53 pass, also with DejaVu Sans as the only font. `test_explainer_figure.py`, `figures.py --check` and `just docs` pass.
Renders of the README, the front page and the three pages of `docs/explore/`, and stills of the figure at a rest and in
a move, are under `<git dir>/wp0.1127/screens/part5-round-4/`.

**Decided.** Under the delegation, in the plan's as-built notes and the
[review record](../../design/reviews/2026-12-28-explainers.md).

**Seen and not changed.** Panel a of `axisymmetric-domain`, a sketch *not to scale*, draws the membrane at mid-height of
the pore, 3 nm above its place in the model and in panel b. The connecting lines rest on that offset.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`; the three thread variables at 1 in every test call. After
`docs/scripts/generate.py` run `uv run docs/scripts/explainers.py fetch`, or the pages have no maps.
`docs/explainers/*.yaml` and `*.json` must not change. A README figure is drawn again with `fetch`, then
`uv run docs/scripts/figures.py --only voltage-sweep`, and so for `-narrow`, `-still` and `-still-narrow`.

**Open.** Nothing for the author.

**Next.** `/np-ship wp 0.1127` at `np-ship/SKILL.md` §4, step 1. Still to do there: the bodies of #1137 and #1138;
`usage.py --summary`; delete this note; `docs: WP0.1127 review recorded`; the early run; the titles of #1129, #1130,
#1136 and #1137 end in a line break; the update onto `main`; and two follow-up chores for the closing report:
`/np-chore fold the explainers' axis rules into the figure style`, and
`/np-chore fold round 3's two rules into the user-docs rules`.
