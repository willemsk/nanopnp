---
type: Software
title: TypeScript 7 read by a program, and Biome's unsafe fix
description: TypeScript 7.0.2 has no ts.createSourceFile and gives syntax trees and names through typescript/unstable/sync, and Biome 2.6.10's unsafe fixes rename a function fit to it.
tags:
- typescript
- front-end
- testing
sources:
- id: typescript
  resource: https://www.npmjs.com/package/typescript/v/7.0.2
  title: TypeScript 7.0.2, its package.json and dist/api
- id: biome
  resource: https://biomejs.dev/linter/rules/no-focused-tests/
  title: Biome documentation, noFocusedTests
- id: script
  resource: ../../.claude/scripts/same_tree.mjs
  title: The comparison of a split TypeScript module with its original
generated:
  by: claude-code/2.1.358
  at: '2026-12-29T00:00:00Z'
---

## TypeScript 7 read by a program

Read and run on 29 December 2026 in `web/node_modules`, for the script `.claude/scripts/same_tree.mjs`:

- The main entry of `typescript` 7.0.2 is `lib/version.cjs`, which gives the version alone. There is no
  `ts.createSourceFile`, on which older tools rely.
- `typescript/unstable/sync` starts the compiler as a process of its own and answers without a promise. `new API({ cwd })`,
  then `updateSnapshot({ openProjects: [<tsconfig>] }).getProjects()[0]`, gives a `program`, whose `getSourceFile` gives the
  syntax trees, and a `checker`, whose `getSymbolAtLocation` says what a name means. `typescript/unstable/ast` holds
  `SyntaxKind`.
- A comparison of all seven long files of the front end took about a second.
- *Unstable* is the package's own word: an update of TypeScript may ask for a change of the script. Nothing that is shipped or
  tested uses this interface.

## Biome's unsafe fix renames `fit`

Biome 2.6.10's rule `noFocusedTests` takes any call of a function named `fit` for a focused test, in every file and not in
tests alone. Its unsafe fix writes `it(…)`. On a file with `const fit = (n) => n + 1; return fit(1)`, `biome lint --write
--unsafe` left `const _fit = …; return it(1)`, which calls nothing that the file holds. In
`web/` the rule's reports are warnings, which do not fail `biome ci`, and the files are formatted with `biome check --write`
alone, whose safe fixes leave the name.
