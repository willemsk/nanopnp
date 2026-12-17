---
type: Ruling Record
title: "8.2 8.30: The GUI tests made fast and steady, agreed 17 December 2026"
description: "Records the author's rulings at WP8.30's plan: the page's test hook counts the requests it has in flight, so that a check that nothing more was sent waits on that count; and the Playwright browser download is cached in CI only where the measured step gets at least 5 s faster."
---

#### 8.2 8.30: The GUI tests made fast and steady, agreed 17 December 2026

Rulings by the author on 17 December 2026, at `/np-plan wp 8.30`, carried by `/np-carry`. The author chose Opus 5.5
at `xhigh` effort for the plan and parallel lanes where they pay (RUL-p722-1); the plan finds serial. The plan's
decisions were drafted and grounded on the code at `9eabf37` by the plan's helper, which handed back two questions;
the main session put them to the author in one call, each with its options, their consequences and a preview. The
author took both recommendations, and the same helper, resumed, finished the plan.

Not asked again, as already ruled: that WP8.30 follows WP8.23 one package at a time (RUL-P8.5-1); that it takes the
research's four changes (RUL-P8.5-2); that the test rules and five steady runs gate it and its times are recorded
(RUL-P8.5-3); and that ruff's TID251 and a guard test refuse a fixed wait (RUL-P8.5-4). Decided by the plan and told
to the author in the round's brief: how a shared server resets what a test reads, the fixture projects' key and lock,
and which helper keeps the one `noqa` (the Phase 8 plan's open decision 13).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.30-1 | *Added 17 December 2026, at WP8.30's plan.* **The page's test hook counts its requests in flight.** Asked "Some workbench tests check that an action sends nothing, for example that Cancel saves nothing. Today they wait half a second and then look. The new rule forbids fixed waits, so each test must know when the page has finished sending. Should the page's test hook, which the tests and the measuring scripts already read, say how many requests are still in flight?", and offered adding the count to the hook (*the recommendation*: the only way such a check is exact) and the tests alone with the page untouched, the author chose "Add the count to the hook (Recommended)", with its preview as written | `window.__nanopnp.state()` gains `pending`: the requests in flight through the page's server client, and one while the workspace's save waits on its timer. A check that nothing more happens waits for the action's end and then for `pending` at nought. WP8.30 changes `web/src/platform/server.ts` and `web/src/main.tsx` beside the tests; nothing on screen changes, so no digest | None; the hook is not specified. Open: WP8.30's item 4 |
| RUL-8.30-2 | *Added 17 December 2026, at WP8.30's plan.* **The browser download is cached only where it pays.** Asked "You ruled that CI caches the browser download. Playwright's own guide advises against it: restoring the cache takes about as long as downloading, and the system packages install on every run anyway. Today the whole step takes 23 to 30 s of a test job that runs 15 to 17 minutes. What should WP8.30 do?", and offered trying it and keeping it only if faster (*the recommendation*: it follows the ruling and lets the measurement decide), caching it as ruled, and dropping it, the author chose "Try it, keep it if faster (Recommended)", with its preview as written | CI caches `~/.cache/ms-playwright` keyed on the locked Playwright version and installs only the system packages on a hit. The cache stays if the Playwright step's median over three runs that hit it is at least 5 s below the median of the three runs before the package's changes; otherwise WP8.30 removes it | The Phase 8 plan's WP8.30 entry, in this commit. Open: WP8.30's items 12 and 14 |
