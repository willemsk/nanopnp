WP0.1202: the trial of Dockview in Lumino's place, after which Lumino stays (RSK-20; ADR-004; RUL-p1150-22, RUL-0.1202-1 to
RUL-0.1202-4). The program and its results do not change. The
[plan](../records/plans/standalone/wp0.1202-dockview-trial.md) records the work, and the
[report](../records/design/dock-trial/report.md) the comparison.

- **Added**
  - The workbench's measuring script checks again that the arrangement of the views comes back after a reload, and now also
    that a saved arrangement is read and written in its own form.
- **Fixed**
  - The measure of Physics by keyboard alone takes Advection out again. It had switched off migration instead since that switch
    was added before Advection.
