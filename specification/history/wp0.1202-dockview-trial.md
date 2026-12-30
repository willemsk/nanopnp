---
type: Ruling Record
title: "8.2 0.1202: The trial of Dockview in Lumino's place, agreed 30 December 2026"
description: "Records the author's four rulings for WP0.1202: Dockview alone is tried, under today's whole workbench, in a build that is thrown away; a switch to it, if the author rules for one, is a package of its own; and the report recommends Dockview only if it passes every mark with its free package, unmodified, and leaves the project less of its own code and fewer workarounds than Lumino does. On the trial's numbers the author then ruled that Lumino stays."
---

#### 8.2 0.1202: The trial of Dockview in Lumino's place, agreed 30 December 2026

The author's request to the planning command was "the trial of Dockview in Lumino's place", the standalone package (RUL-p1000-1)
that RUL-p1150-22 names. The session that carries it was created from another session of the author's, which quotes their
words: "Can we start the two remaining independent WPs on the screens and the dockview trial? Use `Sonnet xhigh` subsessions
for both, planning goes to `Opus xhigh`." At its start they chose lanes where they pay (RUL-p722-1) and one pull request
(RUL-p986-1).

The plan's draft read the workbench at `4624e04` and Dockview's published files, and handed back three questions with their
options, costs and risks, which the main session put to the author in one dialog. The author took the three recommendations
and added no words.

RUL-p1150-22 asks for "the marks Phase 8 used for FlexLayout". Phase 8 registered marks whose miss would have had FlexLayout
built (RUL-P8.2-12). No mark missed through the dock, so FlexLayout was never built and has no numbers. The first question
said so, and offered to build it as well.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-0.1202-1 | *Added 30 December 2026, at WP0.1202's plan.* **The scope: "Dockview, in today's workbench (Recommended)"**, over Dockview and FlexLayout, and over Dockview on Phase 8's small screen | Today's whole workbench is built on each dock and both are measured the same way, on the marks registered for the dock and on what each costs to maintain. The Dockview build is thrown away after the author's verdict, and nothing that a user runs changes. FlexLayout stays unmeasured | RSK-20, in this commit. Open: WP0.1202 |
| RUL-0.1202-2 | *Added 30 December 2026, at WP0.1202's plan.* **The switch: "A package of its own (Recommended)"**, over this package going on to make it | WP0.1202 ends with the report and the author's ruling on the dock. A switch would be planned and built afresh, with its own tests, using the trial's build as a reference | RSK-20, in this commit |
| RUL-0.1202-3 | *Added 30 December 2026, at WP0.1202's plan, before any number of Dockview's was known.* **The rule: "Every mark, and less upkeep (Recommended)"**, over every mark alone, and over a report that recommends neither | The report recommends Dockview only if it passes every mark with its free package, unmodified, and leaves the project less of its own code and fewer workarounds than Lumino does. The author rules on the dock whatever the report says | RSK-20, in this commit. Open: WP0.1202 |
| RUL-0.1202-4 | *Added 30 December 2026, at WP0.1202's item 10.* **The dock: "Lumino stays"**, over Dockview by a package of its own. The author's whole answer: "Lumino stays, but I do want to see the key difference between them still in an artifact with 4" | The workbench keeps Lumino, as the rule of RUL-0.1202-3 recommends: Dockview fails three of the 55 criteria that Lumino passes, and needs 12 workarounds against 10, with 14,935 lines of the project's own code against 15,091. The question gave these numbers before the report was written, and said that other ways of counting the workarounds mostly give a tie. Just before it the author had passed over the last round of fixes to Dockview's copy: "Skip, let's decide." No switch is planned. The main session made the artifact, of four key differences by the author's next word, before both copies were removed | RSK-20 and ADR-004's table of alternatives, with WP0.1202's close |
