- **Fixed**
  - A structure no longer stops at the protonation stage where PDB2PQR turns a side chain to clear a clash with a
    hydrogen that it added, as it does to `GLU 246` of the prepared 2WCD at pH 4.5 (PHY-16, VER-57). The side chain is
    used where PDB2PQR put it, in a produced frame and in a supplied `inputs.pqr`, and the run warns and records each
    turned residue. A turn that pulls the terminal oxygen of a chain's last residue out of place is refused by name, now
    also where PDB2PQR rebuilt that side chain from Cβ, which passed unseen before.
