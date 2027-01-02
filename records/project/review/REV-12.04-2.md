---
id: REV-12.04-2
title: "The charged ends of chains that a structure cuts short likely move ClyA-AS's water flow by 15 to 20 %, and nothing says so"
area: charge
severity: medium
status: open
ruling: 'none; found by the recorded leg of WP12.04, 2 January 2027'
---

# REV-12.04-2: the charged ends of chains that a structure cuts short

*Area:* charge. *Severity:* medium. *Found:* WP12.04's item 8, 2 January 2027, by the recorded leg of VAL-16 and VAL-17.

Stage 7 gives every chain a charged start and a charged end, +1 e and −1 e, because PDB2PQR cannot represent a neutral end
under CHARMM (§5.2). Where a structure leaves residues out at an end, that charge stands where the protein has none. ClyA's
frames hold residues 7 to 292 of a protein that goes on to 303, so neither end is the protein's own. The run names a
start only where its pKa lies below the pH (§5.2), and the net charge shows nothing, because the two ends cancel.

- **What it likely does:** in the recorded leg the program's own charge gives 15 to 20 % less water flow than the paper's on the
  same outline at most points, up to 26 % less current at 0.05 M, and a cation transport number up to 0.060 lower
  ([the numbers](../../../knowledge/08-validation-benchmarks/clya-as-on-the-programs-own-outline.md)). The two charges
  differ mainly at the chains' ends, by +11.3 e beside the narrow entrance and −11.3 e on the outer wall, because the paper's
  frames charge only one start and one end of the twelve.
- **What is untested:** that the ends alone make the difference. The two charges also differ by up to 1.9 e in places
  elsewhere.
- **Which is right is open too.** The paper's frames charge one start of twelve, most likely because PDB2PQR 2.1.1 took the
  dodecamer as one chain, and not by choice. The measured currents do not favour the program's charge.

*Recommendation:* test it before deciding, in about 2 machine hours, half of them PDB2PQR's. Solve the column `own` again with `charge.edits` that
take the ends' charge off every chain, `charge_change_e: -1` on `GLU 7` and `+1` on `HIS 292`. If the gap to the column
`paper` then closes, the author decides between a warning that names the chains that a structure cuts short and a key that
leaves their ends uncharged. WP12.05 compares a second pore, so its plan should first read how PlyAB's chains end.
