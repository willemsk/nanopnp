# 01 · Geometry

This interactive notebook walks Cytolysin A (PDB `2WCD`) through the full geometry pipeline using
`Case.from_structure(..., orient=...)`: structure alignment, 3D density smearing, azimuthal
symmetry averaging, contour extraction, region assembly, and finite-element meshing.

Use the interactive form to configure chain selection, *cis* orientation, and membrane-registration
residues, then adjust the contour isolevel and mesh size scale with sliders to redraw the contour,
region, and mesh in seconds. A companion table estimates what finer meshes cost to solve in
notebook 06.

All six notebooks share a common artefact store at `notebooks/.store` (unless `$NANOPNP_STORE` is
set), so unchanged stages are cached and reused across notebooks 01, 02, and 06.

With `nanopnp[notebook]` installed, run from this directory (prefix with `uv run` in a source
checkout):

<!-- example: run -->
```console
$ python notebook.py
```

This executes the notebook headlessly with its default settings and exits `0`. To explore
interactively in your browser:

```console
$ marimo edit notebook.py
```
