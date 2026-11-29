---
id: REV-92
title: src prose share is 10.6 %, above the 10 % prediction
area: documentation
severity: low
status: declined
ruling: §8.2.11 L10
---

# REV-92 — src prose share is 10.6 %, above the 10 % prediction

*Area:* documentation. *Severity:* low. *Found:* WP45.

The prediction (at most 10 %) assumed docstrings on `PUBLIC` names only. L4 now keeps a condensed docstring on every public method, so `src/nanopnp` closes at 10.6 % (by subpackage in the plan's Outcome). VER-75 (b) holds the ceiling at 12.48 %, set after review counted attribute docstrings (11.48 %).

**Declined** (§8.2.11 L10): the author accepts the share; no further condensing.
