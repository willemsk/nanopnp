---
id: REV-8.26-1
title: A map's column of colour bars and keys takes much width for what it holds
area: interface
severity: low
status: fixed
ruling: 'the NOTE of WP8.19''s ruling record on item 38, the carrying session''s choice, confirmed by the author (RUL-8.19-10); WP8.19''s item 39 (D9)'
---

# REV-8.26-1: a map's column of colour bars and keys takes much width for what it holds

*Area:* interface. *Severity:* low. *Found:* WP8.26's digest, round 2, the cards `charge-probe` and `outline-editor`
([the record](../../design/reviews/2026-12-21-meso.md)).

The author kept both cards and asked, in a note and a pin: "Colourbar label + legend takes a lot of horizontal
whitespace next to the density map, can this be more efficient?" As built (`web/plugins/views/map/furniture.ts`,
`layout` and `drawColumn`), a map with a bar or a key keeps a column beside the plot as wide as its content on one
line, at least 96 px and at most a third of the map. At 1440 × 900 the column of Charge map and of Outline takes that
third, about 155 px: the bar's title wraps over two lines above a 14 px strip whose ends' texts repeat the title's
unit, the strip's height holds no text between its ends, and a key's entry such as *Worst plane (lattice), z =
5.595 nm* wraps under it.

On these two screens a narrower column would not enlarge the map, whose fit is limited by its height: the pore's
24.5 nm of z fill the plot's 610 px at 23.5 px nm⁻¹, while the plot's width already shows r from −1.2 to 7.9 nm
against the model's 6.5. The room pays where the map is limited by its width: zoomed to the constriction, over a
continuum domain wider than it is tall, or in a narrower view.

*Recommendation:* the package that next changes the map's furniture, or one the author asks for, offers a lean column
as a choice panel (`/np-gui`) before it is built: the bar's title turned to run along its strip, as the z axis's title
is; the unit said once, in the title, and not again at the strip's ends; a key's entry shortened under WB-127, a
check's height said by its line's own label on the plot; and the key set below the plot where the map is limited by
its width. The rule, a map's furniture taking no more width than it needs, then folds into `docs/design/workbench.md`
and the GUI reviewer's checklist (RUL-p801-5).

*Fixed:* WP8.19's item 39 (WB-159). The bar's title runs along its strip and says the unit once, a worst plane's height
stands on its line, and the key and the notes stand under the plot where the map is limited by its width. On a pore cut
to residues 100 to 130 at 1440 × 900 the plot of Charge map is 274 px wide, where it was 214, and Outline's 302.
