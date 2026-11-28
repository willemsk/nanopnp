---
findings:
  prefix: MOD
  status: closed
  areas: [stages, coupling, extension, surface]
---

# Modularity findings

The findings log of the [modularity report](modularity.md) (§8.2.7 G1, G4). Each row is one
finding; its section in the report gives what was measured, the consequence, the recommendation
and whether a fix is visible to users. The author ruled `MOD-01` to `MOD-17` on 5 October 2026 and `MOD-18` on 6 October (§8.2.8), and a row moves to `fixed` in the commit
that fixes it.

Closed on 2 November 2026 by WP60: every row is terminal.

**Status** is `open` until ruled; then `accepted` (to be fixed in this phase), `fixed` (the ruling
links the plan that fixed it), or `deferred`, `post-1.0`, `declined` or `wontfix` (the ruling names
the §8.2 row; `wontfix` for a row whose code leaves before it is fixed). **Severity** is `high` for a SHALL the code does not meet, `medium` for a property held only
by convention or an extension needing an edit outside its home, and `low` for size or tidiness.
No test checks the rows: each is read at review (§8.2.13 N3). Once the header says `closed`, review
refuses any row that is not terminal.

| ID | Area | Severity | Status | Ruling | Finding |
|---|---|---|---|---|---|
| MOD-01 | stages | high | fixed | [WP36](../plans/phase-4/wp36-stage-protocol-and-walk.md) | [Two stages have no key, and the protocol declares none](modularity.md#mod-01-two-stages-have-no-key-and-the-protocol-declares-none) |
| MOD-02 | stages | medium | fixed | [WP36](../plans/phase-4/wp36-stage-protocol-and-walk.md) | [The walk holds what the stages should declare](modularity.md#mod-02-the-walk-holds-what-the-stages-should-declare) |
| MOD-03 | coupling | medium | fixed | [WP38](../plans/phase-4/wp38-io-split.md) | [Ten subpackages form one import cycle](modularity.md#mod-03-ten-subpackages-form-one-import-cycle) |
| MOD-04 | coupling | medium | fixed | [WP38](../plans/phase-4/wp38-io-split.md) | [io is both the base layer and the assembler](modularity.md#mod-04-io-is-both-the-base-layer-and-the-assembler) |
| MOD-05 | coupling | low | fixed | [WP37](../plans/phase-4/wp37-cycle-cuts-exit-codes-backend-guard.md) | [The exit-code table lives in the shell and the library imports it](modularity.md#mod-05-the-exit-code-table-lives-in-the-shell-and-the-library-imports-it) |
| MOD-06 | extension | medium | fixed | [WP39](../plans/phase-4/wp39-backend-registries.md) | [The mesher is a branch, not a registry](modularity.md#mod-06-the-mesher-is-a-branch-not-a-registry) |
| MOD-07 | extension | medium | fixed | [WP39](../plans/phase-4/wp39-backend-registries.md) | [The linear solver is a branch, and the schema reads its list](modularity.md#mod-07-the-linear-solver-is-a-branch-and-the-schema-reads-its-list) |
| MOD-08 | extension | low | post-1.0 | §8.2.8 H5; brought forward by REV-272 and §8.2.50 AZ4; §8.2.53 BC3, BC7: Phase 7's library-shape package, its switches as data Phase 6's kernel | [Five registries in four shapes](modularity.md#mod-08-five-registries-in-four-shapes) |
| MOD-09 | extension | low | fixed | [WP5.06](../plans/phase-5/wp5.06-outputs-and-steric-registries.md) | [Outputs and steric models are closed enumerations in the assembler](modularity.md#mod-09-outputs-and-steric-models-are-closed-enumerations-in-the-assembler) |
| MOD-10 | extension | high | fixed | [WP6.12](../plans/phase-6/wp6.12-a-model-as-a-list-of-terms.md); §8.2.8 H3; §8.2.50 AZ1; §8.2.53 BC2; §8.2.54 BD1; §8.2.62 BL6: no term names the backend, the coupled models' terms from WP6.10 | [The backend interface of section 5.4.1 does not exist](modularity.md#mod-10-the-backend-interface-of-section-541-does-not-exist) |
| MOD-11 | surface | low | fixed | §8.2.8 H2; §8.2.23 Y5 | [with_section and register are outside PUBLIC](modularity.md#mod-11-with_section-and-register-are-outside-public) |
| MOD-12 | surface | low | fixed | [WP36](../plans/phase-4/wp36-stage-protocol-and-walk.md) | [PUBLIC is mirrored by hand for the type checker](modularity.md#mod-12-public-is-mirrored-by-hand-for-the-type-checker) |
| MOD-13 | surface | low | fixed | [WP38](../plans/phase-4/wp38-io-split.md); [WP5.08](../plans/phase-5/wp5.08-the-frame-and-the-project-folder.md) | [Three modules and two functions are past review size](modularity.md#mod-13-three-modules-and-two-functions-are-past-review-size) |
| MOD-14 | surface | medium | fixed | [WP40](../plans/phase-4/wp40-stale-refusals.md) | [Refusals name releases that have shipped](modularity.md#mod-14-refusals-name-releases-that-have-shipped) |
| MOD-15 | coupling | low | fixed | [WP38](../plans/phase-4/wp38-io-split.md) | [core reaches upward, once by an annotation and into ten subpackages by the registry](modularity.md#mod-15-core-reaches-upward-once-by-an-annotation-and-into-ten-subpackages-by-the-registry) |
| MOD-16 | extension | medium | fixed | [WP39](../plans/phase-4/wp39-backend-registries.md) | [The stabilisation registry is closed by a Literal in the schema](modularity.md#mod-16-the-stabilisation-registry-is-closed-by-a-literal-in-the-schema) |
| MOD-17 | extension | low | post-1.0 | §8.2.8 H5 | [The validated correction set is a default in eight signatures](modularity.md#mod-17-the-validated-correction-set-is-a-default-in-eight-signatures) |
| MOD-18 | extension | low | wontfix | §8.2.18 T1 | [The Geometry tab has a view only for the stages it knows](modularity.md#mod-18-the-geometry-tab-has-a-view-only-for-the-stages-it-knows) |
