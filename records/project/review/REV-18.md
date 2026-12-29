---
id: REV-18
title: Concurrent sweep members may write the same store key
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-18 — Concurrent sweep members may write the same store key

*Area:* interface. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** Job-array members generate and `put` the same stage 1–6 keys at the same time. Whether
that is safe depends on how atomic `Store.put` is, which has not been measured.

**Resolved.** WP46 D3: `Store.put` stages payloads and record in a sibling directory and renames it onto the entry; the first complete entry stays and both writers return `get()` of it.
