---
id: REV-0.1201-5
title: The Guide link in the help opens a page that does not exist
area: interface
severity: low
status: fixed
ruling: 'none; older than WP0.1201, found by its package review (RUL-p988-4). Owned by Phase 16'
---

# REV-0.1201-5: *nanopnp user guide* in the help answers 404

Owner: Phase 16, which next changes the workbench's help.

The link of `web/src/frame/Help.tsx` goes to `https://nanopnp.readthedocs.io/guide/`, and the documentation site holds its
pages under `/en/latest/`. The package review fixed the same fault of the *Read more* links in `web/src/frame/Form.tsx`
([wp0.1201-2](../../code_reviews/wp0.1201-2.md), finding 11).

*Recommendation:* export `Form.tsx`'s `DOCUMENTATION` address from a module of the frame and use it in both places.

**Fixed** in WP0.1201, on the author's word of 30 December 2026: *"Fix the older faults too please."* The address stands in
`web/src/frame/documentation.ts`, and the *Read more* links and the help both take it. No test holds the link, because
the test scope (§8.2.13 N1) has none for a fixed address.
