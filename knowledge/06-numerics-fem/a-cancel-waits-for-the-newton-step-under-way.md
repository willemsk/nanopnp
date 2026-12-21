---
type: Numerics
title: A cancel waits for the Newton step under way
description: How long a cancelled solve takes to stop. The solve checks its cancel once per Newton step, so a cancel waits for the rest of the step under way; on the 16,562-cell tube a step takes up to 8 s on one thread and 5 s on four, and at 10^6 unknowns a factorisation alone takes 29 to 33 s. The workbench ends a child still running 5 s after its cancel.
tags:
- numerics
- workbench
- cancellation
sources:
- id: speed-up-record
  resource: docs/project/speed-up.json
  title: The speed-up harness's record, the whole solve's factorisation
- id: ver-43
  resource: specification/07-verification/02-tier-1.md
  title: SPECIFICATION.md VER-43, the solver process's cancel
generated:
  by: claude-code/0.8.0-alpha.16
  at: '2026-12-21T00:00:00Z'
verified:
- by: process:tests/tier1/gui/test_gui_solver_process.py::test_fr27_a_child_deaf_to_its_cancel_is_ended_whole_after_the_grace_and_reads_cancelled
  at: '2026-12-21T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_solver_process.py::test_fr27_a_solve_whose_workbench_dies_ends_with_what_it_started
  at: '2026-12-21T00:00:00Z'
---

## A cancel waits for the Newton step under way

A solve checks its cancel token before each continuation rung and after each accepted Newton step
(`solve/stage.py`), so a cancel waits for the rest of the step under way: the Jacobian's assembly,
its factorisation and the line search. No other check falls inside a step, and the factorisation is
one call into compiled code.

### How long the step under way lasts **[verified][^hard-stop]** {#how-long-the-step-under-way-lasts}

Measured 21 December 2026 in the Linux development container (four cores), each walk a
`SolverProcess` from an empty store, as the workbench starts one:

| Case | Threads | Whole walk | Longest time between two of the child's events |
|---|---|---|---|
| The quick-start case, 0.35 nm at the wall | 1 | 4.6 s | 0.3 s |
| User-testing session 03's tube at 0.175 nm, 16,562 cells, every correction on | 1 | 246 s | 8.0 s, a Newton step of the salt ramp |
| The same tube, cancelled in its steric rung | 4 | — | 4.1 s before that rung, and 4.9 s for the steric rung's first step |

A cancel sent 4 s into a step of the tube's steric rung on one thread stopped the child 4.3 s later,
and one sent 2 s into such a step on four threads stopped it 2.9 s later: each waited for the rest of
its step. The whole solve of the speed-up record, 1,000,560 unknowns on 24 cores, spends 29 to 33 s in
each factorisation alone, so a cancel there waits about half a minute.

### The workbench ends a child still running 5 s after its cancel **[tested: tests/tier1/gui/test_gui_solver_process.py::test_fr27_a_child_deaf_to_its_cancel_is_ended_whole_after_the_grace_and_reads_cancelled]** {#the-workbench-ends-a-child-still-running-5-s-after-its-cancel}

The workbench's default is one thread per solve. A child that has not stopped 5 s after its cancel is
ended with every process it started, and its run reads cancelled (VER-43). Ending it loses nothing a
stop at the check would keep: a cancelled run writes no artefact, the store writes each entry under a
temporary name and renames it into place, and a store's lock is a file lock the system lets go with
the process. A run directory is written file by file, each file atomically, in the last
milliseconds of a walk; a child ended inside them leaves the directory part written, as a child
the system kills for its memory does. A child ended with SIGTERM inside compiled code stops at
once
([5. GUI and packaging](../07-software-stack/05-gui-and-packaging.md#sigterm-stops-a-child-busy-inside-netgen-in-milliseconds)).

### A child whose workbench has gone ends itself **[tested: tests/tier1/gui/test_gui_solver_process.py::test_fr27_a_solve_whose_workbench_dies_ends_with_what_it_started]** {#a-child-whose-workbench-has-gone-ends-itself}

The child takes a process group of its own, so that it is ended with what it starts, and so no
longer shares a signal that ends its workbench, such as a closed terminal's hangup. A thread in the
child waits on its parent's sentinel and ends the child's group once the parent has gone, however it
went, a parent killed outright included.

[^hard-stop]: The hard stop's chore, 21 December 2026: each walk a `SolverProcess` timed from the events it posted, its timeline and its cancels recorded in pull request #944, *Measured*; `docs/project/speed-up.json`, `whole.factorisation`.
