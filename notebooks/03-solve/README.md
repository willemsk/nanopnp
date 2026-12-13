# 03 · Single-point solve

This interactive notebook builds a charged cylindrical pore in one line with `Case.cylinder(...)`
(using the negative fixed-charge ring from example 02) and solves the validated ePNP-NS model.

Inspect the predicted current, conductance, and full quantities-of-interest table alongside
pannable, zoomable 2D maps of electrostatic potential (with a colour-range slider), relative ion
concentrations, and axial electro-osmotic flow streamlines, plus interactive radial and axial
cutline sliders. Adjust the pore dimensions, salt concentration, applied bias, or stabilisation mode
and click **Solve**—only modified downstream stages recompute, while shared artefacts remain cached
in `notebooks/.store` (unless `$NANOPNP_STORE` is set), and sliders redraw immediately from the
solved fields.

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
