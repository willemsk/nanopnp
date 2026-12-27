---
id: REV-8.27-1
title: A duplicated browser tab shares the original tab's pick, shown study and Show mesh
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 33 (D9), with no message between tabs
---

# REV-8.27-1: a duplicated browser tab shares the original tab's pick, shown study and Show mesh

*Area:* interface. *Severity:* low. *Found:* WP8.27's review ([the report](../../code_reviews/wp8.27-2.md), finding 6).

D13 holds Physics' pick, shown study and *Show mesh* per browser tab, keyed by an id the page keeps in session
storage and sends as `X-Nanopnp-Tab` (`web/src/platform/server.ts`). A browser's *Duplicate tab* copies the tab's
session storage, so the duplicate sends the same id and shares those three with the tab it came from. Telling the two
apart needs the tabs to coordinate, such as a `BroadcastChannel` claim on load, which is more than a small edit.

*Recommendation:* accept it as the plan's choice and say so in the guide's line on tabs, or give a later package the
handshake.

*Fixed:* WP8.19's item 33. A mark stands in the tab's session storage while its page lives (`web/src/platform/tab.ts`), so
a page that finds it set at its load is a copy and takes an id of its own. A tab whose page ended by a crash, or was
discarded by the browser, also takes a new one, and loses the three.
