---
id: REV-70
title: WP40 D5 and D8 go beyond MOD-14's letter
area: interface
severity: low
status: fixed
ruling: '[WP40](../../plans/phase-4/wp40-stale-refusals.md)'
---

# REV-70 — WP40 D5 and D8 go beyond MOD-14's letter

*Area:* interface. *Severity:* low. *Found:* PR #86 (WP40), the `/wp-ship` review at `bccf29f`.

**Measured.** D5 refuses `artefact:` on `inputs.mesh`, `charge` and `eps_r` at resolution, so
`nanopnp validate case` exits 3 where it exited 0. D8 removes `_UNREAD_CHARGE_KEYS` too. A check
that a string pairing a requirement with a release matches §3's Release column is not built.

**Fixed.** The author ruled D5 and D8 stand, and that the Release-column check is built in this
package: VER-67 gains `requirement_releases` and `release_pairing_mismatches`.
