---
id: REV-0.1151-1
title: "A later NumPy could stop nanopnp reading and writing CCP4 density maps"
area: tooling
severity: medium
status: fixed
ruling: 'none; found by the plan of WP0.1151, 28 December 2026. RUL-0.1151-13: maps are read with gemmi, with no bound on NumPy; WP0.1151''s item 53'
---

# REV-0.1151-1: mrcfile sets an array's `dtype`, which NumPy deprecates

Owner: WP0.1151, item 53 (RUL-0.1151-13).

`density/map.py` reads and writes CCP4 maps through GridDataFormats and mrcfile. mrcfile 1.5.4, its latest release, sets
the `dtype` of a NumPy array, and NumPy 2.5 warns that this is deprecated:

> `DeprecationWarning: Setting the dtype on a NumPy array` (raised in `numpy._core.records`)

`pyproject.toml` sets no upper bound on NumPy, so a NumPy that drops the setting would break every CCP4 map of a new
installation, with nothing changed in this repository. A `filterwarnings` entry of `pyproject.toml` lets the warning
through until then, so no test reports it.

*Recommendation:* at the next update of NumPy or mrcfile, take the first mrcfile release that no longer sets it and remove
the entry. If a NumPy that drops the setting comes first, give NumPy an upper bound until mrcfile follows.

**Ruled** (RUL-0.1151-13, 29 December 2026): CCP4 and MRC maps are read with gemmi, checked
against the present reader, and NumPy gets no upper bound, in place of the recommendation above. WP0.1151's part 10 does it (item 53).
Only reading sets the `dtype`, so writing stays as it is.

**Fixed** on 29 December 2026 (WP0.1151, item 53). `density/grid.py:_read_ccp4` reads every CCP4 and MRC map, for the density map
and for a field, and gives the values, origin and spacing that GridDataFormats gives, bit for bit. The `filterwarnings` entry is
gone: a test that reads a map through GridDataFormats on purpose carries the filter as a mark.
