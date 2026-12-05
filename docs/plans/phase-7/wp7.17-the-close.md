# WP7.17 — The close of Phase 7: the comparison with the paper, the end-of-phase report and v0.8.0

**Status: draft, not planned yet.** Drafted 5 December 2026 by Fable 5.2 at high effort, a helper of `/np-carry`,
grounded in the code at `ddc70e48` (WP7.16's merge, pull request 746, `v0.8.0-alpha.17`). Three decisions wait on
the author (D1, D4, D9); the work items, the verification and the In brief follow his answers. Inherits §8.2.53
BC8, RUL-P7.1-5, RUL-P7.1-7, RUL-P7.1-8 and §8.2.4 D6.

The [Phase 7 plan](phase-7-library-foundations.md)'s WP7.17 entry sets this scope; `SPECIFICATION.md` governs, and
where it and this plan disagree this plan is wrong. Identifiers are pointers into it.

## Execution brief

Scope: the phase plan's WP7.17 entry, its twelve criteria and its *End-of-phase report*;
`.claude/skills/np-ship/phase.md`'s confirmations. Depends on WP7.16, merged. The comparison is on **ClyA-AS**,
the paper's pore, as the author directed at this plan; the wild-type structure 2WCD is no part of it.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1. The pore the comparison solves** | *Drafted, the author's.* The shipped ClyA-AS reference outline (`inputs.profile`) with the paper's own 50 charge frames deposited by stage 7 (`inputs.pqr`), in the five frozen cases' electrolyte, physics and numerics blocks, read from their files. The five frozen files stay as written | RUL-P7.1-7 names the five frozen cases, which carry no fixed charge (WP7.09's D2), and the published values are of the charged pore; the author's note at this plan: ClyA-AS. **To be ruled** |
| **D2. The grid** | 27 solves: 0.05, 0.5 and 3 M at −200, −150, −100, −50, +10, +50, +100, +150 and +200 mV, one sweep rooted at 0.05 M and +10 mV. The five frozen points are members of it. Four opposite pairs at each salt give the rectification | RUL-P7.1-7; every point is a row of the paper's table; zero bias is no member (NUM-26 divides by the current). Decided by the plan |
| **D3. The published values** | The paper's COMSOL table of the ePNP-NS model, read from `$NANOPNP_REFERENCE_DATA`: current, each ion's current, conductance and water flow, with the transport number and the rectification derived from them. Each is declared with its unit, sign and boundary before it is read. Nothing of the table is committed but the 27 rows the report sets beside ours, and the curve's figure | §8.2.4 D6; VAL-16's NOTE; the thesis's table is the same numbers. Decided by the plan |
| **D4. What is set beside ours** | *Drafted, the author's.* The published ePNP-NS values alone | BC8 names the published values; the measured currents and the paper's classical model are in the author's data too. **To be ruled** |
| **D5. The bands and the bar** | Registered here, before any run. Current, conductance, rectification and water flow by `\|ours − published\| / \|published\|`: within 1 %, 2 %, 5 %, 10 %, 20 %, or over 20 %. The transport number by `\|ours − published\|`: within 0.005, 0.01, 0.02, 0.05, or over. WP7.13's bar from `Session.mesh_error` on the centre point, 0.5 M and +50 mV; its ladder is set once the first solve's time and memory are measured (D7). No band passes or fails | BC8; RUL-P7.1-7; RUL-P7.1-8, no number argued after it is known. Decided by the plan |
| **D6. The stabilisation mode** | `none` on P2 potential, concentrations and velocity with P1 pressure, the frozen cases' rung 0, named in the table. The reference's own discretisation is Phase 12's ladder | BC8; `docs/validation/comsol-ladder.sweep.yaml`. Settled |
| **D7. The machine time** | The plan times the centre point's solve, a helper's `RUN`, with its peak memory. If the 27 project over six machine hours the sweep runs 0.5 M alone and the report says so. The workers are the count whose peaks fit 15 GiB | RUL-P7.1-7. Settled |
| **D8. The reference folder** | `$NANOPNP_REFERENCE_DATA` where the author set it; else `<git dir>/wp7.17/`, built by the session from the author's two repositories, which it only reads: the 50 frames unpacked and the paper's table. About 0.5 GB, outside the tree | §8.2.4 D6; `core/paths.py:reference_file`. Decided by the plan |
| **D9. The seven open items** | *Drafted, the author's.* Each placed as its reviewer recommends: REV-7.09-1 and REV-7.15-1 to REV-7.15-3 `accepted` for Phase 12's validation; REV-7.12-1, REV-7.16-1 and REV-7.18-3 `deferred` to the next package that touches their code or clause | §8.4.6; criterion 12, "each row the phase owns is `fixed` or ruled". **To be ruled** |
| **D10. The report and the release** | Each number of the *End-of-phase report* from a command run on this tree, named beside it; the notes folded into `[0.8.0]`; `CITATION.cff`; the rulings a delivered package landed marked in `holds-now.yaml`; the pull request a draft until three platforms pass | `np-ship/phase.md`; RUL-P7.1-5. Settled; the second helper grounds it |

### Grounding

Facts at `ddc70e48`.

**D1.**

- `docs/validation/cases/clya-*.case.yaml`, the five frozen cases: schema `nanopnp/case/v0.6`, `inputs.mesh` alone,
  no `inputs.charge` and no `inputs.pqr`. `pipeline/run.py` deposits no charge for such a case, so each solves an
  uncharged ClyA-AS outline. WP7.09's D2 and WP7.15's grounding say the same: "the repository holds no charged
  ClyA".
- The published values are of ClyA-AS at −72 e: at 0.05 M and +50 mV the paper's transport number is 0.941, and the
  bulk's is 0.35 (`knowledge/04-clya-geometry-and-charge/06-validation-targets.md`).
- `data/geometry/clya_reference_profile.yaml` is the ClyA-AS reference outline. A case naming it as `inputs.profile`
  has its mesh generated by stage 6, so `numerics.mesh.size_scale` moves it and `Session.mesh_error` runs on it; a
  case naming `inputs.mesh` cannot (`sweep/plan.py` reads no wall size for it, and `post/mesh_error.py`'s
  `MIN_GROWTH` refuses three equal meshes).
- The paper's charge frames are `prod5_protein_aligned_100ps_01` to `_99.pdb.pqr` in the author's
  `will2018-data/md_data/prod5_trajectory_last_10ns/prod5_trajectory_last_10ns.7z`; frames 50 to 99 are the paper's
  50 (`tests/tier3/test_charge_archive.py:ARCHIVED`). Each is PDB2PQR 2.1.1 at pH 7.5 with CHARMM, 54,075 atoms,
  −72 e.
- Probed on this tree: a case with that outline and the 50 frames bundled as models of one PQR file, as
  `test_charge_archive.py:_bundle` writes it, runs `nanopnp run --upto charge` in 2 min 35 s on 24 cores: the mesh
  44,316 elements, the published mesh's count; the charge −72 e, producer leg −6 × 10⁻¹⁵, consumer leg 2 × 10⁻¹⁴,
  solid share 0.929. The case, the bundle and the store are in `<git dir>/wp7.17/`. No charged ClyA-AS has been
  solved by this project: `test_charge_archive.py` has never run with the archive (WP28's Outcome).
- The reference model's own charge table, `prod5_clya_charge`, is refused on this mesh by
  `charge/fields.py:check_conservation` (consumer leg 0.99 % against 0.1 %; VAL-15). It is no route for the close.
- `tests/tier3/conftest.py:ENSEMBLE_CASE` is the route from the trajectory (`prod5_clya_as.pdb` and `.dcd`, 50
  frames, C12); both files are in `will2018-data/md_data/`. Its deposit takes about 16 minutes.
- 2WCD is the wild type, a different construct (`knowledge/00-orientation/05-author-rulings-2026-08-these-override.md`,
  ruling 8).

**D2.**

- `docs/sweeps/phase1-reference.sweep.yaml` roots its bias axis at a small bias and its salt axis at 0.05 M, and
  holds no zero bias: NUM-26's relative agreement of the two current routes divides by the current.
- `docs/validation/comsol-ladder.sweep.yaml`'s `case` axis reproduces the frozen points by salt and bias alone.
- The paper's table holds 21 concentrations by 35 biases; 50, 500 and 3,000 mM and each of the nine biases are rows.
- A sweep collects `rectification` from members whose biases are exactly opposite (§5.3.1's NOTE on `outputs`).

**D3.**

- The author gave `/home/repos/will2018-data` and `/home/repos/phdthesis-data/notebooks/transport`; neither path
  exists on this machine. Both repositories are at `/home/willemsk/repos/`, read there.
- `will2018-data/figure_data/conductance/fluxes_v8_NaCl_ePNP-NS_5mM_to_5M_-500mV_to+500mV.csv`: 735 rows; its
  header names the model `npgrid_clya_v8_NaCl.mph`, COMSOL 5.4.0.295, 18 February 2019, and the expression
  `F_const*(tds.z_cpos*tds.ntflux_cpos+tds.z_cneg*tds.ntflux_cneg)`. Columns: `c_salt (mM)`, `V_bias (mV)`,
  `current (pA)`, `current_cation (pA)`, `current_anion (pA)`, three conductances in nS, `current_water (nm^3/ns)`
  and `conductance_water (nm^3/(ns*V))`.
- `phdthesis-data/notebooks/transport/data/comsol/conductance_data_all.csv`, dataset `ePNP-NS`: the same 735 rows,
  the largest relative difference from the paper's 3.9 × 10⁻¹⁶ over 5,880 values. It adds the rectification and the
  transport numbers.
- The same folder of the paper's holds the classical model, three ablations and `fluxes_exp_25C.csv`, the measured
  currents at 50, 150, 500, 1,000 and 3,000 mM from −150 to +150 mV in steps of 5.
- §6.7's NOTE: our current is positive from trans to cis, referenced to the grounded cis electrode. The paper's is
  positive at a positive bias, 211.8 pA at 0.05 M and +200 mV, with G(+200)/G(−200) = 1.64 there. A reversed
  polarity would show as the reciprocal.
- `uv run nanopnp --env` prints `reference none (NANOPNP_REFERENCE_DATA=unset)` here.

**D5, D7.**

- `api/sweep.py:mesh_error` takes `meshes` (three at least) and `ratio` (1.1 at least), and solves the case's own
  mesh first. The machine has 24 cores and 15 GiB. WP7.09's Outcome, before the speed-up: one factorisation on the
  published mesh is 6.2 GB, and the five uncharged frozen cases with example 02 took 2,044 s on two workers.

**D9.**

- `docs/project/review/`: seven files read `status: open`: REV-7.09-1 (medium), REV-7.12-1 (low), REV-7.15-1 to
  REV-7.15-3 (medium), REV-7.16-1 (low), REV-7.18-3 (low). Each holds its reviewer's recommendation.

**D10.**

- `CITATION.cff`: `version: 0.7.0`. `CHANGELOG.md`: `[Unreleased]`, then `[0.7.0]`. `changelog.d/` holds 19 files
  and `knowledge/log.d/` 17, their READMEs among them. The last tag is `v0.8.0-alpha.17`.
- `specification/history/holds-now.yaml`: 39 lines hold `open:`, fourteen of them naming Phase 7 or one of its
  packages.

### Open questions

D1, D4 and D9, put to the author with this draft.
