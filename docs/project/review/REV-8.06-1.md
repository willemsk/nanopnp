---
id: REV-8.06-1
title: The library's messages, as the workbench shows them, in plain words
area: interface
severity: medium
status: fixed
ruling: 'a design wish from WP8.06''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); fixed by WP8.16'
---

# REV-8.06-1: The library's messages, as the workbench shows them, in plain words

*Area:* interface. *Severity:* medium. *Found:* WP8.06's digest, round 1, the cards `equations`, `model-note`,
`link` and `physics` ([the record](../../design/reviews/2026-12-09-physics.md)).

The author: "Explanations should used ASD-STE language: concise, no jargon."; "Also here, \"NUM\" references
don't mean anything to a normal user."; "No PHY, NUM references". WP8.06 leaves the bracketed identifiers out of
each message the workbench shows (`gui/web/fields.py:plain`), names no clause or verifying case in the equations,
writes its own sentences by WB-52 and says a value the schema refuses as what it asks (WB-78). What stays is the
library's: a study's problem reads as the pipeline writes it, with case paths and quoted values, as "physics.model
'pnp' accepts numerics.continuation none only, not 'default_ladder'. … Set numerics.continuation: none, or choose a
model that accepts 'default_ladder': epnp-ns, pnp-ns."; and the equations' notes, `physics/terms.py`, which the
reference pages share.

**Deferred** to WP8.16, *the wording*, with REV-269's sweep: each message a user reads in ASD-STE100, a case path
named by its field's label where the workbench shows it, and a check that no string a screen shows holds a
requirement identifier (WB-78), on every suite as it moves.

The chore of pull request 801 made part of it a standing rule and did that part (RUL-p801-1, RUL-p801-2): no message
of the library, the command line or the workbench names an identifier, the clause moving to the error's `rule`, and no
message prints a Python list or mapping; a refused value is said as what the schema asks. What stays for WP8.16 is the
wording: a case path named by its field's label where the workbench shows it, each message read again in ASD-STE100,
and the schema's descriptions (REV-p801-1).

**Fixed** by WP8.16 (items 1, 2 and 7). A library message that the workbench shows names each value by its field's
label, and the library and the command line keep the case path (`gui/web/fields.py:plain`; VER-125 (a)). VER-88 (e)
holds every text of `gui/` to the plain style, and the kit's mark `words` finds an identifier in no state.
