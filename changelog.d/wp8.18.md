WP8.18: the composer's tool (FR-40, FR-45, FR-25; VER-127 to VER-129, new; WB-156 to WB-158; the Phase 8 plan's
criteria 4, 10 and 12; RUL-8.18-1 to RUL-8.18-6). A physics model can be put together from its terms, in a case file
and in the workbench. The [plan](../docs/plans/phase-8/wp8.18-the-composers-tool.md) records the work, and
[the audit](../docs/design/audit/wp8.18.json) the measures.

- **Added**
  - The case key `physics.terms`, the names of the terms that a coupled model solves. *Advection* and *Body force* can be
    left out, which no switch did, and a single term from an installed package can be added. A list that names every term
    of its model solves as the model does, under the same key. A composed model takes `numerics.continuation: none` alone,
    and the manifest names the terms left out and added.
  - `Registrar.term`, by which a package registers a single term. A case can mix the terms of several packages.
    `KernelTerm.essential` marks a term without which its equation cannot be solved.
  - In `nanopnp gui`, *Equations* shows a card for each equation with a chip for each of its terms. A press takes a term
    out or turns its switch, and a locked chip gives its reason. The column *Terms you can add* holds every other term,
    with its equation, its package and whether a test case verifies it. The form says which terms differ from the
    registered model, and one button puts them all back. The Library's description and the summary before a run name them
    too.
  - A sentence under the momentum equation names every force that the solve applies there, a package's among them.
  - The terms reference has a column *Switched by*, and lists the single terms that installed packages register.
  - To the plugin interface: `EquationBlock` takes `terms`, `switches` and `marked`, `EquationsScene` takes `offers`,
    `writes` and `context`, and `scenes.equations` builds them from `terms=`, `switches=`, `unsolved=`, `order=`,
    `offers=`, `switch=` and `context=`.
- **Changed**
  - The switches *Flow*, *Inertia*, *Variable density*, *Density continuity* and *Dielectric forces* leave the form of
    *Equations*, and stand at the equation that each changes.
  - An equation that the model does not solve keeps its card, which says why.
  - A package's variant is refused when it registers a term that its base can never solve, such as a force added to
    `pnp`. *Migration*: build such a model from `pnp-ns` or `epnp-ns`. Until then nanopnp stops at the start, wherever the
    package is installed, and names the term.
  - A package's variant is also refused when it adds a term whose `Term` and `KernelTerm` have two names, or whose name
    is that of another registered term. *Migration*: give both records one name, and each term a name of its own.
- **Fixed**
  - With *Body force* out, the momentum equation was shown with a zero force while the solve applied a package's own.
  - The tooltip of a button at the foot of the window opened below the window. It opens above the button.
