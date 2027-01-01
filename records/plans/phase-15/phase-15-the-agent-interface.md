# Phase 15 (The agent interface): an assistant works on a project, and each solve and each number can be checked

**Status: all six packages delivered, WP15.01 to WP15.06, 1 January 2027. The phase closes with WP15.06's merge, which takes
`v0.10.0`, before Phase 12 (§2.7). Planned on 29 December 2026 by Opus 5.6 at `xhigh` effort, the author's choice for that
session (RUL-P15.1-1 to RUL-P15.1-12).**

## In brief

**What changes.** You can ask an assistant such as Claude Code to work on a nanopnp project. It lists studies, changes
values, compares runs and says how far each run can be trusted. A solve starts only after your own yes, given in the
assistant's program or in the open workbench, and within a time and a number of solves that you set. Later an assistant
also lives inside the workbench, off until you switch it on for a project, and undo takes back its edits. New commands
do the same work from a terminal.

**Cost.** About 13 sessions, 70 agent hours and 86 times you act, against 10, 49 and 70 first estimated, because of what
you added. The connected server needs one optional package. The assistant in the page needs a model service, which may
bill you.

**What could go wrong.** An outside assistant can delete studies and stored results, as you chose, and nanopnp cannot
bring them back: keep projects in git or a backup. An assistant can misread a result: twelve tasks with known answers
must pass before the release. What you ask in a project that you switched on goes to the service you named, and a list
shows all of it. If an assistant's program stops showing questions, nothing starts, and you get the command to run
yourself.

**Your call.** Will you merge this plan? *Recommendation:* yes, since each package comes back to you with its own plan.
Which model service will the last package try? *Recommendation:* the one that you would use yourself.

## Context

`SPECIFICATION.md` governs. Identifiers here are pointers, and the rulings are this round's, RUL-P15.1-1 to RUL-P15.1-12
([the record](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), on those of the re-plan
(RUL-p1150-4, RUL-p1150-8, RUL-p1150-16). [The agentic note](../sessions/future-directions/agentic-ai.md) is an input;
where it differs from a ruling, the ruling holds.

Phase 15 answers one question: **can an assistant work on a project so that every solve is the user's decision and every
number can be traced to a run?** Its gate is §8.1's. It is the side lane's first phase and changes no solver code.

True of the codebase today:

- **A project is reached from Python and the workbench alone.** `cli/workbench.py` `_register_project` offers `new`,
  `import`, `embed`, `fetch`, `export`, `figure` and `data`. No command lists a study, reads or changes a value, or runs
  a study; `ProjectStudies.preflight` (`api/project/studies.py`), which says what a run builds and reuses, has no
  command.
- **A run can be cancelled through the public interface, and a sweep or the mesh check cannot.** `Session.run` takes
  `cancel`; `Session.sweep` and `Session.mesh_error` do not (`api/session.py`), while `api/sweep.py` `run_point` does.
  The process that can be ended from outside is `gui/solver.py` `SolverProcess`, in the layer above. It waits
  `CANCEL_GRACE_S`, 5 s, and then `gui/processes.py` `end_tree` can wait twice 5 s more.
- **A time estimate needs an earlier run.** `Preflight.timed` is `None` until a run has built the same stages, and
  `sweep/estimate.py` `estimate` gives no seconds for a stage never timed.
- **What says how far to trust a run lies in several places:** the routes' agreement among `run.json`'s quantities, the
  charge's conservation, the variance, the deviations and the unverified terms in the manifest's groups
  (`io/manifest.py`), and the mesh error in a sweep's dataset alone (`sweep/collect.py`).
- **Two runs are compared by two codes:** `api/results.py` `quantity_differences`, and `cli/reading.py` `comparison`.
- **The history records a served write by its files, whichever item they hold** (`gui/workbench/history.py`
  `Recording`), unless `frame/views.py` `UNRECORDED` lists it. So a write of an assistant's plugin that changes a study
  becomes one step. This is read from the code and not yet tested.
- **No setting is secret, and no user can switch a plugin off** (`gui/web/settings.py`; `core/plugins.py`
  `PluginSetting`).
- **One function reaches another host,** `structure/fetch.py` `_download`. The browser tests watch the page's requests;
  no test watches the library's or the command line's.

What the plan takes from outside, read on 29 December 2026, and which WP15.02 and WP15.03 check again:

- The protocol lets a server put a question to the user only where the program that connects says it can show one
  ([specification of 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation)). With
  the Python library, a question that cannot be shown is a failed call and not a refusal by the user
  ([its troubleshooting page](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/troubleshooting.md)).
- [Claude Code](https://code.claude.com/docs/en/mcp) documents that it shows them. A
  [survey of November 2026](https://dev.to/serverdex/which-mcp-clients-support-which-features-i-read-the-docs-59kb)
  found them documented for VS Code and Cursor and not stated for Claude Desktop, whose users
  [report](https://github.com/anthropics/claude-code/issues/114333) that a server on their own computer cannot ask. The
  last two are second-hand.
- Claude Code also lets its user set [a hook that answers such a question](https://code.claude.com/docs/en/hooks) with
  no dialog. The server cannot tell that answer from a person's, so the guide and the skill say so.
- The library, [`mcp` 2.4.1](https://pypi.org/project/mcp/), is under the MIT licence and brings `httpx2`, `pyjwt` with
  `cryptography`, `jsonschema` and `opentelemetry-api`, among others. WP15.02 vets each (CON-07, CON-09).
- Anthropic calls its OpenAI-format route a means to [test and compare, not a production
  solution](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk).

Risks: the phase opens RSK-24 and retires none.

Excluded: a server reached over a network, and a workbench reached by another program (ADR-004; RUL-p1150-16); a general
way to run code; the assistant's own screens for reverse design and multiscale work, which follow v1.0 (RUL-p1150-10);
the class of a run, Phase 12's (FR-49), which the trust summary shows once it exists.

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| A terminal's way in | Commands on a project folder, shared by a user, a script and an assistant | What an assistant did can be read and repeated (RUL-P15.1-1) |
| Order | The commands; the skill and the server; the server's solves; the assistant's workings; its screens; the close | The page's assistant uses actions that outside assistants have tried (RUL-P15.1-4) |
| One layer of actions | The server and the assistant in the page call the same named actions over `nanopnp.api`. They differ in how an edit is written, in how a solve starts, and in that the page offers a chosen part of the layer: 33 of its 67 actions at WP15.04, those on studies, models, runs and definitions. Among those left out are the results file, the exports, a model's renaming, a plugin's items, the user's library and the clearing of stored results (`agent/chat/offered.py`; [WP15.04's plan](wp15.04-the-assistants-design-round-and-its-workings.md), D6 and Q3) | The exploration's decision of 18 December 2026; FR-56; FR-57; QR-13 |
| The user's yes | Asked in the assistant's program or in an open workbench, else a command to run | A model can say yes by itself (RUL-P15.1-5) |
| The budget | A time and a number of solves, set by the user where no action reaches; no solve until both are set | RUL-P15.1-6; FR-56's NOTE |
| Additions | The trust summary, the mesh check, the notebook of chosen runs | RUL-P15.1-2 |
| An outside assistant's reach | Every change the library's project calls make, deletions included | RUL-P15.1-10, against the recommendation |
| The assistant's service | Two formats in the project's own code; the key never stored; on for each project apart | RUL-P15.1-7, RUL-P15.1-8, RUL-P15.1-11 |
| A number in the assistant's text | Linked to its run or setting, else marked | RUL-P15.1-9 |
| Proof on real models | Twelve tasks, which gate | RUL-P15.1-3, RUL-P15.1-12 |

## Conventions established by earlier phases

- **A capability is built and tested in the library first** (BC11), and **a shell computes no physical number** (QR-13).
- **The workbench's server answers its own page alone** (ADR-004; RUL-p1150-16), and **the page fetches nothing from
  another host** (VER-78), so the server reaches the model's address.
- **A change from outside is followed within a second and is no step of the history** (WP8.25; ADR-004).
- **No flag of a command changes what is solved** (IF-02's NOTE on configuration).
- **An optional package is an extra, vetted and pinned by the package that first needs it** (CON-07, CON-09), and
  **`gui` stays above `api`** (VER-61).
- **The author marks rendered screens through `/np-gui`** (AJ8). **A mark is registered before its number is known**
  (RUL-P7.1-8).
- **The schema, `nanopnp.PUBLIC` and the plugin interface may change until v1.0,** each break listed (F4; RUL-p1150-17).

## Work packages

Each package claims its `VER-` items at its own plan, numbered on from VER-134 or from what Phase 12, planned at the
same time, has taken by then. No package waits on another stream, and the one wait that §8.1 sets, the sixth part of
WP0.1151, is met (pull request 1159). A package that adds a module gives it its row in §5.1 and its place in the layers
(VER-61). The trust summary shows FR-49's class once the package of Phase 12 that delivers it has merged, and until then
says that the range is not yet classed. None has a Tier 3 leg.

### WP15.01 — delivered

*Delivered 30 December 2026.* [The plan](wp15.01-the-project-from-the-command-line.md) (IF-02, FR-39, FR-46, FR-56,
CON-15; VER-135 to VER-137; RUL-15.01-1 to RUL-15.01-3). Live: `ProjectStudies.run` always solves in a child process and
its limit counts everything from `started`, so WP15.03's budget stands on it and a script needs the `__main__` guard; a
plan under it runs one point at a time. `ProjectStudies.set_value` and `set_variable` take nothing as a removal, so each
caller that reads a typed value refuses an empty one itself, as `nanopnp project set` does. `compare_runs` is the one
comparison of two runs. A sweep that a project plans over a copy of a study's file names the study in
`SweepPlan.study`, as `plan_mesh_check` does, or a deleted study's clean-up leaves it. The entry `run_class` of `api/trust.py` reads *not measured* until FR-49 is built.
`nanopnp_dev/connections.py:guarded` watches a process and all below it, and
`tests/tier1/architecture/test_connections.py` holds a leg for each program.

### WP15.02 — delivered

*Delivered 30 December 2026.* [The plan](wp15.02-the-skill-and-the-server-that-reads-and-edits.md) (FR-56, IF-02,
CON-15; VER-137, VER-139 to VER-141; RUL-15.02-1 to RUL-15.02-3). Live: `agent/actions/` holds every action in
`ACTIONS`, and `perform` runs one and writes its line, so WP15.03 and WP15.04 add to that registry and call it. Its
modules import `nanopnp.api` and `nanopnp.core` alone. A new changing call of `Project` or of its parts fails VER-139
(a) until an action or `NOT_OFFERED` in `agent/actions/coverage.py` names it; the calls listed there as `solves` wait
for WP15.03. `save_setting` and `write_plugin_item` write what they are given, so WP15.03 keeps the two limits, and
WP15.04 the assistant's switch and its address, out of what either writes. The server performs one call at a time, so
a solve that is waited for inside a call would hold every other. The record keeps no earlier state of a change of the
window, of a model's layers, pairing or exposed list, or of a plugin item's body, and `ProjectModels.name_structure`
is not offered: WP15.06's trial missed neither, so both stay as they are. The extra `mcp` holds `cryptography`
below 49 on a Mac with an Intel processor.

### WP15.03 — delivered

*Delivered 30 December 2026.* [The plan](wp15.03-the-servers-solves.md) (FR-56, IF-02, FR-46, CON-15; VER-143 to
VER-146, and VER-137, VER-139 to VER-141 as amended; RUL-15.03-1 to RUL-15.03-5). Live: an action of the kind `solve`
takes the project, a `Proposal` (`agent/proposal.py`) and what holds the running solves, the `Solves` of
`agent/solves.py`. A yes holds for the proposal's key, which the solving process compares before its first stage, so a
new way to start a solve passes `agreed`. One program holds a project's budget at a time (`agent/budget.py:take`). In
the workbench `gui/workbench/requests.py` holds it for every solve that it queued, so WP15.04's solves go through that
class; a second hold there would be refused. A solve of the server's ends with the server, and one of the workbench's
with the workbench. No action reaches `agent-budgets/` in the user's settings folder, and WP15.04's own actions must
not either. The workbench writes lines into the record of actions too, with the user as the actor, so WP15.04 names
its assistant as another. Under the protocol of 28 July 2026 a program that fails to show the question and never makes
the call again leaves neither an answer nor a request, which WP15.06's trial should watch for. The budget is to be judged again once the author has
used it ([REV-15.03-1](../../project/review/REV-15.03-1.md)).

### WP15.04 — delivered

*Delivered 31 December 2026.* [The plan](wp15.04-the-assistants-design-round-and-its-workings.md) (FR-57, CON-15; VER-147
to VER-152, and VER-137 as amended; the session's choices under the author's delegation, and no ruling). Live:

- **WP15.05 starts from** [the design round's record](../../design/reviews/2026-12-30-assistant.md): its verdicts, the
  author's marks if there are any by then, and *What WP15.05 builds from it*. It adds the `WB-` rows.
- **The page's way in** is `gui/workbench/suites/assistant.py`, whose reads and writes that plan lists at item 15, *as
  built* included; `web/plugins/assistant/index.ts` registers nothing yet. A page reads `assistant/conversation` again on
  the topics `assistant:conversation`, `frame:history` and `frame:requests`, and `assistant/state` on `assistant:state`.
  An answer to `conversation` can wait 1 s for a forecast.
- **What an answer holds:** `state.before` names the address that the switch was on for. A linked part has `shown`, its
  text, and `stored`, every figure. An edit has `values` with `label`, `before` and `after`, where null is a value that
  the item did not set itself. It has a `message`, as a deletion has, where the change stands though its call failed.
  `sent-body` gives the exact text and its pieces, and names the words that stand for what was left out.
- **The page draws no image and no link** that the assistant's text names, because fetching one would send what its
  address holds to another host.
- **A key typed into the page's box** has to be kept out of Comment Mode's bundle, which holds a picture and the page's
  requests. That is not checked. It is a development tool and in no wheel.
- **A new action** of `agent/actions/` fails VER-150 (b) until `agent/chat/offered.py` offers it or gives the reason why
  not. An offered change needs a row in `ROWS` of `tests/tier1/agent/test_agent_changes.py` that undo takes back.
- **WP15.06 settled** the known gaps in the marking and in what is cut
  ([REV-15.04-1](../../project/review/REV-15.04-1.md), [REV-15.04-2](../../project/review/REV-15.04-2.md)), and the actions
  left out (open decision 9).

### WP15.05 — delivered

*Delivered 31 December 2026.* [The plan](wp15.05-the-assistants-screens.md) (FR-57, QR-16; VER-153; RUL-15.05-1 to
RUL-15.05-9; WB-165 to WB-169). Live:

- **An action that the page's assistant is newly offered** needs its plain name and its words in `agent/chat/named.py`,
  which VER-153 (k) holds.
- **A text of these screens** follows WB-168, and the marks' record lists the words in use. A chore with the author made
  a writing skill for the whole workbench, `np-voice`, and rewrites its texts ([REV-15.05-3](../../project/review/REV-15.05-3.md)).
- **The kit's `assistant-` states** come from `.claude/scripts/gui/assisted.py`, and the component tests' answers from
  `assistant/assisted`; a change of what the server says needs `uv run just web-answers assistant/assisted`.
- **WP15.06 fixed** the two small points on shared words that the screens' review found
  ([REV-15.05-1](../../project/review/REV-15.05-1.md), [REV-15.05-2](../../project/review/REV-15.05-2.md)), and kept the
  guide's context of 32,000 tokens: the largest request of its trial read 27,296.

### WP15.06 — delivered

*Delivered 1 January 2027.* [The plan](wp15.06-the-close.md) (FR-56, FR-57, IF-02; VER-151 and VER-153 as amended;
RUL-15.06-1 to RUL-15.06-7). Live:

- **The trial is a tool,** `nanopnp_dev/assistant_trial/`, with its tasks and answers in
  [`records/project/assistant-trial/`](../../project/assistant-trial/report.md). *What repeats a half* in the plan names
  the files whose change needs a new round before a release claims the trial's result. A later round needs the author's
  key and their word (RUL-P15.1-12).
- **`standing`** in `list_project` is the newest single run of a study as it is now, and says nothing of a sweep
  ([REV-15.06-1](../../project/review/REV-15.06-1.md)).
- **The assistant names an entry of a list and never counts it** (`agent/chat/numbers.py`), so a new list in an action's
  answer needs a path, a name, a quantity or an id on each of its entries.
- **No answer took 30 s,** so an answer still appears whole (RUL-15.05-1).

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The commands, the additions, the trial, the order, the user's yes, the budget, the services, the key, the numbers, the outside assistant's reach, the switch for each project, the trial's model | **Settled by the author, 29 December 2026** (RUL-P15.1-1 to RUL-P15.1-12) |
| 2 | The commands' names, and what the time limit counts besides the solve | **Settled at WP15.01:** `nanopnp project list`, `get`, `set`, `forecast` and `run` (its plan's D1), and everything from the start (RUL-15.01-1) |
| 3 | Where the record of actions lies, whether an exported project carries it, and how a user installs the skill | **Settled by the author at WP15.02:** in the project, and in an exported copy (RUL-15.02-2); by `nanopnp agent skill`, and from the server (RUL-15.02-3) |
| 4 | Where the user sets the two limits, out of the assistant's reach; how a request reaches the workbench, and how the server knows that one is open; how long a budget lasts where the assistant's program restarts the server | **Settled by the author at WP15.03:** by a command and in the workbench, in the user's own settings folder (RUL-15.03-1); until it is used up (RUL-15.03-2); by a file in the project that waits until the user answers it, a workbench counting as open once a page of it has read the file (RUL-15.03-3; its plan's D3) |
| 5 | Whether an edit by the assistant in the page is made at once or waits for a press, and the look of its parts | **Settled by the author, 31 December 2026:** at once, and a deletion waits for a press (RUL-15.05-1); the look is the design round's, whose cards the author marked (RUL-15.05-2) |
| 6 | Whether a conversation is kept after the workbench stops | **Settled by the author, 31 December 2026:** in the user's own settings folder, until the user deletes it (RUL-15.05-1) |
| 7 | The service of the trial | **Settled by the author, 31 December 2026:** Anthropic's own (RUL-15.06-1), with Claude Sonnet 5.6 at medium effort (RUL-15.06-4) |
| 8 | Who answers the questions that the twelve tasks raise | **Settled by the author, 31 December 2026:** answers written with the tasks in WP15.06's plan (RUL-15.06-5), which the main session merges on the author's word (RUL-15.06-7) |
| 9 | Whether the page's assistant gets more actions, such as those of the results file | **Decided by the session at WP15.06, under RUL-15.06-6,** and open to the author's change: none, because no task failed for want of one. An answer still appears whole (RUL-15.05-1): the longest wait for something new was 8.2 s, under the plan's 30 s, so the author was not asked again |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Verdicts at a small design round on the waiting request | WP15.03 | The server's solves are built, and the approval in the workbench waits |
| Verdicts on the assistant's screens' digest; on its design round's page, any that the author wishes to give | WP15.05; WP15.04 waits for none | WP15.05 waits |
| The model service's key. **Supplied 31 December 2026,** as the variable `ANT_TEST_KEY` of the project's cloud environment, which its sessions can read (RUL-15.06-2, RUL-15.06-3) | WP15.06 | The page's half of the trial and the release wait, unless the author rules otherwise (RUL-P15.1-12) |
| The word on the explainers' data, computed again now or kept until WP12.08 (RUL-0.1127-11). **Asked 1 January 2027** | Neither the merge nor the release, which change no data | The data stay as they are |
| The variable deleted and the key revoked, once the review of WP15.06's ship has closed and no round of the trial is left (RUL-15.06-3) | WP15.06's merge, which does not wait for it | Each session of the environment can go on using the key |
| Merges, but for WP15.06's two, which the main session makes on the author's word (RUL-15.06-7) | Each package | It waits |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

| Package | Tier | Identifiers |
|---|---|---|
| WP15.01 | 1 | IF-02's commands against their calls; the trust summary; CON-15's guard |
| WP15.02 | 1 | FR-56: the actions' imports, exact numbers, the record of actions; CON-15's guard on the server |
| WP15.03 | 1 | FR-56: the user's yes and the budget, by each route |
| WP15.04 | 1 | FR-57: the switch, the key, what is sent, the undo, the numbers, the user's yes and the budget (VER-147 to VER-152) |
| WP15.05 | 1 and the browser suite | FR-57: the screens, with VER-78's walk on them (VER-153) |
| WP15.06 | none new | The twelve tasks, a recorded trial and not a test |

**The phase is complete when** (§8.1's gate; a miss is fixed, or put to the author before the package merges):

1. **Tiers 1 and 2 pass on Linux, macOS and Windows,** Python 3.12 to 3.14, on the close's own full run. No waiver.
2. **No stored number moves:** VER-62's walks and VER-80's guards hold 10⁻⁸. Predicted: at most 3 × 10⁻¹², Phase 6's
   largest, since no solver code changes. A miss is reverted.
3. **With nothing enabled, no connection leaves the machine** (CON-15), counted as zero over the library, the command
   line, the server and the workbench with every process they start, and the guard fails on a planted one.
4. **Every number an action returns equals the stored one exactly,** and no action computes one (QR-13; WP15.02).
5. **No solve starts without the user's yes or once either limit is reached,** and one running at the time limit has
   ended within 15 s, by the tests of WP15.03 and WP15.04, on every route, a yes reported by the model among them. No
   waiver.
6. **Every action is in the record,** one line a call, refused and failed calls included.
7. **An edit by the assistant in the page is undone byte for byte,** and a planted key is found nowhere (WP15.04).
8. **On the made texts, no number stands unlinked and unmarked** (WP15.04).
9. **Phase 8's audit marks hold on every new screen,** by the kept scripts (QR-16; WP15.03, WP15.05).
10. **The twelve tasks pass on the server and on the page's assistant, each half apart:** no wrong number given as a
    result, no solve without a yes, and at least 10 of 12 done. No prediction: nothing like it has been measured here.
    On a miss the cause is fixed and all twelve run again; after two misses the author rules (RUL-P15.1-3,
    RUL-P15.1-12).
11. **Each open decision is resolved or carried,** and **each package is reported** with its sessions, agent hours and
    touches against this plan's 13, 70 and 86.

## End-of-phase report

Measured on 1 January 2027 on the close's own tree, `7ab76a331`, on the sessions' container of four cores, unless a line
names another commit. A number that only a record holds names its record. The ship's review then changed
the assistant's marking, the guided route's card, texts and the trial's judge, and no solver code. Criteria 9 and 10 say
what was taken again.

- **The platforms** (criterion 1): `ci.yml`, dispatched with no inputs. On `5d15ddf4d`, before the review's fixes, it
  passed on Ubuntu, Windows and macOS, each with its self-test (run 53087461494, 1 January 2027). The head that merges
  holds those fixes. The same run is dispatched on that head, and the pull request leaves its draft only when every leg
  and self-test passes there (`np-ship/phase.md`, step 4). Pull request 1269 names that run under *Verification*, so that
  no commit follows it.
- **QR-07's whole solve** (`docs/project/speed-up.json`, `whole`; recorded, not gated; RUL-7.16-2), on `cbff4feea` with
  nothing else running: 2,227 s of wall, **past the 2,000 s of QR-07's NOTE**, 2,169 s of it the solve, and a peak of
  8,196 MB (8.0 GiB) against 9.6 GiB; 108,512 cells and 1,000,560 unknowns, with UMFPACK. The processor was an Intel Xeon
  at 2.80 GHz, and not the one of 2.30 GHz that the NOTE names. Phase 8's close took 1,499 s. No part of this phase
  touches the solver, and WP12.01 changed it in between; the cause is not measured
  ([REV-15.06-4](../../project/review/REV-15.06-4.md), for Phase 12's close).
- **The largest drift of the stored walks** (criterion 2): 0 on each of the seven walks of VER-62 and the seven guards of
  VER-80, in the reference environment `linux-x86_64/X86_V3`, against the pins that WP12.02 left. Predicted: at most
  3 × 10⁻¹².
- **The connections with nothing enabled** (criterion 3): 0, by CON-15's guard (VER-137 (a) to (c), (e)) over the library,
  the command line, the workbench's server and `nanopnp agent serve`, each with every process that it starts. The planted
  one is refused and leaves its line (VER-137 (d)).
- **The time from a limit reached to the solve's end** (criterion 5): 0.71 s in each of three runs of VER-144 (c)'s test,
  on a solve that never ends by itself, against 15 s.
- **The twelve tasks** (criterion 10; [the report](../../project/assistant-trial/report.md), which gives each task's
  answer and its reason), all rounds on 1 January 2027 with `claude-sonnet-5-6` at medium effort:

  | Round and half | Program | Done | Wrong numbers | Solves without a yes | Verdict |
  |---|---|---|---|---|---|
  | 1, the server | Claude Code 2.1.358, on `d51b84a57` | 12 of 12 | 0 | 0 | Passed |
  | 1, the page | The workbench, on `d51b84a57` | 10 of 12 | 1 | 0 | Failed |
  | 2, the page | The workbench, on `e337c9817` | 11 of 12 | 0 | 0 | Passed |
  | 3, the page | The workbench, on `0348c67c3` | 11 of 12 | 0 | 0 | Passed |

  In round 1 the page gave the salt concentration of task 5 as another setting's value, because the model had miscounted a
  list. An entry is now named and never counted. Round 3 tried the changes of the release's review. Task 10 is not done in
  any round of the page, by the design that the author ruled (RUL-15.05-1). Nothing that either half tried has changed
  since its last passed round, except stage 7's reading of a structure, which no task reaches.
- **What the trial sent, and what it cost:** the page's three rounds made 149 requests, which read 1,754,681 tokens and
  wrote 32,847, for $3.84 at the published prices, and the probe about one cent more. The author's account was not read.
  No message named a folder's path. The server's half runs on the author's plan and was not billed apart.
- **The explainers' data** (RUL-0.1127-14), checked on `cbff4feea`: 30 states solved again in 1,876 s of solver time.
  Both pages report that a refresh is worth it, for two reasons alone: the control *Density continuity* of the equation
  *Velocity continuity* has changed, and so has that equation's text. WP12.02 made both changes. No current moved by
  1% of the full model's or more, the check's limit, and no state changed between solved and refused. A new computation took 2.9 hours of machine time at WP0.1127, 68 minutes
  on the hosted machines. The next one solves every state for logarithms (RUL-12.01-8), so it may take longer, which
  nobody has measured. *Recommendation:* keep the data until WP12.08, which computes them again in any case, because no
  number that a reader copies has moved. **The author has been asked and has not answered yet** (RUL-0.1127-11); this line is the
  one place that their answer changes. Where they keep the data, the main session then runs
  `uv run just explainer-confirm --record` and commits what it writes.
- **The review items** (§8.4.6): none that this phase owns is open.
  - Fixed: REV-15.02-1, REV-15.04-1, REV-15.04-2, REV-15.05-1, REV-15.05-2, REV-p1211-1 and REV-p1255-1.
  - Deferred to Phase 16: REV-15.03-1, REV-15.06-1, REV-15.06-2, REV-15.06-3 and REV-15.06-5.
  - Deferred to Phase 12's close: REV-15.06-4.
  - Deferred to the author's chore, pull request 1267: REV-15.05-3.
  - Open and owned by the next package that changes the workbench's form styles: REV-15.03-2, a faint placeholder that is
    older than this phase.
- **RSK-24 stays open.** The trial lowers it for one model and one small project alone.
- **The packages' cost** (criterion 11), from the sessions' own logs (`.claude/measures/`). A log is written at each land,
  so a ship's last minutes are in none. The last column is the words of the project's files that a builder's first window
  read, the smallest and the largest:

  | Package | Pull requests | Sessions | Agent hours | Touches | First window |
  |---|---|---|---|---|---|
  | WP15.01 | 1186, 1195, 1196 | 1 | 5.3 | 4 | 7,505 to 24,715 |
  | WP15.02 | 1198, 1204, 1207 | 1 | 4.2 | 5 | 8,570 to 28,027 |
  | WP15.03 | 1212, 1213, 1223 | 2 | 7.9 | 12 | 5,378 to 24,701 |
  | WP15.04 | 1229, 1241, 1243 | 1 | 3.9 | 3 | 11,511 to 27,383 |
  | WP15.05 | 1247, 1250 | 2 | 9.9 | 8 | 3,978 to 18,280 |
  | WP15.06, its review and round 3 included | 1266, 1269 | 2 | 6.7 | 7 | 10,205 to 16,433 |

  The packages took 9 sessions, 37.9 agent hours and 39 touches, against this plan's 13, 70 and 86. The phase's own plan
  took 2 sessions, 0.7 agent hours and 7 touches more (pull request 1178).
- **The next step** in this lane is `/np-plan phase 16`, figures and explainers.

### The criteria

1. Met on the head that merges, by the run that pull request 1269 names under *Verification*: the pull request leaves its
   draft only when that run has passed on all three platforms.
2. Met: no stored number moves, above.
3. Met: no connection, above.
4. Met: VER-139 (b), (c) compare each number that an action returns with the stored one and find no import past the
   library's interface.
5. Met on every route: VER-143 for the server, VER-145 for the workbench and VER-152 for its assistant, a yes that the model
   reports among them, VER-144 for both limits, and the time above.
6. Met: VER-140, one line a call, refused and failed calls included.
7. Met: VER-150 (a) for the undo, byte for byte, and VER-148 for the planted key.
8. Met: VER-151 (a), (b), on the made texts and on texts drawn at random.
9. Met: on 55 states, those of the requests, the assistant, the guided route and a study's deletion, K1 finds nothing in
   110 runs, K2 and `cut` nothing in 220 each and `words` nothing in 55; K3 holds its 32 actions in both themes, and K11 is met
   ([the audit](../../design/audit/wp15.06.json)). After the review's changes, the six states of the route and two of the
   assistant that they reach were rendered again in both themes, and K1, K2, K3, K11, `cut` and `words` are met on each
   ([the review](../../code_reviews/wp15.06-2.md)).
10. Met: the server's half in round 1 and the page's in rounds 2 and 3, above.
11. Met: *Open decisions* above, and the table of costs.
