---
id: REV-8.11-3
title: WP8.11's plan scheduled the amendment of §5.3.5 and §3.1's NOTE in a later item than the behaviour
area: workflow
severity: low
status: fixed
ruling: 'found by the review of WP8.11 (finding 14), left to the author because landed history is not rewritten; the reviewer recommends a planning practice, no change to this package; the author pulled it in after the review and it is fixed as recommended in the np-plan writing guidance'
---

# REV-8.11-3: A clause's amendment came a commit after the behaviour it states

*Area:* workflow. *Severity:* low. *Found:* the review of WP8.11
([the report](../../code_reviews/wp8.11.md), finding 14, `specification/03-requirements.md:234`).

Item 4's behaviour landed in `8394b65c`; its §3.1 NOTE and §5.3.5 text landed in `0b6125ee`, as the plan's item 5, a
records item, scheduled. CLAUDE.md asks that a change of specified behaviour update the specification in the same
commit. The history has landed and is not rewritten; the package's final text agrees with its code.

*Recommendation:* plans put a clause's amendment in the item that builds the behaviour, not in a separate records
item. Nothing to change in WP8.11.

*Fixed* as recommended, on the author's pull-in, with no change to code or to WP8.11's history.
`.claude/skills/np-plan/write.md`, under *Work items*, now says that an item building behaviour which changes a
clause lists that clause's amendment in the same item, never in a later records item.
