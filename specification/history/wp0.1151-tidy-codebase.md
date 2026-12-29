---
type: Ruling Record
title: "8.2 0.1151: Tidy the code base before the next phases, agreed 28 December 2026"
description: "Records the author's fifteen rulings for WP0.1151: every Python file of the library over 1,000 lines is split, the physics and formats among them; new checks stop a change; the development tools leave the installed library, the explainers' apart; one large package outside the phases arrives as linked pull requests; files of earlier releases no longer open; best practice sets how far the split goes; and, on 29 December 2026, two parts are added, one that splits seven TypeScript files and one that fixes five open items and two faults of the map."
---

#### 8.2 0.1151: Tidy the code base before the next phases, agreed 28 December 2026

The author asked on 28 December 2026 for a standalone package (RUL-p1000-1), in these words: "Before planning the next
phases in detail, I would like "clean up" the codebase to improve modularity, remove redundancies, remove/update obsolete
code, etc. A good starting point are state-of-the-art best practices, deterministic code quality tools, and compiler
warnings. Make a first proposal on scope and approach, then discuss with me." It is carried by `/np-carry`.

The main session made that proposal and put four questions with it. The author answered "Tidy base" to what prompted the
request, and the three answers that decide something are RUL-0.1151-4 to RUL-0.1151-6. Before planning, the author chose
Opus 5.6 at `xhigh` for it, "For speed", against the recommended Fable (RUL-p927-2), lanes where they pay (RUL-p722-1) and a
stack of linked pull requests (RUL-p986-1).

The plan's draft measured the code at `2bc7764` and handed back three questions with their options, consequences and
costs, which the main session put to the author in one dialog. RUL-0.1151-1 to RUL-0.1151-3 are the answers. The second and
third questions assumed the drafted scope, which the first answer widened. Neither answer depends on it, and the plan was
grounded again on the wider scope.

One statement put to the author was wrong. The option chosen in RUL-0.1151-1 said "no file over 1,000 lines anywhere, so the
check needs no exceptions", and the question counted 31 files. Those are the Python files of the library: seven TypeScript
files of the workbench's front end are over the limit as well, and no option named them. The plan reads the ruling as the 31
files that the question counted, keeps the seven on the check's list under RUL-0.1151-2, and tells the author so in its *In
brief*, with the cost of splitting them too.

On 29 December 2026 the author, now following the work, had read that the seven TypeScript files stayed whole, and answered
on them and on the seven review items that the package had opened. The main session put each question and handed the answers
on in the words that RUL-0.1151-7 to RUL-0.1151-14 quote; what a row says beside the quoted words is this record's. The first
adds a ninth part to the stack, and the items that the author wanted in it make a tenth. Later that day the main session put
to the author the two findings that the review of part 9 had left open, and RUL-0.1151-15 is the answer.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-0.1151-1 | *Added 28 December 2026, at WP0.1151's plan.* **The package's scope is agreed, and every large Python file of the library is split.** Asked "How much should this package cover, and how far should the splitting of large files go?", and recommended "Split the workbench", the author chose "Split the library too" (*against the recommendation*) | The scope is new checks and the dead code they find, the end of the old formats, the development tools out of the installed library, a clean split between the screens and the server, and the 31 files over 1,000 lines split, "including the charge, geometry, meshing and case-format code". Results and screens stay the same. Phase 12's build waits for the parts that move the library's files | VER-134 (a), and §8.1's NOTE on the order with §8.3's estimate, in this commit. Open: WP0.1151 |
| RUL-0.1151-2 | *Added 28 December 2026, at WP0.1151's plan.* **The new checks stop a change.** Asked "Which automatic checks should the project gain, and should they stop a change?", the author chose "Stop on new problems (Recommended)" | A change fails if it adds a warning, unused front-end code, a file over 1,000 lines, or one of 14 further kinds of style fault. Knip joins as a development tool. A file already over the limit is listed with its size and may only shrink | VER-134 (a), in this commit; §7.6, with WP0.1151's items 1 to 3. Open: WP0.1151 |
| RUL-0.1151-3 | *Added 28 December 2026, at WP0.1151's plan.* **The development tools leave the installed library, and the explainers' stay until Phase 16.** Asked "Which development tools should leave the installed library?", the author chose "All but the explainers (Recommended)" | 18 files, 10,320 lines, move to a folder of this repository that is never installed. `nanopnp validate` stays. The three files that compute the documentation's explainers stay for Phase 16, which builds on them | VER-134 (c), in this commit; §5.1, with WP0.1151's item 12. Open: WP0.1151 |
| RUL-0.1151-4 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **One large package outside the phases, as linked pull requests.** On how the work should be packaged, the author, in their own words: "Agreed, but I would prefer one large off-phase WP with linked PRs" | A stack of eight linked pull requests under one plan | None: the plan's D9. Open: WP0.1151 |
| RUL-0.1151-5 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **Files of earlier releases no longer open.** Asked whether files of earlier releases must still open, the author answered "No" | A case, a model or a project written by v0.9.0 or earlier is refused, naming what it declares, what is expected and what to do. The code that converted or moved such files goes, `nanopnp project adopt-runs` with it. It replaces the part of RUL-7.18-1 by which a `v0.6` document reads as its upgrade, RUL-p957-5's adoption of the runs that an earlier parallel sweep left, RUL-8.11-1's reading of comparison files into the results, and the part of RUL-8.12-13 on a comparison file named `shown`. The conversions that v1.0 promises start from v1.0's own formats and stand (IF-01; RUL-p1150-17) | §5.3.1, §5.3.5, VER-47, VER-93 (e), VER-109, VER-112 (a) and (b), VER-115 (d) and VER-133 (d), with WP0.1151's items 8 and 9. Open: WP0.1151 |
| RUL-0.1151-6 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **Best practice sets how far the split goes.** On that question, the author, in their own words: "Let's follow best practices here" | 1,000 lines a file, which is pylint's default limit. RUL-0.1151-1 then settled which files are split | VER-134 (a), in this commit. Open: WP0.1151 |
| RUL-0.1151-7 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **The seven long TypeScript files are split in a ninth part.** Asked "Do you want me to add a ninth part to the stack that splits these seven TypeScript files, with no change in what the screens do?", the author, in their own words: "yes, add a ninth part splitting the seven TypeScript files" | Part 9 of the stack, above part 8. The size test's list then names three files of `src/nanopnp_dev/` alone. It replaces the session's choice, in the NOTE below, that the seven stay whole | The plan's D3, D9 to D11, in this commit; VER-134 (a), with the plan's item 51. Open: WP0.1151 |
| RUL-0.1151-8 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **A rename and an embedded input still write into a refused file.** On renaming a model and embedding an input, which write into a file of an earlier release (REV-0.1151-4), the author chose "Leave it (Recommended)" | Nothing is built. Each still changes only the name or the path, and the file stays refused | None: REV-0.1151-4, declined |
| RUL-0.1151-9 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **`nanopnp model updates` is to name a refused library.** On the command not naming one (REV-0.1151-5), the author chose "Add to this stack" | Part 10, the plan's item 55 | §5.3.5, with item 55. Open: WP0.1151 |
| RUL-0.1151-10 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **Study and Analysis write a run's time in ISO format, local with its offset.** On the two screens writing it in two zones (REV-0.1151-2), the author answered "Use ISO format", and asked which zone and when, chose "Local + offset (Recommended)" | `2026-12-28T15:04:10+01:00` on both screens. The package for the screen items (RUL-p1150-18) changes them later, and WP0.1151 builds nothing for it | None yet. Open: the package for the screen items |
| RUL-0.1151-11 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **The three phases of `kit.cjs` that nothing runs go.** On them (REV-0.1151-3), the author chose "Add to this stack" | Part 10, the plan's item 54 | None: the plan's D12 |
| RUL-0.1151-12 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **The test of a worker's early end is made steady.** On it (REV-0.1151-6), the author chose "Add to this stack (Recommended)" | Part 10, the plan's item 56 | None: the plan's D12. Open: WP0.1151 |
| RUL-0.1151-13 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **CCP4 and MRC maps are read with gemmi, and NumPy gets no upper bound.** On the call that mrcfile makes and NumPy deprecates (REV-0.1151-1), the author, in their own words: "Are there alternative functions we can use? I prefer not to cap if we don't have to.", and then chose "Read with gemmi (Recommended)" | Part 10, the plan's item 53, checked against the present reader on every origin and axis layout. Maps are still written as they are | IF-05's NOTE, §2.6, VER-29 and VER-49, with item 53 |
| RUL-0.1151-14 | *Ruled 29 December 2026 (the main session); recorded at the plan's amendment.* **A computed value keeps its trailing zeros, and the glossary's *Switch* is *Changed setting*.** On the two points (REV-0.1151-7), the author chose "Add to this stack" | Part 10, the plan's item 57: 48.00 pA beside 47.99 pA, for a computed or a recorded value. A value that the user typed stays as typed | None: the plan's D12. Open: WP0.1151 |
| RUL-0.1151-15 | *Added 29 December 2026, while part 10 was built.* **The two faults of the map that the review of part 9 left open are fixed in this stack.** Asked what should happen to them, the author, in their own words: "fix both" | Part 10, the plan's item 59. The map's probe, which the tests and the render kit read, gives the box that a Shift-drag draws, where it gave the plot's rectangle. A read of the marks that is refused after a newer one was answered no longer puts its refusal on the map | None: the plan's D12 |

NOTE: *Decided by the main session on 28 December 2026, not ruled by the author, at the review of the plan.* The author had
left, with the words "Run autonomously from now on. You may merge the plan PR and begin the implementation. I will check
back in the morning." Under that instruction the session took, at each open choice, the most cautious option that fits the
rulings above, destroys no file and changes no result:

- **The seven TypeScript files over the limit are not split in this package.** They stay on the check's list at their size,
  and the author may add a part for them. *Superseded by RUL-0.1151-7.* Three of the development tools of RUL-0.1151-3 (`modularity.py`, `apbs.py` and
  `errors.py`) stay on the list too, so that leaving the library does not free them to grow. The 14 test files over the limit
  are outside the check, as the question of RUL-0.1151-2 was about the library and the front end.
- **The user's own library of models is refused as any project of an earlier release is, and not converted.** RUL-0.1151-5 has
  such files refused with what to do, and a conversion on reading would keep the code that it removes. The refusal names the
  lines to edit, rather than a release that opens the file: builds after 0.9.0 also wrote `nanopnp/project/v0.9`, over cases
  that 0.9.0 refuses. No byte of a refused file changes, and the shipped models can still be taken.

Each is open to the author's change. They hold in the plan's D3 and D5, and in VER-134 (a).

NOTE: *Decided by the session on 29 December 2026, not ruled by the author, as it amended the plan.* Part 9 comes before
part 10, so that the split is held to the answers recorded before a screen changes. A split TypeScript file keeps its path,
and its importers name the part that holds each name (the plan's D11). A map file that gemmi cannot read as the present
reader does is read another way, where its values are plain, and otherwise refused in words (item 53). The main session set
two lanes for part 9, although the measured lanes of parts 7 and 8 were too short to save the 30 minutes of RUL-p722-2.
