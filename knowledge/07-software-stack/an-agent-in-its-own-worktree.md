---
type: Library Behaviour
title: An agent in its own worktree
description: What an agent that the Agent tool starts with worktree isolation gets on the cloud host, what it lacks until it syncs the environment, and what two commit gates cost when they run at once, which sets how many lanes a build may run.
tags:
- software
- library-behaviour
- workflow
sources:
- id: lanes-chore
  resource: .claude/workflow/lanes.md
  title: The lanes of a build
generated:
  by: claude-code/0.8.0-alpha.10
  at: '2026-12-04T00:00:00Z'
tested_with:
  claude-code: 2.1.336
---

## An agent in its own worktree

A build may run two groups of work items at once, each in an agent of its own copy of the repository
(`.claude/workflow/lanes.md`; `SPECIFICATION.md` §8.4.4). The `Agent` tool's `isolation: "worktree"`
gives that copy. Probed with two `general-purpose` agents started together in the background, and the
commit gate run on their trees. [verified][^probe]

### What the agent gets

- **A worktree of the session's commit.** Each agent ran in
  `<checkout>/.claude/worktrees/agent-<id>`, on a new branch `worktree-agent-<id>` at `18360d6`,
  with the main checkout's `.git` as its common directory. That commit was both the main session's
  `HEAD` and `origin/main`, so the probe does not tell which of the two a worktree starts from: a
  lane worker resets to the base its prompt names. `.gitignore` ignores
  `.claude/worktrees/`, so the main checkout's ruff, mypy and pytest do not read it.
- **The commit gate, on its own tree.** A `git commit` in the worktree ran `.claude/hooks/gate.sh`,
  which gated the worktree's tree, not the main checkout's, and wrote its line to the worktree's own
  `<git dir>/nanopnp-gate.log` (the payload's `cwd`, as WP32 made it).
- **Its own `src/`.** `uv run python -c "import nanopnp"` imported the worktree's
  `src/nanopnp/__init__.py`, from a `.venv` in the worktree.
- **A guard on its git commands.** A compound shell command that holds `git` and a command
  substitution was refused as "too complex to verify"; plain git commands ran.

### What it lacks

- **The extras.** A fresh worktree has no `.venv`. Its first `uv run` built one without the extras,
  and the gate failed at collection on `ModuleNotFoundError: No module named 'shapely'`. After
  `uv sync --all-extras --frozen`, which took 0.7 s from the warm cache, the gate passed. So a worker
  syncs first.
- **A clean-up.** A worktree whose agent changed a file is kept, locked, with its branch: the main
  session removes it with `git worktree remove --force --force`, as git 2.43 refuses a locked
  worktree one `--force`, and `git branch -D` once its commits are taken.
  Two worktrees with their environments took about 2 GB of the session's disk; most of each `.venv`
  is linked from uv's cache.

### The ignored files it needs

A worktree holds only tracked files. Of the ignored ones, two matter to a builder: the `.venv`,
which `uv sync --all-extras --frozen` makes in about a second, and the workbench's built front end,
`src/nanopnp/gui/workbench/static/`, which browser tests load and `uv run just web` builds in 15 s
with no `node_modules` and 5 s with them. A copy would be larger and could be stale: the `.venv`
is about 1.5 GB and `web/node_modules` with `examples/plugin/node_modules` about 560 MB. The push
gate, `gate.sh run`, builds the front end itself, so a land tests the current `web/` whatever a
worktree built. Claude Code can copy listed ignored files into the worktrees it makes, through a
`.worktreeinclude` file at the project's root; the project lists none. [verified][^web]

### Foreground is not assured

The session that reviewed the lanes' chore started the project agent `np-reviewer` twice: once with no `run_in_background`,
and once with `run_in_background: false` and `effort: "medium"`. Both came back at once as
"Async agent launched successfully", and their replies arrived later as messages. So a session that
starts two lane workers waits for both completion notices before it joins. [verified][^bg]

### Two commit gates at once

The commit gate's development selection, Tier 1 with `-n auto` on the host's 4 cores, took **233 s**
alone and **383 s and 409 s** when two worktrees ran it at the same time: 1.6 to 1.8 times as long.
The tests share the cores, so lanes save little of the gates' time; what they save is the agents' own
working time between gates. A third lane would slow each gate further, so a build runs at most two
(RUL-p722-3).

[^bg]: The `Agent` calls of 4 December 2026 that reviewed pull request 722, Claude Code 2.1.336 on
    the cloud host, in auto mode: the tool's result for each was an async launch with an output
    file, and each reply came back as the agent's hand-back message.
[^probe]: Two agents of 4 December 2026 on the claude.ai cloud host (Linux, 4 cores, 15 GB), Claude
    Code 2.1.336, on Haiku 5.5, started in one message with `isolation: "worktree"` at commit
    `18360d6`. Each listed its worktree, tried a Markdown commit (refused at the gate's `pytest
    (records)` for want of `shapely`) and imported `nanopnp`. The gate's times are the worktrees'
    `nanopnp-gate.log` `hook development` lines, from `gate.sh` fed a commit payload whose `cwd` was
    each worktree, after `uv sync --all-extras --frozen` and a one-line change to
    `src/nanopnp/__init__.py`: one run alone, then the two together.
[^web]: Timed on 10 December 2026 on the claude.ai cloud host (Linux, 4 cores), Node 22.23.5:
    `uv run just web` in the main checkout with no `node_modules`, then again; `du -sh` of the
    folders. `.worktreeinclude`: the Claude Code documentation's page on worktrees,
    <https://code.claude.com/docs/en/worktrees.md>, *Copy gitignored files into worktrees*, which
    names subagent worktrees (`isolation: "worktree"`) among those it applies to.
