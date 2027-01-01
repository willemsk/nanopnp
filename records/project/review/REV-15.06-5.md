---
id: REV-15.06-5
title: "The assistant marks the digits of a kept run's name, and promises a time that the card may not have"
area: interface
severity: low
status: deferred
ruling: 'none; found by the third round of the trial of WP15.06, and decided by the session under RUL-15.06-6'
---

# REV-15.06-5: two small faults of the page's assistant

Owner: Phase 16.

The third round of WP15.06's trial showed both ([the report](../assistant-trial/report.md)). Neither gives a wrong number.

- **False marks in a run's name.** The workbench marks each number that the project does not hold, and leaves a name alone
  that an action's answer gave. `_LISTS_NAMES` in `src/nanopnp/agent/chat/conversation.py` lists the keys whose lists hold
  names, and lacks the `kept_runs` and `kept_sweeps` of `delete_study`'s answer. Where the assistant deletes a study without
  listing the project first, the digits in the kept run's name are marked as numbers that are not from the project.
- **A time that the card may not have.** The words of `run_study` in `src/nanopnp/agent/chat/offered.py` tell the model
  that the card shows the run's time, and the assistant passes this on. For a study that never ran, the card says *No time
  estimate available.*

*Recommendation.* Add the two keys, with a case in VER-151's test, and write *its time where one is known*. Both change
`agent/chat/`, so the page's half of the trial would need another round before a release claims its result. Make the change
with the next one that needs a round anyway. It would change if a user is misled by a mark.
