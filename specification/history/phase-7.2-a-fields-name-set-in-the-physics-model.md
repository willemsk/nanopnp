---
type: Ruling Record
title: "8.2 P7.2: Phase 7 amended, a field's name set in the physics model, agreed 2 December 2026"
description: "Records the author's ruling at the first amendment of the Phase 7 plan: a package of its own, WP7.18, built after WP7.05, lets a physics model name its solved fields, in the model's file and in the workbench's Physics suite."
---

#### 8.2 P7.2: Phase 7 amended, a field's name set in the physics model, agreed 2 December 2026

A ruling by the author on 2 December 2026, taken at `/np-plan wp 7.05` under `/np-carry`, on branch
`claude/tender-gates-gm9b5j`, and written as the first amendment of the Phase 7 plan, its second plan or
amendment, by the helper that finished WP7.05's plan, on Fable 5.2 at high effort (`np-plan/amend.md`: a package
added in mid-phase). No question was put beyond the third round of WP7.05's plan: the author's answer there,
RUL-7.05-4, names the package, its place and its cost, and this record transcribes it for the phase. The
amendment read what it reaches: §5.3.1's NOTE on `models:`, with the keys a physics model owns and its `exposes:`
list, which keys nothing; the Physics suite's four tools (WP5.18); the schemas of the run record and of the
solved-fields file, each of which a change of keys renames (VER-89; §5.3.3's NOTE on the solved-fields file); and
the Phase 7 packages that move the case file's format, WP7.08 and WP7.10.

Not asked again, as already ruled: that the case schema may change until v1.0, each break listed with its migration
(§8.2.6 F4); that no run record is converted (§8.2.50 AZ5); and that the results file and its screens are Phase 8's
(RUL-P7.1-1). Left to WP7.18's plan, as the author's: the rule for two runs whose names differ. Placed by the
amendment without a question: the package's number, the phase's last, since the records and the open items name
WP7.06 to WP7.17 by number.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-P7.2-1 | *Ruled 2 December 2026 (RUL-7.05-4, at WP7.05's plan); recorded at the Phase 7 plan's first amendment.* **Phase 7 gains a package, WP7.18: a field's name is set in the physics model.** WP7.05 names a run's solved fields by short symbols the library derives, and RUL-7.05-1 left open whether a project may change them. Offered names that stay fixed, a user's own name being one more definition (*the recommendation*), a table of names in each project's results, built in Phase 8, and a table in the physics model, "as COMSOL does", built by "a package of its own after this one", the author chose "In the physics model" (*against the recommendation*) | Phase 7 is seventeen packages and a close. WP7.18 is built after WP7.05 and before WP7.06: a table of names in the physics model's file, a new version of the case file's format, a *Variable names* table in the workbench's Physics suite, and every run, map and formula of the model carrying the name. A name changes no stage key, so a renamed model reuses every stored result of its twin. Its plan puts to the author the rule for two runs whose names differ, which share no formula and no comparison without one. The option's cost joins the estimate: 1 session, 1.5 to 2 agent hours and about 4 touches, to about 21 sessions, 37 to 72 agent hours and 104 touches. The workbench no longer looks the same throughout Phase 7: its Physics suite gains the one table. Once released the table is a file format users write, and is not withdrawn without a migration | The Phase 7 plan (its status, its In brief, WP7.18's entry, open decision 15, the author's row, the verification row), the old text in `phase-7-record.md`; §8.1's Phase 7 row; §8.3; §2.7's v0.8 row; RUL-P7.1-3's pointer, in this commit. Open: WP7.18 |
