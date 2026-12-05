# Close a phase

`/np-ship phase <n>` ships the close package of Phase n, whose merge the repository tags as the release
(§8.2.16 R5; §8.4.1).

1. **Find the close package** in the phase plan, `docs/plans/phase-<n>/phase-<n>-*.md`: its
   `### The close package`, or else the last package of `## Work packages`. From here, `wp.md` works
   on its WP number.
2. **Run `wp.md`** §0 to §3 on the close package's PR. A close's PR is a **draft** from here to step 4
   (§8.4.4; RUL-P7.1-5): open it as one, or convert it (`gh api -X POST
   repos/{owner}/{repo}/pulls/{n}/ccr/convert_to_draft`).
3. **Before the review, confirm the close** on this tree. Fix or report each miss:
   - Each other package of the phase is merged.
   - Each row of the phase plan's `## Open decisions` is resolved, or carried with its owner.
   - Each findings log of the phase (`docs/user-testing/findings.md`, a study's log) has the header
     `closed`; the review register stays open. Each review item that the phase owns, a file of
     `docs/project/review/`, has the `status` `fixed`, or is ruled `accepted` with its later
     package, `deferred`, `post-1.0`, `declined` or `wontfix` (§8.4.6). An item never moves.
   - The numbers of the end-of-phase report are run again on this tree. Never copy them from an
     Outcome. Among them is QR-07's whole solve, about 30 minutes and a helper's `RUN`:
     `uv run python -m nanopnp.validation.speedup whole --out "$G/speed-up.json" > "$G/whole.log" 2>&1`,
     `G` being `<git dir>/speedup`. Its `whole` entry goes to `docs/project/speed-up.json`, and its
     seconds and peak to the report beside QR-07's 2,000 s and 9.6 GiB, recorded and not gated
     (QR-07's NOTE; RUL-7.16-2).
   - The notes are folded: `uv run .github/scripts/fold_notes.py X.Y.0`, `X.Y.0` being the open
     series' release, counted from the last version tag on `main` and not from the phase's number
     (§8.4.1; §8.2.67 BQ4), committed as
     `docs: fold the notes into the X.Y.0 release`, leaves `changelog.d/` and `knowledge/log.d/` their
     READMEs alone, and writes each folder's missing `index.md` lines and `mkdocs.yml`'s navigation. `CHANGELOG.md` has the `[X.Y.0]` section, and `CITATION.cff` has its `version` and
     `date-released` (`CONTRIBUTING.md`, *Versions and releases*). The fold runs here alone, and one
     close is open at a time, so the two files have one writer.
   - `docs/plans/current.md` drops the stream's line, or puts `No stream is open.` and the next step
     in its place where no other stream is open (the core's *Streams*), and the stream's
     `phase-<n>/current.md` says the phase is closed and points at the next.
   - The three platforms pass on this tree (§8.2.50 AZ8): dispatch `ci.yml` on the close's branch
     with no inputs (`mcp__github__actions_run_trigger`, `run_workflow`), confirm the run's head
     SHA, and stop while a `platforms` leg or its self-test is not `success`. A red leg is fixed at
     its cause in this package, as the steward's rules say; never by a skip or a raised bound.
     While a leg runs or is red, the PR stays a draft, its In brief asks for no merge, and no report
     offers one.
4. **Run `wp.md`** §4 to §6, or §5 and §6 if `wp.md` §0.3 sent you to §5. Mark the PR ready
   (`…/ccr/ready_for_review`) only once every leg of step 3's run is `success` on the PR's head; a
   commit pushed after that run dispatches it again.
5. **The tag.** The push that merges the close sets `CITATION.cff`'s version with its section, so
   `tag.yml` tags its last commit `vX.Y.0` alone and publishes the Release (`CONTRIBUTING.md`,
   *Versions and releases*). It refuses a release that is not the open series'; one close is open at a
   time (§8.4.4), so no other release can take the version the fold named first. Nothing is
   pushed or dispatched after the merge; a later `/np-ship phase <n>` reports the tag as `wp.md` §7 does.

Report as `wp.md` §6 does. Add the confirmations of the close, and the tag the merge will take.
