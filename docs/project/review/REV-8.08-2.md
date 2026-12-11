---
id: REV-8.08-2
title: Cut away the front half leaves the whole pore in view
area: interface
severity: medium
status: fixed
ruling: 'the author''s note on the digest card `cut-away`, "Log this as a REV item to address later", deferred to WP8.09, whose Mol* beside an (r, z) view opens with the near half cut away (WB-44); fixed in WP8.09 (item 4): `gui/web/molview.py:_cut`'
---

# REV-8.08-2: Cut away the front half leaves the whole pore in view

*Area:* interface. *Severity:* medium. *Found:* the author, marking WP8.08's digest, round 2, card `cut-away`
(`docs/design/reviews/2026-12-10-molecular-2.md`).

With View's *Cut away the front half* on, the pore turns side on with its axis, but no half of it is gone: "I don't
think the view is cut, as I still see the whole pore." The shot is `frame-view-clipped-light` of
`docs/design/molecular/round-2/`.

`gui/web/molview.py:scene` puts a `clip` node, a plane through the axis with normal
`(−sin φ, cos φ, 0)`, under the representation, and aims the camera from `target − d · normal`, on the plane's
negative side. Two causes fit what the shot shows and are not yet told apart: Mol* keeps the half on the normal's
side it is not given, so the far half is cut and the near half, which hides it, stays; or the viewer drops the
`clip` node of this MolViewSpec version and nothing is cut. The classic workbench draws the same scene, so the
fault is not one of WP8.08's move.

*Recommendation:* WP8.09, whose Mol* beside an (r, z) view opens side on with the near half cut away (WB-44), tells
the two causes apart in the browser, fixes the cut for View and for its own view, and adds the check that a cut
view draws no atom in front of the plane.

**Fixed** (WP8.09, 11 December 2026, item 4). The first cause: Mol* 5.13.1's MolViewSpec loader turns its own clip
plane, normal +y, onto the normal given about their cross product, which a normal along −y lacks, so the plane kept
+y and cut the far half. `gui/web/molview.py:_cut` gives such a plane its normal +y with `invert`, for View and for
Meso's *Structure*; on `pore-prepared` a 9 by 9 grid of picks over the canvas found 5 atoms over 1 Å in front of the
axis before and none after (VER-106 (m); [the knowledge
note](../../../knowledge/07-software-stack/the-molecular-suite-in-the-rebuilt-workbench.md)).
