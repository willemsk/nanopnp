---
type: Ruling Record
title: "8.2 p975: The tests a session runs by hand, agreed 22 December 2026"
description: "Records the author's ruling at the chore of pull request 975: a session or an agent runs by hand only the tests its change can affect, and leaves the full selections to the push gate and CI."
---

#### 8.2 p975: The tests a session runs by hand, agreed 22 December 2026

A helper of the chore had run the whole browser suite, 329 tests in 13 to 14 minutes, four times over
one set of fixes, though CI runs the same suite on every pull request. Asked by the author what it was
doing after 1 hour and 41 minutes, the session said that from then on it would run only the tests a
change affects and leave the full browser run to CI. The author answered: "Make that a general rule for
all tests."

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p975-1 | **A session or an agent runs by hand only the tests its change can affect, and leaves every full selection to the push gate and CI.** | These are the test files the change touched, and those covering the code it changed or a caller of it. A failed test is run again alone, by its node id. Where the reach cannot be told, the folders it reaches are run. A break elsewhere is found by the land's push gate or by CI's legs, before the merge as before. The push gate, CI and the nightly run keep their selections (RUL-p822-2, RUL-8.30-4, RUL-8.30-7) | §8.4.2; `CLAUDE.md`, *Testing*; `.claude/rules/tests.md`; `.claude/skills/steward/failures.md`; `.claude/agents/np-reviewer.md`; `.claude/workflow/lanes-build.md`, in this pull request |
