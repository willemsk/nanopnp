---
id: REV-04
title: VER-61's ratchet did not see an import moved into a function
area: verification
severity: medium
status: fixed
ruling: '[WP37](../../plans/phase-4/wp37-cycle-cuts-exit-codes-backend-guard.md)'
---

# REV-04 — VER-61's ratchet did not see an import moved into a function

*Area:* verification. *Severity:* medium. *Found:* WP37's shipping review (PR #80).

**Measured.** The `upward:` list covered only `top` imports. An upward edge already in the static
relation as a `TYPE_CHECKING` import (`geometry → mesh`) could come back as an import inside a
function, and neither the static relation nor `upward:` would change: WP37 D12, "a deferred import
is not a cut", was held by review alone. One such edge existed, `gui → nanopnp`.

**Resolved.** A `deferred_upward:` list records it, VER-61 asserts it both ways, and a
function-scope import of `nanopnp.mesh.primitives` in `geometry/analyte.py` fails naming the edge,
the module and the line.
