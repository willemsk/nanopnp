# Licence

**The `nanopnp` source code is licensed under the BSD-3-Clause licence.** See
[`LICENSE`](https://github.com/willemsk/nanopnp/blob/main/LICENSE) for the full text.

**A complete installation used to solve simulations carries GPL-2+ obligations.** This is because
the default direct linear solver, SuiteSparse UMFPACK, is licensed under GPL-2+ and is bundled
inside the NGSolve wheel. The `nanopnp` library itself remains BSD-3-Clause and calls UMFPACK only
through NGSolve.

UMFPACK is the default solver because SciPy's BSD-licensed SuperLU ran out of memory on
reference-sized nanopore factorisations. SuperLU remains available as an option
(`numerics.linear.solver: superlu`), though an installation using the standard NGSolve wheel still
includes UMFPACK, so its overall licence obligations do not change. Running `nanopnp --env` prints
this notice along with the path to the installed licence file.

Every installation ships with
[`src/nanopnp/THIRD-PARTY-LICENSES.md`](https://github.com/willemsk/nanopnp/blob/main/src/nanopnp/THIRD-PARTY-LICENSES.md),
which lists all third-party components, their licences, and your rights to replace dynamically
linked LGPL components.

The tables of the published ClyA model and the measured currents in
[`data/reference/clya-as/`](https://github.com/willemsk/nanopnp/tree/main/data/reference/clya-as) are
also covered by the BSD-3-Clause licence. If you use them, please
[cite the paper](citing.md#the-epnp-ns-model) they come from.

The optional Gmsh mesher backend (`nanopnp[gmsh]`) is also GPL-2+; it is never imported on the
default code path, and `nanopnp` works completely without it.
