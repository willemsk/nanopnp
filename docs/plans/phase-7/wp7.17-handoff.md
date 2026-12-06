# WP7.17 hand-off

**Step.** Ship (`/np-ship phase 7`, Sonnet 5.5 at medium): `phase.md` step 3's confirmations are written and
committed; the platforms' dispatch, the numbers' rerun and step 4 are left. PR
[757](https://github.com/willemsk/nanopnp/pull/757), a draft (its Verification already records the review).

**Done.**

- `docs: fold the notes into the 0.8.0 release` (the commit after `b381bc7b`): `fold_notes.py 0.8.0` (CHANGELOG's
  `[0.8.0]`, notes deleted, indexes, `mkdocs.yml`), `CITATION.cff` 0.8.0 at 2026-12-06, `docs/plans/current.md` (phases
  1 to 7 closed), `phase-7/current.md` and the phase plan closed, REV-7.17-1 `accepted` for Phase 12 and REV-7.17-2
  `deferred` to the next package that touches stage 3 (the author's answers), the phase report's row 12 updated.
- Confirmed: the phase's other packages are merged; the open decisions 1 to 15 are settled; `docs/user-testing/findings.md`
  is `closed`; no review item of the phase is `open` (REV-8.01-1 and REV-p752-1 are other streams'); the branch is up to
  date with `origin/main` (`30f05203`).

**Measured.** None new.

**Decided.** The nine files of the drift walk were taken as the eight tier-2 files that call the stability golden plus
`test_protonation_2wcd.py` (the plan's D10 names them only by count). The ledger is not rerun: the head adds `main`'s
cache-keying change and no solver code; the drift, VER-91 and the whole solve are the check (review finding 10).

**Open.** None.

**Next.** After the land: (1) read the `RUN`'s logs (`<git dir>/speedup/whole.log`, `speed-up.json`, `drift.log`): put the
`whole` entry into `docs/project/speed-up.json`, its seconds and peak beside QR-07's 2,000 s and 9.6 GiB in the phase
plan's *End-of-phase report* (recorded, not gated), and any drift beyond the report's 3.4e-14 or a VER-91 failure in its
tables; (2) dispatch `ci.yml` on the branch with no inputs (`mcp__github__actions_run_trigger`, `run_workflow`) at the
pushed head, confirm its head SHA and `WAIT` on the three platforms; fix a red leg at its cause (`WORKER`); (3) delete this
note in the last commit, update the PR's In brief and Deliberately not done (the platforms, whole solve and fold done;
the two items placed), then `wp.md` §4 to §6 and mark ready only when every leg is `success` on the head.
