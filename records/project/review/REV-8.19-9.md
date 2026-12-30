---
id: REV-8.19-9
title: 'Meso''s and Molecular''s screens: marks, contrast and layout'
area: interface
severity: low
status: fixed
ruling: 'none; found by the screen review and the plugin''s critique of WP8.19''s stack at its ship. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-9: meso's and Molecular's screens: marks, contrast and layout

*Area:* interface. *Severity:* low. *Found:* WP8.19's ship, on 27 December 2026, in the shots of the stack's screens.
All are older than WP8.19, except that its *PDB ID* section, now three fields, makes the form's order worse.

- On *Outline*'s map the outline and the probe radius have under 3:1 contrast on the density's purple (WB-24), and the keyed isolevel and lumen radius lie hidden under the outline.
- The molecule's charge bar in the dark theme has a pale middle, where the map's has a dark one (WB-49).
- Zero charge inside the pore looks like no data, since no outline of the pore is drawn on the charge map.
- Meso's *Structure* view draws the pore very small, and its toolbar wraps one icon alone to a second row.
- In *Conservation checks* the verdict breaks between its mark and *within*. *Residues, pore* is set 4 px off its column, *Everything* has no gap before its arrow, and *Boundary ring, of the interior's largest* is long (WB-127).
- In Prepare, the third way to give a structure, *PDB ID*, comes after the orientation of the first two; nothing lists an entry's assemblies; only the (i) says that a fetch replaces the structure file; two controls are called *Chains*; the footer's *Build ensemble* names the next tool; and *Save prepared structure* stands under it, not beside it (WB-103, RUL-8.16-14).

*Recommendation:* draw map lines with the casing that contours have, and group the three ways to give a structure under *Structure file*.

*Carried* (27 December 2026). Deferred to the project's re-plan by the session that carries WP8.19, not by the author, on
the author's delegation, and open to their change. The re-plan holds it next.

**Fixed** by WP0.1201's items 2, 6, 10 and 11, but for two of its points. The molecule's charge bar keeps its pale middle,
because it shows the colours that the atoms have, and a dark middle would hide neutral residues on the molecule's dark
ground (WB-49; the plan's D10). The list of an entry's assemblies is REV-0.1201-1, for Phase 9.
