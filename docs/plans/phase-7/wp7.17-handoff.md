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

**Measured.** On `ba3dd32f`, 24 cores: whole solve 1,302 s wall (solve 1,267 s), peak 8,879 MB; drift walk 51 passed in 438.78 s,
largest same-mesh drift 3.367e-14 (unchanged), VER-91 passed in the land's push gate.

**Done (since).** Whole entry in `docs/project/speed-up.json`; the phase plan's *End-of-phase report* has the whole solve,
the 51-test drift run and VER-91; both in the commit `docs: WP7.17 hand-off, ship platforms`.

**Decided.** As before; the ledger is not rerun.

**Open.** None.

**Next.** After the land: (1) dispatch `ci.yml` on the branch with no inputs (`mcp__github__actions_run_trigger`,
`run_workflow`) at the pushed head, confirm its head SHA and `WAIT` on the three platforms; fix a red leg at its cause
(`WORKER`); (2) delete this note in the last commit, update PR 757's In brief and Deliberately not done (the platforms,
whole solve and fold done; the two items placed), then `wp.md` §4 to §6; mark ready only when every leg is `success`.
