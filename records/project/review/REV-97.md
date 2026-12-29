---
id: REV-97
title: A directive comment is defined twice, differently
area: verification
severity: low
status: fixed
ruling: '[WP45](../../plans/phase-4/wp45-prose-strip.md)'
---

# REV-97 — A directive comment is defined twice, differently

*Area:* verification. *Severity:* low. *Found:* WP45 review (finding 14).

`.claude/scripts/same_tree.py` treats a shebang and a coding line as directives and matches its prefixes anywhere in a comment; `test_prose_share.py` and VER-75 (b) list six prefixes at the comment's start. A shebang therefore counts as code for L5 and as prose for VER-75 (b).

**Fixed** in WP45 (§8.2.11 L10): `test_prose_share.py` uses `same_tree.is_directive`, and VER-75 (b) names the shebang and coding line.
