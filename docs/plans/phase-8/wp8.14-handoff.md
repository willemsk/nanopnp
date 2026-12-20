# WP8.14 hand-off, plan review fixed, one question open

- **Step:** Plan, review: the main session's `code-review` of the plan at `7c0b5d9` reported five findings; this
  fixer (Opus 5.5 at high, the author's choice) applied all five (`np-plan/review.md` steps 3 and 4) and handed back
  `ASK` for one question the first fix uncovered. Step 5, the summary, waits for the answer.
- **Done:** `docs: WP8.14 implementation plan, review fixes` (this commit): the plan, VER-116 (h) and (i), WB-125 and
  WB-126, `docs/code_reviews/wp8.14.md`, `current.md` and this note. PR #920's body is updated; its *Fresh-context
  review* box is left for the main session.
- **Measured:** the plan is 6,336 words, 1,470 of them `### Grounding` and 1,350 `### Implementation details`; its
  In brief 287. `decisions.py --check` and `duplicates.py` passed.
- **Decided:** finding 5 was confirmed in part: `states.boot("charged-tube", …)`'s continuum model names its PQR
  molecular model, so Meso draws that model's list; `molecular()` is None only where `charge_case` refuses and no
  atoms are drawn, and *Layers* is then held. The empty model's hold reuses `NO_STRUCTURE`. VER-116 (a) keeps its
  2WCD wording; the plan's row adds chains A to L of `DEPOSITED_2WCD` beside the ring.
- **Open:** Q1, quoted: "Charge map's new layer draws the dielectric on the mesh: how much of each element near the
  protein's surface is solid, from 0 to 1. It needs a transition width above 0. Today that width belongs to a
  study, not to a model, so the charge Meso builds for a model alone never has one, and the layer would always say
  each material takes its constant. Where should the width be kept? (The dielectric on the mesh, D11; Q1;
  REV-274's point 3)"
- **Next:** record the author's answer as RUL-8.14-6 in
  `specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md` and its `.holds.yaml`
  (`.claude/workflow/rulings.md`), then apply it to the plan's D11, its Grounding under D11, item 19 and (o)'s row,
  and remove Q1. If the answer is *On the continuum model*: §5.3.1's owners sentence in
  `specification/05-software-design/03-1-case-file.md` gains `charge.dielectric_transition_nm` for the continuum
  model, `io/models.py:OWNERS` gains its row in item 19, Charge map's form gains the field, and VER-116 (o) draws
  the layer on a `MesoModel` whose continuum model sets 0.2 nm. If *leave the layer out*: move D11, item 19 and
  VER-116 (o) out, REV-274's point 3 to a review item's later package. Re-count, update `current.md` and PR #920's
  body (`gh api -X PATCH`), commit `docs: WP8.14 implementation plan, review fixes 2`, and hand back `DONE` with the
  manager's summary (`.claude/skills/np-plan/summary.md`).
