# Tidy the code base before the next phases

**Status: requested, 28 December 2026.**

## The author's request

> Before planning the next phases in detail, I would like "clean up" the codebase to improve modularity, remove redundancies, remove/update obsolete code, etc. A good starting point are state-of-the-art best practices, deterministic code quality tools, and compiler warnings. Make a first proposal on scope and approach, then discuss with me.

## The first proposal

Behaviour and results stay the same, and each gain gets an automatic check.

- **A. Sweep and guard rails:** remove verified dead code and leftovers, close the small review items it touches, and add checks (new test warnings fail, unused web code is flagged, stricter lint rules where they find real problems, no file grows past its size).
- **B. Workbench structure:** split the large screen classes and oversized files, and tidy the `gui/web` and `gui/workbench` split.
- **C. Slimmer library:** move development tools out of the installed package, and drop the readers of old formats.

Not proposed: every lint rule, and any change to physics or numerics.

## The author's answers

1. What prompted this: "Tidy base".
2. Order and packaging: "Agreed, but I would prefer one large off-phase WP with linked PRs".
3. Whether any case files, projects or results from earlier releases must still open: "No".
4. How far the structural split goes: "Let's follow best practices here".
