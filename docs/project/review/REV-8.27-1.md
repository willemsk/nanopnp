---
id: REV-8.27-1
title: A duplicated browser tab shares the original tab's pick, shown study and Show mesh
area: interface
severity: low
status: open
ruling: 'none; a doubt of WP8.27''s review, D13 as chosen'
---

# REV-8.27-1: a duplicated browser tab shares the original tab's pick, shown study and Show mesh

*Area:* interface. *Severity:* low. *Found:* WP8.27's review ([the report](../../code_reviews/wp8.27-2.md), finding 6).

D13 holds Physics' pick, shown study and *Show mesh* per browser tab, keyed by an id the page keeps in session
storage and sends as `X-Nanopnp-Tab` (`web/src/platform/server.ts`). A browser's *Duplicate tab* copies the tab's
session storage, so the duplicate sends the same id and shares those three with the tab it came from. Telling the two
apart needs the tabs to coordinate, such as a `BroadcastChannel` claim on load, which is more than a small edit.

*Recommendation:* accept it as the plan's choice and say so in the guide's line on tabs, or give a later package the
handshake.
