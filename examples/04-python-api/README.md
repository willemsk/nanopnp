# 04 · Driving nanopnp from Python

**Audience:** Method developers and researchers scripting simulations in Python.  
**Runtime:** Well under a minute.  
**Requirements:** `nanopnp` installed (add the `examples` extra to generate the plot).

`tour.py` walks through the public Python API (importing directly from `nanopnp` and
`nanopnp.case`) and highlights four capabilities that go beyond the CLI:

1. **Stage introspection:** Inspects all registered stages (`Session().stages`)—numbers, inputs,
   outputs, and schemas—without importing solver backends.
2. **Progress callbacks and cancellation:** Runs a case with `Session(store).run(case, progress=...)`
   to receive live progress updates (and supports thread-safe cancellation via `CancelFlag()`,
   writing no partial run directory if cancelled).
3. **Content-addressed caching and input substitution:** Modifies mesh resolution with
   `case.with_(maxh_nm=2.0)` and substitutes the generated mesh as an external file, running partial
   walks with `upto=`. Changing mesh size updates the mesh artefact hash without invalidating the
   materials artefact; supplying a byte-identical renamed copy of the mesh keeps the exact same
   content hash.
4. **Reading exported 2D fields:** Because the case includes `fields` in `outputs`, the report
   stage exports XDMF + HDF5 files (`fields_omega` for the whole domain and `fields_omega_w` for
   the fluid alone) containing SI values at P2 nodes (`phi_V`, `c_Na+_mol_m3`, `u_m_s`, `p_Pa`,
   `j_Na+_A_m2`). `tour.py` loads them with `meshio`, writes `fields.csv`, and plots the potential
   when Matplotlib is installed. *(Runs without `fields` in `outputs` can be exported afterwards
   via `nanopnp export <run>` or `RunData.open(<run>).export()`.)*

Run the script from this directory (prefix with `uv run` if running from a source checkout):

<!-- example: run -->
```console
$ python tour.py
```

The script writes `tour.json` containing the stage hashes and exported field names verified by the
test suite.

## Automated verification

`tests/tier2/examples/test_examples_04_python_api.py` runs the command above verbatim and confirms that:

- refining the mesh changes the mesh artefact hash while leaving the materials hash unchanged;
- supplying the generated mesh as an external file—and renaming a byte-identical copy—preserves both
  the mesh and materials hashes; and
- the exported XDMF/HDF5 files contain the exact SI field names defined for the model.

## Next steps

- See *The Python interface* in the user guide and the generated *Python API* reference for full
  signatures and plotting helpers.
