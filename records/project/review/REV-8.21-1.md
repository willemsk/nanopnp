---
id: REV-8.21-1
title: The molecule's One subunit switch drawn as an icon
area: interface
severity: low
status: fixed
ruling: 'a design wish from WP8.21''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); the author asked that it be solved in a future package; fixed by WP8.16'
---

# REV-8.21-1: The molecule's One subunit switch drawn as an icon

*Area:* interface. *Severity:* low. *Found:* WP8.21's digest, round 2, the card `molecule-strip`
([the record](../../design/reviews/2026-12-14-views.md)).

The author kept the molecule's strip and wrote: "Log as a REV to solve in a future WP: Replace the \"One subunit\"
button by an icon." The strip's tools are icons named on hover (D9), but a scene's switches are drawn as text toggle
buttons: Meso's *One subunit* (`gui/workbench/suites/meso.py`, the molecule scene's `switches`) is the only one a
suite sends today, and it stands at the strip's end as the one word-button among icons.

**Deferred** to WP8.16, *the digests' wishes*: a switch gains an icon of its own (a scene's `MoleculeSwitch` naming
one from the strip's set, `web/plugins/views/icons.ts`), drawn as the other tools are, with its label as the hover
name and the accessible name, and its pressed state shown; *One subunit* takes one.

**Fixed** by WP8.16 (item 10). A scene's switch names an icon: *One subunit* a ring with a wedge apart, and Molecular's
*Cut* a pair of scissors. Its label is the hover name and the accessible name, and it is drawn pressed as the scene says
(VER-125 (b) and (j)).
