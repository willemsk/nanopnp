---
id: REV-15.06-1
title: "Nothing tells an assistant or a terminal whether a sweep is of the study as it is now"
area: interface
severity: low
status: deferred
ruling: 'none; found by the review of WP15.06''s plan, and decided by the session under RUL-15.06-6'
---

# REV-15.06-1: a sweep older than its study

Owner: Phase 16.

`list_project` and `nanopnp project list` give a study's sweeps as folders alone (`agent/actions/project.py:_list_project`).
Where the study's salt has changed since a sweep was solved, neither says so, and an assistant can give the sweep's
current as the present one (RSK-24). WP15.06 closes this gap for single runs, with the field `standing`. For a sweep, the
action's description and the skill then say that nothing shows whether the study has changed since.

`ProjectStudies.plan_sweep(study).directory` is the folder of the sweep as the study stands now, but its name comes from
the plan's hash. On the charged tube that hash changed when the project's folder was moved, so a comparison by it alone
would call every sweep of a moved or copied project old. `ProjectRuns.standing` avoids this for a run, because it also
tries the folders where the project once stood.

*Recommendation.* Add a call beside `ProjectRuns.standing` that compares a sweep's recorded plan with the present one, with
the project's earlier folders tried too, and give its answer in the listing. A mesh check is a sweep as well and needs the
same. It would change if the trial of WP15.06 shows an assistant that gives an old sweep's number as the present one: then
it is fixed before the release.
