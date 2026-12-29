---
id: REV-37
title: A broken gmsh wheel is not a refusal
area: interface
severity: low
status: fixed
ruling: '[WP39](../../plans/phase-4/wp39-backend-registries.md)'
---

# REV-37 — A broken gmsh wheel is not a refusal

*Area:* interface. *Severity:* low. *Found:* PR #47 (WP23), a review finding not fixed.

**Measured.** A gmsh wheel that imports but fails to initialise surfaces as an exception, not as
`MissingExtraError` naming the extra.

**Resolved.** WP39 D11: `gmsh.initialize()` failure raises `GmshInitialisationError`, which `meshers.py` translates to `MissingExtraError` naming `gmsh` and the underlying error.
