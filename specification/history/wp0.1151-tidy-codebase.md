---
type: Ruling Record
title: "8.2 0.1151: Tidy the code base before the next phases, agreed 28 December 2026"
description: "Records the author's six rulings for WP0.1151: every Python file of the library over 1,000 lines is split, the physics and formats among them; new checks stop a change; the development tools leave the installed library, the explainers' apart; one large package outside the phases arrives as linked pull requests; files of earlier releases no longer open; and best practice sets how far the split goes."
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

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-0.1151-1 | *Added 28 December 2026, at WP0.1151's plan.* **The package's scope is agreed, and every large Python file of the library is split.** Asked "How much should this package cover, and how far should the splitting of large files go?", and recommended "Split the workbench", the author chose "Split the library too" (*against the recommendation*) | The scope is new checks and the dead code they find, the end of the old formats, the development tools out of the installed library, a clean split between the screens and the server, and the 31 files over 1,000 lines split, "including the charge, geometry, meshing and case-format code". Results and screens stay the same. Phase 12's build waits for the parts that move the library's files | VER-134 (a), and §8.1's NOTE on the order with §8.3's estimate, in this commit. Open: WP0.1151 |
| RUL-0.1151-2 | *Added 28 December 2026, at WP0.1151's plan.* **The new checks stop a change.** Asked "Which automatic checks should the project gain, and should they stop a change?", the author chose "Stop on new problems (Recommended)" | A change fails if it adds a warning, unused front-end code, a file over 1,000 lines, or one of 14 further kinds of style fault. Knip joins as a development tool. A file already over the limit is listed with its size and may only shrink | VER-134 (a), in this commit; §7.6, with WP0.1151's items 1 to 3. Open: WP0.1151 |
| RUL-0.1151-3 | *Added 28 December 2026, at WP0.1151's plan.* **The development tools leave the installed library, and the explainers' stay until Phase 16.** Asked "Which development tools should leave the installed library?", the author chose "All but the explainers (Recommended)" | 18 files, 10,320 lines, move to a folder of this repository that is never installed. `nanopnp validate` stays. The three files that compute the documentation's explainers stay for Phase 16, which builds on them | VER-134 (c), in this commit; §5.1, with WP0.1151's item 12. Open: WP0.1151 |
| RUL-0.1151-4 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **One large package outside the phases, as linked pull requests.** On how the work should be packaged, the author, in their own words: "Agreed, but I would prefer one large off-phase WP with linked PRs" | A stack of eight linked pull requests under one plan | None: the plan's D9. Open: WP0.1151 |
| RUL-0.1151-5 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **Files of earlier releases no longer open.** Asked whether files of earlier releases must still open, the author answered "No" | A case, a model or a project written by v0.9.0 or earlier is refused, naming what it declares, what is expected and what to do. The code that converted or moved such files goes, `nanopnp project adopt-runs` with it. It replaces the part of RUL-7.18-1 by which a `v0.6` document reads as its upgrade, RUL-p957-5's adoption of the runs that an earlier parallel sweep left, RUL-8.11-1's reading of comparison files into the results, and the part of RUL-8.12-13 on a comparison file named `shown`. The conversions that v1.0 promises start from v1.0's own formats and stand (IF-01; RUL-p1150-17) | §5.3.1, §5.3.5, VER-47, VER-93 (e), VER-109, VER-112 (a) and (b), VER-115 (d) and VER-133 (d), with WP0.1151's items 8 and 9. Open: WP0.1151 |
| RUL-0.1151-6 | *Ruled 28 December 2026 (the main session); recorded at WP0.1151's plan.* **Best practice sets how far the split goes.** On that question, the author, in their own words: "Let's follow best practices here" | 1,000 lines a file, which is pylint's default limit. RUL-0.1151-1 then settled which files are split | VER-134 (a), in this commit. Open: WP0.1151 |

NOTE: *Decided by the main session on 28 December 2026, not ruled by the author, at the review of the plan.* The author had
left, with the words "Run autonomously from now on. You may merge the plan PR and begin the implementation. I will check
back in the morning." Under that instruction the session took, at each open choice, the most cautious option that fits the
rulings above, destroys no file and changes no result:

- **The seven TypeScript files over the limit are not split in this package.** They stay on the check's list at their size,
  and the author may add a part for them. Three of the development tools of RUL-0.1151-3 (`modularity.py`, `apbs.py` and
  `errors.py`) stay on the list too, so that leaving the library does not free them to grow. The 14 test files over the limit
  are outside the check, as the question of RUL-0.1151-2 was about the library and the front end.
- **The user's own library of models is refused as any project of an earlier release is, and not converted.** RUL-0.1151-5 has
  such files refused with what to do, and a conversion on reading would keep the code that it removes. The refusal names the
  lines to edit, rather than a release that opens the file: builds after 0.9.0 also wrote `nanopnp/project/v0.9`, over cases
  that 0.9.0 refuses. No byte of a refused file changes, and the shipped models can still be taken.

Each is open to the author's change. They hold in the plan's D3 and D5, and in VER-134 (a).
