---
type: Ruling Record
title: "8.2 p986: A change delivered as a stack of pull requests, agreed 22 December 2026"
description: "Records the author's ruling at the chore of pull request 986: chore and work-package pull requests are handled in the same way, as a linked stack if the author decides so, asked before planning."
---

#### 8.2 p986: A change delivered as a stack of pull requests, agreed 22 December 2026

The author gave the ruling on 22 December 2026 in the statement to `/np-chore`, with the question's wording, when a chore
asks it, the stack's nine rules and the evidence for them; the chore put no question to the author. The evidence: pull
requests 973 to 979, apart from 975, formed a chain from `main`, each later one based on the branch of the one before,
without being linked, so merging 979 put it into 978's branch and not into `main`; after the other five were linked as
stack 980, one merge brought all of them into `main` as one push with one run of `tag.yml`. The chore checked both against GitHub's API.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p986-1 | **"Chore and work-package pull requests are handled in the same way: as a linked stack if the author decides so, asked before planning."** | One question, "How should this arrive: one pull request, or a stack of linked ones?", asked with the planning model and the lanes for a work package, and before the change for a chore with more than one separable part. The stack's rules are `.claude/workflow/stack.md`, which every other instruction points to. One pull request works as before. No script, hook, GitHub workflow or permission changes | §8.4.4, in this pull request |
