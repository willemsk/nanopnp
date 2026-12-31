# Charge and permittivity fields

Instead of deriving fixed charges from an atomic protein structure, you can supply fixed-charge
and dielectric fields directly on a regular `(r, z)` grid via `inputs.charge` and `inputs.eps_r`.
Stage 7 loads, projects, and verifies these fields on the finite-element mesh.

For charges generated from PDB/mmCIF structures via PDB2PQR and PROPKA, see
[From a structure to a charge](charge.md).

## Field header documents

External fields are described by a YAML header (`schema: nanopnp/field/v0.5`) referenced in the
case file with `format: field1`. See the
[field-document reference](../_generated/reference/field-document.md) for the complete schema. Each
header specifies:

- **`quantity` and `units`:** what physical quantity the grid represents (see table below);
- **grid geometry:** `origin_nm`, `spacing_nm`, and `shape`;
- **`q_net_e`:** the known total net charge of the field in elementary charges;
- **`axis_cutoff_nm`:** radius of the axis guard that avoids singular `1/r` behaviour near `r = 0`;
- **`provenance`:** metadata recording how the field was generated; and
- **values:** either `data:` pointing to an array file on disk (`.npz` by default, OpenDX/CCP4 with
  the `structure` extra, or the reference COMSOL grid table) *or* `form:` specifying a registered
  analytic shape (`uniform`, `gaussian_ring`, or `slab`) with typed parameters.

Using `form:` is ideal for controlled studies and benchmarks where an exact analytic integral is
known—for example, `gaussian_ring` integrates to its exact declared charge (see
[example 02](../_generated/examples/02-charged-pore.md)). Analytic forms are strictly typed and
parameterised rather than arbitrary Python expressions, keeping provenance unambiguous.

## Supported physical quantities

| `quantity` | Allowed units | Physical meaning |
|---|---|---|
| `areal_charge_density` | `C/m^2` or `e/m^2` | Azimuthally integrated charge per unit area of the `(r, z)` half-plane |
| `volume_charge_density` | `C/m^3` or `e/m^3` | Volumetric charge density (converted with the `2πr` axisymmetric factor) |
| `solid_fraction` | `1` | Dimensionless solid fraction in `[0, 1]` used to blend protein and fluid permittivities |

Units must always be declared explicitly and are never guessed—distinguishing areal from volumetric
charge density requires knowing whether the geometric `2πr` factor has already been applied.

**Direct absolute permittivity fields are not accepted.** Because the electrolyte's permittivity
depends locally on ion concentration in ePNP-NS, supplying a static permittivity map would silently
override the dielectric decrement while still reporting an ePNP-NS run. Supply a `solid_fraction`
field instead so the solver blends the solid permittivity with the concentration-dependent fluid
permittivity consistently.

## Charge conservation gate

When stage 7 deploys a supplied charge field onto the mesh, it checks that the total charge is
faithfully preserved across two independent stages:

- **Producer check:** compares the integrated charge of the input grid against the declared
  `q_net_e`.
- **Consumer check:** compares the integrated charge of the deployed finite-element field on the
  mesh against the input grid.

Stage 7 also verifies quadrature-order agreement (confirming that the mesh resolves the field),
checks that negligible charge sits at the grid edges, and logs any charge removed by the axis
guard. If any check exceeds tolerance, `nanopnp` exits with code `4`, naming the failed check,
measured discrepancy, and location. All measurements are recorded in the manifest's `charge`
section.

If a supplied field fails the quadrature check, or passes the producer check but fails the consumer
check, the grid has finer features than your mesh can resolve. Deposit the map as described below,
refine the mesh in the charged region, or use a slightly broader smearing width.

## Maps finer than the mesh {#deposit}

By default, `nanopnp` samples a supplied charge map at points inside each mesh cell. The charges of a
protein change sign over hundredths of a nanometre, so sampling them on an ordinary mesh misses part
of the charge, and the run is refused. Set `deposit: true` to hand the charge of every grid point,
whole, to the mesh cell that contains it:

```yaml
inputs:
  charge: {path: charge.field.yaml, format: field1, deposit: true}
```

The total charge is then kept however coarse the mesh is, and the manifest records
`interpolation: deposited`. The setting works for a map in a file and for an analytic `form`. All the
checks above still run, with two differences: charge near the axis is kept, so `axis_cutoff_nm` has
no effect, and a grid point that carries charge outside the mesh is refused.

*(Structure-derived charges deposited directly from PQR files follow a slightly different
conservation report without an axis guard; see
[The conservation report](charge.md#the-conservation-report).)*
