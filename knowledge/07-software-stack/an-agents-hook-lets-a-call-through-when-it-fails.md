---
type: Software
title: An agent's hook lets a call through when it fails
description: A PreToolUse hook that crashes, is missing, answers nothing or runs past its timeout lets the tool call through in Antigravity, and in Claude Code any exit but 0 and 2 does; Claude Code also skips a project agent's own hooks in a folder that is not trusted. A guard therefore needs a wrapper that turns every failure into a refusal, and a check that it ran at all.
tags:
- claude-code
- antigravity
- hooks
sources:
- id: claude-hooks
  resource: https://code.claude.com/docs/en/hooks
  title: Claude Code documentation, hooks, the exit codes and PreToolUse
- id: claude-agents
  resource: https://code.claude.com/docs/en/sub-agents
  title: Claude Code documentation, sub-agents, hooks in an agent's front matter
- id: antigravity-hooks
  resource: https://antigravity.google/docs/hooks
  title: Antigravity documentation, hooks, timeouts and failure behaviour
- id: guard
  resource: tools/qa-agent/guard.sh
  title: The QA agent's guard
generated:
  by: claude-code/2.1.354
  at: '2026-12-21T00:00:00Z'
verified:
- by: process:tests/tier1/gui/test_gui_qa_agent_side.py::test_a_guard_that_fails_in_any_way_refuses_the_call_in_each_home
  at: '2026-12-21T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_qa_agent_side.py::test_a_missing_or_broken_guard_never_holds_up_another_agent_or_session
  at: '2026-12-21T00:00:00Z'
---

## An agent's hook lets a call through when it fails

Read on 21 December 2026, in the documentation the sources name:

- **Antigravity** logs and ignores every failure of a workspace hook, a missing program, an exit other
  than 0, a timeout and an answer it cannot read among them, and goes on as if the hook had said
  nothing. A guard refuses only by exiting 0 with `{"decision": "deny"}`.
- **Claude Code** blocks on an exit of 2, or on an exit of 0 with a `deny` in its JSON. Any other exit,
  an exit of 0 with JSON it cannot read, and a timeout (600 s unless the hook sets its own), lets the
  call go on. From 2.1.295 a hook's `onFailure` settles it instead: `block` refuses the call on any of
  these failures, and `continue` lets it go on.
- **Claude Code on Windows without Git Bash** runs a shell-form hook in PowerShell, and there a
  `PreToolUse` hook that fails with `onFailure` unset refuses the call.
- **Claude Code** runs the hooks in a project agent's front matter only where the folder's trust
  dialog was accepted, and a `-p` session does not count as trusted. The agent still runs, without
  them. The hooks of the project's settings run inside sub-agents too, and their payload names the
  agent in `agent_type`.
- **Antigravity** does not say whether hooks that an agent's front matter names run for that agent
  alone, nor whether a workspace's hooks run in a sub-agent.

In a cloud session of Claude Code 2.1.354 the front matter's hook of the agent `np-qa` did not run, and
the same guard in `.claude/settings.json` did, in the agent and with `agent_type` in its payload.

### A wrapper turns each failure into a refusal, and the guarded program checks that it was guarded **[tested: tests/tier1/gui/test_gui_qa_agent_side.py::test_a_guard_that_fails_in_any_way_refuses_the_call_in_each_home]** {#a-wrapper-turns-each-failure-into-a-refusal}

`guard.sh` runs the decision with a deadline of its own, below the hook's, and answers with a refusal
where the decision crashed, said nothing or was not in time. None of that helps where the hook is never
started, so the guard leaves a mark for each command it lets through, and the agent's one program does
nothing without it.

### A project hook on every tool must never exit 2 by accident **[tested: tests/tier1/gui/test_gui_qa_agent_side.py::test_a_missing_or_broken_guard_never_holds_up_another_agent_or_session]** {#a-project-hook-must-never-exit-2-by-accident}

A shell exits 2 for a script that is missing or that it cannot parse, and Claude Code reads an exit of 2
as a refusal. A hook in the project's settings that matches every tool would then refuse every call of
every session, the one that would repair it among them: after a switch to a branch without the script,
or while a conflict marks it. The settings end such a command with `|| exit 1`. On Windows
without Git Bash an exit of 1 refuses too, unless the hook sets `"onFailure": "continue"`, as this
one does. The guarded agent's calls then go on as well, under the session's own permissions, and only
the mark its program asks for still binds it. `block` is no use on such a hook: it would refuse every
session's calls, and not the guarded agent's alone.
