# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.05 and WP7.18 merged, WP7.06 built and reviewed, on its pull request for CI and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is built: the numbers the workbench worked out in its own code now come from
the library, each with its own test, and with them the data of the 3D pictures of a solved field and of the
deployed charge. The workbench only draws what the library hands it, so the workbench rebuilt in the next phase, a
notebook and the command line read the same numbers. One screen changes: a mesh-quality bar counts exactly the
elements a click on it fills.

**Cost.** The carried session goes on to the review and the ship; your touch is the package's merge.

**What could go wrong.** A number could have changed on its way: each is compared in its test with the stored record
or a value worked by hand, and the review reads the moves again.

**Your call.** Merge WP7.06 once CI is green. The review left no new item, and REV-7.06-1, the 3D charge scene no screen asks for, is fixed as you ruled: it went.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.05 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and REV-7.05-1 stay open for WP7.11,
  REV-7.18-1 for Phase 8, and REV-7.18-2 and REV-7.18-3 are open.
- **WP7.06, the shell's numbers into the library, is built and reviewed** on its pull request
  ([its plan](wp7.06-the-shells-numbers-into-the-library.md);
  [the rulings](../../../specification/history/wp7.06-the-shells-numbers-into-the-library.md), RUL-7.06-1,
  RUL-7.06-2); REV-7.06-1, the 3D charge scene that no screen asked for, went at the author's pull-in.
- **Next:** the author merges WP7.06 once CI is green; the repository tags it, the next alpha of `v0.8.0`.
  The review dropped four tests outside the test scope and fixed three small findings. **By scope after it:**
  `/np-plan wp 7.07`, the library's shape.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
