---
id: REV-8.07-1
title: A colour scale's range set by the user
area: interface
severity: low
status: deferred
ruling: 'a design wish from WP8.07''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); moved by RUL-P8.4-11 to WP8.21'
---

# REV-8.07-1: A colour scale's range set by the user

*Area:* interface. *Severity:* low. *Found:* WP8.07's digest, round 1, the card `sicn`
([the record](../../design/reviews/2026-12-10-continuum.md)).

The card asked whether Mesh's map, coloured by SICN, should span the mesh's own range rather than 0 to 1, as a good
mesh is all one pale colour. The author: "You should be able to adjust the range as is desired. That should be
inherent to the plotting system though." Today each colour bar of `views:map` takes its range from the server's
scene (`scenes.py:_bar`, the layer's `scale`), and no view lets a user set it; the plot's axes have no range of the
user's either (REV-8.06-2).

**Deferred** to WP8.16: a range of the user's for every colour scale of the plotting system, `views:map` and the
plots alike, set from the bar's ends or the view's properties, with the keyboard, and a reset to the scene's range;
put to the author with a drawn board first. Mesh's SICN and gamma keep 0 to 1 until then. The rule is general
beyond Continuum, so the chore after WP8.07's merge folds it into the design document and the GUI reviewer's
checklist (RUL-p801-5), and a review names a colour scale without it against this item until WP8.16 builds it.

**Moved** (RUL-P8.4-11, 13 December 2026): WP8.21, the shared views' second pass, where the workbench audit of that day repeats it ([the ledger](../../plans/phase-8/audit-ledger.md)).
