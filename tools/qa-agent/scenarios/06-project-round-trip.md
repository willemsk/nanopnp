---
title: Project round trip
case: examples/01-quickstart/quickstart.case.yaml
---
# Project round trip

A project's values, layout and runs survive quitting and opening it again, and a run's resolved case gives the same result from the command line (FR-25).

## Walk

1. `serve` it. In Physics, *Electrolyte*, set *Concentration* from 0.1 M to 0.2 M; in Study, *Study setup*, change the bias from 0.05 V to `0.08` V. The bias is then marked as changed; the concentration has no default and carries no mark. Resize the project tree by its edge, and show the bottom panel.
2. In Study, *Overview*, press *Run study*, and wait for `'role=row[name=/^Done 1/]'`. Read the *Quantities* tab in Analysis, and `record`.
3. Choose *Quit* in the *File* menu and confirm in the question it asks. Look at what the page says, then `stop`: it should say that the workbench had ended by itself.
4. `serve` it again, which opens the same project.
5. See whether each changed value, its mark, the count at the top right, the layout and the finished run, in *Runs* and in Analysis, are as you left them. The queue starts empty.
6. `reproduce`, and hold what it prints to the screen.

## Hold it to

- **Functional:** *Quit* ends the server; the project opens again without a refusal; the command line runs the resolved case.
- **Physical:** each changed value is restored exactly, in its unit; the reproduced current and conductance agree with the record to a relative 1e-9, and the bias exactly.
- **Look:** the marks and the finished run read the same after opening again.
