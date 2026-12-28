---
type: Ruling Record
title: "8.2 p1132: The source archives, agreed 28 December 2026"
description: "Records the author's rulings at the chore of pull request 1132: both source archives are trimmed to what their readers need and held under 15 MB, the git history is not rewritten, and GitHub's download keeps the code, the documentation, the specification, the knowledge base and the examples; a build of that download takes the release's version, and the session merges the pull request."
---

#### 8.2 p1132: The source archives, agreed 28 December 2026

The author's statement on 28 December 2026, given to `/np-chore`: "we need to significantly reduce the size of the source
archive file, as it is currently above the 100MB limit. Ideally we target max 15 MB. Can you investigate and propose
solution options?" The chore measured the two archives a release offers. The source distribution of `v0.9.0` is 103 MB,
where that of `v0.8.0` is 22 MB, and GitHub's download of `main` is 104 MB. The design screenshots,
`docs/design/**/*.png`, are 77 MB of each. Leaving out the screenshots alone leaves 27 MB, and compressing them without
leaving anything out stays above 30 MB, so only the choice of what an archive holds meets the target.

The questions were put with `AskUserQuestion`, each option with its cost and its risk. Asked how far the fix should go,
over filtering the archives (*the recommendation*), also moving the screenshots out, and also rewriting the history, the
author replied: "I am inclined towards 2, as I think it is the more sustainable option. 3 would be nice, but breaks all
the pull request history... Perhaps we should in general find a better way to separate the agentic development files from
the actual source code and docs." Every option filters the archives, which this chore does. It does not move the
screenshots out, the second option, towards which the author was inclined. Leaving that for later is the session's
choice and not a ruling: the author's last sentence asks a wider question, where all the development records go, and
`docs/project/review/REV-p1132-1.md` holds both. Asked what GitHub's download should contain, the author picked the
recommendation, as RUL-p1132-2 says.

With the pull request ready, the session reported that a package built from GitHub's download takes version `0.0.0`, a
fault older than this chore, which its review had recorded as `REV-p1132-3`. The author wrote: "Fix the 0.0.0 version
bug. You merge when ready."

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1132-1 | **Both source archives are trimmed and stay under 15 MB, and the history is not rewritten.** The author's target, and their refusal of the third option | The source distribution holds what builds the wheel and the sources of what it redistributes, about 8.5 MB. CI fails a ready pull request whose archive passes 15,000,000 bytes. A clone is as large as before | §7.6, in this pull request |
| RUL-p1132-2 | **"Code, docs, specification"** (*the recommendation*), over what builds the package alone and over the code with its tests | GitHub's download keeps the documentation, the specification, the knowledge base and the examples, and leaves out the tests, the plans, the code reviews, the workflow under `.claude/` and the folders of `docs/design/`, about 11 MB. Its tests cannot be run from it, nor can examples 06 and 07, which read a structure file of the tests | §7.6, in this pull request |
| RUL-p1132-3 | **"Fix the 0.0.0 version bug."** | `git archive` writes the commit's `git describe` into `.git_archival.txt`, so a build of GitHub's download takes the release's version, which its run manifests record (FR-25). CI fails a ready pull request whose download builds under another version than the checkout. `REV-p1132-3` is fixed | §2.7, in this pull request |
| RUL-p1132-4 | **"You merge when ready."** | The session merges pull request 1132 once CI passes on its head. The word is for this pull request; §8.2.67 BQ7 stands otherwise | None |
