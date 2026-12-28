---
id: REV-8.19-4
title: Whether OPM becomes the default source of a fetch, and gives the membrane its thickness
area: interface
severity: low
status: deferred
ruling: 'none; left by WP8.19''s plan (D11) and RUL-8.19-8, which adds OPM as a choice. Owned by the project''s re-plan after Phase 8. Placed in Phase 9, with the structure pipeline''s loose ends, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-4: OPM as the default source of a fetch, and its thickness for the membrane

*Area:* interface. *Severity:* low. *Found:* WP8.19's plan ([the plan](../../plans/phase-8/wp8.19-the-close.md), D11,
*Grounding* and *Out of scope*), on 26 December 2026, from the author's question about the fetch by PDB ID.

Two questions are open. Should OPM become the default source of a fetch by PDB ID, with RCSB behind it for what OPM does
not hold? And should OPM's thickness for an entry be offered for the membrane?

The author wrote: "I wonder if we would should not use the OPM database by default, as structures are already aligned
there (https://opm.phar.umich.edu/)." Told what OPM gives and lacks, the author chose "Add OPM now, as a choice"
(RUL-8.19-8). RCSB stays the default. OPM as the default source is not ruled, and the author has not ruled on the
thickness.

What the plan found on OPM, on 26 December 2026:

- OPM places a structure in its membrane, with the bilayer's centre at z = 0 and its normal along z.
- It holds membrane proteins alone, and not every one. A researcher's report, resting on its quoted passages alone,
  gives about 14,000 representative entries. `1ubq` and one designed pore answered 404.
- It holds one file for each entry, so it has no assembly to choose.
- No terms of use were found for its files. The Apache 2.0 licence that it states covers its interface alone.
- Its files' address is named by the site's own script alone, and may move.
- Its interface answers `/primary_structures/pdbid/<id>` with the entry's `thickness` and `tilt`. For `2wcd` it gives a
  thickness of 30.8, with an error of 0.7. The file of 2WCD holds two planes of dummy atoms at z = ±15.4 Å.

Today the fetch reads no interface of OPM's. It takes the file alone, from the address that the site's script names. A
comment in `structure/fetch.py` says that the file opens with a REMARK that gives the membrane's half-thickness.

*Recommendation:* put both questions to the author at the project's re-plan after Phase 8's close. The re-plan owns this
item.
