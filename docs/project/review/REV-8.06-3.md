---
id: REV-8.06-3
title: A field's value in SI units beside its box
area: interface
severity: low
status: fixed
ruling: 'a design wish from WP8.06''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); settled by RUL-8.16-1 and built in WP8.16'
---

# REV-8.06-3: A field's value in SI units beside its box

*Area:* interface. *Severity:* low. *Found:* WP8.06's digest, round 1, the card `physics-2560`, its first pin
([the record](../../design/reviews/2026-12-09-physics.md)).

The author: "The fill in boxes can sit next to their names. I would add the expected unit at the right hand side
as well, or an automatically calculated value with SI units in grey?" WP8.06 puts each box beside its label and
its unit at its right (WB-79). The value turned into SI units, in grey beside the box, as 1 M shown with
"1000 mol m⁻³", is a new design wish: it needs a rule for which units a field shows it beside (a field already
in SI units shows none) and room in a 280 px pane.

**Deferred** to WP8.16: draw it on a board beside today's form, with the rule, for the author's verdict.

The chore of pull request 801 wrote the wish into the form's rule, "where useful" (RUL-p801-3; the design
document's WB-82): the board settles which fields show the value, in `--muted` after the unit.

**Fixed** by WP8.16 (items 17 to 21). At its plan the author ruled a setting in place of the grey value: "Let's build a
settings toggle to switch between SI and natural units." *Units* switches every number and every box between *Natural*
and *SI*, and changes no stored value (RUL-8.16-1 to RUL-8.16-3; WB-149; VER-125 (e) to (h) and (m) to (o)).
