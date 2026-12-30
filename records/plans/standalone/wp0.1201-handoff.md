# WP0.1201 hand-off, implement finished

- **Step:** Implement is finished: all 16 items of [the plan](wp0.1201-screen-items.md) are ticked. Its pull request is to be
  opened as a draft, and `/np-ship wp 0.1201` follows.
- **Done:** The commit *the author's marks on the screens recorded* (item 15), and the commit that holds this note (item 16).
- **Measured:** Nothing beyond `records/design/audit/wp0.1201.json`.
- **Decided:** The fault that *Quantities* wrote a recorded bias as `50` is fixed in this package, because WB-21 already rules
  it and the package sends that table's values. `qoi_rows` keeps its text for the library's callers, and the workbench asks for
  the zeros by `zeros=True`.
- **For the ship:**
  - `kit.cjs` was not run again after that fix, which changes only the digits of a run's quantities. The Analysis tests
    of Tier 1, the browser suite and the component tests pass on it, and so do Study's component tests.
  - Item 1's commit had taken in a stray folder `--help/`, written by `render_workbench.py --help`, which reads the option as
    its output folder. Item 16's commit removes it. Grouping the commits leaves both, since no neighbours hold them.
  - The guide's pictures were built and shot by two scripts outside the checkout, `<git common dir>/wp0.1201/guide/make.py`
    and `shoot.py`.
- **Open:** Nothing.
- **Next:** The main session lands, opens the draft pull request from `np-pr-title` and `np-pr.md` in the git common folder,
  and starts `/np-ship wp 0.1201`, whose first action is the full review of the branch against `main`.
