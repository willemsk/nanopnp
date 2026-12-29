# Code review wp0.1173: Separate the development records from the source, the plan's review

2026-12-29 · PR #1173, head `dc0ec9d` · scope: the plan
[`docs/plans/standalone/wp0.1173-separate-development-records.md`](../plans/standalone/wp0.1173-separate-development-records.md)
and its ruling record with its sidecar, against `SPECIFICATION.md`, RUL-0.1173-1 and RUL-0.1173-2, the code at that head and
`np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting only
(RUL-p855-1); the fixes by a fresh `np-planner`, Fable 5.2 at high effort · status: completed.

Checks run by the fixer: each finding read against the files it names at that head; the revised `rounds.sh` run five times
against a throwaway remote, in two shallow clones and a second worktree; the searches and the listing that the plan now gives,
at that head; the mirror's dry run; and one `raw` address of a picture read through the session's proxy. No test of the
repository and no gate. Nothing was pushed to `design-rounds`.

## Findings

All fifteen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed, one with a correction to
its proposed check (10). None changes a ruling of the author's, and none changes specified behaviour, because the plan's commit
amends no clause: the build amends each with the behaviour it describes.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Plan, line 153; D3 | `rounds.sh` kept its record of the last sync in `refs/remotes/origin/design-rounds`, which any plain `git fetch` moves, so a `push` could be refused and a `get` could miss a round. Confirmed: this clone fetches `+refs/heads/*:refs/remotes/origin/*`, and `land.sh` itself recommends `git fetch --unshallow` | Fixed: the script keeps the tip in `refs/rounds/base`, which it alone moves, and `push` decides by ancestry and not by a remote-tracking ref. Criterion 4 and its row gain a plain fetch between another session's push and this one's `put`, `get` and `push`, which the trial passes |
| 2 | Important | Line 210; item 2 | A refused push of `design-rounds` failed the land before the session's branch was pushed, and `np-carry` would have sent that failure to a fixer. Confirmed against `land.sh` and *A failed land* | Fixed: the land pushes the session's branch first, and then the pictures. A failure there names itself, says that the work is pushed, and is landed once more; a second failure is `BLOCKED`. Item 1 adds the bullet to `np-carry/SKILL.md`, and item 2 has the builder's hand-back say it, because the main session read its skill before item 1 changed it |
| 3 | Important | Line 186; step 3 | The rewrite of paths would break nine footnotes of `knowledge/` that read `git show 0ff2d619:docs/plans/wp….md`. Confirmed. The same six notes hold nine `resource: git:0ff2d619:docs/plans/…` lines in their front matter, which the proposed search would not have found | Fixed: step 3 leaves a path that directly follows `<sha>:` or `/blob/<sha>/`, D4 says so, and a search for `[0-9a-f]{7,40}:records/` must be empty |
| 4 | Important | Line 160; D3 | Two helpers that stored at once could lose one's pictures, because `commit()` moved the local branch without naming its old value. Confirmed | Fixed: `git update-ref` takes the old value, and `put` and `push` start again from the new tip. Where nothing is unpushed, the branch and `base` move to origin's tip in one transaction. The trial stores six folders at once from two worktrees and finds all six |
| 5 | Nit | Line 103 | Two library boards draw a round's picture as a CSS background, which the move removes. Confirmed, and no other file of `docs/design/` but Markdown, the rounds' JSON and the two gallery scripts names a PNG file | Fixed: *Grounding* and the table of edits name both boards, which take the picture's `raw` address on `design-rounds`. A search lists what else names one |
| 6 | Nit | Line 201 | `generators/library/build.py` builds two paths from `"docs" / "design"`. Confirmed | Fixed: it has its row in the table, and a search finds a path joined from quoted parts |
| 7 | Nit | Line 192; step 4 | The search for what step 3 missed needed a slash after the folder, so it missed `docs/design/generators"` in `pyproject.toml`. Confirmed | Fixed: the search prints every path under a moved folder's old name, less the four files of `docs/design/` that stay. `pyproject.toml` has its row |
| 8 | Nit | Line 110; D3 | `digest.py:Render` lists a folder without its subfolders, and the rounds keep their shots under `shots/`. Confirmed | Fixed: the commands take a folder of the branch, `<topic>/round-<n>/shots`, so a folder that `get` fills holds the pictures at its top level. Item 5 says so for `earlier.render` |
| 9 | Nit | Line 180; step 1 | A `blob` address inside `![…](…)` serves a page and not the picture, and the workbench audit shows nine pictures so. Confirmed; these nine are the only ones | Fixed: a link that starts with `!` takes the `raw` address. The repository is public, and a `raw` address of `main` answered this session with `image/png`. How GitHub's own page draws it stays untried, and the plan says so. A verification row reads one address once the branch is pushed |
| 10 | Nit | Line 213 | Only `decisions.py` was guarded against reading an absent folder as empty. Confirmed for `duplicates.py` and `mirror_items.py`. `duplicates.py` prints no count, so there is none to compare | Fixed otherwise for that script: a verification row compares the last line of the mirror's dry run before and after the move, and lists every path that a script, a workflow or a configuration file names and that does not exist. A missed folder of any script shows there |
| 11 | Nit | Line 212; item 4 | `SECURITY.md` lists `docs/plans/` among the protected paths. Confirmed | Fixed: item 4 names its *Protected paths*, with `records/` |
| 12 | Nit | Line 194 | `usage.py:RECORD_DIRS` would stop counting a plan or a review as a record. Confirmed | Fixed: the table adds `"/records/"` |
| 13 | Nit | Line 214; item 6 | RUL-p1150-19's line would stay `open`, and `docs/plans/current.md` would still offer the package. Confirmed | Fixed: item 6 sets the line to `spent` and removes the entry. That entry is no stream's line, and item 3 already rewrites the paths of that page, so the core's rule on the position pages is kept in what it guards |
| 14 | Nit | Line 156 | A network failure was read as a missing branch. Confirmed | Fixed: only exit status 2 of `git ls-remote --exit-code` says that origin holds no such branch. Otherwise the commands exit 2, except that `put` stores on the local branch with a warning, and `get` serves a folder that the clone holds |
| 15 | Nit | Line 165 | `put` succeeded on a folder without a picture. Confirmed | Fixed: it exits 1 and commits nothing, and prints the count it stored. Criterion 4 has the case, and step 9 of the publish skill goes on only where `put` succeeds |

**What the fixer found besides**, each now in the plan:

- `land.sh:fail` prints a hint to land with `--lease` wherever a lease is set and `HEAD` has left it. After the session's branch is
  pushed that hint is wrong, so the land prints the pictures' failure itself, and the land that follows is a plain one.
- `np-carry` starts the next builder while a builder's land runs. Item 3's builder therefore checks on origin that every picture
  is there before it commits their removal, and hands back `BLOCKED` where one is not.
- That check read `origin/design-rounds`, the ref of finding 1. It now fetches origin's tip and reads what it fetched.
- Two fetches at once in a shallow clone fail on `shallow.lock`. In the trial's first run six `put`s at once took that for an
  origin that could not be read, and two of them gave up after five tries. The script now tries a fetch five times and a commit
  ten times, with a pause between.
- A `get` in a clone that holds an unpushed folder did not see what another session had pushed since. It now reads origin's tip
  where the local branch lacks the folder.

## The word targets

With the fixes the plan holds about 5,400 words against a target of 3,500: 1,100 in the grounding, 1,730 in the details against
1,000, and 2,580 elsewhere against 1,500. Before the review it held 3,290, 550, 760 and 1,980. Of the growth, 650 words are the
whole of `rounds.sh` in place of a sketch of it, since four findings were faults in what the sketch left open and the plan
claims that the script was run as written. The rest are the facts that the findings rest on, the four searches, the rows of the
table and the two new verification rows; each is a check or a fact that a builder would otherwise guess (RUL-p988-3).
