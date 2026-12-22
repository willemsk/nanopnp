---
type: Ruling Record
title: "8.2 0.1015: Most browser tests moved to component tests, agreed 22 December 2026"
description: "Records the author's rulings at WP0.1015's plan: 270 of the 334 browser test functions move to component tests over recorded server answers and 64 keep driving the real workbench; Vitest runs them in a real Chromium, a development dependency alone; and they run on every ready pull request and before a push that changes the workbench."
---

#### 8.2 0.1015: Most browser tests moved to component tests, agreed 22 December 2026

The author asked on 22 December 2026 for a standalone package (RUL-p1000-1), in these words: "Move most browser tests
down to fast component tests". It is carried by `/np-carry`. Before planning, the author chose Opus 5.6 at `xhigh` for
the plan, against the recommended Fable, for `judged small` (RUL-p927-2), lanes where they pay (RUL-p722-1) and a stack
of linked pull requests (RUL-p986-1).

The draft's helper grounded the plan on the code at `fe7c083` and tried the tool in a throwaway copy of the front end
outside the repository. It handed back three questions, each with three options, their consequences and a preview; the
carrying session put them in one call. The author took the recommendation in each, adding no words, and the same helper,
resumed, finished the plan. Told to the author in the first question and not asked: WP8.28 merges before this package
is built, and the list of what stays was sorted by the tests' names, a scan of what each touches and a reading of about
a tenth of their code, so a few tests may change sides during the build, each named in its pull request.

The plan's review, the same day, changed no ruling. By RUL-0.1015-1's own rule it moved one test back, `ver102_x`, which
asserts what a reload keeps: 65 functions stay and 269 move. It also raised RUL-0.1015-3's estimate from about a minute
more on a push to about a minute and a half, since each test of the whole page first takes the page back to its start.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-0.1015-1 | *Added 22 December 2026, at WP0.1015's plan.* **Four browser tests in five move to component tests, and 64 keep driving the real workbench.** The package's scope. Asked "How much should move to the new fast tests? You asked to move most browser tests down to fast component tests. Today 334 tests drive the whole workbench in a browser against a running server, about 50 minutes of machine time on every finished pull request. A component test instead draws one part of the page from recorded server answers, with no server. Your request leaves open which tests must keep using the real thing. …", and offered this (*the recommendation*: it is what the request asks for, and each suite keeps a real check from the screen to the file), only the shared views and the frame, 154 tests, and nearly all, 34 staying, the author chose "Four in five move (Recommended)", with its preview as written | A browser test stays only where its claim needs the page and the server together: every tool of a state drawn from live answers, one edit and one build per suite, what outlives a page, an installed plugin, the console, Comment Mode, the QA agent, a file the server renders, and the window's picture. A moved test's assertions of the page stand in a component test, and those of the server in Tier 1. A new browser test is placed by the same rule | VER-122, in this commit. Open: §7.1, WP0.1015's item 2 |
| RUL-0.1015-2 | *Added 22 December 2026, at WP0.1015's plan.* **Vitest runs the component tests in a real Chromium.** Asked "What should run the new component tests? The workbench's page has no component tests today, so there is no tool for them, and a new one is a new dependency. It would be used for development only and never reach a user's installation.", and offered this (*the recommendation*: 147 of the 270 tests need a layout, a drawing or a drag, and a trial showed all three working), Vitest over a simulated page, in which 123 tests could move, and today's Python tests over a recorded server, with no new dependency, the author chose "Vitest in a real browser (Recommended)", with its preview as written | `vitest`, `@vitest/browser-playwright` and `playwright` join `web/package.json`'s development dependencies, with the 36 packages they bring, all under MIT, Apache-2.0 or ISC (CON-09). None is in a build or a wheel. The tests are TypeScript, in `web/tests/` | None: a development dependency of the front end has no clause. Open: `web/package.json`, WP0.1015's item 2 |
| RUL-0.1015-3 | *Added 22 December 2026, at WP0.1015's plan.* **The component tests also run before a push that changes the workbench.** Asked "When should the component tests run? Today no browser test runs before a push: they run on GitHub, and only once a pull request is marked ready, so a broken screen is found late. You ruled that to keep a push short, and it now takes under 3 minutes. The new tests are fast enough to reconsider. They would run on every ready pull request in any case.", and offered this (*the recommendation*: a draft pull request runs no test, so a broken screen would otherwise stay unseen until it is marked ready), ready pull requests alone, and every push of code, the author chose "Also before workbench pushes (Recommended)", with its preview as written | The push gate runs the component tests where a change reaches the workbench, about a minute more by the trial's estimate, and nothing more on another push. A host with no Chromium cannot push such a change, and the message says so. The browser suite in `tests/gui/` stays out of the gate, as RUL-8.30-4 has it | Open: §7.1 and §7.6, WP0.1015's items 2 and 4 |
