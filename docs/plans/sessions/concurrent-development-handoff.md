# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretches A to D, items 1 to 13, are built, ticked and committed; stretches E and F and
item 20 remain.

## Done

- `a04424f` chore: the repository tags a merge, counted in merge order (item 12)
- `db1c39f` chore: versions count releases in merge order, and no session tags (item 13)

## Measured

- `.github/scripts/next_tag.sh <commit>` in a scratch clone of this branch: `v0.7.0-alpha.17` for a commit adding
  `changelog.d/wp6.17.md`; `v0.7.0` for one setting `CITATION.cff` to 0.7.0 with a `## [0.7.0]` section; nothing
  for `changelog.d/a-fix.md` or for today's branch head; exit 1 for `v0.7.0-alpha.16^` (before the last tag), for
  the tagged commit itself, for 0.7.0 without its section and for 0.8.0 while the series is 0.7.0. After a tagged
  alpha.17, an untagged `wp6.18.md` then a chore gives `v0.7.0-alpha.18` on the chore; after `v0.7.0`,
  `v0.8.0-alpha.1`.
- `release.yml`'s notes step, run by hand: an alpha with two notes gives the package's first, links made absolute
  at the tag; `v0.7.0-alpha.16` has none and is built, not released.
- `links.py`: 1,744 relative links, none broken; `decisions.py --check` passes.

## Decided

- **Counted from the last tag, not from the push.** `next_tag.sh` takes one commit and reads the changes since the
  highest version tag among its ancestors, which must be the repository's highest. A merge whose run GitHub
  cancelled (one pending run per concurrency group) is tagged at the next push, on that push's commit. So
  `tag.yml` runs on every push to `main`, with no `paths` filter, in one concurrency group `tag`.
- A release must be the open series' (`X.Y.Z` after `vX.Y.Z-alpha.N`), or above the last release; a release beats
  a package's note in the same changes.
- **An alpha is a pre-release.** `release.yml` publishes each alpha as a GitHub pre-release whose notes are the
  `changelog.d/` notes added since `git describe` of the tag's parent; a tag with none is built only, as every tag
  up to `v0.7.0-alpha.16`. §2.7 says so.
- The dispatch of `tag.yml` keeps `tag` and `sha`; it checks the `CHANGELOG.md` section for a release only.
  `np-ship/wp.md` §7 only reports the tag (the lowest that `git tag --contains` lists) and prints the dispatch for
  the author where none holds the merge; `.claude/settings.json` still allows `gh workflow run tag.yml`, untouched.
- `holds-now.yaml`: BQ4 and BQ11 now hold in §8.4.1 (no longer `open`); AL14's heading check is marked superseded
  by BQ9 and BQ11 in its first cell, its holds line and BQ11's row of record 67.
- Beyond item 13's list, for BQ4: `np-plan/phase.md`'s *Work packages* row, `np-plan/rulings.md`'s *Who merges*
  bullet and `README.md`'s release table's note.
- Left for later items, as the last note said: §8.4.4's lanes bullet and `np-ship/wp.md` §4's and §6's lane lines
  (items 14, 16); `np-chore` step 8's draft (item 17); `CONTRIBUTING.md`'s two doors (item 18); BQ9's holds entry
  (item 16). The *Done when* grep and its quoting files stay item 20's.

## Open

None.

## Next

Stretch E: read `docs/plans/sessions/concurrent-development.md`, *Work items*, item 14 with R3 and D8, then
`specification/08-implementation-plan/04-development-process.md` §8.4.4 and `.claude/workflow/core.md`'s
*Two lanes*.
