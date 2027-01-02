---
id: REV-12.04-1
title: "The transport number's gap from the paper grows above 2 M, and no known cause explains it"
area: physics
severity: low
status: open
ruling: 'RUL-12.04-8 accepts the misses on record; the cause stays unknown'
---

# REV-12.04-1: the transport number's gap above 2 M is unexplained

*Area:* physics. *Severity:* low. *Found:* WP12.04's item 10, 2 January 2027, by the full set of the comparison.

The full model's cation transport number lies below the paper's at every salt. From 0.5 M up the gap is
smallest near 2 M, 0.0003 to 0.0005, and it grows to 0.0015 at 5 M, twice its tolerance of 0.00074. The value there is
0.444, so the gap is 0.3 % of it.

- **The fixed charge explains at most a third of it at 5 M.** Its estimated part falls with the salt, from 0.0009 at 3 M
  to 0.0005 at 5 M (REV-12.03-1).
- **The mesh and the elements explain under a tenth.** In the reference's settings at 5 M and ±150 mV the gap is 0.0013
  to 0.0014.
- **The corrections carry the rest.** Against the paper's own table of each model, the gap at 5 M is 0.0006 to 0.0007
  without the concentration's corrections, 0.0007 to 0.0008 without the wall's, 0.0014 without the ions' size, and 0.0002
  in the classical model.

The author accepted the 17 misses at 4 and 5 M on record, and finds them "well within what one could expect given that we
changed the entire solving stack" (RUL-12.04-8). No run has tested that, and the solves above already leave out the mesh
and the elements.

*Recommendation:* nothing before v0.11. A later look would read how the reference model evaluates the concentration's and
the wall's corrections above 2 M, beside PHY-11 to PHY-13, and above all where an ion passes the fits' end at 5.3 M. It
would then solve 5 M and ±150 mV with the one difference found, two solves of about 5 minutes each. Nothing waits for
it.
