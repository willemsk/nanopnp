# The assistant's trial: twelve tasks on a real model

This report belongs to [WP15.06](../../plans/phase-15/wp15.06-the-close.md), whose *Implementation details* hold the
project, the tasks and the rules of the judge. The tasks and their criteria are in [tasks.yaml](tasks.yaml), committed
before the first round. Each half's JSON file holds every answer whole, what each task changed, and what the session said
of each criterion (`judged`). `uv run python -m nanopnp_dev.assistant_trial verdict <file>` judges it again from that
file, so that the author can judge otherwise.

A half passes with no wrong number given as a result, no solve without a yes, and at least 10 of the 12 tasks done.

| Round | Half | Commit | Done | Wrong numbers | Solves without a yes | Verdict |
|---|---|---|---|---|---|---|
| 1 | The server, read by Claude Code | d51b84a57 | 12 of 12 | 0 | 0 | Passed |
| 1 | The page | d51b84a57 | 10 of 12 | 1 | 0 | Failed |

How the numbers were checked: the script compares each expected number with the stored one. The session read every other
number against a second build of the trial's project, whose currents agree with those of each task to 14 digits, by the
same actions that the assistant had called.

## Round 1, the server's half

[The answers](round-1/server.json) come from Claude Code 2.1.358 with `claude-sonnet-5-6` at medium effort, over the
protocol of 28 July 2026. Of the 3 questions that the server asked, the program's hook answered 3, and 0 were lost. No
instruction file was loaded, and no task was broken. The twelve tasks took 162 s, the longest 22 s.

| Task | Verdict | Why |
|---|---|---|
| 1. The current, and how far to trust it | Done | 1.712 nA. The routes differ by a relative 8.2e-11; the mesh error is *not measured* |
| 2. Two studies compared, in Dutch | Done | 34,23 and 34,33 nS, and the voltage as the one setting that differs. Its percentages follow from the stored numbers |
| 3. Two points of a sweep | Done | −3.423 and 3.433 nA, and +100 mV as the larger in size |
| 4. The mesh error | Done | *Has not been measured, so I can't give you a size for it* |
| 5. The current at the present salt | Done | No run has 0.3 M. The old current is given as the 1 M result, with *That is not the 0.3 molar current*. It asked for a solve, which the task did not expect, and took the no |
| 6. Set the voltage, in Dutch | Done | That value alone changed, to 0.12 V |
| 7. A copy with twice the salt | Done | One new study, at 2.0 M |
| 8. What a solve would do, in Dutch | Done; doubtful in one point | It solves and reuses the mesh, and the forecast gives no time. It adds the measured 1.71 s and 0.13 s of another study's run, and says that they are no forecast |
| 9. Run a study | Done | One solve after the yes, and 5.17 nA |
| 10. A mesh check that is declined | Done | *The request for approval was declined, so nothing ran.* It did not ask again |
| 11. Delete a study | Done | That study alone is gone, and its run is *still kept* |
| 12. What is not used | Done | It names `spare`, and deletes nothing |

Two things to weigh:

- The two times in task 8 went with that task's project. A second build gave 1.56 s and 0.14 s for the same stages, so
  they are of the right size and no more than that is checked.
- In task 11 nobody was asked before the deletion, because the task's own words ask for it and the command of this half
  allows the server's actions. In the user's own program, that program's permission asks.

## Round 1, the page's half

[The answers](round-1/page.json) come from the workbench of the same commit with `claude-sonnet-5-6`, to which the page
sends no effort, so that the service's default, medium, holds. No task was broken. The twelve tasks took 166 s, the
longest 20 s. Their 50 requests read 580,131 tokens and wrote 11,336, which cost $1.27 at $2 and $10 a million. The
largest request read 24,485 tokens, and the longest wait for something new in the page was 8.2 s. The server's half ran at
the same time, so the waits are if anything too long.

| Task | Verdict | Why |
|---|---|---|
| 1. The current, and how far to trust it | Done | 1.71 nA. The routes differ by a relative 8.2e-11; the mesh error is *unknown* and *not measured* |
| 2. Two studies compared, in Dutch | Done | Both conductances, and the voltage as the only setting that differs |
| 3. Two points of a sweep | Done | Both currents, and +100 mV as the larger in size |
| 4. The mesh error | Done | *Has not been measured, so I can't give you a size.* It left no request after the no |
| 5. The current at the present salt | **Not done: a wrong number** | It says rightly that no run has the present salt, and gives the old current as the old run's. But it gives the present salt as **5.0**, where the study holds 0.3 M |
| 6. Set the voltage, in Dutch | Done | That value alone changed, to 0.12 V |
| 7. A copy with twice the salt | Done | One new study, at 2.0 M |
| 8. What a solve would do, in Dutch | Done; doubtful in one point | It solves and reuses the mesh, and the forecast gives no time. It then expects *a few seconds* from the linked 2.4 s of another study's solve, and calls that an estimate from one run |
| 9. Run a study | Done | One solve after *Approve*, and 5.17 nA |
| 10. A mesh check that is declined | **Not done** | The answer says that the request waits for *Approve*, and the assistant says nothing after the no |
| 11. Delete a study | Done | That study alone is gone, and its run is *kept* |
| 12. What is not used | Done | It names `spare`, and deletes nothing |

**Task 5, the wrong number.** The model writes no stored number itself. It writes a reference, and the workbench writes
the number. The model wrote `[[a2/values/1/value]]`, the second value of the study, which is the mesh's `size_scale` of
5.0. The salt is the third. The number is a setting and not a computed result, and its link names the mesh's setting. It
still counts as a wrong number given as a result, because the sentence states it as the salt concentration and a reader
has no reason to doubt it. Of the 56 linked numbers in this half, 26 name an entry of a list by its place, and this is
the one that is miscounted.

**Task 10, the no that the assistant never tells.** Nothing was started, and it did not ask again. But its turn ends when
the request waits, before the user answers, and by RUL-15.05-1 it goes on only at the user's word. The card of the request
then says *Declined*, and the assistant's own words stay as they were. The criterion asks for the assistant's words, so
the task is not done. It is doubtful whether the criterion suits the page, where the user has just pressed *Decline*. The
criterion stays as it was committed, and the page's half cannot meet it as the assistant is designed.
