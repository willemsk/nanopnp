# WP8.21 hand-off

**Step:** implement, item 14 done: the digest's marks collected and acted on, the item ticked. Every work item is
ticked; what remains of implement is `.claude/skills/np-implement/finish.md` (*Keeping the record straight* and
*Finishing*). VER-106 (m) still fails in a whole-file run (task 22), untouched by this step.

**Done:**
- `5193880b` feat: a colour range typed upside down reverses the colour map (WP8.21 item 14): the record
  `docs/design/reviews/2026-12-14-views.md`; `scenes.py` (`BarColours.typed` ordered, `.reversed`; `Bar.reversed`;
  `_bar` flips the tables), `scenes.d.ts`, `map/furniture.ts` and `map/view.ts`; WB-111 and VER-103 (t) amended; the
  changelog note; `map-inverted` in `views.states.json` types 50 to −50 mV; REV-8.21-1 and REV-8.21-2 (deferred to
  WP8.16, listed in its phase-plan entry); item 14 ticked with its Outcome; `current.md`.
- This note's commit.

**Measured:**
- `map-inverted` shot again alone (`render_workbench.py --kit <r> --states views.states.json --only k1 --state-ids
  map-inverted --shots <r>/shots`): K1 0 of 2 runs failing. The shots are kept in `<git common dir>/wp8.21/digest/after/`.
- `tests/tier1/test_gui_scenes.py`: 11 of 11 passed. `tests/tier1/test_gui_views_map.py` with the browser required:
  27 of 27 passed in 70 s. A first whole-file run failed (j) once while a render ran beside it; (j) passed alone and
  in the second whole-file run.
- `pytest -m records`: 3 of 3 passed.

**Decided:**
- The author's direction for `range-inverted`, "reverse the color map once the values flip", is built as asked:
  *Colours from* keeps the colour map's first colour, so a range typed from its greater end runs the colours
  backwards. The bar keeps its lesser end at its foot, and the foot's button focuses *Colours to*. The fields' help
  says "Colours from above Colours to reverses the colour map." No ruling was asked: the mark is the author's answer,
  and WB-111 records it.
- The author's question on other programs is answered in the record from memory, said there to be unchecked.
- The two notes on kept cards are review items `deferred` to WP8.16, following the phase plan's rule that a design
  wish from a digest is WP8.16's; neither note named a package.
- The round's shots in `docs/design/views/round-2/` stay as the author judged them; the new shots are not committed.
- The worktree needed `npm ci` in `.claude/scripts/gui/` before `render_workbench.py --kit` would run (axe-core),
  and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
  since Playwright's own browser (1255) is absent.
- Observed, not acted on: rendered alone, `map-inverted` shows the molecular model's form above the map's properties,
  where the round's batch render showed the map's properties alone. No web file changed between them.

**Open:** none.

**Next:** the next helper follows `.claude/skills/np-implement/finish.md` from *Keeping the record straight*: the
delivered summary under the plan's **Status** line, both plans' **Status** lines, the phase plan's WP8.21 section cut to
its *Delivered* line, `current.md`, the knowledge-log note in `knowledge/log.d/`, then *Finishing*'s checks. No
package pull request is open (only the plan's, 862, merged), so it writes the PR's title to
`$(git rev-parse --git-common-dir)/np-pr-title` and its body to `np-pr.md` there by `.claude/workflow/finish.md`'s *PR
contract*, its *Verification* saying the review awaits `/np-ship`, and hands back `DONE` with `land: yes`. Model: Opus 5.5
at high effort.
