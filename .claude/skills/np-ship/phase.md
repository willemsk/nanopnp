# Close a phase

`/np-ship phase <n>` ships Phase n's close package; the repository tags its merge as the release
(§8.2.16 R5; §8.4.1).

1. **Find the close package** in `docs/plans/phase-<n>/phase-<n>-*.md`: its `### The close package`,
   else the last package of `## Work packages`. From here, `wp.md` works on its WP number.
2. **Run `wp.md`** §0 to §3 on the close package's PR. It is a **draft** until step 4 (§8.4.4;
   RUL-P7.1-5): open it as one, or convert it
   (`gh api -X POST repos/{owner}/{repo}/pulls/{n}/ccr/convert_to_draft`).
3. **Before the review, confirm the close** on this tree. Fix or report each miss:
   - Every other package of the phase is merged.
   - Every row of the phase plan's `## Open decisions` is resolved, or carried with its owner.
   - Every findings log of the phase (`docs/user-testing/findings.md`, a study's log) has the header
     `closed`; the review register stays open. Every review item the phase owns, a file of
     `docs/project/review/`, is `fixed`, or ruled `accepted` with its later package, `deferred`,
     `post-1.0`, `declined` or `wontfix` (§8.4.6). An item never moves.
   - The end-of-phase report's numbers are run again on this tree, never copied from an Outcome.
     One is QR-07's whole solve, about 30 minutes, a helper's `RUN`:
     `uv run python -m nanopnp.validation.speedup whole --out "$G/speed-up.json" > "$G/whole.log" 2>&1`,
     `G` being `<git dir>/speedup`. Its `whole` entry goes to `docs/project/speed-up.json`; its seconds
     and peak go in the report beside QR-07's 2,000 s and 9.6 GiB, recorded, not gated (QR-07's NOTE;
     RUL-7.16-2).
   - The notes are folded: `uv run .github/scripts/fold_notes.py X.Y.0`, committed with the `index.md`
     lines and `mkdocs.yml` navigation it writes as `docs: fold the notes into the X.Y.0 release`.
     `X.Y.0` is the open series' release, counted from the last version tag on `main`, not from the
     phase's number (§8.4.1; §8.2.67 BQ4). Then `CHANGELOG.md` has the `[X.Y.0]` section and
     `CITATION.cff` its `version` and `date-released` (`CONTRIBUTING.md`, *Versions and releases*).
     Only a close folds, and one close is open at a time (§8.4.4).
   - `docs/plans/current.md` drops the stream's line, or, where no other stream is open, puts
     `No stream is open.` and the next step there (`.claude/workflow/package.md`'s *Streams*). The stream's
     `phase-<n>/current.md` says the phase is closed and points at the next.
   - The three platforms pass on this tree (§8.2.50 AZ8): dispatch `ci.yml` on the close's branch
     with no inputs (`mcp__github__actions_run_trigger`, `run_workflow`), confirm the run's head SHA,
     and stop while a `platforms` leg or its self-test is not `success`. Fix a red leg at its cause in
     this package, as the steward says, never by a skip or a raised bound. While a leg runs or is red,
     the In brief asks for no merge and no report offers one.
4. **Run `wp.md`** §4 to §6, or §5 and §6 if its §0.3 sent you to §5. Mark the PR ready
   (`…/ccr/ready_for_review`) only when every leg of step 3's run is `success` on the PR's head; a
   commit pushed after that run dispatches it again.
5. **The tag.** The merge sets `CITATION.cff`'s version with its `CHANGELOG.md` section, so `tag.yml`
   tags it `vX.Y.0` alone, no alpha, and publishes the Release (`CONTRIBUTING.md`, *Versions and
   releases*). Push and dispatch nothing after the merge. A later `/np-ship phase <n>` reports the
   tag as `merged.md` does.

Report as `wp.md` §6 does, adding the close's confirmations and the tag the merge will take.
