---
id: REV-85
title: tests/impact.py uses os.path against the coding conventions
area: process
severity: low
status: fixed
ruling: '[WP43](../../plans/phase-4/wp43-development-loop.md)'
---

# REV-85 — tests/impact.py uses os.path against the coding conventions

*Area:* process. *Severity:* low. *Found:* WP43 review (`/code-review xhigh`).

`.claude/rules/python.md` says `pathlib.Path`, never `os.path`, and covers `tests/**/*.py`.
`tests/impact.py` uses `os.path.realpath`, `join`, `split` and `basename` at about ten sites, some
of them in the recorder's per-event callbacks, where a `Path` object per call would cost.

**Fixed.** `Path` replaces every `os.path` call in `tests/impact.py`. The per-event callbacks already look a path up in the `relpaths` and `identities` caches, so a `Path` is built on a miss only.
