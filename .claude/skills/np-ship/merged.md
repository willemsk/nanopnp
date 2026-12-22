# After the merge

`wp.md` §0 directs a merged package's PR here, and `phase.md` directs a closed phase's PR here. For a
stack, the package's PR is the top part (`.claude/workflow/stack.md`).

`.github/workflows/tag.yml` tags the merged commit and triggers its release; this session neither pushes commits nor dispatches workflows.

1. Run `git fetch origin main --tags`. Identify the merged commit from the PR's `merge_commit_sha`, or from its last commit on `main` under a rebase merge.
2. Report the lowest tag listed by `git tag --contains <merged commit>`, together with its `tag.yml` run and the `release.yml` run it triggered. If a run was cancelled, explain that the commit will be tagged on the next push to `main`.
3. If the package added `changelog.d/wp<n>.md` and either no tag holds the commit or a run failed, report the failure with the run's link and provide the author's repair command (computing `<tag>` from `.github/scripts/next_tag.sh <merged commit>`):

   ```bash
   gh workflow run tag.yml --ref main -f tag=<tag> -f sha=<merged commit>
   ```

   Then stop.
