---
id: REV-93
title: VER-75 (a) says leading underscore; dunder methods count as public
area: documentation
severity: low
status: fixed
ruling: '[WP45](../../plans/phase-4/wp45-prose-strip.md)'
---

# REV-93 — VER-75 (a) says leading underscore; dunder methods count as public

*Area:* documentation. *Severity:* low. *Found:* WP45.

`test_prose_share.py` treats `__call__` and other dunder methods of a public class as public, so the hook Protocols keep their one-line docstrings. VER-75 (a) and L4 say "leading underscore".

**Fixed** in WP45 (§8.2.11 L10): L4, VER-75 (a), `python.md` and `CLAUDE.md` say a dunder method counts as public.
