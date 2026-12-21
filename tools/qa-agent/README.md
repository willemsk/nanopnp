# The QA agent

An exploratory agent that walks the browser workbench like a scientist, through six scenarios,
grades each one, and files what it finds as Comment Mode bundles. It changes nothing in the
repository. A second skill turns what it filed into fixes and tests.

It is for people developing nanopnp, and runs in Claude Code and in Antigravity on Linux and macOS.

## Running it

Build the workbench and Comment Mode once with `uv run just web`. Then, in a session of either
program opened in this folder:

- `/np-qa` walks all six scenarios, and `/np-qa 03 05` the ones named.
- `/np-triage` sorts the bundles, confirms each finding, and takes it through the project's own
  doors: a package in flight, a chore, or a review item.

Leave the checkout alone while a pass runs: any change to the working tree fails the run.

Claude Code finds an agent that a pull added when a session starts. The browser is the one the
browser tests use: install it once with `uv run playwright install chromium`, or name one in
`NANOPNP_CHROMIUM`. Start the program from a shell that does not set `UV_LOCKED`, which `uv` refuses
beside the `--frozen` of the driver's command.

## What a run leaves

Runs go beside the bundles, under `$NANOPNP_FEEDBACK` or else `.nanopnp/feedback/`:

```text
.nanopnp/feedback/
├── qa-20261221-143000/
│   ├── SUMMARY.md             # the grades, the notes and links to the bundles
│   ├── summary.json           # the same, for a program
│   ├── run.json               # the scenarios asked for, and the working tree at the start
│   └── 03-region-and-mesh/    # its project, pictures, logs, problems and grade
└── 20261221-143210-qa-03-region-and-mesh/    # what it filed: a Comment Mode bundle
```

`uv run just clean-feedback` removes them with the other bundles.

## The rubric

| Tier | What it asks | A failure |
|---|---|---|
| Functional | Does the walk work, with no error logged? | fails the scenario |
| Physical | Does the screen agree with the run's own record, with the right signs and units? | fails the scenario |
| Look | Is everything legible, labelled and told plainly? | warns |

The driver refuses a functional pass where the page logged an error or a request failed.

## What keeps it read-only

1. **It has no tool that writes.** Its tools read files and run a command.
2. **The guard** (`guard.sh`, `guard.py`) is a `PreToolUse` hook that lets through reading and one
   command, the driver, and refuses everything else, commands joined to the driver's among them.
   Both programs let a call through when a hook fails, so the wrapper answers every failure with a
   refusal: a crash, no answer, a missing `uv`, or a deadline passed. In Claude Code the hook is in
   `.claude/settings.json`, since an agent's own hooks are skipped in a folder that is not trusted.
   It therefore starts for every call of every session, and ends at once, in about 3 ms, for any
   agent but `np-qa`. The driver's command runs without a prompt. Where Claude Code cannot start the
   wrapper at all, because the file is missing or on Windows without Git Bash, the call goes on under
   the session's own permissions: refusing it would stop every other session too. The guard then does
   not bind the agent's tools, and the third check still stops the pass.
3. **The driver checks that the guard ran.** The guard leaves a mark for each command it lets
   through, and the driver does nothing without it. A session that skips the hook cannot run it.
4. **The browser runs no code.** The workbench's console runs Python, and *Open in Marimo* starts a
   server that does, with all that you may do yourself. The driver's browser refuses both requests,
   so that no command the guard lets through can run code.
5. **The working tree is compared.** The driver records the commit and every changed or untracked
   file before and after, and a difference fails the run and names the files.

The bounds hold what the agent does by itself. The workbench it drives can write a project to any
folder its user can, so the agent's instructions forbid it to save outside the scenario's own, and
the fifth check catches a write into the checkout that git does not ignore. The browser resolves no
name but the loopback address, while the workbench itself can still download a structure from the
Protein Data Bank by its ID.

In Antigravity, whether an agent's own hooks run for it alone is not documented, and this home has
not been run yet. The third check covers it: if the hook does not run, no pass starts.

## Layout

| File | Purpose |
|---|---|
| `agent.md` | The agent's instructions, for both programs |
| `run.md`, `triage.md` | The steps of `/np-qa` and `/np-triage`, for both programs |
| `scenarios/` | The six scenarios; the front matter names what each opens |
| `qa.py` | The driver: runs, grades, the working tree and the report |
| `session.py` | A scenario's workbench and browser, held between the driver's commands |
| `guard.sh`, `guard.py` | The hook |

`.claude/` and `.agents/` hold only what each program needs to find these: the agent's front matter
and hook, and the two skills. Each points here, so the instructions are written once. The tests are
`tests/tier1/gui/test_gui_qa_agent_side.py` and `tests/gui/frame/test_gui_qa_agent.py`.
