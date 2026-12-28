# WP0.1127 hand-off

**Step.** Ship, part 5 of 5 (#1138). The README's item (item 25, RUL-0.1127-25) is built and round 3 of the digest is
ready to publish. Nothing else of the package is open before the author's marks.

**Done.**

- `cfba094` feat: show a voltage sweep through ClyA in the README
- The commit of this note: round 3's `picks.json`, `digest.json` and shots, the review record, the knowledge note.

**Measured.** In the plan's as-built notes of item 25. `<git dir>/wp0.1127/screens/part5-round-3-readme/`: the README in
a column as wide as GitHub's and the documentation's front page, light and dark, at 902 or 1440 and 390 px, and
`sweep-moving` with its clip. The other 65 shots of `part5-round-3-final/` still hold: no page of `docs/explore/`
changed.

**Decided.** In the plan's as-built notes of item 25, under the delegation. The digest's first question on the README,
moving or still, is the author's, and the moving figure is built in.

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
