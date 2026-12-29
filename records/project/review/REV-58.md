---
id: REV-58
title: The azimuthal reduction projects cells it then drops
area: performance
severity: low
status: post-1.0
ruling: §8.2.9 I3
---

# REV-58 — The azimuthal reduction projects cells it then drops

*Area:* performance. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** `symmetry/reduce.py` multiplies and projects all cells for every harmonic though only
bins with `K_j ≥ k` are kept, up to about 2× work. Correct.

**Post-1.0.** A saving no gate needs (§8.2.9 I3).
