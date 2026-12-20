---
type: Orientation
title: Conventions used throughout
description: The notation and the marking of claims used throughout the knowledge base.
tags:
- orientation
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## Conventions used throughout

- Plain-text notation, not LaTeX macros: `phi`, `c_i`, `eps_r`, `nabla`.
- `⟨c⟩` is `(1/n)Σc_i`, not the ionic strength, and `d` is the distance to the nearest pore
  boundary (`.claude/rules/physics-numerics.md`).
- Correction functions take dimensionless `c̄ = ⟨c⟩/(1 M)` and `d̄ = d/(1 nm)`.
- A claim verified by running code is marked `[tested: <test>]`, naming the test;
  a claim verified by arithmetic or by reading a primary source is marked `[verified]`
  and cites an entry from `bibliography/references.yaml` via a CommonMark reference-style link
  (`[Author (Year)][citekey]`, with managed bottom blocks synced by
  `uv run .claude/scripts/bibliography.py --sync-refs`).
- Claims whose source or supplementary information cannot be inspected directly are marked
  `[unverified — OPN-nn / paywalled SI]` (or `[unverified — paywalled]`); paywalled bibliography
  entries whose DOI and metadata alone are confirmed carry `verification: metadata-only-paywalled`
  in `bibliography/references.yaml`. Entries whose details were copied from a secondary source,
  without opening the work, carry `verification: unopened`. They may stay uncited, but
  `bibliography.py --check` refuses a citation of one from an in-scope document until the work has
  been opened and the entry carries another verification value.

---

