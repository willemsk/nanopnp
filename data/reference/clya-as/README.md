# Reference data for the published ClyA-AS model

These files hold the results of the ClyA-AS model of Willems et al. (2020), the currents measured on the
same pore, and the fixed charge of the pore. `nanopnp` is compared with them.

**Please cite the paper if you use these files:** K. Willems, D. Ruić, F. L. R. Lucas, U. Barman,
N. Verellen, J. Hofkens, G. Maglia, and P. Van Dorpe, "Accurate modeling of a biological nanopore with an
extended continuum framework", *Nanoscale* **12**, 16775–16795 (2020),
[doi:10.1039/D0NR03114C](https://doi.org/10.1039/D0NR03114C). This is a request, not a condition. The files
are under the same BSD-3-Clause licence as the program.

## Files

| File | Contents | Rows |
|---|---|---|
| `currents-epnp-ns.csv` | Current, conductance and water flow of the full model | 735 |
| `currents-pnp-ns.csv` | The same for the classical model | 735 |
| `currents-no-concentration.csv` | The same without the corrections that depend on the concentration | 735 |
| `currents-no-wall.csv` | The same without the corrections that depend on the distance to the wall | 735 |
| `currents-no-steric.csv` | The same without the steric term | 735 |
| `measured-currents.csv` | Measured current and conductance in NaCl at 25 °C, with their standard deviations; collected by Florian L. R. Lucas, analysed by Kherim Willems | 305 |
| `pore-integrals.csv` | Ion content, mobile charge and mean properties of the electrolyte inside the pore, as integrals over its volume, for the full and the classical model | 1,722 |
| `pore-wall-integrals.csv` | Ion content and mobile charge within 0.5 nm of the pore's wall | 1,722 |
| `radial-potential.csv` | Electric potential averaged over each cross-section of the pore at 0 mV, by the reference model | 378 for each salt |
| `radial-potential-maps.csv` | The same average, recomputed from the reference model's maps of the potential at five salts | 378 for each salt |
| `clya-charge.yaml`, `clya-charge.npz` | Fixed charge of the pore, averaged over the 50 frames of the molecular dynamics run, on a grid of 0.02 nm | 360 × 831 nodes |
| `index.yaml` | Source, SHA-256 digests, units and signs of every file above | |

The rows of the first eight tables are unchanged copies of the paper's. In the header of
`measured-currents.csv`, the collector's first name was completed to the full name.

## Units and signs

`index.yaml` lists each column's unit and the factor that converts it to the unit `nanopnp` uses.

- **Current and water flow:** Both are positive at a positive bias. The *cis* side is grounded.
- **Averages:** Divide an integral by `pore_volume` to obtain the mean over the pore. The mobile charge
  (`scd_ions`) is the whole charge of the ions, in coulombs, and needs no division.
- **Averaged potential:** `radial-potential.csv` leaves out the 0.1 nm beside the wall.
  `radial-potential-maps.csv` gives the average both ways.
- **Standard deviation of the measured conductance:** It is negative at a negative bias, because it was
  obtained by dividing by the bias. Use its magnitude.

## Reading the charge file

Name the header in a case file, and set `deposit: true`. The grid is finer than the mesh in most of the
pore, and without this setting the program refuses the file.

```yaml
inputs:
  charge:
    path: clya-charge.yaml
    format: field1
    deposit: true
```

The charge file was compared once with the 50 frames, by solving the same case from both. The record is
[`docs/project/clya-charge-file.json`](https://github.com/willemsk/nanopnp/blob/main/docs/project/clya-charge-file.json).
