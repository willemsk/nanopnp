---
id: REV-62
title: A mesh named by store key is refused
area: interface
severity: low
status: fixed
ruling: '[WP5.05](../../plans/phase-5/wp5.05-named-models-and-study-overrides.md)'
---

# REV-62 — A mesh named by store key is refused

*Area:* interface. *Severity:* low. *Found:* PR #57 (WP28); verified open at `5559c7e`.

**Measured.** `inputs.mesh: {artefact: …}` is refused (`mesh/ingest.py`), so a mesh can be supplied
only as a file.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the named-model capability (REV-136), which references a continuum model's mesh.

**Fixed** (WP5.05, `e56d8a6`): `inputs.mesh.artefact` takes the 64-character store hash of a stage-6 mesh artefact.
The mesh stage takes the store, and its key is the stored artefact unchanged, so a stored mesh keeps its hash; a
hash the store does not hold is refused naming the hash and the store's root, and `format` or `groups` beside it
are refused. `artefact:` on `inputs.charge` and `inputs.eps_r` stays refused (§5.3.1 NOTE on `inputs:`). Tier 1:
`test_a_mesh_named_by_store_key_is_the_stored_artefact`.
