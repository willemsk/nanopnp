# Landing by hand

The core's *Gate and push* sends a session here where `just land` cannot run, and for step 7, where a
branch is behind `main`, where `main` took its commits in another form, or where a land stops on a
conflict (`core.md`; §8.2.56 BF11). `just land` runs steps 1 to 6, with `--onto-main` step 7's update
first (`.claude/scripts/land.sh`).

1. `uv run .claude/scripts/decisions.py --check` passes: each ruling has its one `holds-now.yaml`
   entry and each review item's file parses. The decisions pages, the review register and the
   indexes of the plans and reviews are built with the site and never committed; `uv run just
   records` writes them for a local read (§8.2.67 BQ6).
2. `git status` is clean.
3. If the change touches a documentation source, run `uv run just docs` first; it writes the
   navigation to the ignored `mkdocs.generated.yml` and leaves the tree clean. The sources are
   `SPECIFICATION.md`, `specification/`, `knowledge/`, `CHANGELOG.md`, `examples/*/README.md`,
   `data/corrections/`, `docs/` outside `plans/` and `code_reviews/`, `mkdocs.yml`, and docstrings
   in `src/`.
4. Rebase on an existing `origin/<head>`, unless step 7 rewrote the branch on `main`.
5. Run the push gate and push only a tree it passed (§8.4.2; §7.6); a pass of the commit hook never
   stands in for it.
   1. Start it with Bash `run_in_background`:
      `.claude/hooks/gate.sh run > <log> 2>&1; echo "exit $?" >> <log>`, or `uv run just gate <log>`.
   2. Wait for it as for the land above.
   3. Push when the log ends in `exit 0`, and end the turn only then: a turn that ends on an
      unpushed commit trips the environment's stop hook.
6. Run `git push -u origin <branch>`. On a network failure, retry after 2, 4, 8 and 16 s.
7. `main` keeps a linear history and takes a pull request only when it is up to date with it
   (§8.4.4). Bring a branch up to it with `uv run just land <log> --onto-main`, the log first, never
   a merge. It rebases on `origin/main`, keeps both sides of a Markdown or YAML record where both
   only added lines, takes `main`'s `uv.lock` and locks again, renumbers each requirement identifier
   `main` took (`duplicates.py --renumber`), and pushes with a lease. On any other conflict it stops
   and names the paths: resolve them by hand, then land with `--lease <the sha last pushed>`; a
   conflict resolved by hand in code is reviewed on its own diff at medium effort. A branch whose
   commits `main` took in another form, as a plan's PR merged before its build, is rebuilt on
   `origin/main` from its own new commits (`git cherry-pick`) and landed with
   `uv run just land <log> --lease <the sha last pushed>`, on the package's own branch only. A tick
   names no commit (§8.4.4), so a rewrite moves none. A commit an Outcome or a review report names
   is the pull request's own, kept by `refs/pull/<n>/head`; a merge's rewrite of it is not
   corrected (RUL-P6.19-4).
