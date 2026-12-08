# WP8.05 hand-off, ship: pulled-in REVs

## Step
Ship, after the report. The author pulled in REV-8.05-4 and REV-8.05-5 on PR #787. The builder fixed both; the diff review at medium effort is next.

## Done
- 4b745c4 fix: the map carries a plane's fill, picked material, band and key; scenes re-exports the plot's types (one commit for both REVs; REV files already `status: fixed`, changelog extended).
- Landed head: 3a6198e.

## Measured
- Builder: test_gui_scenes, test_gui_views_map, test_gui_views_others, test_gui_views_linked: 19 passed; biome ci, npm run build and `just docs` clean.

## Decided
- The author pulled in REV-8.05-4 and -5; np-reviewer reviews the diff a8ba45e..3a6198e alone at medium (BF5, BF8).

## Open
none.

## Next
Read the reviewer's reply. Fix any small finding through `WORKER` (np-builder) and re-review it at medium. Then remove REV-8.05-4 and -5 from PR #787's **Deliberately not done**, delete this note in the commit `docs: WP8.05 pulled-in REVs recorded`, and hand back `WAIT` for CI on PR #787 with `land: yes`.
