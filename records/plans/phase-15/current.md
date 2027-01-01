# Phase 15: where the stream stands

**Status: closed, 1 January 2027; the merge of WP15.06 takes `v0.10.0`.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** An assistant can now work on a nanopnp project, from its own program or inside the workbench, and starts
a solve only after your yes. Twelve tasks with known answers were tried on a real model in both places, and both passed.
The word Preview has gone. Phase 15 is closed, and version 0.10.0 is released when its close merges.

**Cost.** The phase took about 9 sessions, 38 agent hours and 39 times you acted, about half of the estimate. The three
rounds in the workbench cost 3.84 dollars of your promotional credit.

**What could go wrong.** The result holds for the one model tried. Every session in the project's cloud environment can
read the key until you delete it. One large solve now takes 37 minutes, past its limit of 33. Phase 12 changed the solver
in between, but the cause is not measured, and Phase 12's close looks into it.

**Your call.** Shall the interactive pages' results be computed again now? *Recommendation:* no, keep them until Phase
12's close, because no number on them has moved noticeably. No round of the trial is left. Will you revoke the key and
delete its variable now? *Recommendation:* yes. During the review, an unrelated outside package was run by mistake while
it could read the key. No trace of the key was found, but what the package sent was not traced.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md), with its
  [end-of-phase report](phase-15-the-agent-interface.md#end-of-phase-report);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.10`.
- **Merged:** WP15.01 to WP15.06 (`v0.10.0-alpha.4` to `v0.10.0`); the phase plan has a line for each.
- **The close,** [WP15.06](wp15.06-the-close.md)
  ([RUL-15.06-1 to RUL-15.06-7](../../../specification/history/wp15.06-the-close.md)): built and reviewed
  ([the review](../../code_reviews/wp15.06-2.md)).
- **The trial:** [the report](../../project/assistant-trial/report.md). The server's half passed with 12 of 12 in round 1,
  the page's with 11 of 12 in round 2 and again in round 3, after the review's changes.
- **Open items:** none that this phase owns. REV-15.03-1, REV-15.06-1, REV-15.06-2, REV-15.06-3 and REV-15.06-5 go to Phase 16,
  [REV-15.06-4](../../project/review/REV-15.06-4.md) to Phase 12's close, and REV-15.05-3 to pull request 1267.
- **Next:** `/np-plan phase 16`, figures and explainers, in this lane.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** the word on the explainers' data, which nothing waits for; and, once no round of the trial is
  left, the key revoked and its variable deleted.
