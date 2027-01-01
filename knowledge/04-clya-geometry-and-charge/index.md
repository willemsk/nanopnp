# ClyA-AS — geometry, fixed charge, and validation targets

* [ClyA-AS — geometry, fixed charge, and validation targets (overview)](00-overview.md) - The ClyA-AS pipelines from structure to geometry, charge and mesh, and the numeric validation targets.
* [1. Geometry pipeline, as executed](01-geometry-pipeline-as-executed.md) - The geometry pipeline as executed, with measurements on the MD archive, the contour script and 2WCD.
* [2. Model geometry and conventions](02-model-geometry-and-conventions.md) - The model geometry and its conventions, with the bilayer profile and the ion-exclusion shell measured.
* [3. Fixed-charge pipeline](03-fixed-charge-pipeline.md) - The fixed-charge pipeline: the delivered table, the 1.25 % aliasing and the closed-form kernel.
* [4. Mesh](04-mesh.md) - The thesis states no mesh; the delivered polygon's spacing and feature size; the drawn membrane corners.
* [5. Solver and sweeps](05-solver-and-sweeps.md) - The solver and sweep settings of the reference case.
* [6. Validation targets](06-validation-targets.md) - The validation targets: transport number, radial potential, conductance, rectification and electro-osmosis.
* [7. Stated limitations and caveats](07-stated-limitations-and-caveats.md) - The limitations and caveats the source work states.
* [8. Gaps and ambiguities (questions for the author)](08-gaps-and-ambiguities-questions-for-the.md) - Gaps and ambiguities in the source, as questions for the author.
* [Tier-1 test evidence: contours and charge deposition](09-tier-1-test-evidence-contours-and.md) - What the Tier-1 tests of contour extraction and charge deposition establish.
* [Tier-1 test evidence: the derived dielectric's transition](10-tier-1-test-evidence-the-derived.md) - What the Tier-1 tests of the derived dielectric's transition establish.
* [Tier-1 test evidence: the VAL-05 harness and its closed forms](11-tier-1-test-evidence-the-val-05-harness.md) - What the Tier-1 tests of the VAL-05 harness and its closed forms establish.
* [Tier-2 test evidence: quadrature gates, the exclusion shell and the contour](12-tier-2-test-evidence-quadrature-gates.md) - What the Tier-2 tests of quadrature gates, the exclusion shell and the contour establish.
* [Tier-3 test evidence: the charged-tube sweep and the table's margin](13-tier-3-test-evidence-the-charged-tube.md) - What the Tier-3 tests of the charged-tube sweep and the reference charge table's margin establish.
* [PDB2PQR's residue and hydrogen names, and the protonated density](14-pdb2pqrs-residue-and-hydrogen-names-and-the-protonated-density.md) - Which residue name PDB2PQR writes for a protonated side chain, which radius each atom takes from the CHARMM set, and why the protonated density needs the state patch.
* [The channel's axis of 2WCD against its ring axis](15-the-channel-axis-of-2wcd.md) - What the channel-axis method measures on chains A–L of 2WCD, the two limits that rest on it, and where the method is known to be weak.
* [The charge check's reach against a shifted outline of 2WCD](16-the-charge-checks-reach-against-a-shifted-outline.md) - The deposit's solid share of 2WCD's built outline supplied beside its structure and shifted along z, which shifts stage 5 and the deposit's gates refuse, and how far a frame error passes.
* [A charge that follows the local pH, on ClyA](a-charge-that-follows-the-local-ph.md) - What spike 2026-12-fd-12 found when ClyA's titratable charge followed the local pH inside the solve, how large the choice of join to PROPKA's pKa values is against that effect, and what the charge stage has to hand to the solve.
