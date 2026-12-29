# Code review wp0.1173-2: the development records apart from the source, the package's review

2026-12-29 · PR #1175, base `494c888f`, head `b5c34485` · scope: `git diff -M 494c888f...b5c34485`, against the plan
[`records/plans/standalone/wp0.1173-separate-development-records.md`](../plans/standalone/wp0.1173-separate-development-records.md),
VER-61, VER-79, §7.6, §8.4.1, §8.4.2, §8.4.4, §8.4.6, RUL-0.1173-1, RUL-0.1173-2, RUL-p1132-1 and RUL-p1132-2 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads · status: completed. The plan's review is
[`wp0.1173.md`](wp0.1173.md).

Checks run: each changed line of the 2,036 files compared by a script with its old line, `records/` read as `docs/`, and what
differed otherwise read by hand; `rounds.sh` with the fixes against a throwaway remote, in two shallow clones and a second
worktree; `digest.py build` twice into one folder; and the two gallery scripts on a copy, with empty lists of cards. Tests run,
all passing with the fixes: `tests/tier1/architecture/test_written_architecture.py` and `test_layering.py`. `just docs` built.
No benchmark, no gate, no `--nightly`, no browser test.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, all confirmed; 10 and 11 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `.claude/scripts/gui/rounds.sh:97`; specification axis (§8.4.1) | After a push laid this clone's pictures on origin's commit and was refused, `refs/rounds/base` stayed at the older tip. The next push took what the other session had added for this clone's own, and could put back an old version of a picture corrected since | Fixed: `base` moves in the transaction that moves the local branch, and also where origin's tip is already an ancestor. The run repeats the case, and the correction stands |
| 2 | Important | `.claude/skills/np-gui/publish.md:37`, `.claude/scripts/gui/digest.py:build`; specification axis (§8.4.4) | From a topic's second round in one session, `put` stored the earlier rounds' shots under the new round's folder, because `digest.py build` cleared stale crops and not stale shots | Fixed: `build` deletes each shot that its cards do not show, and step 5 of the skill says so |
| 3 | Important | `.claude/scripts/gui/rounds.sh:70`; specification axis (§8.4.4) | Beside unpushed pictures, `get` served this clone's copy of a folder that another session had changed on origin, and served an old copy in silence where origin could not be read | Fixed: `get` reads origin's folder unless this clone changed that folder since `base`, and prints a warning where origin could not be read |
| 4 | Important | `.claude/scripts/gui/rounds.sh:56`, `:93`; specification axis (§8.4.1) | A failed `git read-tree` left an empty index, so the next commit would have dropped every other picture from the branch's tip | Fixed: both calls stop the command. With a tree object removed, `put` exits 1 and the branch does not move |
| 5 | Important | `records/design/generators/gallery/{choices,mockups}/build.py`; standards axis | The style sheets copied into a rebuilt gallery imported `docs/design/tokens.css` from outside it, so its pages had no colour, font or size | Fixed: each script writes the import back to `../tokens.css`, the copy that the gallery holds |
| 6 | Minor | `.claude/scripts/gui/rounds.sh:44`; standards axis | A commit that could not be made at all, as without a name for its author, was retried ten times and reported as a branch that had moved | Fixed: only a failed move of the branch is retried. A push that lost that race three times now says so, and not that origin refused it |
| 7 | Minor | `docs/design/workbench.md:405`, and the rows to 565; standards axis | About thirty paths in the text were written from `docs/design/` and named nothing after the move, and the introduction said that the artefacts and two screenshots stand beside the page | Fixed: the paths start at `records/design/`, and the introduction names the branch |
| 8 | Minor | `.github/workflows/guard.yml:4`; standards axis (§7.6) | The header named the plans alone where the check closes all of `records/` | Fixed |
| 9 | Minor | `knowledge/06-numerics-fem/netgen-meshes-a-round-off-move-of-a-region-apart.md:96`; standards axis (the plan's D4) | A footnote cited a file at `aa3b13cd`, before the move, by its path after the move | Fixed: the old path is back. No other living text names a path under `records/` that does not exist |
| 10 | Minor | `CHANGELOG.md:23`; standards axis | The introduction's link showed `docs/plans/` and opened `records/plans` | Fixed. The same mismatch in the dated sections stays, as D4 keeps a record's words |
| 11 | Minor | The plan, *`rounds.sh` (item 1)*; standards axis | Its bullets on `base`, `get` and `push` no longer said what the script does after fixes 1, 3, 4 and 6 | Fixed: an Outcome note beneath them |

Nothing is left to the author, and no finding is in older code.

## Checked and found true

- **The pictures.** All 344 stand on `origin/design-rounds` with the path and blob they had before the move, and the README
  alone is left over.
- **The move.** Outside the lines that the plan's table names, every changed line differs from its old one only by `records/`
  for `docs/` or by the depth of a link. What still names a moved path under `docs/` is a file at an old commit.
- **The protected paths.** `guard.yml`, its message, `CODEOWNERS`, `SECURITY.md`, §7.6 and the pull request's template name
  `records/` alike. The stamp's exception in `gate.sh` holds for one remote branch, and only for a tree of PNG files and the
  `README.md`; the scan for secrets still reads its commits.
- **The test scope (§8.2.13 N1).** The one new test guards VER-79's register against a folder that reads as empty. No test is
  dropped.
- **Layering, backends, physics and numerics.** `src/nanopnp/` changes in one comment, and no form, flux, gate or tolerance
  changes.
