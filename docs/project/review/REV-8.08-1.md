---
id: REV-8.08-1
title: A PQR model opens on Prepare, whose form is held
area: interface
severity: low
status: fixed
ruling: 'a finding of WP8.08''s measures whose fix moves WB-75, deferred to WP8.17, which owns the PQR model and the first structure (RUL-P8.3-4); fixed in WP8.17'
---

# REV-8.08-1: A PQR model opens on Prepare, whose form is held

*Area:* interface. *Severity:* low. *Found:* WP8.08's measures, the state `pqr` of
`.claude/scripts/gui/molecular.states.json`.

Molecular's *Reset the layout*, and a click on the item's own row, open the item's first tool, as WB-75 says:
Prepare structure. A molecular model that reads a PQR file has no structure, so Prepare's form is held and says
why, and its view, *Orientation*, shows the PQR's atoms side on beside the *Structure* view that View opens. The
user sees a held form and two views of the same atoms.

The fix moves a rule: the item's row would stand for its first tool that is not held (WB-75), or Prepare would open
*Structure* for a model with no structure (D3). The tool's `views(item)` is synchronous and knows no model's
state, so either needs the host to read the tools' states before it lays out the views.

*Recommendation:* WP8.17, which gives a PQR model its *Open structure…* and a first structure, settles which tool a
model with no structure opens on, and amends WB-75 or D3 with it.

**Fixed** (RUL-8.17-3; WP8.17, 25 December 2026). An item's row opens its first tool whose form is not held, which
amends WB-75: a PQR model opens on View (WB-152; VER-126 (f), (n)).
