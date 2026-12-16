---
type: Ruling Record
title: "8.2 8.13: Today's workbench leaves, agreed 16 December 2026"
description: "Records the author's rulings at WP8.13's plan, where today's workbench leaves: the rebuilt workbench keeps colour themes of a user's own, built in WP8.13 in its Settings, and the store's size with its two clean-ups, of the unused results and of every result, in its Settings; each a feature an earlier ruling asked for that only today's workbench offered."
---

#### 8.2 8.13: Today's workbench leaves, agreed 16 December 2026

Rulings by the author on 16 December 2026, at `/np-plan wp 8.13`, carried by `/np-carry`. The author chose Opus 5.5
at `xhigh` effort for the plan, Fable's quota being spent (§8.2.56 BF9), and serial work over lanes (RUL-p722-1).
The plan's helper listed the 52 things today's workbench does and checked each against the rebuilt workbench's code
at `f8714cb` ([the list](../../docs/plans/phase-8/wp8.13-what-todays-workbench-does.md)): 44 present, one WP8.27's,
three small gaps the plan restores, two leaving by earlier rulings, and two features an earlier ruling of the
author's asked for that only today's workbench offered. The helper handed back two questions on those two; the main
session put them to the author in one call, each with its options, their consequences and a preview. The author took
each recommendation, and the helper that drafted the plan finished it.

Not asked again, as already ruled: that NiceGUI, uPlot, `webgui`, the canvas and `--classic` leave with today's
workbench (RUL-P8.3-1); that a project's comparisons move into the results file when its results are first read, the
comparison item and `Project.runs`' three comparison methods leaving (RUL-8.11-1); that a release's wheel carries the
built front end and an install from the source builds it with Node (RUL-P8.3-3); and that the settings filter to the
values set away from their defaults (FR-34). Decided by the plan and told to the author in the round's brief: the
licence line in *About*, and a suite with no tool saying that its plugin did not load.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.13-1 | *Added 16 December 2026, at WP8.13's plan.* **The rebuilt workbench keeps colour themes of a user's own, built in WP8.13.** Asked "Should the new workbench keep colour themes of your own, which only today's workbench offers? Today you can duplicate the light or dark theme in Settings and edit each of its 53 colours, as you asked on 5 November; the new workbench offers the system's choice, light and dark, and ignores a theme you made. Today's workbench is removed in this step, so the editor goes unless the new one gets it.", and offered keeping them, built in this step (*the recommendation*: the author asked for themes of their own, and the only screen that has them leaves in this step), keeping them, built with the plugin step (WP8.23), and dropping them, the author chose "Keep, built in this step (Recommended)", with its preview as written | Settings' *Theme* lists the user's themes beside the system's choice, light and dark; *Duplicate this theme* copies a shipped theme and chooses the copy; each colour of a user's theme is a hex box with its swatch, saved at once; a chosen user theme recolours the workbench, and a theme made in today's workbench works again. A user's theme is not checked for contrast (§8.2.33 AI1; QR-16). About one more build session | None; the Phase 8 plan's WP8.13 entry, in this commit. Open: WP8.13's item 3 |
| RUL-8.13-2 | *Added 16 December 2026, at WP8.13's plan.* **The rebuilt workbench's Settings keep the store's size and its two clean-ups.** Asked "Should the new workbench keep the store's size and its two clean-up buttons, which only today's Settings offers? Today Settings shows how much disk the project's stored results take, with 'Remove the unused results…' and 'Remove every result…', as you asked on 10 November; the new workbench has only the size cap, which removes unused results after each run. They go with today's workbench in this step unless the new one gets them.", and offered keeping them in Settings (*the recommendation*: it is the only way to remove unused results without writing Python, and it leaves in this step) and dropping them, the author chose "Keep, in Settings (Recommended)", with its preview as written | Settings' *Runs* ends with *The store*: its size and what the project's runs keep, *Remove the unused results…* and *Remove every result…*, each asking first whatever the confirmations setting, as undo cannot bring a result back (RUL-8.22-2), and making no step of the history (§8.2.38 AN5). About half a build session | None; §5.3.2's NOTE stands; the Phase 8 plan's WP8.13 entry, in this commit. Open: WP8.13's item 4 |
