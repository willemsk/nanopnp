# 07 · From a PDB entry to a charged simulation

**Audience:** Anyone taking a protein structure all the way from PDB coordinates to a charged
ePNP-NS simulation.  
**Runtime:** About five minutes on one core.  
**Requirements:** `nanopnp` installed with the `structure` extra (see the *Getting started* guide).

Picking up where [example 06](../06-pdb-to-mesh/README.md) left off, this example takes Cytolysin
A (PDB `2WCD`, [Mueller et al. (2009)][mueller2009]) through the full pipeline: PDB2PQR
([Dolinsky et al. (2004)][dolinsky2004]) and PROPKA ([Olsson et al. (2011)][olsson2011])
protonation, axisymmetric fixed-charge deposition with charge-conservation checks, and a complete
charged ePNP-NS solve ([Willems et al. (2020)][willems2020]). It also shows how
to export and reuse PQR files, toggle the optional ion-exclusion shell and smooth dielectric
switches, and why feeding an exported high-resolution charge lattice back onto a coarse mesh is
rejected.

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout). The commands read the deposited 2WCD entry from the repository's `tests/` folder, which the
downloadable source archives leave out, so work from a clone of the repository.

## Full pipeline to a charged solve

<!-- example: run -->
```console
$ python ../06-pdb-to-mesh/prepare.py ../../tests/data/structures/2wcd.pdb.gz 2wcd-prepared.pdb
$ nanopnp run 2wcd.case.yaml --store store --run-dir run
$ nanopnp inspect run --section charge
$ nanopnp stage protonation 2wcd.case.yaml --store store --export 2wcd.pqr
$ nanopnp stage charge 2wcd.case.yaml --store store --export charge.field.yaml
$ nanopnp run from-pqr.case.yaml --store store --run-dir run-pqr --upto charge
$ nanopnp run switches.case.yaml --store store --run-dir run-switches --upto charge
$ nanopnp inspect run-switches
```

1. **`python ../06-pdb-to-mesh/prepare.py`** prepares and aligns `2WCD` exactly as in example 06.
2. **`nanopnp run 2wcd.case.yaml`** runs the complete end-to-end pipeline: PDB2PQR with PROPKA
   assigns partial charges and radii at pH 7.5 under CHARMM, stages 2–6 build the mesh from the
   protonated structure, stage 7 smears and projects the atomic charges onto the mesh with
   conservation verification, and stages 8–12 solve the validated ePNP-NS model at +50 mV in
   0.15 M NaCl.
3. **`nanopnp inspect run --section charge`** displays the protonation summary (`Q_net`, unapplied
   states, per-chain differences) and the full charge-conservation report. Running
   `nanopnp inspect run` confirms zero deviations from the validated model.
4. **`nanopnp stage protonation … --export 2wcd.pqr`** exports the protonated atoms, charges, and
   radii to a PQR file whose charges sum to `Q_net`.
5. **`nanopnp stage charge … --export charge.field.yaml`** writes the axisymmetric charge-density
   lattice (`nanopnp/field/v0.5` + `charge.field.npz`) for external tools.
6. **`nanopnp run from-pqr.case.yaml --upto charge`** reloads `2wcd.pqr` through `inputs.pqr`
   without re-running PDB2PQR/PROPKA, reproducing the exact same density, mesh, and deposited
   charge field byte-for-byte.
7. **`nanopnp run switches.case.yaml --upto charge`** enables two optional interface switches off
   in the validated model: a 0.25 nm ion-exclusion shell (`exclusion_offset_nm`) built in stage 5
   and a 0.15 nm smooth dielectric transition (`dielectric_transition_nm`) built in stage 7.
8. **`nanopnp inspect run-switches`** confirms that both switches and the resulting `exclusion`
   material are recorded clearly under `deviations`.

*(For fast runtime, these case files set `numerics.mesh.size_scale: 4`, making elements four times
coarser than the default preset. This is a discretisation choice suitable for testing and
exploration rather than a mesh-converged prediction; full resolution takes tens of minutes. The next
section gives the difference it makes.)*

## Results on finer meshes

`corners.sweep.yaml` solves the same pore on two finer meshes, at `size_scale` 2 and at the default
size, 1. It covers the case's own point and the weakest and strongest salt at −200 and +200 mV. To
run it, plan it with `nanopnp sweep plan corners.sweep.yaml` and pass the plan to `nanopnp sweep run`.
The ten solves take about two hours on one core.

The table gives the difference of each coarser mesh from the default one: of the current as a
percentage, and of the cation transport number `t+` as it stands.

| Salt and voltage | Current, `size_scale` 4 | Current, `size_scale` 2 | `t+`, `size_scale` 4 | `t+`, `size_scale` 2 |
|---|---|---|---|---|
| 0.15 M, +50 mV (this case) | 0.05 % | 0.002 % | 0.0001 | 0.0001 |
| 0.005 M, −200 mV | 0.004 % | 0.003 % | 0.0003 | 0.0002 |
| 0.005 M, +200 mV | rejected | 0.01 % | rejected | < 0.0001 |
| 5 M, −200 mV | 0.04 % | 0.008 % | 0.0002 | 0.0001 |
| 5 M, +200 mV | 0.08 % | 0.001 % | 0.0002 | < 0.0001 |

At 0.005 M and +200 mV the shipped mesh is too coarse. `nanopnp` computes the current in two ways and
rejects a result where they differ by more than 0.1 %. Here they differ by 0.14 %, because the current
is small. On the two finer meshes they agree within 0.02 %. Set `size_scale` to 2 or less for a
salt this weak.

These differences measure the mesh alone. They say nothing about how close the model is to an
experiment.

## Rejection of the exported charge lattice

<!-- example: refused -->
```console
$ nanopnp run resupplied.case.yaml --store store --run-dir run-resupplied --upto charge
```

`resupplied.case.yaml` feeds the exported `charge.field.yaml` back through `inputs.charge`. Stage 7
aborts with exit code `4` at its **quadrature-agreement check**: because atomic fixed charge
oscillates in sign over hundredths of a nanometre—far finer than a mesh triangle—point-sampling the
grid at quadrature points causes severe aliasing.

<!-- example: run -->
```console
$ nanopnp run resupplied-deposited.case.yaml --store store --run-dir run-resupplied-deposited --upto charge
```

`resupplied-deposited.case.yaml` is the same case with `inputs.charge.deposit: true`. The charge of each
grid point then goes whole to the mesh cell that contains it, as a structure's own charge does, so the
mesh keeps the full charge and stage 7 accepts the grid.

## Automated verification

`tests/tier2/examples/test_examples_07_pdb_to_charged_run.py` runs the blocks above verbatim and checks
that:

- the full `2WCD` workflow completes with zero model deviations;
- the manifest's `Q_net` matches the independent sum of charges in `2wcd.pqr`, and every
  conservation check passes;
- the negatively charged pore is cation-selective (`t+ > 0.5`) with dual-route current agreement;
- reloading `2wcd.pqr` produces a byte-identical charge deposit;
- `switches.case.yaml` builds an `exclusion` domain and records both deviations;
- reloading `charge.field.yaml` is caught and rejected by the quadrature-agreement gate; and
- depositing the same grid keeps `Q_net` and passes every conservation check.

## Next steps

- Read *From a structure to a charge* in the user guide for details on titration options,
  conservation metrics, and supported physics models.
- Revisit [Example 06](../06-pdb-to-mesh/README.md) for exporting structure, density, and contour
  artefacts.

<!-- bibliography-refs:start -->
[dolinsky2004]: ../../docs/reference/bibliography.md#dolinsky2004
[mueller2009]: ../../docs/reference/bibliography.md#mueller2009
[olsson2011]: ../../docs/reference/bibliography.md#olsson2011
[willems2020]: ../../docs/reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
