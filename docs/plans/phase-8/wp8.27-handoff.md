# WP8.27 hand-off, ship: the review

**Step.** Ship, `np-ship/wp.md` §4. Preflight passed (branch at `main`'s tip 54d5feda, changelog and log lines in place,
`uv run just docs` passed). PR #949's body names base `54d5feda` and head `9558a194` under **Verification**.

**Done.** PR #949 body updated (docs box ticked, review base and head recorded). No code commits.

**Measured.** `uv run just docs`: built in 14 s, rc 0.

**Decided.** The hunt and the reviewer run on head `9558a194`; the land of this note moves the head by this note's
commit only, which is a hand-off note and so within the reviewed head (§0.3).

**Open.** None.

**Next.** After the hunt and `np-reviewer` return: for each small finding left, `WORKER` to `np-builder` then `REVIEW`
at medium; record each other finding as `docs/project/review/REV-8.27-<k>.md`; delete this note; update
`docs/plans/phase-8/current.md`, the package plan's and phase plan's **Status**; add the usage summary to the Outcome
and the PR's **Measured**; commit `docs: WP8.27 review recorded`; hand back `WAIT` (`land: yes`) for CI.
