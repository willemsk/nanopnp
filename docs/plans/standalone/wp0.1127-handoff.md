# WP0.1127 hand-off

**Step.** Ship, part 5 of 5 (#1138). The screen review of the real pages is closed: every finding is fixed. The author
asked for one more item in the same round, on the README. Round 3 of the design digest is not begun.

**Done.**

- `a026b88` fix: act on the screen review of the explore pages
- `0669a2f` fix: mend what the unshot states of the explore pages showed
- The commit of this note: the numbers' table on a phone, a full stop that stood alone on a line, `round-3/review.md`
  and `round-3/findings.md`, the review record, the as-built notes.

**Measured.** `<git dir>/wp0.1127/screens/part5-round-3-final/`: 64 shots of the pages and `static-six-light`, each
window as tall as its page, all in the theme asked for. No page scrolls sideways, and no fault of the figures' own. The
only console error on the pages is GitHub's rate limit for the star count.

**Decided.** In [the findings](../../design/explainers/round-3/findings.md) and the plan's as-built notes. No close call.

**Environment.** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`, `NODE_PATH` at the global modules; the three thread
variables at 1 in every test call. After `docs/scripts/generate.py` run `uv run docs/scripts/explainers.py fetch`, or the
pages have no maps. `docs/explainers/*.yaml` and `*.json` must not change.

**Open.** Nothing for the author.

**Next.**

1. **The README.** The author, 28 December 2026: "Ensure consistency with the readme.md, and add some scientific
   eyecandy to there as well." Start at `README.md` and `docs/index.md`, which this stretch left alone. `pore-in-membrane`
   and the static figures of `docs/assets/figures/` are at hand in both themes.
2. **Round 3 of the digest** (`.claude/skills/np-gui/publish.md`, steps 1 to 6 and 9): topic `explainers`, label "Round 3,
   the real pages", built into `<git dir>/wp0.1127/digest/explainers/round-3/out/`, its `earlier` round 2's `shots/`.
   Render again what the README item changes. Plain words, one question a card, no identifiers, the earlier crop beside
   each changed one. Round 2's `equations-full-dark` is a light shot. Cards:
   - the current–voltage curve's axes (`voltage-full-light`, box `curve`; before: round 2's);
   - the flow switched off (`equations-flow-light`, boxes `flux` and `momentum`; before: round 2's);
   - the rewritten words, a page whole at a size that can be read (`phone-voltage-full-light` is 390 px wide);
   - the maps' ticks (`equations-wall-light`, box `maps`; before: round 2's);
   - the dark page, really dark (`equations-full-dark`);
   - the front page with its new figure (`index-full-light`, box `system`; the front page was in no earlier round);
   - the six panels on made-up values, said to be made up (`static-six-light`);
   - the README.

   What the author marked *keep* without a note goes under `stands_for` or `unjudged`. Commit `round-3/` and hand back
   `PUBLISH`.
3. On the author's marks, `/np-ship wp 0.1127` at `np-ship/SKILL.md` §4, step 1. Still to do there: the bodies of #1137
   and #1138; `usage.py --summary`; delete this note; `docs: WP0.1127 review recorded`; the early run; the titles of
   #1129, #1130, #1136 and #1137 end in a line break; the update onto `main`; and the follow-up chore that folds the axis
   rules into the general figure style, for the closing report.
