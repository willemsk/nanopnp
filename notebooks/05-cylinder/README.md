# 05 · Cylindrical pore, end to end

This interactive notebook walks through a complete four-stage workflow on a rectifying cylindrical
pore built with `Case.cylinder(...)` (charged near its *cis* entrance as in example 03):

1. **Meshing:** Compare a fixed 0.35 nm wall mesh against automatic Debye-length wall sizing
   (`λ_D / 5`, capped at 0.05 nm) with element-size and mesh-quality visualisations.
2. **Solving:** Run the validated ePNP-NS model and inspect 2D potential, concentration, and flow
   maps with an interactive potential colour-range slider.
3. **Profiles:** Slice radial and axial cutlines interactively at any radius or height.
4. **I–V sweep:** Run `session.sweep(case, axis="bias_V", values=[...])` and examine conductance
   and rectification ratios.

Each compute step runs only when you press its button and reuses unchanged stages from
`notebooks/.store` (unless `$NANOPNP_STORE` is set).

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
