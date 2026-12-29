---
id: REV-8.19-3
title: Two browser tabs share an identifier where one is duplicated while it shows another website
area: interface
severity: low
status: wontfix
ruling: 'none; accepted as a limit by the session carrying WP8.19, on 27 December 2026, under the author''s delegation and open to their change'
---

# REV-8.19-3: two browser tabs share an identifier where one is duplicated on another website

*Area:* interface. *Severity:* low. *Found:* the review of WP8.19's part 2 ([the report](../../code_reviews/wp8.19-3.md),
finding 5), in older code: the fault stood before REV-8.27-1's fix, which mends every other way to copy a tab.

A tab keeps the identifier by which the server holds its pick, its shown study and *Show mesh* in its session storage,
and a mark stands beside it while a page of the workbench lives there (`web/src/platform/tab.ts`). A page that finds the
mark at its load is a copy, and takes an identifier of its own. A tab that has gone on to another website has no such
page, so its mark is cleared. Where the user duplicates the tab there, and then goes back to the workbench in both, each
finds the identifier with no mark and keeps it. The two tabs then share those three choices until one is closed. No
result, file or setting is touched.

*Recommendation of the reviewer:* accept it. A Web Lock named by the identifier would tell the two apart, at the cost of
an asynchronous step before the page's first read. The plan's D9 decided on a mark with no message between tabs.

**Accepted, with no change** (27 December 2026). The main session of `/np-carry` decided this and not the author, who was
away and had written: "I will go to bed now. Work autonomously. Take decisions using your best judgement, and in the
long-term usability and maintainability of the program." The comment in `tab.ts` states the limit. The decision is open
to the author's change, and is recorded in [WP8.19's ruling record](../../../specification/history/wp8.19-the-close.md).
