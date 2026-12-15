# Log

Entries are the dated events the notes record, newest first; git holds every earlier edit.

## 2026-12-15
* **Record**: two Python threads restoring solves in NGSolve at once end the process with a segmentation fault in `ngcomp::SetValues`, so the workbench's server writes a run's fields file under one lock for the process (WP8.12; VER-112) ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md#817-two-threads-restoring-solves-at-once-crash-the-process))

## 2026-12-06
* **Record**: ClyA-AS on the shipped reference outline with the paper's 50 charge frames at −72 e, 44,316 elements, stabilisation `none`, converges at all 27 points of 0.05, 0.5 and 3 M by nine biases; its current and conductance lie within 1.2 % of the paper's COMSOL values, the transport number within 0.0019, the water flow within 1.1 % and the rectification within 1.5 %, and three meshes move the current 0.003 % at 0.5 M and +50 mV, so the gap is not the mesh's (WP7.17; BC8; RUL-7.17-1 to RUL-7.17-3) ([The first comparison with the paper](08-validation-benchmarks/the-first-comparison-with-the-paper.md))
* **Record**: the paper's charge frames do not register to the prod5 trajectory at CG of HIS 292 of chain C, 1.06 Å off in 33 of 50 frames, so the five frozen points on the outline stages 1 to 5 build are refused at the charge step (WP7.17; RUL-7.17-5; REV-7.17-1) ([The first comparison with the paper](08-validation-benchmarks/the-first-comparison-with-the-paper.md))

## 2026-12-05
* **Record**: a number-stability walk left with one recorded mesh, recorded new or re-pinned with `--update` on Linux, has no mesh-moved tolerance, and where its test runs on macOS and Windows each leg fails until those meshes are folded in; `2wcd-shell`, re-pinned so by WP7.09, failed the nightly and release legs there from v0.8.0-alpha.10, and its macOS and Windows meshes lie 2.2e-14 from the Linux pin (VER-62) ([Netgen meshes a round-off move of a region apart](06-numerics-fem/netgen-meshes-a-round-off-move-of-a-region-apart.md))
* **Record**: the path that sweeps the salt in the classical model and switches the corrections on at the target is refused at an idealised tube's 5 M corners at −0.05 C/m², its last classical rung past the packing limit, Φ = 1.0006 near the mouths, where NUM-18's ladder converges; where both paths return quantities they lie within 2.0 × 10⁻¹² relative, so NUM-18's ladder stands (WP7.15; NUM-18; REV-283) ([The continuation trial, the corrections at the target salt](06-numerics-fem/the-continuation-trial.md))
* **Record**: NUM-02's log branch moves the corners' quantities by up to 2.5 × 10⁻⁴ at 0.005 M and 9.0 × 10⁻⁷ at 5 M, and climbs the −0.05 C/m² charge ramp at damping 0.2 where the primitive climb needs 0.08; it is refused at the same strong-salt rung (WP7.15; GU-23) ([The continuation trial, the corrections at the target salt](06-numerics-fem/the-continuation-trial.md))
* **Record**: on a 16,562-cell tube the threaded assembly takes the Jacobian and residual from 75.8 s to 19.9 s and the solve stage from 217.4 s to 150.9 s; inside NGSolve's task manager the BLAS under UMFPACK must be held to one thread, or the quick-start's solve runs 2.8 times slower on four cores (WP7.16; QR-07; RUL-7.16-3, RUL-7.16-5) ([The speed-up, where a solve's time goes](06-numerics-fem/the-speed-up.md))
* **Record**: QR-07's whole solve, 1,000,560 unknowns, takes 1,570 s and 8,872 MiB under UMFPACK on four cores, and 866 s and 11,212 MiB under PARDISO from pip's `mkl`, the quantities equal to 2.9e-13; UMFPACK's held `Update()` is no cheaper than a fresh factorisation at that size, PARDISO's halves it (WP7.16; NUM-21; REV-281) ([The speed-up, where a solve's time goes](06-numerics-fem/the-speed-up.md))
* **Record**: a headless Chrome on a Colab T4 through `google-colab-cli` 0.8.1 pinned by its wheel's sha256: an `authorized_user` login file of one JSON object, the session's commands because `colab run` uploads only its script, `libnvidia-gl-<driver major>` (580 on the T4), ANGLE on Vulkan on the card, and 0.03 compute units for a 5-minute run ([A browser on a Colab T4](07-software-stack/a-browser-on-a-colab-t4.md))
* **Update**: the rebuilt front end's kit as WP8.01's trial measured it: React 19.3.1, React Aria Components 1.23.0, Lumino 2.11.0 and 2.3.4, `plotly.js-dist-min` 4.3.1, Mol* 5.13.1 and vtk.js 38.2.2 with their licences; plotly.js's zoom redraw (`REDRAWDELAY`), its own event emitter and gl3d's tick numbers in the canvas; Lumino's tab made current on the press; Mol*'s buttons with no focus indicator ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-12-04
* **Record**: an agent started with worktree isolation gets a worktree of the session's commit with its own commit gate, lacks the extras until `uv sync --all-extras --frozen`, and two commit gates at once take 1.6 to 1.8 times one alone on the 4-core cloud host ([An agent in its own worktree](07-software-stack/an-agent-in-its-own-worktree.md))
* **Record**: VER-95's uncharged pore between Ag/AgCl electrodes, cis 1 M and trans 3 M, reverses at −22.3749 mV, −3.331 × 10⁻⁴ of Planck's junction share from `−(1 + t) V_T ln r`; the residual grows 3.245 and 2.78 times per threefold dilution, as `λ_D²`, and the membrane's `ε` moves it; ground, search, a sweep's crossing and the slope conductance agree (WP7.10) ([Planck's limit and the reversal potential between Ag/AgCl electrodes](02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md))
* **Record**: VTK 9.7.2 reads example 01's exported XDMF as quadratic triangles (type 22) and a third-order `.vtu` as cubic ones (type 69), each probe within 2.2 × 10⁻⁸ and 9.3 × 10⁻⁸ of the field's largest magnitude; at subdivision level 0 the surface filter draws the corners alone (WP7.11) ([Exported fields in VTK and ParaView](07-software-stack/exported-fields-in-vtk-and-paraview.md))
* **Update**: the capacitor's 3.4 × 10⁻² `V_T` source error and the planar and source-free forms' exactness at the default order, measured again with bare forms on NGSolve 6.2.2608 and sourced (WP7.11; REV-232) ([2. Axisymmetric weak forms](06-numerics-fem/02-axisymmetric-weak-forms.md))
* **Record**: each run's measured current into the pore's wall, zero in the model, is 9.5% of Na⁺'s and 5.1% of Cl⁻'s recorded current on example 02 at the shipped wall size of 0.35 nm and 2.2% and 1.7% at 0.1 nm (WP7.11; VER-97) ([The sampled current density and its error at a wall](06-numerics-fem/the-sampled-current-density-at-a-wall.md))
* **Record**: between density grids of 0.05 and 0.025 nm the protonated 2WCD profile moves at most 0.0408 nm and the hydrogen-free one 0.0297 nm, so the polar hydrogens' aliasing adds 0.0110 nm, within the 0.02 nm simplification tolerance (WP7.11; REV-182) ([PDB2PQR's residue and hydrogen names, and the protonated density](04-clya-geometry-and-charge/14-pdb2pqrs-residue-and-hydrogen-names-and-the-protonated-density.md))
* **Record**: under PHY-23's dielectric decrement the ion concentrations converge at second order with P2 elements, the potential and the flow at third; VER-98 measured smallest rates 2.94 (`φ̃`), 3.04 (`ũ`), 2.61 (Na⁺), 2.12 (Cl⁻) and 2.68 (`p̃`) on 0.4, 0.2 and 0.1 nm, the finest errors 7.1 × 10⁻⁶ and under (WP7.12; RUL-7.12-2) ([The dielectric decrement's order under P2 elements](06-numerics-fem/the-dielectric-decrements-order.md))
* **Record**: a quantity's mesh error is estimated from four meshes at a ratio of 1.5 in `size_scale`, the orders read from the element counts; on VER-14, VER-18, an exact Gouy–Chapman current between coaxial electrodes and VER-17's pore the estimate was 0.97 to 1.007 of the true error and the true error 0.79 to 0.82 of an asymptotic ladder's bar (WP7.13; FR-46; VER-100) ([The mesh-error estimate and the wall layer Netgen meshes](06-numerics-fem/the-mesh-error-estimate.md))
* **Record**: Netgen meshes VER-17's pore with a wall at `λ_D/5` and down to 0.3 of it by its grading alone, at 1 M and 5 M, the wall segments at most 1.152 times the target and the smallest SICN 0.703, every gate passing (WP7.13; REV-286) ([The mesh-error estimate and the wall layer Netgen meshes](06-numerics-fem/the-mesh-error-estimate.md))

## 2026-12-03
* **Update**: a child session that `create_session` starts runs at the model and effort it is given on the 1-hour cache, has `AskUserQuestion`, `Agent` and `Skill`, starts near 93k tokens, and takes no instruction from its parent's messages; a grant in its system prompt authorises its first task alone; a child that ends without a message wakes no one; and a child's `AskUserQuestion` came back answered with its first option, not by the author, so `/np-carry` cannot run in a child ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))
* **Record**: a webgui scene samples each triangle at its Lagrange nodes of the drawn order, so a scalar field's sampled extremes equal its nodal array's within 5 × 10⁻¹⁵ of its largest size, a logarithmic concentration's those of c, and a vector's are its components' with a padding 0 ([GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Update**: the `0.62e1` notation of the wall coefficient is the COMSOL report's, not the ESI's; the ESI, the report and the thesis all give 6.2 nm⁻¹ (REV-227) ([The five things most likely to trip you up](00-orientation/02-the-five-things-most-likely-to-trip-you.md))

## 2026-12-02
* **Update**: each exception class declares its exit code, and `classify` reads it along the MRO; only the foreign errors stay keyed by `module:Class` strings, so classifying still imports no exception module ([9. The CLI's import budget, measured](07-software-stack/09-the-clis-import-budget-measured.md))
* **Update**: the run record has one reader, `io.runs.read_record`, which decodes the canonical floats before it validates and is the only module that opens `run.json` by name ([10. `canonical()` is the on-disk format, not only the hash input](07-software-stack/10-canonical-is-the-on-disk-format-not.md))
* **Record**: a solved field read between its nodes by its cell's six or ten basis functions, of `ln c` on the logarithmic branch, reads a quadratic or a cubic back within 1.1 × 10⁻¹⁴ of its size, where the linear read on the split missed by 2.6 × 10⁻³, and example 01's fields within 1.8 × 10⁻¹⁵ of the backend's evaluation ([A solved field is read between its nodes by its cell's basis](06-numerics-fem/a-field-is-read-between-its-nodes-by-its-cells-basis.md))
* **Record**: a definition over a solved run is checked once from its names' units and walked on arrays by the walk that resolves a case's variables exactly; the array equals the exact walk within 10⁻¹² and is NaN exactly where it refuses, a power set NaN where either operand is, as `1**nan` and `nan**0` are 1 ([An expression walked on arrays, and its traps](06-numerics-fem/an-expression-on-arrays-and-its-traps.md))
* **Record**: each ion's current density, sampled with a run's fields from the residual's flux bracket, sums over a cross-section of the test pore to its recorded current within 1.8 × 10⁻⁴; at a charged wall on example 02 it shows a current into the wall 42% of the fluid's largest at a 0.35 nm wall mesh, 3% at 0.1 nm ([The sampled current density and its error at a wall](06-numerics-fem/the-sampled-current-density-at-a-wall.md))

## 2026-12-01
* **Record**: Netgen meshes two 2WCD regions 9.7 × 10⁻¹⁴ nm apart to 6171 and 6185 triangles; stage 5 rounds the vertices it hands the mesher to 10⁻⁹ nm, after which both mesh to 6199 under Netgen 2606 and 2608, a midpoint still splitting about one derivation in 200 ([Netgen meshes a round-off move of a region apart](06-numerics-fem/netgen-meshes-a-round-off-move-of-a-region-apart.md))
* **Update**: Python 3.12 is the floor from WP7.01; Python 3.11 users stay on v0.7.0 ([8. Python 3.12 floor and the 3.14 development interpreter](07-software-stack/08-python-version-floor-the-310-target-is.md))
* **Update**: Pint 0.26.2 keeps the Fraction registry's exact conversion and formats nothing, as 0.25.3 did ([24. pint with a Fraction registry converts exactly, and formats nothing](07-software-stack/24-pint-with-a-fraction-registry-exact-units.md))
* **Record**: from NiceGUI 4.0 a pool call raises `CancelledError` at shutdown and never returns `None` ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Record**: MDAnalysis 2.11 reads mmCIF through gemmi, `CIF` and `MMCIF` mapped to its `MMCIFParser` and `MMCIFReader`; nanopnp still reads mmCIF with gemmi itself ([2. Structure, trajectory and density](07-software-stack/02-structure-trajectory-and-density.md))
* **Update**: the Shapely facts hold on 2.2.0 ([4. Geometry, meshing and I/O](07-software-stack/04-geometry-meshing-and-io.md))
* **Record**: Netgen 6.2.2608's surface-element array has no `np` field and `nodes` only as wide as the widest element; NGSolve and Netgen 6.2.2608 are the floor, and moved every one of the thirteen stored walks' meshes, the largest drift 1.2 × 10⁻⁴ (2WCD charged) ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))

## 2026-11-30
* **Record**: an extension's distribution is found from a folder on `PYTHONPATH` holding its `.dist-info`; the registrar's digest keys code, not data, and an import failure is refused before the interface's version is read ([An installed extension found by its entry point](07-software-stack/an-installed-extension-found-by-entry-point.md))
* **Record**: VER-14's Rice and Whitehead profile holds 10⁻³ on a tetrahedral tube 0.5 nm long, at 1.7 × 10⁻⁴ in the thin regime; tetrahedra have no axis condition, so the transverse velocity stays near 5 × 10⁻⁵ as the wall is refined ([Tier 2 — Analytic benchmarks (minutes)](08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md))
* **Record**: the small charged pore's `pnp-ns` solve in 3D closes on its axisymmetric twin as the wall's mesh is refined, 0.35 % and 0.71 % at 0.5 nm, 0.12 % and 0.14 % at 0.25 nm; the total current is blind to the flow, whose removal moves Na⁺'s current by −3.2 % and Cl⁻'s by +2.3 % ([Tier 2 — Analytic benchmarks (minutes)](08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md))

## 2026-11-29
* **Update**: The axisymmetric `2π` is one object, `numerics/measures.py:TWO_PI`, which `Measures.azimuthal_factor` returns and the forces reach through `post/qoi.py`; the forces restore it under any measure (WP6.16's review). ([7. Quantities of interest — and the flux trap](06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md))
* **Update**: One cold `pnp-ns` step of five fields on VER-17's pore in 3D takes 19.2 s and 1.29 GiB at `R/6` and 54.2 s and 3.12 GiB at `R/12`, 435,028 unknowns, at 27 and 29 GMRES iterations; the small charged pore's 3D solve lies 0.30 % and 0.75 % from its 2D twin in current and flow rate (WP6.16's prototype, `a63c036`). ([6. Linear solvers](06-numerics-fem/06-linear-solvers.md))
* **Update**: VER-84, VER-17's conductance on the pore's 3D mesh, is 0.194 % from the closed form at `R/6` and `R/12` (WP6.16). ([Tier 2 — Analytic benchmarks (minutes)](08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md))
* **Update**: The restored factor is the measure's, `2π` axisymmetric and 1 in planar 3D, and the indicator steps along the mesh's last coordinate (WP6.16). ([7. Quantities of interest — and the flux trap](06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md))
* **Update**: `GMResSolver` also returns on an Arnoldi breakdown before it records the residual it reached, so an exact preconditioner ended with the first residual alone and was refused as at its cap; `SplitGmres` now computes the preconditioned residual itself there (WP6.15's review). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: NUM-22's split-preconditioned GMRES takes one Newton step of VER-17's three fields on the pore's 3D mesh, 212,466 unknowns, in 9.02 s and 0.64 GiB at 21 iterations, against UMFPACK's 47.3 s and 6.0 GiB, each field within 2.7e-10 of the direct step; the count stays at 21 from 94,152 unknowns, and the converged 2D solves agree to 1.0e-15 (WP6.15). ([6. Linear solvers](06-numerics-fem/06-linear-solvers.md))
* **Update**: `GMResSolver` returns its iterate at `maxiter` without a word, and its stop reads the preconditioned residual alone; NUM-22's solver checks both (WP6.15). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: One Newton step of VER-17's three fields on the pore's 3D mesh under UMFPACK: 6.00 GiB and 51.5 s at 212,466 unknowns, the factor 83 to 89 % of each step; only `R/6`, 85,317 unknowns, met 4 GiB and 10 s, and the author ruled NUM-22's iterative solver first (WP6.14; §8.2.64 BN1). ([6. Linear solvers](06-numerics-fem/06-linear-solvers.md))
* **Update**: SICN and gamma of a straight-sided tetrahedron equal Gmsh's; netgen's vertex order gives a positive `det[p₀−p₃, p₁−p₃, p₂−p₃]`; the pore's 3D mesh needs `optsteps3d` 8 to hold the floor of 0.3 (WP6.14). ([Tier-1 test evidence: the domain indicator and the quality measures](06-numerics-fem/13-tier-1-test-evidence-the-domain.md))

## 2026-11-28
* **Update**: A measure refuses a mesh of another dimension and states its rule on tetrahedra; an order-2 solve on 76,192 tetrahedral unknowns peaks at 1.5 GiB, and 293,324 run out of 16 GiB; VER-83 converges at 2.86 and 3.04 (WP6.13). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: `poisson`, `pb` and `pb-linear` composed from one term each equal the forms they replace bit for bit; `poisson`'s slots keep the `r` weight's order, without which it moves by 9.5e-4; the thirteen walks hold to 2.9e-12 (WP6.12). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: `physics/models.py` is split into five modules, `io.resolved`'s annotation import now naming `physics.interface` (WP6.12). ([25. xenon and import-linter beside ruff's C901 and VER-61](07-software-stack/25-complexity-and-import-contract-tools.md))
* **Update**: The kernel compiles each slot's integrand (`Compile()`, no C++ compiler): PHY-23 under `reference` assembles in 0.38 s, not 39.8 s, on the 118-element cylinder, the residual unchanged and the Jacobian within 1.3e-17 (REV-302). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: PHY-23's terms and NUM-28's `f_KH` differentiate the permittivity in the wall distance too, where a correction file fits it to `d` (REV-303). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: NUM-02's log branch is the case key `numerics.log_variables`, a switch record that excludes PHY-23's switch, is a deviation and is refused by the ladder; `guard-log` holds to 4.1e-16 entered by it (WP6.11; §8.2.62 BL7; REV-298). ([1. Discretisation](06-numerics-fem/01-discretisation.md))

## 2026-11-27
* **Update**: `-m tier2` no longer pulls in the `slow` tests: `tests/conftest.py` leaves them out unless `--slow`, whatever `-m` says (a chore after WP6.10's carry). ([12. The suite's BLAS threads buy nothing; parallelism has to come from workers](07-software-stack/12-the-suites-blas-threads-buy-nothing.md))
* **Update**: The kernel's composed residual equals the stored operator to 3.1e-16 and the thirteen walks hold to 2.9e-12; a slot split term by term moves the rule, by 7.9e-5 for the diffusion and migration apart; the decrement's drift in the wind moves PHY-23 under `reference` by 7.4e-6 and makes its assembly fifty times slower; the route check no longer sees a dropped term (WP6.10; §8.2.62 BL5). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: A helper cannot run the `/code-review` skill, which starts its own agents, so the main session runs the hunt and `np-reviewer` checks its findings (§8.2.61 BK1). ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))

## 2026-11-26
* **Record**: A residual composed from terms equals today's to 2.1e-16 where each of today's integrals is one slot whose contributions are summed and integrated once; today's stabilisation wind leaves out PHY-23's decrement; dropping the steric flux stops example 02's walk at NUM-26's route check, 6.5e-3 against 1e-3 (WP6.09's prototype, `1b5f5e3`). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Record**: VER-80's six guard walks lie 3.4e-12 to 1.7e-2 from example 02's default walk on the same mesh; without inertia the walk shows a broken path, not an ignored switch, and at constant density both by a factor of about three. Each repeats its stored values to 0.000e+00 on the recorded tree (WP6.08; §8.2.59 BI1). ([Tier-2 test evidence: ladder walks, block systems and extraction routes](06-numerics-fem/16-tier-2-test-evidence-ladder-walks-block.md))

## 2026-11-25
* **Update**: A helper's prompt cache lives 5 minutes and the main session's 1 hour, so a helper that waits on the push gate writes its context again; the main session lands (WP6.07; §8.2.56 BF11). ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))
* **Update**: The four helper agents run on their files' models and efforts and start at about 13k tokens, beside 73k to 76k; a project's settings do not disable an account's plugins (WP6.07). ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))
* **Update**: A project agent file sets its agent's model, effort and tools, and is loaded only when a session starts, so a new agent is probed from the next session (WP6.07). ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))
* **Update**: A flat tetrahedron that takes a neighbour's centre signs its rays by that neighbour's fourth atom, not its own, which rounding decided: 23 of 45 trial walls held a ray with no length or off the diagram, and none does. An axis found from joggled input is reported as a warning (WP6.06's ship; §8.2.55 BE5, BE6). ([The channel's axis of 2WCD against its ring axis](04-clya-geometry-and-charge/15-the-channel-axis-of-2wcd.md))
* **Update**: The channel's axis locked off its line at a flat rim because the Voronoi edges beside a tetrahedron that fixes no centre were dropped, not because of the rim's tie; 17 of 24 trial draws locked, up to 0.84° (1.05° in one more), and none does once the edges run on. A refused triangulation is joggled; a lumen with atoms on its axis still reads 7° to 8° off (WP6.06; REV-279). ([The channel's axis of 2WCD against its ring axis](04-clya-geometry-and-charge/15-the-channel-axis-of-2wcd.md))

## 2026-11-24
* **Record**: A general-purpose helper has no tool to ask the author or start an agent; the main session serves both for it (WP6.05). ([26. What a Claude Code helper can do](07-software-stack/26-what-a-claude-code-helper-can-do.md))
* **Update**: NGSolve's wheel carries a route to PARDISO through pip's `mkl` on Windows and Linux x86-64, read and not run (WP6.04; REV-281). ([1. FEM backend: NGSolve/Netgen](07-software-stack/01-fem-backend-ngsolvenetgen.md))

## 2026-11-23
* **Update**: The comparison against the published results gates v0.13, the Phase 12 release, after the rescoping round of 23 November 2026 (`SPECIFICATION.md` §8.2.51 BA5); the analyte forces are Phase 11 and v0.12. ([Tier 3 — COMSOL differential tests (hours, nightly)](08-validation-benchmarks/03-tier-3-comsol-differential-tests-hours.md))
* **Update**: The survey script of code review 039, `.claude/scripts/audit/survey.sh`, is removed with its folder (WP6.03); the git tag `copilot-host` marks the last commit that holds it. ([25. xenon and import-linter beside ruff's C901 and VER-61](07-software-stack/25-complexity-and-import-contract-tools.md))

## 2026-11-22
* **Record**: On Windows the reloading server's supervisor must read a private copy of its input, and its worker must stop itself: a worker reopening the supervisor's input behind a pending read never starts, uvicorn's Windows shutdown waits for a worker only a console's Ctrl+C ends, and terminating the worker skips the shutdown that cancels its solves (WP6.01; VER-78). ([GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Record**: At a ragged rim, rounding of 1e-14 decides whether the channel's axis iteration holds the true line or one up to 0.6° off; Windows reads the tilted test wall at 11.38° (WP6.01; REV-279). ([The channel's axis of 2WCD against its ring axis](04-clya-geometry-and-charge/15-the-channel-axis-of-2wcd.md))
* **Update**: The comparison against the published results gates v0.12, the Phase 11 release, after the re-plan of 22 November 2026 (`SPECIFICATION.md` §8.2.49 AY2); it gated v0.7 before. ([Tier 3 — COMSOL differential tests (hours, nightly)](08-validation-benchmarks/03-tier-3-comsol-differential-tests-hours.md))

## 2026-11-21
* **Update**: The Qt shell and its PyInstaller bundle are removed (WP5.27); the workbench is installed by `uv` and `nanopnp gui --selftest` checks its compiled payloads. The PySide6, `QWebEngineView` and PyInstaller measurements are kept as history for an installer after 1.0. ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Update**: UMFPACK's GPL-2+ obligation is an installation's, stated in `src/nanopnp/THIRD-PARTY-LICENSES.md` and by `nanopnp --env`. ([6. Licence summary](07-software-stack/06-licence-summary.md))
* **Record**: NiceGUI 3.18 ships plotly.js 3.1.1 and ECharts 6.1.0 with ECharts GL 2.1.0; Plotly draws contours, arrows, equal aspect and a 3D surface coloured by a field, ECharts none of the first three, and Plotly's own mode bar misses WCAG's 24 px target and 3:1 focus ring (WP5.22's round; WB-57). ([GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-11-20
* **Record**: `webgui.js` 0.2.39 takes its opening camera from a scene's `gui_settings.camera` and its background from its container's text colour, so a host page frames a region and follows a dark theme without modifying the renderer (WP5.21; WB-50). ([GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-11-17
* **Record**: 2WCD's outline supplied beside its structure passes the charge check shifted up to 4 nm toward trans (solid share 0.979 to 0.541) and is refused by the deposit from 5 nm (0.479); toward cis stage 5's junction refuses any shift over 0.39 nm (WP5.19; REV-247; §8.2.42 AR5). ([The charge check's reach against a shifted outline of 2WCD](04-clya-geometry-and-charge/16-the-charge-checks-reach-against-a-shifted-outline.md))

## 2026-11-16
* **Record**: `Diff` of a `VoxelCoefficient` is zero with no error; the solid fraction's gradient is the bilinear interpolant's own, cell by cell (WP5.18; REV-250). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))

## 2026-11-12
* **Update**: `geometry/analyte.py` no longer imports `mesh.primitives` under `TYPE_CHECKING`, so the `geometry` to `mesh` pair the import-contract trial found is gone with MOD-03's row (WP5.17; REV-170). ([25. xenon and import-linter beside ruff's C901 and VER-61](07-software-stack/25-complexity-and-import-contract-tools.md))
* **Update**: The flux-trap note names the analytic cylindrical pore by `CylinderPore`, which `mesh_cylinder_pore` meshes; the class `CylindricalPoreGeometry` is gone (WP5.17; REV-170). ([7. Quantities of interest — and the flux trap](06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md))
* **Update**: The OCC-extent trap's measurement is posed on `mesh_cylinder_pore(CylinderPore(...), ...)`, which replaces `CylindricalPoreGeometry(...).generate`; no mesh moves (WP5.17; REV-170). ([NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: The vocabulary and cross-platform element-count measurements on the analytic pore name `mesh_cylinder_pore` and `CylinderPore` for the deleted `CylindricalPoreGeometry`; the numbers stand (WP5.17; REV-170). ([4. Geometry, meshing and I/O](07-software-stack/04-geometry-meshing-and-io.md))

## 2026-11-11
* **Record**: The straightness limit of the channel's axis (0.03 nm) warns and does not refuse, as the author ruled on REV-239; the convergence, coverage and orientation gates and the `axis: z` budget still refuse. ([The channel's axis of 2WCD against its ring axis](04-clya-geometry-and-charge/15-the-channel-axis-of-2wcd.md))
* **Record**: The channel's axis of 2WCD lies 0.0073 nm from its ring axis, its farthest centre 0.0148 nm from the line; the `z` budget and the straightness limit are twice these, and a ragged rim is the method's known weakness (WP5.16; REV-239). ([The channel's axis of 2WCD against its ring axis](04-clya-geometry-and-charge/15-the-channel-axis-of-2wcd.md))

## 2026-11-10
* **Record**: Quasar's `!important` colours sit in a cascade layer and yield only to an `!important` rule in an earlier one, NiceGUI's `theme`; the frame hands the tokens to Quasar's colour variables, and the 3D view's background follows a change in the settings (WP5.15). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Update**: The author checked the six findings that rest on the ESI or the COMSOL report: the COMSOL report's footnotes name their sections and pages, and its PDF is published with the article's ESI; the current is evaluated on the cis reservoir boundary, the grounded one, which the paper's main text names and the report does not print; ruling 1 says the SI, the report and the thesis all give 6.2 nm⁻¹; the weak forms are ESI §1.4; the mesh note states what the thesis and the report each hold (WP5.12; §8.2.37 AM18; REV-227). ([C.10 Quantities of interest](09-comsol-reference-settings/04-physics-settings.md), [Author rulings](00-orientation/05-author-rulings-2026-08-these-override.md), [8. Mesh resolution](06-numerics-fem/08-mesh-resolution-and-adaptivity.md))
* **Update**: The background notes state the current: the current is the boundary flux by the two routes of FR-23, never the cross-section integral; "Quantities the thesis computes" cites FR-23 and PHY-21; the Einstein drift points to its tested home; the relaxation time keeps all three terms; the electro-osmotic divergence belongs to the thin-EDL form; the λ_D table names its permittivity (WP5.12; §8.2.36 AL17). ([9. Quantities the thesis computes](02-electrokinetics-background/09-quantities-the-software-must-compute.md), [1. The electrical double layer](02-electrokinetics-background/01-the-electrical-double-layer.md))
* **Update**: ClyA carries −60 e and the validated ClyA-AS model −72 e, two constructs (ruling 8); the 27-mutation list covers five of the eight AS mutations and repeats ClyA-RR₅₆K's Q8K, which is open (OPN-04); the two glossaries hold one definition each (WP5.12). ([3. ClyA in depth](03-nanopore-biology/03-clya-in-depth-the-reference-system.md), [Still open](00-orientation/06-still-open.md))
* **Update**: The provenance note states AL17's rule, a rule's home its clause and a measurement's its concept, and the knowledge index says when to read each directory (WP5.12; §8.2.36 AL17). ([Provenance and how to extend this](00-orientation/04-provenance-and-how-to-extend-this.md))
* **Update**: The software-stack concepts state the current rules: a stage never picks its own workspace, the floor is Python 3.11, the GUI table names NiceGUI, FastAPI, uvicorn and Mol*, the licence summary is a table read from the installed metadata, the local assets are the external sources, and the superseded GL shim, the 3.10 analysis, four suite-time tables and the removed coverage and recorder machinery leave; versions point to `uv.lock` (WP5.12). ([7. Local assets](07-software-stack/07-local-assets.md), [6. Licence summary](07-software-stack/06-licence-summary.md), [12. The suite's BLAS threads](07-software-stack/12-the-suites-blas-threads-buy-nothing.md))
* **Record**: The import costs of the case schema and the view-models move from the GUI note to the CLI's import budget (WP5.12). ([9. The CLI's import budget](07-software-stack/09-the-clis-import-budget-measured.md))
* **Update**: The benchmark ladder points to §7's rows and keeps what the specification lacks; §2.8 states VER-19's exact far field and VER-21's Henry reference; the COMSOL oracle is optional (RSK-14); the model-report reconciliation keeps the permittivity arithmetic, and the like-for-like table says what nanopnp does for each setting (WP5.12; §8.2.36 AL17). ([Tier 2 — Analytic benchmarks](08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md), [D. Reconciliations with the model report](09-comsol-reference-settings/05-contradictions-with-the-rest-of-this.md))
* **Update**: The ClyA-AS concepts state the rulings as current: the 0.15 M radial-potential row is no regression target (ruling 7), pore averages carry the `2πr` Jacobian (ruling 6), nanopnp does not build the reference's field-point charge, the net-charge target is `Q_net` to 10⁻³, closed gaps are one line each, and 2WCD against the reference polygon is stated at the corrected `Z_MD` = 5.655 nm with 5.63 nm as one sensitivity line (WP5.12; §8.2.36 AL15, AL17). ([1. Geometry pipeline](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md), [8. Gaps and ambiguities](04-clya-geometry-and-charge/08-gaps-and-ambiguities-questions-for-the.md))
* **Update**: The delivered polygon's measurements point to `data/geometry/README.md` and the §5.2.1 NOTE, and §5.2's radius-band NOTE points to the measured margins (WP5.12; §8.2.36 AL17). ([4. Mesh](04-clya-geometry-and-charge/04-mesh.md), [1. Geometry pipeline](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Update**: The analyte concepts state rulings 4, 5 and 9 as current, and the PlyAB note is retitled for what it holds; the pore's charge pipeline and the pore's EOF and pressure targets become pointers to the ClyA-AS concepts (WP5.12; §8.2.36 AL15, AL17). ([10. The continuum force computation](05-analyte-and-forces/11-correction-continuum-force-computation.md), [2. Charge representation](05-analyte-and-forces/03-charge-representation-both-forms-and.md))
* **Record**: The drag, Maxwell and Henry measurements of VER-19 to VER-21 move, with their markers, from the analyte gaps to the Tier-2 test evidence (WP5.12). ([Tier-2 test evidence: electro-osmosis, electrophoresis and the force routes](05-analyte-and-forces/13-tier-2-test-evidence-electro-osmosis.md))

## 2026-11-09
* **Update**: The numerics concepts point to §6 for the formulation table, the weak forms, the scales, the stabilisation policy, the Newton settings, the ladder, the fallbacks, the solver choice and the current's indicator form, and keep what building them measured; the NGSolve-traps note is retitled for what it holds and its sections run in reading order (WP5.12; §8.2.36 AL17). ([Numerics overview](06-numerics-fem/00-overview.md), [NGSolve traps and measured numerics facts](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Update**: The ePNP-NS concepts back §4, which governs; their copies of §4's symbols, equations and correction forms become pointers, the reference's charge construction is labelled as the one nanopnp does not reproduce, and the errata are numbered as §4.6's six rows, E5 added (WP5.12; §8.2.36 AL15 to AL17). ([ePNP-NS — the physics behind §4](01-physics-epnpns/00-overview.md), [8. Errata in the source](01-physics-epnpns/08-errata-in-the-source-with-the-arithmetic.md))
* **Record**: The sodium diffusivity cap at 5.3 M is 8.113 × 10⁻¹⁰ m² s⁻¹ from the governing coefficients; the thesis's rounded ones give 8.127 × 10⁻¹⁰ (WP5.12; §8.2.37 AM13). ([8. Errata in the source](01-physics-epnpns/08-errata-in-the-source-with-the-arithmetic.md))
* **Update**: The limiting-current benchmark's two lessons move from the physics notes to the benchmark ladder's §2.5; the Langevin cutoff's evidence becomes a pointer to the physics note (WP5.12). ([Tier 2 — Analytic benchmarks](08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md), [Tier-1 test evidence: the Langevin cutoff](06-numerics-fem/12-tier-1-test-evidence-the-langevin.md))
* **Record**: VAL-06's budget split, agreement margins, charge-zeroing check and ring results move here from §7.4's NOTE (WP5.11). ([3. Charge and electrostatics](07-software-stack/03-charge-and-electrostatics.md))
* **Record**: The ion-exclusion shell's resampling bound, the division of its `wall` edges and the two alternatives set aside move here from §5.2 (WP5.11). ([2. Model geometry and conventions](04-clya-geometry-and-charge/02-model-geometry-and-conventions.md))
* **Record**: The Einstein-ratio range is per ion, 1.21–1.67 × kT/e for Na⁺ and 1.13–1.28 for Cl⁻, so the stabilisation's Péclet factor is 0.60–0.88 (WP5.11). ([4. Stabilisation](06-numerics-fem/04-stabilisation.md))
* **Record**: xenon and import-linter trialled on the tree: import-linter's layers contract repeats VER-61 with less, xenon's radon measure disagrees with ruff's `C901` on 15 of 22 functions; neither is recommended (WP5.10). ([25. xenon and import-linter](07-software-stack/25-complexity-and-import-contract-tools.md))

## 2026-11-05
* **Record**: A workbench shortcut is matched in the page and the command runs on the server; Quasar paints its panels, cards and menus white whatever the theme (WP5.08). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-11-04
* **Record**: pint with a `Fraction` registry converts units exactly; 0.25.3 is the newest release that supports Python 3.11 (WP5.07). ([24. pint with a Fraction registry](07-software-stack/24-pint-with-a-fraction-registry-exact-units.md))

## 2026-11-03
* **Record**: Pinning a protonation state by holding a residue's key out of `apply_pka_values` and applying the patch, and the neighbour a pin can move (WP5.04). ([23. Pinning a protonation state](07-software-stack/23-pinning-a-protonation-state-through-apply-pka-values.md))
* **Update**: PDB2PQR's CHARMM residue and hydrogen names: a protonated GLU or ASP keeps its parent name, so the radius comes from the state patch, not the residue name (WP5.03). ([PDB2PQR's residue and hydrogen names, and the protonated density](04-clya-geometry-and-charge/14-pdb2pqrs-residue-and-hydrogen-names-and-the-protonated-density.md))
* **Update**: PDB2PQR 3.8.0 writes terminal patches as `NTER` and `CTER`, has no `docutils` pin and keeps `CHARMM.DAT` unchanged; the `structure` extra takes 3.8 (REV-175). ([3. Charge and electrostatics](07-software-stack/03-charge-and-electrostatics.md))

## 2026-11-02
* **Update**: What the framework spike taught about NiceGUI with Mol*: the ready flag, the long timeout, and no camera move under software GL (WP5.02). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-11-01
* **Update**: A non-finite Newton trial residual aborts at minimum damping and cuts the damping above it; it is no longer a forced step (WP59 D5). ([Tier-1 test evidence: Newton's counterexamples](06-numerics-fem/14-tier-1-test-evidence-newtons.md))

## 2026-10-30
* **Update**: The no-MPI claim is narrowed to the lock file and the build configuration, and the rectification sentence no longer asserts that a fixed-charge asymmetry alone rectifies (WP57; REV-111, REV-155). ([1. FEM backend](07-software-stack/01-fem-backend-ngsolvenetgen.md), [7. Ionic current rectification](02-electrokinetics-background/07-ionic-current-rectification.md))
* **Update**: The notes on the import cost and on the stage workspace name the Python interface, `Case` and `Session`, in place of `load_case`, `resolve` and `run_case` (WP57). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md), [A stage's workspace](07-software-stack/11-a-stages-workspace-falls-back-to-the.md))

## 2026-10-29
* **Update**: Rectification needs an axial asymmetry of the geometry or of the fixed charge, not of the geometry alone (WP55's physics review of the sweep session). ([7. Ionic current rectification](02-electrokinetics-background/07-ionic-current-rectification.md))

## 2026-10-24
* **Update**: Added the offscreen Qt and headless Playwright section to 07-software-stack/05 and marked the libEGL shim as superseded (WP5.01). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-10-21
* **Add**: A glossary of the project's shorthands: specification identifier prefixes, the NUM-18 ladder and its rungs, review registers and the pipeline terms. ([Glossary of project terminology and shorthands](00-orientation/07-glossary.md))

## 2026-10-19
* **Update**: Marked the advice to mollify the wall-distance field and the advice to apply field-wise row scaling as superseded by the CODE_REVIEW_010 rulings (PHY-02, NUM-31, NUM-10). ([1. Symbols](01-physics-epnpns/01-symbols.md), [7. Implementation notes carried forward](01-physics-epnpns/07-implementation-notes-carried-forward.md), [3. Nondimensionalisation](06-numerics-fem/03-nondimensionalisation.md))
* **Update**: Stated that the validated wall-distance field is the unsmoothed C⁰ field and that C¹ mollification is a deviation, off by default (author ruling, CODE_REVIEW_010). ([8. Mesh resolution and adaptivity](06-numerics-fem/08-mesh-resolution-and-adaptivity.md))
* **Update**: Retargeted the `[tested: …]` markers that named a test deleted by the test scope (WP50, §8.2.13 N3): 31 markers became `[verified]` on their source footnote, or were dropped where the concept has none, and `pending.yaml` was removed.
* **Update**: Removed the empty `****` markers that retargeting left in nine concepts, the empty `verified:` key of concept 13, and the present-tense statements about `--extended`, `no_cover` and `test_plan_shape.py` that WP50 made false (WP50 review).

## 2026-10-18
* **Update**: Stated that `ngsolve/__init__.pyi` ships only in the Linux wheel, so the stub test checks it where present. ([16. NGSolve's bundled stubs cannot type](07-software-stack/16-ngsolves-bundled-stubs-cannot-type.md))
* **Update**: Repointed the six source citations that named plan files which do not exist (`wp18`, `wp20`, `wp21`, `wp28`, `wp30`, `wp32`) at the plans that do, and re-wired the claims for the 1 M NaCl conductivity, the zero-bias route check, the telescoping round-off statistics, the trailing-NUL behaviour and the fluid-only indicator to tests that assert them (WP48 review).
* **Update**: Corrected the integration-order example to the tested fourth-degree polynomial and synchronised the specification's maintenance text with the closed, zero-pending ledger (WP48 review).
* **Update**: Linked executable force-scale arithmetic to its existing assertions, recorded the exercised gemmi version, and restricted the FEM wheel table to its checked lockfile range (WP48 review).
* **Update**: Repaired historical plan addresses and viewer attribution, pinned hashing, singular-system and sweep measurements to their immutable records, and separated historical magnitudes from current reproductions (WP48 review).

## 2026-10-16
* **Update**: Backed all 63 remaining domain claims across the bundle with Tier-1 and Tier-2 test evidence and immutable plan records, reducing total pending claims across the knowledge bundle to zero and lowering the ceiling to 0 (WP48 item 8).
* **Update**: Backed all 51 pending NGSolve-trap `Library Behaviour` claims in `06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` with Tier-1 and Tier-2 test evidence (`tests/tier1/test_ngsolve_traps.py` and existing suites) and historical commit footnotes, lowering the pending ceiling from 114 to 63 (WP48 item 7).
* **Update**: Backed all 90 pending software-stack `Library Behaviour` claims across `07-software-stack/01..16` with Tier-1 and Tier-2 test evidence (`tests/tier1/test_library_behaviour.py` and existing suites), lowering the pending ceiling from 204 to 114 (WP48 item 6).
* **Update**: Recorded `tested_with` package-version mappings across all seventeen `Library Behaviour` concepts and enforced non-empty `tested_with` mappings in VER-68 (WP48 item 5).
* **Update**: Replaced every executable `[verified]` arithmetic and closed-form claim across the bundle with Tier-1 test evidence (`tests/tier1/test_knowledge_arithmetic.py` and existing Tier-1 suites), reducing `verified_unsourced` to zero (WP48 item 4).
* **Update**: Backed all 100 pending Test Evidence claims across the seventeen Test Evidence concepts with explicit test assertions or immutable historical records (WP48 item 3).
* **Update**: Linked source footnotes and immutable plan records to report readings, topological/calculus identities and standalone archive observations across the bundle, including the ten unsourced COMSOL reference-settings claims (WP48 item 2).

## 2026-10-14
* **Update**: The folder lost its leading dot and is now `knowledge/`; every citation follows.
* **Update**: The notes became a bundle of concepts, one idea each, with a header, a ledger of test-backed claims and this log (WP47).
* **Update**: Recorded how the documentation build treats the bundle ([13. Documentation tooling: MkDocs, Material and Zensical](07-software-stack/13-documentation-tooling-mkdocs-material.md)).

## 2026-10-12
* **Record**: The Python version floor, and what a 3.10 target would cost. ([8. Python version floor — the 3.10 target is not free](07-software-stack/08-python-version-floor-the-310-target-is.md))
* **Record**: The suite's BLAS threads buy nothing; parallelism has to come from workers. ([12. The suite's BLAS threads buy nothing; parallelism has to come from workers](07-software-stack/12-the-suites-blas-threads-buy-nothing.md))
* **Record**: The sub-agent frontmatter keys that code.claude.com documented on 12 October 2026 are the set that tests/tier1/test_plan_shape.py checks ([Tier-1 test evidence: stores, paths, OCC names, NaN and reduction tolerances (WP45 item 23)](07-software-stack/19-tier-1-test-evidence-stores-paths-occ.md))

## 2026-10-06
* **Record**: After import nanopnp.io.case the only nanopnp subpackages in sys.modules are core and io , 6 October 2026 ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-10-05
* **Record**: Within one `<platform>-<machine>` key, NumPy's SIMD dispatch moves a PDB-derived mesh (WP35 review, 5 October 2026) ([8.1 NGSolve traps found by implementing this — all silent](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))

## 2026-10-04
* **Record**: The axisymmetric weak forms, the axis and the quadrature order that avoids NaN (WP34). ([2. Axisymmetric weak forms](06-numerics-fem/02-axisymmetric-weak-forms.md))

## 2026-10-03
* **Record**: The suite's BLAS threads buy nothing; parallelism has to come from workers. ([12. The suite's BLAS threads buy nothing; parallelism has to come from workers](07-software-stack/12-the-suites-blas-threads-buy-nothing.md))

## 2026-10-02
* **Record**: Netgen keeps every ring vertex and rounds each edge's segment count, so a shell's wall fails the gate in bands of wall target (WP30 review, 2 October 2026, netgen 6.2.2606) ([8.1 NGSolve traps found by implementing this — all silent](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Record**: Read from the shipped webgui.js and from the scenes the render child writes, 2 October 2026 (WP31 D8) ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-10-01
* **Record**: The fixed-charge pipeline: the delivered table, the 1.25 % aliasing and the closed-form kernel. ([3. Fixed-charge pipeline](04-clya-geometry-and-charge/03-fixed-charge-pipeline.md))
* **Record**: PDB2PQR 3.7.1 and PROPKA 3.5.1 as a per-frame driver , 1 October 2026 ([3. Charge and electrostatics](07-software-stack/03-charge-and-electrostatics.md))

## 2026-09-30
* **Record**: The geometry pipeline as executed, with measurements on the MD archive, the contour script and 2WCD. ([1. Geometry pipeline, as executed](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Record**: The axisymmetric weak forms, the axis and the quadrature order that avoids NaN (WP26 implementation session). ([2. Axisymmetric weak forms](06-numerics-fem/02-axisymmetric-weak-forms.md))
* **Record**: Stabilisation: the mode as built and what each term does (test-suite timing work). ([4. Stabilisation](06-numerics-fem/04-stabilisation.md))
* **Record**: Package facts, read from PyPI's metadata on 30 September 2026 : pdb2pqr 3.7.1 is BSD-3, a pure-Python wheel, and requires Python ≥ 3.11, < 4 ([3. Charge and electrostatics](07-software-stack/03-charge-and-electrostatics.md))
* **Record**: Re-measured on 30 September 2026, four cores, 1504 tests in the default selection (tiers 1 and 2, not slow, the GUI file apart) ([12. The suite's BLAS threads buy nothing; parallelism has to come from workers](07-software-stack/12-the-suites-blas-threads-buy-nothing.md))

## 2026-09-29
* **Record**: The geometry pipeline as executed, with measurements on the MD archive, the contour script and 2WCD. ([1. Geometry pipeline, as executed](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Record**: DensityMap.read exported .map and failed to read it back until WP25 did so , 29 September 2026 ([2. Structure, trajectory and density](07-software-stack/02-structure-trajectory-and-density.md))
* **Record**: Gmsh facts, measured on 4.15.2 with netgen 6.2.2606, Linux (WSL2), 29 September 2026 (WP23; the implementation is mesh/gmsh_backend.py, the evidence the WP23 plan's Design and Outcomes) ([4. Geometry, meshing and I/O](07-software-stack/04-geometry-meshing-and-io.md))
* **Record**: Measured 29 September 2026 on a Linux rebuild of the probe recipe in this container (WP24 D16, D17): PyInstaller 6.22.3, MDAnalysis 2.10.0, gemmi 0.7.5, scikit-image 0.26.0, Shapely 2.1.2 with GEOS 3. ... ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-09-28
* **Record**: Answered by the author, 28 September 2026: it was. The delivered 185-vertex polygon was made with pqr2grid's radial binning at L = 15 nm (h = 0.05 nm), so w/h = 31/30.05 = 1.03161 and r_a = 0.96935 r ... ([1. Geometry pipeline, as executed](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Record**: Measured on 2WCD, 28 September 2026 (§1.4): ±0.1 of isolevel moves the bulk-resistor conductance by about ±5 % ([8. Gaps and ambiguities (questions for the author)](04-clya-geometry-and-charge/08-gaps-and-ambiguities-questions-for-the.md))
* **Record**: NGSolve traps found by implementing the model, all of them silent (codebase review of 28 September 2026, CR-2). ([8.1 NGSolve traps found by implementing this — all silent](06-numerics-fem/09-ngsolve-traps-found-by-implementing.md))
* **Record**: The GUI and packaging stack: PySide6, the web viewer and PyInstaller (codebase review of 28 September 2026). ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))
* **Record**: The tolerance is therefore taken relative to max(1, E_k) (codebase review of 2026-09-28, CR-7) ([Tier 3 — COMSOL differential tests (hours, nightly)](08-validation-benchmarks/03-tier-3-comsol-differential-tests-hours.md))

## 2026-09-26
* **Record**: Read on 26 September 2026 (SPECIFICATION.md OPN-02, closed) ([1. Geometry pipeline, as executed](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Record**: Stage 6 (WP21) measures the wall segment lengths over the resolved target, at the §5.2.2 sizes otherwise; netgen 6.2.2606, Linux, 26 September 2026 ([8. Mesh resolution and adaptivity](06-numerics-fem/08-mesh-resolution-and-adaptivity.md))
* **Record**: Measured with scikit-image 0.26.0 on 26 September 2026 ([4. Geometry, meshing and I/O](07-software-stack/04-geometry-meshing-and-io.md))
* **Record**: Read, 26 September 2026: create_polygon_contour in the author's pqr2grid (~/repos/pqr2grid, MIT, 2019) ([7. Local assets](07-software-stack/07-local-assets.md))

## 2026-09-25
* **Record**: The author ruled on 25 September 2026 that R_i is the CHARMM Rmin/2 of PDB2PQR's CHARMM.DAT, the set carried by the reference ensemble's per-frame PQR files (§1.1) ([1. Geometry pipeline, as executed](04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md))
* **Record**: The structure, trajectory and density libraries and how they behave. ([2. Structure, trajectory and density](07-software-stack/02-structure-trajectory-and-density.md))
* **Record**: That copyleft is file-level, so it is fine used unmodified as a separate package (CON-09, amended 25 September 2026) ([6. Licence summary](07-software-stack/06-licence-summary.md))

## 2026-09-24
* **Record**: Resolved, 24 September 2026 : the floor is now 3.11 (§8.2.2 B4, WP17) ([8. Python version floor — the 3.10 target is not free](07-software-stack/08-python-version-floor-the-310-target-is.md))

## 2026-09-23
* **Record**: Found by WP16 (23 September 2026) when a CLI test asserted that a refused nanopnp mesh wrote nothing to stdout; every nanopnp run on an MSH case had been writing the same stray line, which a caller pa ... ([4. Geometry, meshing and I/O](07-software-stack/04-geometry-meshing-and-io.md))
* **Record**: Read 23 September 2026 from the publishers' own announcements ([13. Documentation tooling: MkDocs, Material and Zensical](07-software-stack/13-documentation-tooling-mkdocs-material.md))

## 2026-09-22
* **Record**: The GUI and packaging stack: PySide6, the web viewer and PyInstaller. ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-09-21
* **Record**: Measured 21 September 2026 on the default ladder of an epnp-ns case at 0.1 M and 20 mV, twelve rungs on a cheap cylindrical pore ([5. Nonlinear solution](06-numerics-fem/05-nonlinear-solution.md))
* **Record**: Measured 21 September 2026, P2 GridFunction on a unit-square mesh, Draw(gf, mesh, order=k, show=False).GetData() then json.dumps ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-09-20
* **Record**: Chosen for the bundle, one-dir (ADR-004, amended 20 September 2026) ([5. GUI and packaging](07-software-stack/05-gui-and-packaging.md))

## 2026-09-06
* **Record**: Measured directly (6 September 2026; too large to vendor, so it is named by $NANOPNP_REFERENCE_DATA and Tier 3 skips without it) ([3. Fixed-charge pipeline](04-clya-geometry-and-charge/03-fixed-charge-pipeline.md))

## 2026-09-02
* **Record**: The licences of the dependencies. ([6. Licence summary](07-software-stack/06-licence-summary.md))
