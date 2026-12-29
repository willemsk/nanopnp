---
id: REV-96
title: About 157 prose lines in src and tests still carry identifiers or plan history
area: documentation
severity: low
status: fixed
ruling: '[WP45](../../plans/phase-4/wp45-prose-strip.md)'
---

# REV-96 — About 157 prose lines in src and tests still carry identifiers or plan history

*Area:* documentation. *Severity:* low. *Found:* WP45 review (finding 11).

About 93 docstrings and 64 comments in `src/nanopnp` cite `FR-` or `NUM-` identifiers or plan history such as "WP23 D3", and 156 test-module docstrings start with an identifier. L4 and `CLAUDE.md` keep identifiers to test names and commit messages, but `python.md` asks for the source of every constant, which is often a specification identifier.

**Fixed** in WP45 (§8.2.11 L10): plan history left the prose of `src/` and the test comments; test-module identifiers go with REV-91.
