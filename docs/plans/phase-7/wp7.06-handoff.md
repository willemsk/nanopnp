# WP7.06 hand-off

## Step

Plan, first helper (Fable 5.2 at high): the draft is grounded on `078128e`; D1 and D5 are with the author.

## Done

- `docs: WP7.06 plan draft`: the draft, `wp7.06-the-shells-numbers-into-the-library.md` beside this note, whole
  but for the rulings: its Decisions, Grounding, Implementation details, Work items, Verification and Out of scope
  are written for the recommended answers.

## Measured

- `np.histogram(q, bins=10, range=(0.0, 1.0))` has the edges `0.30000000000000004`, `0.6000000000000001` and
  `0.7000000000000001`; `np.arange(11) / 10` equals the floats of the band's text, `f"{low:.1f}"`. A quality of
  exactly 0.3, 0.6 or 0.7 is counted one bar below the bar that fills it.
- 2,757 words in the draft: 890 in Grounding, 327 in Implementation details, 1,554 outside both; 273 in the
  In brief.

## Decided

- The author picked Fable 5.2 at high effort as the planning model.
- Six of the eight decisions are the plan's or settled. Close calls for the report: the two colour-scale rules
  stay two, by §8.1's list of Phase 7's screen changes, and are not asked (D4); the element means live in
  `post/`, not `charge/`, which cannot read `post.export.FIXED_CHARGE_ATTRIBUTE` (D2); the render child keeps
  its reads of the run's record and store (D3); the shell keeps the angles' rounding (D6); each number is tested
  in a file that imports no `gui` module, beside the three shell tests of VER-60, which stay (D7).
- The plan's pull request is not open: the branch held no commit ahead of `main`. The next helper opens it.
- The finishing commit owes: the ruling record
  `specification/history/wp7.06-the-shells-numbers-into-the-library.md` with its `.holds.yaml`; the status line,
  D1's and D5's *Why/source*, the In brief's **Your call** and `### Open questions`; the Phase 7 plan's WP7.06
  entry where an answer moves it; the stream's `current.md`; the self-check; the plan's pull request.

## Open

1. "Which of the numbers that the workbench works out for itself should this package move into the library?"
   Options: "The survey's list (Recommended)"; "The entry's six only"; "The list and the 3D scenes".
2. "Should the library hold one rule for a mesh-quality bar's count and its fill?" Options: "One rule
   (Recommended)"; "Leave both as they are".

## Next

Read the draft, then `.claude/skills/np-plan/rulings.md`. Record the answers as RUL-7.06-1 and RUL-7.06-2. By
answer:

1. "The survey's list": as drafted. "The entry's six only": drop the membrane warning from D1, item 6, its
   details and its verification row; `gui/web/tools.py:membrane_warning` and `MEMBRANE_OFF_NM` stay; add
   REV-7.06-1 for the phase's criterion 5, owned by the close, WP7.17. "The list and the 3D scenes": a new
   survey, on Fable. Ground a `post/scenes.py` that takes `gui/render.py:render`'s restore and
   `ngsolve.webgui.Draw` call and `render_charge`'s, returning the scene's data, its field names and its element
   count; `_fix_range`, the scene files' names and their sweep stay. `gui` stays in `backend:` through
   `gui/web/selftest.py`. Add an item and its test's route to a scene (`tests/tier1/test_gui_render.py`).
2. "One rule": as drafted, and amend §8.1's Phase 7 GUI increment
   (`specification/08-implementation-plan/01-phases-and-gates.md`, the row "| 7 | None. The shell follows …") in
   the same commit: a screen also changes where a mesh-quality bar counts an element whose quality lies on its
   edge with the bar that fills it; name it in the plan's **Pointers**. "Leave both as they are":
   `quality_histogram` keeps `np.histogram(values, bins=bins, range=(0.0, 1.0))`, `in_band` stays `_mesh_layer`'s
   expression, the test row asserts each alone and the disagreement at 0.6, and REV-7.06-1 (or -2) records it for
   Phase 8's rebuild.

Then finish as `np-plan/wp.md`'s *Finishing* says, to the commit `docs: WP7.06 implementation plan` and the
pull request `docs: plan WP7.06: The shell's numbers into the library`.
