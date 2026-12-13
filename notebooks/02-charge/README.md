# 02 · Charge and materials

This interactive notebook takes the `2WCD` pore from notebook 01 through protonation and material
setup: PDB2PQR and PROPKA assign partial charges at the pH and force field chosen in the form,
stage 7 projects fixed charges onto the finite-element mesh (plotted around zero with the solid
boundary overlaid), and a second form displays the concentration- and wall-dependent ePNP-NS
correction curves at your chosen salt concentration. All figures support interactive panning and
zooming.

Because this notebook uses the same `Case.from_structure(...)` setup as notebooks 01 and 06, shared
stages are served from `notebooks/.store` (unless `$NANOPNP_STORE` is set). Starting from an empty
store takes roughly a minute to prepare and mesh `2WCD`.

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
