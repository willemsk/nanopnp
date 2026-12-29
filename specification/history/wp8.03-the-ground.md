---
type: Ruling Record
title: "8.2 8.03: The ground, agreed 6 December 2026"
description: "Records the author's rulings at WP8.03's plan: the one example plugin that the guide teaches from is written in TypeScript and built with the workbench's own tools, and the workbench names each plugin's panel itself while the guide states a view's accessibility duty, so that no plugin is refused on it."
---

#### 8.2 8.03: The ground, agreed 6 December 2026

Rulings by the author on 6 December 2026, at `/np-plan wp 8.03` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
left serial. The draft, committed as `4beb0d5` on the code at `2450e9b`, put two questions in one call, each with
its options, their consequences and a preview. A second helper on Fable 5.2 at high effort, chosen by the author
(RUL-p683-1), recorded the rulings and finished the plan. The plan's other decisions were decided by the plan:
they are in [the plan](../../records/plans/phase-8/wp8.03-the-ground.md), not here.

Not asked again, as already ruled: that a plugin may be written with any tools or none (RUL-P8.2-5); that the
interface is documented for others at v0.9, with a working example the gate builds apart and loads, and may
change until v1.0 (RUL-P8.3-6); that the front end is built into each release's package and not committed
(RUL-P8.3-3); that accessibility is a gate for the project's own screens (RUL-P8.2-9); and that every version
nanopnp declares stays 0 before v1.0 (RUL-7.07-3), so the plugin interface's version is 0 where the Phase 8
plan's entry wrote 1.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.03-1 | *Added 6 December 2026, at WP8.03's plan.* **The example plugin is written in TypeScript and built as the workbench's own plugins are.** Asked "The guide will teach others to write a workbench plugin from a working example that our checks build and load (RUL-P8.3-6). No example exists today: the trial's plugins were thrown away, and each needed Node, a programmer's build tool. You ruled that a plugin may be written with any tools; what the one example asks of its reader is open. What should the example plugin be written in?", and offered plain JavaScript with no build tool (*the recommendation*: a scientist writes one with Python and an editor, and the checks still catch a mistake against the interface), TypeScript built as the project's own are, and both, the author chose "TypeScript, built as ours are" (*against the recommendation*), with its preview as written: `examples/plugin/` with a build step, `npm run build`, then `uv build`; a mistake against the interface is caught as the writer types; about half an agent hour more, and the checks install the example's own tools at each run, a few seconds; a first plugin needs Node and a build tool, so fewer scientists will try one; undone easily, by replacing the example in one later package | `examples/plugin/` is a package of its own with its `package.json` and lock, pinned to the TypeScript and Vite the workbench builds with. `npm run build` checks its source against a copy of the interface file and writes one ES module into the Python package, and `uv build` makes its wheel. `uv run just web` builds it at each push gate and CI run, and the kept test of VER-101 loads that wheel. The guide's plugin page teaches from it, names Node as what the example needs, and says in one sentence that a plugin written as a plain ES module needs no build tool (RUL-P8.2-5). Each later change of the interface updates this one example | ADR-004's NOTE on the front end rebuilt, its *Plugins*; VER-101, in this commit. Open: WP8.03 |
| RUL-8.03-2 | *Added 6 December 2026, at WP8.03's plan.* **The workbench names each plugin's panel, and the guide states a view's accessibility duty; no plugin is refused on it.** Asked "Accessibility is a gate for our own screens (RUL-P8.2-9). The trial found that the interface asks nothing of a plugin's view: one drawn on a canvas could load with no keyboard path and no name for a screen reader. Our own plugins are audited at each step; an outside plugin is not. What should the workbench require of an outside plugin's views when it loads them?", and offered the panel named by the workbench with the duty in the guide (*the recommendation*: a declaration proves nothing about the view behind it) and the refusal of a view that declares no keys, the author chose "Named by the workbench, duty in the guide (Recommended)", with its preview as written | The workbench gives each view's panel its name, from the title its kind returns, and its description, from the keys its kind states, which are optional. The guide's plugin page states the duty of a view: each action a pointer can take has a keyboard path, each control has a name and a role, and a view that takes keys states them. The project's own plugins are held to it by the audit of each package (RUL-P8.2-9; QR-16); an outside plugin is loaded whatever it states | ADR-004's NOTE on the front end rebuilt, its *Plugins*; VER-101 (b), in this commit. Open: WP8.03 |
