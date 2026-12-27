---
id: REV-8.19-1
title: No case with an analyte in its mesh solves, and the pipeline would let the fluid slip on it
area: physics
severity: medium
status: accepted
ruling: 'none; found at WP8.19''s item 27. Accepted for Phase 11, the analyte''s forces (FR-21, FR-22), by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change'
---

# REV-8.19-1: no case with an analyte in its mesh solves

*Area:* physics. *Severity:* medium. *Found:* WP8.19's item 27, on 27 December 2026, while a case that asks for
`analyte_force` was sought for REV-p888-2.

`outputs: [analyte_force]` is offered by the guide and accepted for a mesh with the material `analyte`. No kept case
or test walks one: the tests of `tests/tier2/physics/` solve on a mesh and with boundaries of their own. A case was
made of a pore of 2 nm radius with a sphere of 1 nm radius at its centre (`mesh_pore_with_analyte`, read through
`inputs.mesh`, its seams mapped to `interface`). It stops at the ladder's first transport rung with "UMFPACK
factorisation failed", at 5,472 and at 2,379 unknowns, with the corrections on and off. So no wrong number is given.
Two faults stand behind it:

1. **The axis.** The mesh that the pipeline reads in holds one boundary region `axis`, beside the fluid and beside the
   body. The concentrations' space is defined on the fluid's domains, and NGSolve then also counts the unknowns of that
   whole region, so those on the axis inside the body are free and stand in no equation: 9 empty rows of 629 on the
   coarse mesh. The mesh as Netgen makes it has an `axis` region for each stretch, and solves.
2. **The slip.** `mesh/primitives.py:DEFAULT_BOUNDARIES`, which the ladder uses, sets `u = 0` on `wall|membrane` and
   not on `analyte`. §4's table of boundaries asks for no-slip on `Γ_a`. Solved directly on Netgen's own mesh with these
   boundaries, the speed on the body's surface is not zero, while on the wall it is. Correcting the first fault alone
   would therefore give a wrong force with no word said.

*Recommendation:* the package of Phase 11 that brings the analyte into a case mends both together, with a case walked by
`Session.run` and compared with `tests/tier2/physics/test_force_routes.py`'s three routes. Not mended at WP8.19: it is
older code that the close neither touched nor broke, and the capability is Phase 11's.

*Carried* (27 December 2026). Accepted for Phase 11, the analyte's forces. The session that carries WP8.19 decided this
and not the author, on the author's delegation. Phase 11 brings the analyte into a case, and the two faults must be
mended together. The package of Phase 11 that does so holds it next. The decision is open to the author's change, and is
recorded in [WP8.19's ruling record](../../../specification/history/wp8.19-the-close.md).
