---
title: Region and mesh
case: examples/01-quickstart/quickstart.case.yaml
---
# Region and mesh

A scientist checks the quickstart's pore and its mesh, and the screen shows the pore the case describes and the mesh the specification's recipe gives.

## Walk

1. `serve` it: the quickstart, imported and not yet built. In Continuum, *Region*, read the pore radius (2 nm), the membrane thickness (6 nm) and the reservoir radius (10 nm), and hold the drawing to them on its axes. The reservoir's edge lies outside the first frame: zoom out for it.
2. Drag one of the drawing's handles, see that its field follows, and undo it with `Control+z`.
3. *Build region*, wait until its row in the tree says it is built, and look at the domains and the key.
4. In *Mesh*, *Build mesh*, wait for it, and read *Built*: the count of elements, the least SICN and the least gamma.
5. Look at the mesh at the wall, at r = 2 nm, and zoom in on it with the view's own tools. Set *Coloured by* in the form to `SICN`, then open *Mesh quality* and read the plot, which is empty until then.
6. `file` one point on the mesh at the pore's wall with `--checkpoint` and the text `The wall at r = 2 nm.` Read its bundle's `REPORT.md`, and see that its `r` and `z` are the place you pinned, to the width of a pixel or two at the map's scale.

## Hold it to

- **Functional:** both builds end and their rows say so; the views draw; the checkpoint's picture shows the mesh, never a blank area.
- **Physical:** the drawing agrees with the three lengths; the mesh has **392 elements**, the recipe's count for this pore (`specification/05-software-design/02-pipeline-stages.md`); SICN and gamma are above 0.3; the elements are finest at the wall.
- **Look:** the pore is framed with room around it, the mesh's lines are legible on their fill, and the axes carry nm.
