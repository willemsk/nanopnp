# 04 · Bias sweep and rectification

This interactive notebook solves an asymmetrically charged cylindrical pore (using the *cis* charge
ring from example 03) across four applied biases with a single `session.sweep(case, axis="bias_V",
values=...)` call. Each bias point warm-starts from a converged neighbour, and opposite biases pair
automatically into current-rectification ratios.

Explore plots of every quantity against bias beside the full per-point results table, or adjust the
salt concentration and voltage points and click **Sweep**. Sweep datasets and member artefacts are
cached in `notebooks/.store` (unless `$NANOPNP_STORE` is set).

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
