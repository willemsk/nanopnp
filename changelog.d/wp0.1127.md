WP0.1127: interactive explainers in the documentation, and migration as a term with a switch (FR-23, FR-25, FR-40,
QR-12, QR-13, QR-15; VER-130 to VER-133, new; PHY-04, PHY-22, NUM-24, NUM-26 and VER-46 amended; RUL-0.1127-1 to
RUL-0.1127-26). The documentation gains two pages that a reader operates. The
[plan](../records/plans/standalone/wp0.1127-interactive-explainers.md) records the work.

- **Added**
  - *Explore*, a section of the documentation with two interactive pages on a ClyA pore. *Equations and current* switches
    parts of the model off, and *Voltage and salt* moves the conditions. Each shows the current, what carries it, and the
    maps of ions, potential and water, from solves made in advance. The numbers are an illustration and not a prediction,
    and each page names its mesh and the version that computed it. A guide says how to add a page.
  - The README and the documentation's front page show an animated figure of a voltage sweep through ClyA: the maps of the
    ions, the potential and the water beside the current–voltage curve. It rests at each solved voltage and interpolates
    between them, and stands still for a reader who asks for reduced motion.
  - The case key `physics.migration`, true by default. False removes the drift of the ions in the electric field, for
    teaching. It is a deviation in the manifest, the continuation ladder refuses it, and the electrostatic models take it
    true alone. *Equations* in `nanopnp gui` has its switch.
  - `by_term=True` for `section_currents`, on a run and in a project: the current that each term of an ion's flux
    carries, such as diffusion or migration.
  - A sweep's record of a refused member holds the check, its value and its place, beside the message.
- **Changed**
  - The README names the switches of the model that the program has, and says that the rectification takes a voltage
    sweep.
  - The schemas are `nanopnp/case/v0.10` and `nanopnp/physics-model/v0.10`. Files under `v0.6` and `v0.8` still read. A
    case's own hash moves once with the identifier. No stored result does, and a state that an earlier version solved
    still opens.
  - The term *Nernst–Planck* holds the ion equation and its diffusion, and the drift is a term of its own, *Migration*.
    *Migration*: a list of `physics.terms` in an earlier file is read as naming it. Where you change the `schema` line
    yourself, add `Migration` after `Nernst–Planck`. A sweep's axis over `physics.terms` is not changed for you: add the
    name to each of its lists.
  - A package that declares a whole model with `ModelDeclaration` states the new switch too. *Migration*: add
    `"migration": (True, False)` to its `switches`, or `(True,)` where the model needs the drift. A package that registers
    a variant or a single term changes nothing.
  - Where nothing drives an ion, as without migration between equal reservoirs, a sweep gives a note in place of the
    rectification ratio, and the conductance, the transport number and the slope conductance are null, because the
    currents are round-off.
