# 06 · From a PDB entry to a solved simulation

This interactive notebook solves the validated ePNP-NS model on Cytolysin A (PDB `2WCD`), reusing the
structure, geometry, and charge stages prepared in notebooks 01 and 02. Choose the salt
concentration, applied bias, stabilisation mode, and mesh size scale in the form, then inspect the
predicted current, conductance, tabbed stage figures and Newton convergence history, 2D field maps
(potential, relative concentrations, and electro-osmotic flow), interactive axial/radial cutlines,
and full quantities table.

Shared upstream stages load directly from `notebooks/.store` (unless `$NANOPNP_STORE` is set).
From an empty store, the full walk takes roughly eleven minutes (mostly the solve) at the default
coarsened `size_scale = 4`, with a table estimating runtimes at finer resolutions.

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
