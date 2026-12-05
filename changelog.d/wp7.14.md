WP7.14: the refusals reworded (FR-35; QR-12; VER-88; RUL-7.14-1 to RUL-7.14-3; REV-254). The
[plan](../docs/plans/phase-7/wp7.14-the-refusals-reworded.md) records the work.

- **Changed** (messages): every refusal and warning of the library and its tools, the command line's own refusals,
  its help text and the exit codes' meanings are now whole sentences, each with a capital and a full stop. A
  requirement's code stands only in brackets at the end of its sentence. A script that reads a message's words or
  the help text must read the exit status and the error's class instead: neither moved, and no case path, field or
  stored text moved.
- **Changed** (messages): each meaning of `nanopnp.core.errors.EXIT_MEANINGS` is a sentence, for example `The schema
  or the validation refused the case. A retry fails in the same way.`
- **Changed** (messages): an extension written for another interface is refused with `The extension is written for
  extension interface <n>, and this nanopnp provides <m>.`

- **Changed** (messages): gate texts now start with a capital: `Orientation gate:`, `Azimuthal spacing gate:`,
  `Rotation-angle gate:`, `Axis z displacement gate:`, `Channel coverage gate:`, `Channel convergence gate:`,
  `Density gate:`, `Stage 4 contour gate,` and `Stage 5 junction gate,`.
- **Changed** (messages): `ChargeFieldError`'s message is now `Charge gate[ at <location>]: <gate>. <quantity>`. The
  words of its `gate` field stay, and its `quantity` texts are now sentences.
- **Changed** (messages): `GeometryToleranceError`'s message is now `Geometry comparison, <leg> leg: … (VAL-05).`
- **Changed** (messages): the PHY-13 clamp warning now reads `… for N sample(s). The peak concentration … The worst
  is at (r, z).`
- **Changed** (messages): `GateViolationError`'s text now reads `The <gate> gate fails: …` and `MeshQualityError`'s
  `The mesh quality gate '<gate>' fails: …`. Each detail follows as a sentence, where it came after `; ` before.
- **Changed** (messages): the stage 4, 5 and 6 gates (`ContourGateError`, `RegionGateError`, `WallSizeGateError`)
  now give the measured value and its place in one sentence and the limit in the next: `Stage 6 wall-size gate,
  <criterion>: <measured>, <where>. The gate asks for <threshold>. …`. Their `measured`, `threshold` and `where`
  fields are reworded to fit, and no class, field name or exit code moved.
- **Changed** (command): the line for an exit-1 error now reads `nanopnp <command>: The error <Class> is unexpected.
  Run the command again with --traceback.` Every `help=` and `description=` text of `nanopnp` is a whole sentence.
- **Added** (library): `nanopnp.post.fields.VectorFieldError`, a subclass of `UnknownNameError`. It is raised when a
  vector field is named without its component.
