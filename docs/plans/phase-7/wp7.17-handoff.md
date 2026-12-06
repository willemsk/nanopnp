# WP7.17 hand-off

**Step.** Ship (`/np-ship phase 7`, Sonnet 5.5 at medium), first helper: `wp.md` §0 to §4 up to the review's start.
The close package's pull request is [757](https://github.com/willemsk/nanopnp/pull/757), a draft.

**Done.**

- Pull request 757 found; the branch is 10 commits behind `origin/main` (`30f05203`), so this hand-back carries
  `land: onto-main`.
- Preflight: `git diff origin/main... -- CHANGELOG.md knowledge/log.md` is empty; `changelog.d/wp7.17.md` exists.
- The PR body's **Measured** now holds the plan and implement totals and the reading lines; **Verification**
  records the base `30f05203` and says the head is the branch's head after the land's rebase.
- `docs: WP7.17 hand-off, ship review`: this note.

**Measured.** Reading of this helper: the core, `helper.md`, the ship's three files and the hand-off, about 5,000
words before its first edit.

**Decided.** The review runs before the close's confirmations (the implement note's Next), so the fold, the
platforms' run and QR-07's whole solve run on the tree the review leaves.

**Open.** None handed back. REV-7.17-1 and REV-7.17-2 go to the author after the review (RUL-P7.1-8).

**Next.** The helper that follows takes the reviewer's reply and the hunt's findings, checks the reply's base and
head against the PR's Verification (the head after the land's own commits), fixes or lists each finding as `wp.md`
§4 says (small ones to `np-builder` as `WORKER`), deletes this note, writes the Outcome with the summed cost and
the records of §4.3, and commits `docs: WP7.17 review recorded`. Then `phase.md` step 3's remainder: REV-7.17-1
and -2 as one `ASK`, `fold_notes.py 0.8.0`, `CITATION.cff`, the three platforms' `ci.yml` dispatch, and QR-07's
whole solve as a `RUN`.
