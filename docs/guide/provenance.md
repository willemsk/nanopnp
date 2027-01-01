# Provenance and deviations

Every `nanopnp` run writes a `manifest.json` alongside its archived `case.yaml` and `run.json`. The
manifest uses the exact same canonical serialisation format that `nanopnp` hashes—storing
floating-point numbers in lossless hexadecimal—so the archived record and the hashed bytes can
never disagree. Use `nanopnp inspect <run-dir>` to read it in plain text (or `--json` for scripts).

![Inputs, content hashes, the run directory and nanopnp reproduce, from left to right](../assets/figures/provenance-flow-light.svg#only-light)
![Inputs, content hashes, the run directory and nanopnp reproduce, from left to right](../assets/figures/provenance-flow-dark.svg#only-dark)

A run directory records the inputs, the software and every departure from the validated model, so `nanopnp reproduce` can solve it again and compare.
{ .np-caption }

## Manifest sections

Each manifest is organised into eight sections:

| Section | What it records |
|---|---|
| `inputs` | Content hashes of the case file, mesh, and all external input files |
| `environment` | `nanopnp` version, Python version, OS/platform, and numerical library versions |
| `geometry_and_mesh` | Mesh content hash, element counts, physical group mappings, and quality metrics |
| `charge` | Supplied or deposited fields, declared vs deployed net charge, conservation checks, and (for structures) protonation summary (`Q_net`, unapplied states, per-chain differences) |
| `materials` | Electrolyte parameter file and version, plus concentration-clamping counts |
| `solver` | Finite-element orders, linear/nonlinear solver settings, and step-by-step continuation history |
| `stabilisation` | Stabilisation mode, parameters, and the stabilisation term's contribution to each current |
| `deviations` | Every configuration switch or input that departs from the validated ePNP-NS model |

## Deviations from the validated model

The published agreement between ePNP-NS and experiment ([Willems et al. (2020)][willems2020]) came
from one specific configuration: the **validated default**, with every ePNP-NS electrolyte
correction enabled at its fitted parameters, Borukhov steric exclusion
([Borukhov et al. (1997)][borukhov1997]), variable-density Navier–Stokes flow with inertia, no
stabilisation, and no dielectric-gradient force.

Whenever a run changes any switch away from that validated baseline, the manifest lists it under
`deviations` alongside both the value used and the validated default.

A deviation is **not an error**—running classical PNP-NS, performing an ablation study, adding
unequal reservoirs, or testing an optional ion-exclusion shell are all normal scientific workflows.
Recording deviations simply ensures that no result from an altered model can ever be mistaken for
the validated baseline. Deviations introduced by supplied inputs (such as a mesh containing an
`exclusion` domain) appear under `deviations.contributed`.

Within the `charge:` block, changing `forcefield`, `titration`, `smearing.sharpness`,
`exclusion_offset_nm`, or `dielectric_transition_nm` away from their validated defaults counts as a
deviation. By contrast, `charge.ph` is an experimental condition and `smearing.grid_spacing_nm` is
a discretisation setting, so neither is flagged as a deviation (see
[From a structure to a charge](charge.md)).

Remember that YAML **schema defaults are not the validated defaults**: omitting
`electrolyte.corrections` defaults each correction to `none` (classical PNP-NS), which the manifest
explicitly flags as a deviation (see [Case files](case-files.md)).

## Reproducing a run

To independently verify any archived run:

```console
$ nanopnp reproduce <run-directory>
```

`nanopnp reproduce` re-solves the archived `case.yaml` from scratch in a clean temporary store
(bypassing all cached stages) and compares every recorded scalar output against the original run
within `--tolerance`. It exits `0` only if every quantity matches.

Internal algorithm version numbers are hashed into their respective stage keys. If only an internal
algorithm version changed between the original run and reproduction, `nanopnp reproduce` reports
both version numbers and judges agreement by the reproduced mesh and numerical outputs.

Differences in library versions, Python interpreter, or platform are reported alongside the
comparison; pass `--strict-environment` to treat environment differences (including algorithm
version changes) as failures. Input files referenced by the case must still exist at their recorded
paths, except custom correction files, which are read from the run's archived copies if the
originals have moved or changed. If you specify `--store`, it must not already contain the run's
cached artefacts.

<!-- bibliography-refs:start -->
[borukhov1997]: ../reference/bibliography.md#borukhov1997
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
