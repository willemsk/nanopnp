---
name: nanopnp
description: Read, compare, change, forecast and run simulations of the ionic current and the flow through a biological nanopore with the nanopnp command line. Use it when the user asks about a nanopnp project, a case file, a study, a run, a sweep, a pore's current, conductance, selectivity or electro-osmotic flow, or how far to trust such a result.
license: BSD-3-Clause
---

# nanopnp

nanopnp computes the ionic current and the flow through a nanopore. It solves the
Poisson-Nernst-Planck and Navier-Stokes equations around the pore's axis, in a steady state. The
user keeps the work in a project: a folder of models, studies, runs and results.

If a program has connected you to nanopnp's own server, use its actions to read and change the
project and to solve in it (*Solve through the server*, below). They take the same names of items.
Use the commands below in a terminal, where you have no server.

## Rules

1. **Give a number only as a command printed it, with its unit.** Never estimate, complete or
   recall one. If no command gives the number, say so.
2. **Say how far to trust a run's numbers.** Beside them, give what its trust summary says. *Not
   measured* does not mean *passed*.
3. **Ask before you solve.** Run `nanopnp project forecast`, tell the user what the run builds and
   how long that took before, and wait for a yes. Say so where there is no estimate. Then run it
   with `--time-limit`, and use the limit that the user agreed to.
4. **Ask before you delete.** A deletion is final: nothing in nanopnp brings back what it takes.
   Tell the user what will go first.
5. **Ask before you download.** `nanopnp project fetch` is the one command here that reaches
   another computer.
6. **A change is saved at once.** The workbench's *Undo* does not take it back. Read the value
   before you change it, and tell the user the old one and the new one.

## Read a project

```console
nanopnp project list my-project
nanopnp project get my-project study/tube
nanopnp project get my-project study/tube boundary_conditions.bias_V
nanopnp project get my-project physics/tube
```

- `list` prints the models, the studies with their runs, the newest first, the sweeps and the
  problems. A run is *out of date* where its models have changed since.
- Under a study's runs, *now* names the newest run of the study as it is now, or says that there is
  none. With `--json`, and through the server, this is `standing`. A value set on the study itself
  leaves an earlier run *up to date with its models*, but that run is no longer of the study as it
  is. Give the numbers of any run other than *now* only as those of an earlier version.
- *Now* covers single runs, not sweeps. With a sweep's numbers, tell the user that nothing shows
  whether the study has changed since.
- `get` prints each value of a study with its unit and the model that owns it. For a model, it
  prints the values away from their defaults.
- Name a study as `study/<name>`, and a model as `molecular/<name>`, `continuum/<name>` or
  `physics/<name>`. The molecular model holds the pore, the continuum model the mesh, and the
  physics model the electrolyte and the applied voltage.

Every command takes `--json`, which prints one JSON object in place of the text. Read that form
when you need a value to its last digit. Messages and progress go to the error stream.

## Change a value

```console
nanopnp project set my-project study/tube boundary_conditions.bias_V 0.1
nanopnp project set my-project study/tube boundary_conditions.bias_V -- -2e-2
nanopnp project set my-project study/tube boundary_conditions.bias_V --reset
nanopnp project set my-project study/tube variables.salt 0.15 --unit mol/L
nanopnp project set my-project study/tube variables.half --expression "salt / 2" --unit mol/L
nanopnp project set my-project study/tube models.physics other-salt
```

- A value set on a study counts for that study alone. A value set on a model counts for each study
  that reads the model. `nanopnp model users my-project physics tube` shows which those are.
- `--reset` gives a study its model's value back, and a model the default.
- A list is one value: give the whole list, as YAML writes it.
- A value that is not valid is refused, and the file stays as it was. A change that gives the
  project a new problem is saved, and the command prints the problem: tell the user.

## Run a study

```console
nanopnp project forecast my-project tube
nanopnp project run my-project tube --time-limit 30min
```

- `forecast` says which stages a run builds and which it takes from the store, and how long the
  same stages took before. It solves nothing. Where nothing is left to build, the run is quick.
- `run` ends when the solve does, and prints the run. The limit is a number with `s`, `min` or `h`,
  and counts everything from the start of the command.
- A run that reaches its limit leaves no run folder. The stages that finished stay in the store, so
  the next run continues from them. Ask the user before you start it again with a longer limit.

A sweep solves the study at several values, and a mesh check solves it on its own mesh and on
three finer ones, to estimate the error that the mesh brings:

```console
nanopnp project forecast my-project tube --sweep
nanopnp project run my-project tube --sweep --time-limit 2h
nanopnp project forecast my-project tube --mesh-check
nanopnp project run my-project tube --mesh-check --time-limit 2h
```

A sweep costs one run for each of its points, and a mesh check about eight to twelve runs. The
forecast of a mesh check gives no time. The points that finished before the limit are kept.

## Solve through the server

The server's `run_study` starts a run, a sweep or a mesh check, and its `rebuild_run` solves a run
again whose stored solve was removed.

- **The user is asked by the server, in your program.** The question states the forecast and the
  budget. Only the user's own answer starts the solve. A yes that they gave you in the chat starts
  nothing, so tell them that a question will come.
- **A no stands** until the user asks for the solve again. Do not start it in another way, such as
  in a terminal.
- **The user sets a budget first:** a total time and a number of solves, with
  `nanopnp agent budget` in a terminal of their own. A sweep or a mesh check counts each of its
  points. You cannot set the budget, so do not try to. Where it is missing or used up, tell the
  user what the refusal says.
- **The call returns as the solve starts.** Go on with other work, and look at `read_solves` now and
  then. Do not wait in a loop. `cancel_solve` stops a solve.
- **A solve ends when your program ends the server.** For a long one, give the user the command of
  *Run a study* above.
- **Where your program cannot show the question,** nothing starts, and the state is `waiting`. The
  request stays in the project until the user approves or declines it in the workbench, days later
  too. Tell the user that it waits there. If the answer holds a command, give it to the user as
  well, and do not run it yourself. `read_solves` says what became of the request, and
  `cancel_solve` withdraws one that is no longer wanted.

## Read and compare runs

`nanopnp project list` prints each run's folder, below the project folder.

```console
nanopnp inspect my-project/runs/tube/0ae439f2320a
nanopnp inspect my-project/runs/tube/0ae439f2320a --section trust
nanopnp inspect my-project/runs/tube/0ae439f2320a my-project/runs/tube/7c1d5b90e4f8
```

With two runs, `inspect` prints the inputs that differ, and each quantity side by side with the
relative difference. A quantity's name ends in its unit, where it has one: `current_A` is in
ampere, `conductance_S` in siemens and `eof_m3_s` in cubic metres per second.

A run records only what its case lists under `outputs`. To learn what the pore holds inside, add
`pore_averages` (each ion's mean concentration), `pore_charge` (the ions' charge, beside the wall and
beyond it) or `pore_potential` (the potential averaged over each cross-section) to that list.
`water_conductance` gives the water flow over the applied voltage.

## The trust summary

Seven lines end the text of a run. They repeat what the run's record holds and judge nothing.

| Line | What it says |
|---|---|
| `current routes` | How far two independent calculations of the current differ |
| `charge` | The pore's fixed charge on the grid and on the mesh, against the net charge declared |
| `azimuthal variance` | The largest variation around the pore's axis that the averaging took away |
| `deviations` | The switches that are set away from the validated defaults |
| `unverified terms` | The terms of the equations that no analytic test covers |
| `mesh error` | The error bars of a mesh check of the same solve |
| `class` | Whether the run lies in the validated range. No run is classed yet |

*Not measured* means that the record holds no such evidence, and the line gives the reason. For
example, a run has a mesh error only after a mesh check. Name what was not measured, and never
count it as a check that passed.

## Exit codes

| Code | Meaning | What to do |
|---|---|---|
| 0 | The command succeeded | |
| 1 | An unexpected failure | Run it again with `--traceback`, and show the user the output |
| 2 | The command line was wrong | Correct it; `--help` after any command lists what it takes |
| 3 | An input or a value was refused | Correct what the message names. A retry fails in the same way |
| 4 | A numerical check stopped the run | Tell the user the quantity and the place that the message names |
| 5 | The solver did not converge | Suggest a step from a voltage or a salt concentration that converges |
| 130 | Cancelled, or stopped at the time limit | Ask the user how to go on |

Never change a tolerance, a switch or a check to make a refused run pass, unless the user asks for
that change and knows what it does.

## Commands that delete or overwrite

```console
nanopnp model tidy my-project
nanopnp store prune --store my-project/store
```

Each of these only lists what would go. `nanopnp model tidy my-project --yes` deletes the models
that nothing uses, and `nanopnp store prune --store my-project/store --remove` deletes the stored
results of an older version of nanopnp. Show the user the list, and add the option only after a yes.

`nanopnp project figure` and `nanopnp project data` write to the file that `--out` names, over any
file that stands there.
