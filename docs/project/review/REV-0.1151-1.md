---
id: REV-0.1151-1
title: "A later NumPy could stop nanopnp reading and writing CCP4 density maps"
area: tooling
severity: medium
status: open
ruling: 'none; found by the plan of WP0.1151, 28 December 2026. Owned by the next update of a dependency (`docs/project/updating-a-dependency.md`)'
---

# REV-0.1151-1: mrcfile sets an array's `dtype`, which NumPy deprecates

Owner: the next update of a dependency (`docs/project/updating-a-dependency.md`).

`density/map.py` reads and writes CCP4 maps through GridDataFormats and mrcfile. mrcfile 1.5.4, its latest release, sets
the `dtype` of a NumPy array, and NumPy 2.5 warns that this is deprecated:

> `DeprecationWarning: Setting the dtype on a NumPy array` (raised in `numpy._core.records`)

`pyproject.toml` sets no upper bound on NumPy, so a NumPy that drops the setting would break every CCP4 map of a new
installation, with nothing changed in this repository. A `filterwarnings` entry of `pyproject.toml` lets the warning
through until then, so no test reports it.

*Recommendation:* at the next update of NumPy or mrcfile, take the first mrcfile release that no longer sets it and remove
the entry. If a NumPy that drops the setting comes first, give NumPy an upper bound until mrcfile follows.
