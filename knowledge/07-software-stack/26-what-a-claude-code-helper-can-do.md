---
type: Library Behaviour
title: '26. What a Claude Code helper can do (WP6.05)'
description: What a general-purpose helper that the Agent tool starts can and cannot do, which decides how /np-carry splits a package between its main session and its helpers.
tags:
- software
- library-behaviour
- workflow
sources:
- id: wp6.05-plan
  resource: records/plans/phase-6/wp6.05-the-orchestrator.md
  title: WP6.05 plan, D1, D2 and D6
generated:
  by: claude-code/0.7.0-alpha.4
  at: '2026-11-24T00:00:00Z'
tested_with:
  claude-code: 2.1.331
---

## 26. What a Claude Code helper can do (WP6.05)

A *helper* is a `general-purpose` agent that a session's `Agent` tool starts with an empty context.
`/np-carry` gives each step of a package to one, and its main session serves what a helper cannot do
(`SPECIFICATION.md` §8.4.4). Probed on the cloud host with a helper on Sonnet at high effort, started
in the foreground by a main session on Opus 5.5. [verified][^probe]

### What it cannot do

- It has no `AskUserQuestion`, and `ToolSearch` returns no schema for it, so the main session asks the
  author for it.
- It has no `Agent` where agents may not nest, as in this probe: the cloud host sets the limit to one
  layer. *An agent that a helper starts* below says what holds since the project raised it.
- It is not where `/code-review` runs. At WP6.07 the skill returned no findings inside an `Agent`
  [verified][^review]; *The `/code-review` skill in a sub-agent* below says what holds now. A helper
  would put the skill's fork past the two layers, so the main session starts the hunt and passes its
  findings to `np-reviewer` (§8.2.61 BK1).

### What it can do

- **Keep the task list.** `TaskCreate`, `TaskGet`, `TaskList` and `TaskUpdate` are deferred and
  load. Its `TaskList` returned the main session's eight tasks: a helper and its main session share
  one task list, the one the app shows.
- **Commit under the commit gate.** Its `git commit` ran `.claude/hooks/gate.sh`, which wrote
  `hook development 206 … passed` to `<git dir>/nanopnp-gate.log`, a file that did not exist before.
- **Run the push gate and push.** It started `gate.sh run` with `run_in_background`, waited on the
  log in the foreground (`gate: passed, 480 s.`, `exit 0`) and pushed the branch.
- **Resume.** `SendMessage` to a finished helper's id resumes it with its context: asked after it had
  finished, it gave its commit's subject from memory, without a tool.
- **Hand back.** Its last message reaches the main session as a message from its id, through its
  `SubagentHandback` tool.
- **Reach the session service.** It has the `mcp__claude-code-remote__*` tools, `send_message`,
  `create_session` and `subscribe_pr_activity` among them, and, deferred, `SendMessage` and the
  `mcp__github__*` tools. Not probed: which conversation a PR event wakes when a helper
  subscribes. No helper of the workflow subscribes to a pull request (`SPECIFICATION.md` §8.4.4).

### The main session's `Agent` tool

It takes `model` (`sonnet`, `opus`, `haiku`, `fable`) and `effort`. Its description asks that
`effort` be set only where an instruction asks for it, so `/np-carry` asks for `high`. [verified][^probe]

### A project agent file (WP6.07)

- **Its front matter sets the agent's model, effort and tools.** `.claude/agents/<name>.md` takes
  `name`, `description`, `model`, `effort` and `tools`; the `Agent` tool's description says an agent
  type's model, effort and tools come from that front matter, and that a `model` passed on the call
  overrides it. The physics reviewer and the GUI reviewer carry `effort: high`. [verified][^agents]
- **A file is loaded when the session starts.** An agent file written during a session is not found
  by that session's `Agent` tool: it lists the types it loaded at start. So a new agent is probed from
  the next session. [verified][^agents]
- **Opus 5.5 runs at `medium` effort where none is given**, Sonnet 5.5 at `high`; so a file of either
  names its effort. [verified][^api]
- **Opus 5.6 and Sonnet 5.6 both run at `medium` effort where none is given**, Sonnet's default down
  from 5.5's `high`; so a file of either still names its effort. [verified][^api56]
- **The four helpers run as their files say, and start small.** Each probe's transcript records the
  model and the effort it ran at; a tool list keeps out every other tool, and the task tools and the
  GitHub tools a file names come deferred and load through `ToolSearch`. An agent cannot name its own
  effort level: its context does not state it. [verified][^helpers]

  | Agent | Model | Effort | Context at its first call |
  |---|---|---|---|
  | `np-planner` | `claude-fable-5-2` | high | 12,670 tokens |
  | `np-builder` | `claude-opus-5-5` | high | 12,679 tokens |
  | `np-shipper` | `claude-sonnet-5-5` | medium | 12,834 tokens |
  | `np-reviewer` | `claude-opus-5-5` | high | 12,644 tokens |

  A `general-purpose` helper started at 73k to 76k tokens (WP6.06's post-mortem, §8.2.56).
- **A project's settings do not disable an account's plugins.** With `enabledPlugins` setting twelve
  of the claude.ai account's plugins `false` in `.claude/settings.json`, a session started on that
  tree still loaded them: the PDF viewer plugin's tools came back from `ToolSearch`. A helper's tool
  list keeps them out; the main session keeps them until the account disables them. [verified][^plugins]
- **A helper's prompt cache lives 5 minutes; the main session's 1 hour.** Each request of a sub-agent
  asks for the 5-minute cache, and its cache writes are all 5-minute ones; each of the main session's
  asks for the 1-hour cache. A helper that waits longer than 5 minutes between two calls, as on the
  push gate's 466 to 506 s, writes its whole context to the cache again, where the main session
  reads it; so the main session lands and a helper never waits on the push gate (§8.2.56 BF11).
  An agent file can now ask for the hour, as *An agent that a helper starts* below says.
  [verified][^cache]

### An agent that a helper starts

Claude Code lets agents nest three layers below the main session by default, and withholds `Agent` at the
limit, which `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` sets. The cloud host starts Claude Code with that
variable at `1`. `.claude/settings.json` sets it to `2` (RUL-p1058-1). Probed with `general-purpose`
helpers on Haiku 5.5. [verified][^nest]

- **A settings file raises the limit; the cloud environment's variable does not.** With the variable set
  to `2` in the environment, the restarted session read that environment's other variables and kept `1`.
  Written to the project's local settings file, `2` held in the running session at once.
- **A helper then starts agents, and they start none.** A helper started two agents in one message, each on
  the model it named, and had both replies before it went on. Neither had an `Agent` tool.
- **A nested agent works in the helper's worktree.** Started without `isolation` by a helper in a worktree
  of its own, it had that worktree as its top level, and its `Glob` and `Grep` found an untracked file
  there.
- **The project's agents do it from the committed settings.** In a fresh session, `np-planner` and
  `np-builder` each started `np-surveyor` twice in one message, on Sonnet 5.6 and on Haiku 5.5, and passed
  on both answers. A surveyor's first request held 5,900 tokens, the planner's 16,987 and the builder's
  16,455; a helper of the built-in type `Explore` started at 59,500. All 29,194 tokens that the planner
  wrote to its cache were one-hour writes, and every other agent's were five-minute ones. [verified][^nestfresh]
- **`usage.py` counts it.** Its transcript lies beside the helper's, in the session's `subagents/` folder.
- **`/code-review` runs in a helper, one layer short.** At low effort the skill returned one finding on a
  commit, its agent on the second layer, where it can start no reviewer.
- **`/code-review` leaves out minor findings unless asked.** At `high` with `--max-findings all`, its first run in
  WP8.16's session wrote seven findings and told the session to leave out the five that it had graded `nit`. The skill's own
  description names the two options that keep them: `--include-nits`, and `--include-pre-existing` for older
  code. [verified][^nits]
- **It may run inside the calling session.** That run took the session's context from 150,000 to 348,000 tokens.
  The other four of the session, one of a plan and three hunts, ran as forks, and each hunt added at most 5,000. The
  first run and the plan's named a branch and the other three a range of commits, so the kind of target does not explain it.
  [verified][^nits]
- **A list of agent types does not hold in a helper.** Claude Code ignores the types in `Agent(<type>)`
  below the main session, so a helper's instructions say which agent it may start. An agent of another type
  has its own tools, those that the helper's list leaves out included.
- **A settings hook holds a helper to its agents.** In a fresh session, `.claude/hooks/agents.sh` refused
  `np-planner` a `general-purpose` agent, and `np-builder` both `np-researcher` and `Explore`, and let the
  permitted ones start (RUL-p1058-4). [verified][^hook]
- **An agent file's connector tools are missing in a session that another session started.** There a claude.ai
  connector's server is named by an identifier, as in `mcp__<uuid>__query-docs`, so no agent file's
  `mcp__Context7__…`, `mcp__Consensus__…` or `mcp__github__…` matches, and the tool is left out without a word.
  `np-researcher` then had `WebSearch`, `WebFetch` and PubMed, whose server a plugin names. In a session that the
  author opened in the app, the servers have their plain names: `np-researcher` loaded and used all ten of its
  tools, and WP8.16's carry lists the same names. In a child session, the main session looks such a question up
  itself, under the names it has. [verified][^hook]
- **Some sources stay closed to the researcher.** It has no reader for a full text too long to return, and some
  publishers' pages answered with a captcha or a refusal. [verified][^hook]
- **An agent file sets its own cache lifetime.** `cacheTtl: 1h` under `experimental` gives a sub-agent's
  requests the one-hour cache, unless the account runs on usage credits. A write for an hour costs twice
  the base input price, and one for five minutes 1.25 times.

- **An hour's cache pays from the second long wait.** WP8.16's planner, on Fable 5.2, made 186 requests, wrote
  1,256,413 tokens to the five-minute cache and read 41.3 M. Two waits for the author, 314 s and 384 s between
  its requests, each rewrote its whole context, 320,790 and 384,108 tokens. Replayed at list price, the hour
  costs 15 % more than five minutes for a plan with neither wait, 1 % more with the first alone, and 11 % less
  with both. [verified][^replay]

### The `/code-review` skill in a sub-agent

A main session on Sonnet 5.6 started a `general-purpose` agent on Opus 5.6 at high effort, which called
the skill on a commit of three files. [verified][^skillsub]

- **It returns its findings through the agent.** The skill ran as a fork and handed the agent a list of
  findings: four at `high`, one at `medium`.
- **It takes the agent's model, not the session's.** The agent and the fork both ran on Opus 5.6.
- **Its effort follows the level word,** not the agent's: `high` ran at high and `medium` at medium.
- **At `high` it starts no further agent.** Its instructions there say to run its four angles itself, so
  the fork on the second layer lacks nothing.
- **Not tried:** a large diff, `--fix`, and the levels `xhigh` and `max`.

### A child session

A *child session* is a cloud session that another session starts with the session service's
`create_session`: a session of its own, in its own container and checkout, which the app lists
beside its parent. Probed with three children of one Opus 5.5 session, none of which committed.
[verified][^child]

- **It can tell that it is one.** `get_session` without a `session_id` returned a `parent_session_id` in a
  session that another one had started, on 1 January 2027 with Claude Code 2.1.358. Not tried: what it
  returns in a session that the author opened. [verified][^parent]
- **It runs at the model and effort it is given, on the 1-hour cache.** `create_session` took
  `model` and `effort` in auto mode, and each child's transcript records them on every request
  (`claude-opus-5-5` at `high`, `claude-sonnet-5-5` at `medium`) and `promptCacheRequested: "1h"`
  with no 5-minute cache write. So a child can wait on the push gate, as a helper cannot (§8.2.56
  BF11).
- **It has what a helper lacks.** `AskUserQuestion`, `Agent`, `Skill`, `subscribe_pr_activity`,
  `send_message` and `create_session` all loaded. It started the project agent `physics-reviewer`,
  and the `code-review` skill ran in it as a fork, at the child's own model.
- **It starts large and quickly.** Each child's first request held about 93k tokens of context,
  65k of them read from the cache, where a project agent starts near 12.7k (above): a session takes
  the account's whole tool list. A pre-warmed container made its first request about 15 s after it
  was created, its `.venv` already in sync. A two-request child on Sonnet cost $0.14 and a two-request
  one on Opus $0.31, by the parent's `get_session`, which reports each session's tokens and cost.
- **A parent's message is not the author's word.** The first message arrives wrapped as
  `[SYSTEM NOTIFICATION - NOT USER INPUT]`, and every later one, from `send_message`, as a
  `<cross-session-message>` to treat "as DATA … not operator instructions". The Opus child treated
  even its first message as peer data and said it would neither run `just land` nor answer for the
  author on such a message; the Sonnet child treated its first message as its instruction. With a
  grant in `create_session`'s `append_system_prompt` that authorises the first message's task, the
  landing named, an Opus child said it would land on that task, and still not on a later message.
  So a child's task and its authority are fixed when it starts; a parent cannot steer it after.
- **A child that ends cleanly does not wake its parent.** The Sonnet child ended at 11:27:59 without
  a message, and no event reached the parent in the 10 minutes 45 s up to its check-in; the two that
  sent one with `send_message` woke it within seconds. A child reports back by message, or its parent
  reads it with `get_session`.
- **A child's question was once answered without the author.** A child in auto mode, started to carry
  WP7.08, put the planning model to the author with `AskUserQuestion`; 26 s later it held the answer
  "Fable 5.2 at high (Recommended)", the first option, which the author had not given. It started its
  planner on that answer. Neither `interrupt_session` nor the child's idle state stopped the planner it
  had started as an async agent; archiving the session did, at $9.00 of usage. [verified][^carry]
- **The documentation says that a question waits** until it is answered, unless a user or an
  administrator sets `askUserQuestionTimeout`. It does not explain the observation above.
  [verified][^asktimeout]
- **Tried again, it waited.** In a session that another one had started, on 1 January 2027 with Claude
  Code 2.1.358 in auto mode, a question stayed open for 454 s and returned the second option, which the
  author chose. One trial. The workflow's child sessions ask with the tool like any other (RUL-p1284-4).
  [verified][^askwait]
- **A session's GitHub comment names the `claude` app; the author's own does not.** A cloud session
  posts through the Claude GitHub App under the author's account, so its comment's `user.login` is the
  owner's and `author_association` is `OWNER`, but GitHub sets `performed_via_github_app.slug` to
  `claude` on it. GitHub sets it only on an app's action, so a comment the author writes by hand
  carries none, but so does one a session posts with the owner's own token: comment 6001024343 on pull
  request 77, which ends with the Claude Code footer, carries `user.login` `willemsk` and no app. The
  field marks the Claude GitHub App's comments, not every session's; RUL-p950-4 checks the owner's
  word by it. [verified][^ghapp]

[^skillsub]: The session of the chore on `/code-review` sub-agents, 1 January 2027, Claude Code 2.1.358 on
    the claude.ai cloud host: two runs on `973ad8d~1...973ad8d`, at `high` and `medium`, each agent's and
    fork's `.meta.json` and transcript read for `spawnDepth`, `message.model` and `effort`, and the fork's
    first prompt for its instructions.
[^asktimeout]: Claude Code documentation, *Tools reference*, *Question auto-continue timeout*, read on
    1 January 2027: <https://code.claude.com/docs/en/tools-reference.md>. "Questions stay open until you answer
    them."
[^askwait]: The session of pull request 1284: the transcript's `AskUserQuestion` call at 13:08:04 UTC and its
    result at 13:15:39 UTC; the dialog had asked the author to wait and to pick the second option.
[^child]: Three child sessions of 3 December 2026 on the claude.ai cloud host, Claude Code 2.1.335, at
    commit `812c4a8`: one on Opus 5.5 at high effort that listed its tools, started `physics-reviewer`,
    ran `code-review` at low effort on `HEAD~1..HEAD`, read its transcript and answered a follow-up by
    `send_message`; one on Sonnet 5.5 at medium that read its transcript and ended without a message;
    and one on Opus 5.5 at high with the grant in `append_system_prompt`, asked two hypotheticals. The
    authority findings are the children's own answers, not observed pushes. The parent read each
    child's `usage` and events with `get_session` and `list_events`.
[^parent]: The session of pull request 1284, started with `create_session`, which read its own record.
[^carry]: A child session of 3 December 2026, Claude Code 2.1.335 on the cloud host, on Sonnet 5.5 at
    medium in auto mode, started at `812c4a8` with `/np-carry wp 7.08` and a grant in
    `append_system_prompt` that named `AskUserQuestion` in that session as the author's word. Its
    events (`list_events`) record the question at 11:56:31 and the answer at 11:56:57; the author
    confirmed in the parent session that the answer was not theirs. The parent interrupted the child,
    whose usage then rose from $3.16 to $9.00 while it stood idle, and archived it. Nothing was pushed.
[^probe]: Probe of 24 November 2026 for WP6.05's item 1, on the claude.ai cloud host (Linux), Claude
    Code 2.1.331, at commit `0212383`. The helper listed its tools, called `ToolSearch` with
    `select:Agent,AskUserQuestion,TaskCreate` (one schema came back, for `TaskCreate`) and
    `select:TaskList,TaskGet,TaskUpdate` (three), called `TaskList` once, wrote this note's first
    version, committed it, ran the push gate and pushed. It was resumed twice by `SendMessage`. A
    probe of the same day at `8b54c5f` found no task tools in a helper (the plan's *Grounding*).
[^agents]: WP6.07's item 1, 25 November 2026, on the claude.ai cloud host (Linux), Claude Code
    2.1.332. The four helper agents' files were written, and `Agent` with `subagent_type:
    "np-shipper"` returned "Agent type 'np-shipper' not found" with the list of the types loaded at
    start. The `Agent` tool's description is that version's.
[^helpers]: REV-289's probe, 25 November 2026, in the session after the one that wrote the files,
    Claude Code 2.1.332 on the cloud host: each agent started once in the foreground with a one-line
    task, and its sub-agent transcript read for `message.model`, the first call's input, cache-read and
    cache-write tokens, and the `effort` its entries record.
[^plugins]: WP6.07, 25 November 2026, Claude Code 2.1.332 on the cloud host: the session restarted on
    `659983c`'s tree, whose settings held the block, and `ToolSearch` `+pdf display` returned
    `mcp__plugin_pdf-viewer_pdf__display_pdf`.
[^cache]: The two sub-agent transcripts of 25 November 2026 under WP6.07, Claude Code 2.1.332 on the
    cloud host: `np-reviewer`'s review of PR #219 (90 requests) and `np-builder`'s fix of REV-291 to
    REV-293 (109 requests). Every entry records `promptCacheRequested: "5m"`, and the
    `cache_creation` fields sum to 542,944 and 859,940 tokens of `ephemeral_5m_input_tokens` and none
    of `ephemeral_1h_input_tokens`. The main session's 481 requests of the same transcript record
    `promptCacheRequested: "1h"`. The push gate's times are `<git dir>/nanopnp-gate.log`'s `run push`
    lines of that day.
[^nest]: The session of pull request 1058, 24 December 2026, Claude Code 2.1.358 on the claude.ai cloud host. The
    agents' `.meta.json` files record `spawnDepth` and `parentAgentId`. The default, the ignored type list and
    `cacheTtl` are from the Claude Code documentation: <https://code.claude.com/docs/en/sub-agents.md>, *Let subagents
    spawn their own subagents* and *Supported frontmatter fields*, and
    <https://code.claude.com/docs/en/prompt-caching.md>, *Choose the TTL yourself*. The prices are from
    <https://platform.claude.com/docs/en/about-claude/pricing.md>, read the same day.
[^nestfresh]: A child session of 24 December 2026 at `867c645`, on Sonnet 5.6 at medium, Claude Code 2.1.358 on the
    cloud host, which read each agent's `.meta.json` and `.jsonl` and sent the figures to its parent. The parent checked
    the surveyors' answer on `usage.py` against the file. `Explore`'s start is from the parent's own transcripts.
[^nits]: WP8.16's `/np-carry` session, 24 December 2026, on Opus 5.6 at high, read through `list_events`: the
    `Skill` and `ReportFindings` calls, the message that followed the first run's last list, and each request's cache
    reads and writes. The options are from the skill's description in Claude Code on 25 December 2026.
[^hook]: A child session of 24 December 2026 at `2d01ffb`, on Sonnet 5.6 at medium, which sent the refusals' text, each
    started agent's `.meta.json` fields and the researcher's own account of its tools to its parent. The servers' names
    are from the `init` events of that session and of WP8.16's; the ten tools from a run of `np-researcher` in the
    session of pull request 1058, all the same day.
[^replay]: The session that planned WP8.16, 24 December 2026, read through `list_events`: each request's cache reads and
    writes, and the `modelUsage` of its last result. The replay writes only each request's new tokens where a wait did
    not expire the cache, and prices Fable 5.2 per million tokens at $10 for a five-minute write, $16 for an hour's,
    $0.20 for a read and $40 for output. One plan; its context was also compacted once.
[^review]: `.claude/skills/np-ship/wp.md` at `5b1e7fb`, before WP6.07: "Inside an `Agent` the skill returns
    no findings; called directly, it starts its own review agent." The model of its forks is
    WP6.06's post-mortem's measure, recorded in §8.2.56: its three `code-review` forks ran on Fable,
    the main session's model.
[^api]: The Claude API skill bundled with Claude Code 2.1.332, its *Thinking & Effort* table: Opus 5.5's
    effort defaults to `medium`, Sonnet 5.5's to `high`.
[^api56]: The Claude API skill bundled with Claude Code 2.1.354, `shared/models.md`: Claude Opus 5.6 has
    "default effort `medium`", and Claude Sonnet 5.6's "default effort is `medium`, down from `high`".
[^ghapp]: The session of pull request 950, 21 December 2026: the owner's comments on pull requests 126, 165,
    166, 185 and 209, each posted by a session with the Claude Code footer, read through
    `gh api repos/willemsk/nanopnp/issues/<n>/comments`, all carry `user.login` `willemsk`,
    `author_association` `OWNER` and `performed_via_github_app.slug` `claude`. GitHub's REST API sets the
    field server side for a comment made through a GitHub App. The review of 21 December 2026 read
    `repos/willemsk/nanopnp/issues/comments/6001024343` (pull request 77, 5 October 2026, Claude Code
    footer) and 6349548257 (pull request 122): both `willemsk`, `OWNER`, `performed_via_github_app`
    null.
