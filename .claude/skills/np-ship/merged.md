# After the merge

`wp.md` §0 sends a merged package's PR here, and `phase.md` a closed phase's.

`.github/workflows/tag.yml` tags the merged commit and starts its release; this session pushes and
dispatches nothing.

1. `git fetch origin main --tags`. The merged commit is the PR's `merge_commit_sha`, or under a
   rebase merge its last commit on `main`.
2. Report the lowest tag `git tag --contains <merged commit>` lists, with its `tag.yml` run and the
   `release.yml` run it started. A cancelled run is tagged at the next push, on that push's commit:
   say so.
3. Where the package added `changelog.d/wp<n>.md` and no tag holds the commit, or a run failed,
   report it with the run's link and the author's repair, `<tag>` from
   `.github/scripts/next_tag.sh <merged commit>`:

   ```bash
   gh workflow run tag.yml --ref main -f tag=<tag> -f sha=<merged commit>
   ```

   Then stop.
