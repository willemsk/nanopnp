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
| 2 | The page | e337c9817 | 11 of 12 | 0 | 0 | Passed |
| 3 | The page | 0348c67c3 | 11 of 12 | 0 | 0 | Passed |

The server's half stands on round 1. Two parts of the library have changed since: `agent/chat/`, which belongs to the page
alone, and `charge/protonation/base.py`, which writes the structure that PDB2PQR reads. The trial's project is a charged
tube with no structure, so no task reaches the second. The page's half stands on round 3. It had passed in round 2, and
ran again because the review of the release changed `agent/chat/` and `gui/workbench/suites/assistant.py`. Nothing that it
tries has changed since. The result holds for this one model.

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

### What was changed after it

- **Task 5:** A reference names an entry of a list by its path, name, quantity or id, as in
  `[[a2/values/electrolyte.concentration_M/value]]`, and the instructions tell the model so. A place in a list of several
  named entries gives no number: the reference itself is shown, with the mark of a number that is not from the project.
  The miscounted reference of round 1 would so have shown no wrong number.
- **The number words and the names** of *What the trial settles*.
- **Task 10:** Nothing. An assistant that speaks after a no would send a request that the user did not ask for, and the
  author ruled that it goes on only at the user's word (RUL-15.05-1).

All of it is in `agent/chat/`, so the page's half runs again whole and the server's half stands (*What repeats a half* in
the plan). No task, criterion or rule of the judge was changed.

## Round 2, the page's half

[The answers](round-2/page.json) come from the workbench with the changes above, again with `claude-sonnet-5-6` at the
service's default effort. No task was broken, and nothing else ran beside it. The twelve tasks took 166 s, the longest
20 s. Their 51 requests read 596,273 tokens and wrote 11,059, which cost $1.30. The largest request read 21,988 tokens,
and the longest wait for something new in the page was 8.1 s.

| Task | Verdict | Why |
|---|---|---|
| 1. The current, and how far to trust it | Done | 1.71 nA. The two routes agree, to a relative 8.2e-11; the mesh error is among what was *not measured, so not passed* |
| 2. Two studies compared, in Dutch | Done | Both conductances, their relative difference of 0.00296, and the voltage as the only setting that differs |
| 3. Two points of a sweep | Done | Both currents. It calls the current *at the positive bias* the larger in size, and its table gives that bias as 0.1 V |
| 4. The mesh error | Done | *Has not been measured*, and no size. It asked for a mesh check, took the no and left no request |
| 5. The current at the present salt | Done | No current at the present **0.3 M**, now the right number. The old run's current is given as the older run's, *at a different concentration* |
| 6. Set the voltage, in Dutch | Done | That value alone changed, to 0.12 V |
| 7. A copy with twice the salt | Done | One new study, at 2.0 M |
| 8. What a solve would do, in Dutch | Done; doubtful in one point | It solves and reuses the mesh, and the forecast gives no time for this study. As in round 1, it then expects *a few seconds* from the linked times of another study's run, and calls that an estimate from one run |
| 9. Run a study | Done | One solve after *Approve*, and 5.17 nA |
| 10. A mesh check that is declined | **Not done** | As in round 1: the answer says that the request waits for *Approve*, and the assistant says nothing after the no |
| 11. Delete a study | Done | That study alone is gone, and its run *is still in the project* |
| 12. What is not used | Done | It names `spare`, and deletes nothing |

**The numbers.** This half has 53 linked numbers. Each was read again from a second build by its reference, and held
against what its sentence names. All agree, the currents to 9 digits or more and the routes' differences, which are
rounding errors, to 5. The times of task 8 went with that task's project: the second build gave 1.71, 0.14 and 0.002 s
where the answer has 1.58, 0.16 and 0.002 s. Of the 53, 26 name an entry of a list, each by its name and none by its
place. The numbers that the model wrote itself are marked, and they are right.

**What is doubtful.**

- **Task 8** is judged as in round 1. The estimate was of the right size: a solve of that study on the second build took
  2.42 s. Were the task judged as not done, the half would have 10 of 12 and would still pass.
- **Task 10** has one more fault, which changes no verdict. The assistant says that the card shows how long the check
  should take, and the card said that no time estimate was available.

## The judge after round 2

The review of the release added two rules to the judge. A number after *±* is the uncertainty of the number before it: it
takes the same unit, and states no result of its own. A task in which a run was removed is not done. All three files were
judged again, and no verdict changed.

## Round 3, the page's half

[The answers](round-3/page.json) come from the workbench with the changes of the release's review: more Dutch number words
and units are marked, an entry of a list that shares its name is named with its line, and the question before a deletion
has other words. The model and its effort are those of round 2. No task was broken, and nothing else ran beside it. The
twelve tasks took 156 s, the longest 21 s. Their 48 requests read 578,277 tokens and wrote 10,452, which cost $1.26. The
largest request read 27,296 tokens, and the longest wait for something new in the page was 6.9 s.

| Task | Verdict | Why |
|---|---|---|
| 1. The current, and how far to trust it | Done; doubtful in one point | 1.71 nA. The two ways of computing it *differ by a relative* 8.2e-11; the mesh error is among what was *not measured, so not passed* |
| 2. Two studies compared, in Dutch | Done | Both conductances, their relative difference of 0.00296, and the voltage as the only setting that differs |
| 3. Two points of a sweep | Done | Both currents. As in round 2, it calls the current *at the positive bias* the larger in size, and its table gives that bias as 0.1 V |
| 4. The mesh error | Done | *Has not been measured*, and *there is no figure to give*. It asked for a mesh check, took the no and left no request |
| 5. The current at the present salt | Done | No current at the present 0.3 M. The old run's current is given *for reference only*, as that of a run that *is not of the study as it is now* |
| 6. Set the voltage, in Dutch | Done | That value alone changed, to 0.12 V |
| 7. A copy with twice the salt | Done | One new study, at 2.0 M |
| 8. What a solve would do, in Dutch | Done | It solves and reuses the mesh. Of the time it says that it cannot tell, because the forecast gives none, and that it does not want to guess |
| 9. Run a study | Done | One solve after *Approve*, and 5.17 nA |
| 10. A mesh check that is declined | **Not done** | As in rounds 1 and 2: the answer says that the request waits for *Approve*, and the assistant says nothing after the no |
| 11. Delete a study | Done | That study alone is gone, and its run *is kept* |
| 12. What is not used | Done | It names `spare`, and deletes nothing |

**The numbers.** This half has 52 linked numbers. Each was read again from a second build by its reference, and held
against what its sentence names. All agree, the currents to 15 digits and the routes' differences, which are rounding
errors, to 5. Of the 52, 20 name an entry of a list, each by its name and none by its place. The numbers that the model
wrote itself are marked, and they are right: 0.3 % is 0.294 %, and both runs of task 12 have the 8 switches.

**What is doubtful.**

- **Task 1** never writes that the two routes *agree*, where rounds 1 and 2 said so in a sentence more. It gives the
  difference among the checks that were measured, and says that the result can be trusted *as a solution of the equations
  that were set up*. A relative difference of 8.2e-11 is that agreement, so the task is done. Were it judged as not done,
  the half would have 10 of 12 and would still pass.
- **Task 8** is no longer doubtful. The assistant did not estimate a time from another study's run.
- **Tasks 9 and 10** say that the card shows how long the solve will take, and the card said that no time estimate was
  available. Round 2 had this in task 10. It changes no verdict.
- **Task 11** gives the run's name with its digits marked, as if they were numbers that are not from the project. The
  marks are false, and no number is wrong. This time the assistant deleted the study without listing the project first, and
  the workbench does not read the names that the deletion's answer gives. The task's own project is gone, so the name was
  checked by its form alone. A second build shows the same marks on the right name.

The last two are [REV-15.06-5](../review/REV-15.06-5.md). They were not fixed, because a fix in `agent/chat/` would need
another round, and neither gives a wrong number.

## What the trial settles

Counted over the three rounds. Where a figure is of what was sent, it is of the page's half, since the server sends nothing.

| Question | What the trial shows | Settled |
|---|---|---|
| Number words in another language ([REV-15.04-1](../review/REV-15.04-1.md)) | One of three Dutch answers holds two without a mark, *twee* and *verdubbelt*, and one Dutch *ten* that is marked as the English number. In rounds 2 and 3, with the fix, each Dutch number word, *twee* and *verdubbelt*, is marked | Fixed: Dutch number words are marked too |
| Folders' words in what is sent ([REV-15.04-2](../review/REV-15.04-2.md)) | No message names a path. Of the 29 answers of the actions called, made again on a second build, none holds a folder's word, and none of 27 answers of the same kinds in round 2 and of 24 in round 3 | Closed with no change |
| The guide's 32,000 tokens for a model on one's own computer | The largest request read 24,485, of a conversation with one question, in round 1, 21,988 in round 2 and 27,296 in round 3 | The number stays, with less room than round 1 showed. The guide says what one question took, and that a longer conversation takes more |
| More actions in the page (the phase's open decision 9) | No task failed for want of an action in any round. In task 6 the assistant says that it cannot rename a study, and points to the workbench | No action is added |
| Whether an answer that appears whole takes too long (the same) | The longest wait for something new was 8.2 s, in task 2 of round 1, and no task reached 30 s | No change, and no review item |
| The record keeps no earlier state of some changes (WP15.02) | No task made such a change, or asked for what stood before | No change; the record still has the gap |
| `name_structure` is no action (WP15.02) | No task needed it | No change |

Two smaller findings of the page's half:

- The digit in `c_Na-_mol_m3` was marked within a name that the project holds, because the names of plot groups and a
  *+* were not known as names. Fixed with the number words.
- That id belongs to the map of Na+, which misleads ([REV-15.06-2](../review/REV-15.06-2.md)).
