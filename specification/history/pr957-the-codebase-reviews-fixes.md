---
type: Ruling Record
title: "8.2 p957: The codebase review's fixes, agreed 21 December 2026"
description: "Records the author's rulings at the chore of pull request 957, which fixes the findings of a review of half the codebase: a sweep point whose neighbour's solution is no usable start is solved again from scratch; the points a killed worker interrupts run again one at a time; two programs that change one project both keep their changes; the workbench's access token stays in the browser's address, with a warning; nanopnp offers to move runs left in the wrong folder; files that gave a wrong or empty answer without a message are refused; and a run is to keep a copy of its correction files, a run whose file changed being refused until then."
---

#### 8.2 p957: The codebase review's fixes, agreed 21 December 2026

A review of about half of `src/nanopnp` found 33 defects ([pr957](../../records/code_reviews/pr957.md)). Asked whether to
apply the patches, the author said: "Commit the report, including security issues. Then run any findings with
significant implications past me first. We aim to fix all issues." The session put six choices in two `AskUserQuestion`
calls of three questions each, its recommendation first in each. The author took five recommendations and chose against one.
A third call settled the delivery: one draft pull request with a commit for each subject. The author chose a serial
build there, then said during the build: "Use subagents for the implementation." Two lanes built it. On 22 December
a fourth call put one refusal that the review of the fixes had added ([pr957-2](../../records/code_reviews/pr957-2.md),
finding 1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p957-1 | **A sweep point whose neighbour's solution is no usable start is solved again from scratch** (*the recommendation*), over leaving it failed with a better message and over a setting in the case file | The point's record says that the start failed, and why. A point with no solution fails twice, so later | NUM-18's NOTE on a warm-started member; §5.3.4; in this pull request |
| RUL-p957-2 | **The points a killed worker interrupts run again one at a time, and the sweep goes on** (*the recommendation*), over marking them failed at once and over stopping the sweep | A point killed again is recorded as failed, its message naming memory as the likely cause and fewer `--workers` as the remedy | §5.3.4; in this pull request |
| RUL-p957-3 | **Two programs that change one project both keep their changes** (*the recommendation*), over refusing the later save and over a warning in the guide. Each reads the project again just before it changes it, under a short lock between processes. Where both change one setting, the later one wins | ADR-004's statement that no lock is held between processes no longer holds for the project and results files. A project file that does not read is shown as a problem, and no save replaces it | ADR-004; §5.3.5; in this pull request |
| RUL-p957-4 | **The workbench's access token stays in the address handed to the browser, and the documentation warns of it** (*against the recommendation* of a code that works once) | On a computer other people use, another user can read the address from the process list. The guide and `SECURITY.md` say to start with `--no-browser` there | ADR-004; the guide and `SECURITY.md`; in this pull request |
| RUL-p957-5 | **`nanopnp` offers to move runs that an earlier parallel sweep left in `store/runs`** (*the recommendation*), over moving them on opening a project and over leaving them | Opening such a project says how many there are and names the command. Nothing moves until the user runs it | §5.3.5; in this pull request |
| RUL-p957-6 | **Files that gave a wrong or empty answer without a message are refused** (*the recommendation*), over letting flow outputs pass and over warnings alone: joined PQR files, a charge edit on a residue held several times, `eof_rate` or `analyte_force` with the flow off, a PDB ensemble whose models differ, and a project whose item names leave its folder | An old case file of these kinds stops before the run until it is edited | §5.2's NOTE on stage 1; §5.3.1; §5.3.5; in this pull request |
| RUL-p957-7 | **A run is to keep a copy of each correction file its case names by path, so that an old run is always calculated with its own coefficients** (*against the recommendation* of the refusal alone), over a warning beside a wrong number. The refusal the review added stays until then | This pull request refuses the fields and section currents of a finished run whose correction file changed since. The copy is REV-p957-1 | §5.3.2, the refusal, in this pull request; the copy with REV-p957-1 |
