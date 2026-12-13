---
id: REV-6.17-3
title: A reproduction does not compare the extensions a manifest records with those loaded
area: provenance
severity: low
status: fixed
ruling: 'deferred by WP6.17''s plan (D5) to Phase 7''s plan, which places it in WP7.08, the entry points; fixed by WP7.08, the entry points, in `8a92fc4`: `api.reproduce.check_extensions` reports another version or digest with the environment''s differences, refused under `strict_environment`, and refuses one not installed; VER-94 (e)'
---

# REV-6.17-3: A reproduction does not compare the extensions a manifest records with those loaded

Left by [WP6.17's plan](../../plans/phase-6/wp6.17-the-installed-packages.md), D5. From WP6.17 a run's manifest
names under `inputs.extensions` each registration the run used, with its package, version and the digest of its
code. `api/reproduce.py` checks the input files' hashes and the mesh, and reports each key of the Environment
group that differs; it reads nothing of an extension.

A reproduction on a machine without the package is refused, since the case's model is not registered. One on a
machine with another version of the package, or with its code edited, runs against its fresh store and
compares the scalars as VER-35 has them, but the report does not say that the extension differs.

*Recommendation:* `reproduce` reports each recorded extension whose version or digest differs from the one
loaded, beside the environment's differences, and fails on one under `strict_environment`.
