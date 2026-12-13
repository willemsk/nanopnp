---
id: REV-6.17-1
title: An installed package has no door for a pore shape, a charge form or a stage
area: interface
severity: low
status: fixed
ruling: 'RUL-P7.1-2: all three doors are built in Phase 7, by WP7.08, the entry points; whether the project ships shapes of its own stays Phase 10''s round (§8.2.53 BC14); fixed by WP7.08, the entry points: `Registrar.pore_shape`, `pore_drawing`, `charge_form` and `stage`, each named in the manifest (RUL-7.08-1 to RUL-7.08-3), verified by VER-94'
---

# REV-6.17-1: An installed package has no door for a pore shape, a charge form or a stage

Left by [WP6.17's plan](../../plans/phase-6/wp6.17-the-installed-packages.md), D1. §8.2.53 BC5 has an installed
package declare "its terms, corrections, shapes or solvers", and §5.5's NOTE repeats the list. The registrar WP6.17
builds has a door for each registry that a case key selects: a model, a variant of a coupled model, a correction
model, a steric model, a stabilisation mode, a linear solver, a mesher and an output. Three kinds have none.

- **A pore shape.** `io/case.py` types `geometry.pore.shape` as `Literal["cylinder"]` and an analyte's shape as a
  literal of three: a shape is a value of the case schema, and no registry holds one. A door needs that registry,
  a schema key checked against it, and the region each shape draws, which is a package's work and not a door's.
- **A charge form.** `charge/fields.py:register_form` is a registry, but a field document names its form, not the
  case, so a run's use of a registered form cannot be read from its case as WP6.17's record reads the others.
- **A stage.** `Session.register_stage` registers a stage of one's own for one session (§8.2.23 Y10), and
  `core/stages.py:register` is internal. A stage from an installed package would be walked by every session.

*Recommendation:* take the three with the public names of the kernel's records in Phase 7 (BC7), the pore shape
first: it is the one BC5 names. Until then §5.5's NOTE lists shapes and the registrar offers none.
