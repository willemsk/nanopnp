WP6.17: the installed packages; tag `v0.7.0-alpha.17` once merged (FR-25; FR-40; FR-45; QR-08; QR-12; QR-14;
VER-85; §8.2.53 BC5; §8.2.62 BL8; RUL-6.17-1 to RUL-6.17-4). The
[plan](../docs/plans/phase-6/wp6.17-the-installed-packages.md) records the work. No stored number changes, and no
key of a run without an extension moves; every manifest's Solver group gains `terms`.

- **Added** (extensions, QR-14; FR-40): an installed package registers through one entry point of the group
  `nanopnp.extensions`, whose function receives a `nanopnp.Registrar` and declares the interface's version,
  `registrar.written_for(1)`, before its eight doors: `model`, `variant`, `correction_model`, `steric_model`,
  `stabilisation`, `solver`, `mesher` and `output`. `variant(name, of, add)` registers a coupled model with terms
  appended. The library reads the group once a process, at the first read of any registry. The guide's
  [Extensions](../docs/guide/extensions.md) page holds a package of two files to copy.
- **Added** (refusal, QR-12): an extension that fails to import, raises, registers a taken name, hands over an
  object with no code, declares another version or none, or calls a door before declaring is refused naming its
  package, version and entry point; `ExtensionLoadError`, exit 3, from every command and from `nanopnp env`
  after it prints the environment.
- **Added** (provenance, FR-25; QR-08): each registration is recorded with a digest of the code handed over. A case
  that selects one lists it under the manifest's `inputs.extensions`, and the list keys its solve; a generated
  mesh's recipe takes its mesher's digest. `nanopnp env` lists the registrations.
- **Added** (FR-45): `KernelTerm.verified_by` names each term's analytic case. The manifest's `solver.terms` lists
  each term in force with its case, `unverified` where it states none; the workbench marks it beside the
  equations, and the reference gains *Terms and their cases*. Three of the library's own state none: Dielectric
  decrement, Dielectric-gradient force and Variable density, the last on by default (REV-6.17-2).
- **Added** (Tier 2, VER-85): a fixture distribution, found by a fresh process through `PYTHONPATH`, adds half the
  migration drift again to `pnp`; on VER-17's pore its conductance is 0.155 % from 1.5 times the Maxwell–Hall form.
- **Changed** (a break of the public surface; §8.2.62 BL8): `nanopnp.PUBLIC` gains `Registrar` and loses
  `register_model` and `registered_models`; `nanopnp.physics.registry` keeps both, internal.
- **Changed** (case schema): a correction model's name that is no file is admitted where an extension registered
  it; the schema's identifier is unchanged.
