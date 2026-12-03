WP7.08: the entry points (FR-09; FR-25; FR-27; QR-08; QR-14; VER-94; RUL-7.08-1 to RUL-7.08-4; REV-6.17-1;
REV-6.17-3). The [plan](../docs/plans/phase-7/wp7.08-the-entry-points.md) records the work.

- **Added** (extension interface): four doors on `nanopnp.Registrar`. `pore_shape(name, outline, *, parameters)`
  registers a pore shape by its wall, around which the library draws and names the region;
  `pore_drawing(name, draw, *, parameters)` one by its whole region, whose edge names the library checks against
  the faces each bounds; `charge_form(name, builder, *, charge_parameter=None)` an analytic fixed-charge form; and
  `stage(function, *, name=None)` a stage every walk of every session takes after the pipeline's own and before a
  session's own. No door changed, so `Registrar.API_VERSION` stays 0. A run's manifest names each under
  `inputs.extensions`; a shape and a form key the solve, and a stage only its own artefact.
- **Changed** (schema): `geometry.pore.shape` names a registered shape, and the shape's numbers are keys of
  `geometry.pore` beside it, a cylinder's `radius_nm` as before. A key the shape does not read, or one it reads that
  is missing, is refused when the case is resolved, naming `geometry.pore.<key>`, no longer when it is read. A
  cylinder's case hash and region key are unchanged.
- **Changed** (schema): `inputs.charge` takes a `form`, a registered analytic form with its parameters, grid and
  `q_net_e`, in place of a `path`; each of its leaves keys stage 7. A case without one keeps its hash.
- **Changed** (inputs): a field document that names a form an installed package registered is refused, naming
  `inputs.charge.form`; the case names such a form.
- **Changed** (reproduction): `nanopnp reproduce` compares each extension the manifest records with the one loaded.
  Another version or digest is listed with the environment's differences and refused under
  `--strict-environment`; the hashes of the stages whose keys hold the record, and of those that read them, are
  then not compared, and `Reproduction.unchecked` names them. A registration that is not installed is refused, naming its package and
  version. `api.reproduce.check_extensions` is new.
- **Added** (VER-94): a Tier 2 test that a second fixture package, found by a fresh process, runs a cone through
  each pore door within 2 % of the cone's closed form, conserves a Gaussian ring written as a case's charge form,
  walks a stage that stores the reciprocal conductance and is read stored by a second run, and is reported by a
  reproduction at another version and refused by one without it.
