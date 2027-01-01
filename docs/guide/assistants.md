# AI assistants

An AI assistant, such as Claude Code or Codex, can work on a [workbench project](workbench.md) with
you. It can read the project, compare runs, change models and studies, and say what a run would
build. With your approval, it can also run studies. `nanopnp` offers two ways to do this, and you can use both:

| | The skill | The server |
|---|---|---|
| What it is | A text file that teaches an assistant the `nanopnp` commands | A program that offers one project's actions to an assistant |
| What the assistant needs | A terminal | Support for the [Model Context Protocol](https://modelcontextprotocol.io) (MCP) |
| Extra to install | None | `mcp` |
| Can start a solve | Yes, with `nanopnp project run` | Yes, after you approve it and within your budget |
| Record of actions | None | One line for each action, in the project |

!!! warning "Keep a copy of your project"
    An assistant can delete studies, models, and stored results. **A deletion is final:** neither
    `nanopnp` nor the workbench's *Undo* can bring anything back. Keep your projects in git or in a
    backup before you let an assistant change them.

This page is about assistants that run in a program of their own. The workbench also has
[an assistant built in](workbench/assistant.md), which uses an AI service that you choose.

## The skill

The skill follows the [Agent Skills](https://agentskills.io) format. It teaches an assistant the
[project commands](running.md#projects-from-a-terminal), the exit codes, and the
[trust summary](running.md#trust-summary). It also tells the assistant to quote only numbers that a
command printed, and to ask you before it solves, deletes, or downloads anything.

Run `nanopnp agent skill` to list the folders where assistant programs look for skills, and what
each one holds. Add an option to copy the skill into one of them:

```console
$ nanopnp agent skill --claude
$ nanopnp agent skill --agents --user
$ nanopnp agent skill --to path/to/skills
```

| Option | Where the skill goes |
|---|---|
| `--claude` | `.claude/skills/nanopnp`, for Claude Code |
| `--agents` | `.agents/skills/nanopnp`, for Codex, Gemini CLI, Antigravity, and Cursor |
| `--to <folder>` | A folder `nanopnp` inside the folder that you name |

`--claude` and `--agents` start from the working folder. Add `--user` to start from your home folder
instead, so that the skill is available in all of your projects.

After you update `nanopnp`, run the same command again. If the copy differs from the new skill, the
command leaves it unchanged and exits with code `3`; add `--force` to replace it.

## The server

`nanopnp agent serve` serves a single project over standard input and output. It opens no network
port and downloads nothing, and it starts a solve only [after you approve it](#solves). It needs the `mcp` extra, which you install like any
other [optional extra](../getting-started.md#optional-extras).

You do not run the command yourself. Instead, tell your assistant's program how to start it. In
Claude Code, for example:

```console
$ claude mcp add nanopnp -- nanopnp agent serve /path/to/my-project
```

Many other programs read a JSON file with an entry like this one. The documentation of your program
gives the name and place of the file:

```json
{
  "mcpServers": {
    "nanopnp": {
      "command": "nanopnp",
      "args": ["agent", "serve", "/path/to/my-project"]
    }
  }
}
```

If the program cannot find `nanopnp`, give the full path of the command. To work on several
projects, add one entry with its own name for each of them.

The server also offers the skill to programs that can take a skill from a server.

### Actions

| Group | What the assistant can do |
|---|---|
| Read | List the project; read studies, models, runs, sweeps, the results file, and your model library; compare two runs; forecast a run; see what a clean-up would delete |
| Studies and models | Set and reset values; make, duplicate, and rename studies and models; make linked copies of models; copy models from your library and save models to it |
| Inputs and results | Add input files and measured data; change definitions, probes, cuts, and plot groups; export figures, data, and the whole project; write a [notebook of chosen runs](python.md#a-plot-groups-numbers-and-figure) |
| Window and plugins | Open and close items, change the window's layout and the project's settings, and change the items of installed plugins |
| Solve | Run a study, its sweep, or its mesh check; rebuild a run whose stored solve was deleted; follow and cancel its own solves |
| Delete | Delete studies, models, and plugin items; clear stored results and the runs of deleted studies |

A change of a study or a model passes the same checks as in the workbench, and an invalid value is
rejected without changing the file. Each change is saved at once, and an open workbench shows it.

The server marks each action either as read-only or as one that can destroy data. A program can use
these marks to decide when to ask for your approval, but it is free to ignore them. Check your
program's settings before you let it act without asking.

### Files outside the project

**The server is not confined to the project folder.** An action that takes a file path reads or
writes that file wherever it is, with your own permissions:

- An export replaces an existing file of the same name without asking.
- Saving a model to your library changes the library that all your projects share.
- A relative path starts from the project folder, and `~` stands for your home folder.

### Solves

An assistant can ask the server to run a study, a sweep, or a mesh check, or to rebuild a run whose
stored solve was deleted. Nothing starts until you have done two things: set a budget, and approved
that solve.

**The budget** is a total time and a number of solves. Set both for each project, either
[in the workbench](#requests-in-the-workbench) or in a terminal:

```console
$ nanopnp agent budget my-project --time-limit 2h --solves 10
```

- A sweep or a mesh check counts one solve for each of its points. A solve counts once it has
  started, even if it then fails or you cancel it.
- A solve that is still running when the time is used up is stopped and leaves no run. A sweep keeps
  the points that finished.
- The budget lasts until it is used up, also when the assistant's program starts again. Setting it
  again starts from zero. If the assistant's server is running a solve then, a shorter time also stops
  that solve sooner, but a longer time does not extend it. Solves in the workbench's queue take the
  new time in both cases.
- Run the command with no option to see what is spent and what is left. Add `--clear` to remove the
  budget, which also stops a running solve.
- The budget is stored in your own settings folder and not in the project. The server gives the
  assistant no action that sets it, and the command changes it only from a terminal. If you move
  the project, set the budget again.

**The question** appears in the assistant's program. It names the study, the stages that the run
builds and reuses, the time that they took before, the number of solves that it counts, and what is
left of your budget. Accept it to start the solve. If you decline it, close it, or leave it
unanswered for an hour, nothing starts. Your approval holds for the study as it was when you were
asked: if the study or one of its input files changes before the solve starts, nothing is solved.

If the program cannot show questions, nothing starts. The request then
[waits for you in the workbench](#requests-in-the-workbench). If no open workbench shows it, the
assistant also gives you a command to run yourself.

!!! warning "Programs that answer for you"
    Some programs can answer a server's question automatically, for example with a hook in Claude
    Code. `nanopnp` cannot tell such an answer from yours. If you use one, exclude this server from
    it. Your budget still applies.

The assistant can follow its solves and cancel them. **A solve that the server runs ends when the
assistant's program closes.** For a long solve, start the run in the workbench or in a terminal.

These limits do not apply to an assistant that has a terminal. It can use `nanopnp project run`,
which the skill teaches it to do only after you agree to the forecast and to a
[time limit](running.md#projects-from-a-terminal). Your program's own permissions decide whether it
may.

### Requests in the workbench

A request that waits is stored in the project. It stays there until you answer it or the assistant
withdraws it, even after the assistant's program has closed. An open workbench shows a notice within
about a second, and a workbench that you open later shows it when it opens the project.

You can answer in two places:

- **The dialog** opens from *Answer* in the notice, or from *File → Assistant's requests…*. It shows
  each request in full: who asked and when, the stages that the run builds and reuses, the time that
  they took before, and the number of solves that it counts.
- **The *Requests* tab** of the bottom panel shows one short row for each request. *Details…* opens
  that request in the dialog.

In both places, *Approve* adds the run to the workbench's queue, and *Decline* removes the request.
*Approve* is disabled while the budget does not cover the request, and the reason stands beside it.
A warning (▲) shows when the estimated time is longer than the time that is left. You can still
approve the request, but the budget stops the solve when its time is used up.
You can set or clear the budget in the same place, also when no request waits. If solves run on the
budget, the workbench asks before it clears it, because clearing it stops them.

- The workbench works out the forecast from the study as it is now, not as it was when the assistant
  asked. If the study changes again before you approve, nothing is queued, and you see the new
  forecast.
- An approved run continues after the assistant's program closes. It ends if you stop it in the queue
  or stop the workbench, or when the time of the budget is used up. When the budget stops a run, a
  notice and the *Log* tab tell you which run it was and why.
- If several approved runs solve at the same time, the time of each one counts.
- The server and the workbench cannot use a project's budget at the same time. Wait until the solves
  of the other one have ended.

If you run the command that the assistant gave you, the request still waits. Decline it afterwards.

## The record of actions

The server writes one line for each action to `agent/actions.jsonl` in the project folder, including
actions that were refused or that failed. Print the record with:

```console
$ nanopnp agent record my-project
```

Each line gives the time, the assistant's program, the action with its arguments, the item that it
changed where the arguments do not name it, and the outcome. The outcome `asked` marks a call that
ended while a question to you was open or its request still waited in the workbench. Your answer has
its own line, also when you approve or decline a request in the workbench.
For a change of a study's or a model's value, it also gives the earlier value, so that you can set it
back by hand; for a change of the window or of a model's layers, it gives only the new one. For a
deletion, it names what was deleted. Every path outside the project is listed. The printed text
shortens long values; add `--json` to print the lines in full, as they are stored.

If the server cannot open the record, it refuses the action. If it can open the record but then fails to
write the line, for example because the disk is full, the action is already done and stays done. The
answer to the assistant says so, and the record has no line for that action. The commands that an
assistant runs in a terminal, with or without the skill, also leave no line in the record.

**An exported project carries the record.** The copy that `nanopnp project export` writes includes
`agent/actions.jsonl` unchanged. Anyone who receives the copy can read what the assistant did, when,
and with which program, including the paths of files outside the project. Delete the file from the
copy if you do not want to share it.

## Privacy

`nanopnp` itself sends nothing to an AI service. Your assistant's program does: whatever it reads from
the project, through the server or through a command, may go to the company that runs the assistant.
Check that company's terms before you open unpublished structures or results.

A project from someone else may contain text that misleads an assistant. Review what the assistant
wants to do in such a project before you approve it.
