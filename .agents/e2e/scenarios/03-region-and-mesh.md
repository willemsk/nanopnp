---
id: 03-region-and-mesh
title: The region and its mesh for the quickstart cylinder
status: planned # Becomes active once Comment Mode and the guard hook exist (docs/plans/sessions/dev-tooling-and-qa.md, D1 and D5)
project:
  import: examples/01-quickstart/quickstart.case.yaml
  as: quickstart
---

# Scenario 03: region and mesh

## Goal

A scientist inspects the idealised cylinder's region and mesh, and the mesh the screen reports is the one the
specification's recipe gives.

## Journey

1. Import the quickstart into the run's folder (see `.agents/e2e/fixtures/README.md`) and start a server on that
   project.
2. In Continuum › Region, read the pore radius (2 nm), the membrane thickness (6 nm) and the reservoir radius (10 nm)
   against the drawing; drag or step one grip and check that the field follows, then undo.
3. In Continuum › Mesh, build the mesh and read its quality report and element count.
4. Inspect the mesh near the pore wall, where the wall size (`wall_h_nm` 0.35) refines it, using the view's own
   controls.
5. Pin a point on the mesh view in Comment Mode as the scenario's checkpoint, and file each finding.

## Rubric

- **Functional (`FAIL`):** the region and the mesh draw without a WebGL error, a console error or a page error; the mesh
  builds and its report appears; the frozen picture shows the view's content, never a blank area.
- **Physical sanity (`FAIL`):** the drawing's proportions match the values shown; the element count is 392, the
  recipe's count for this pore (`specification/05-software-design/02-pipeline-stages.md:555-567`); the mesh is finer at
  the wall than in the reservoir.
- **Look and use (`WARN`):** the default framing shows the pore with room around it; the mesh's lines are legible
  against the fill; the report's numbers carry units.
