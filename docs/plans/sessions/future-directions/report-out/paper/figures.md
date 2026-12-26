# The figures of the report

**Status:** second version, 25 December 2026. The list was written before the chapters so that the
figures could be drawn in parallel. The captions of the new figures now follow what is drawn and
agree with the report. The governing brief is [brief-paper.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/brief-paper.md).

## Conventions shared with the page

- **Files.** The report links each figure as `figures/<identifier>.svg`, or `.png` where the entry
  says that the figure is a rendering. An animation is linked by its still frame,
  `figures/<identifier>.svg`, and the page puts the animation in its place.
- **Captions.** In the report a figure is an image link whose text alternative stands between the
  brackets, followed by a paragraph that begins with its number in bold, such as **Figure G1.** The
  report's caption governs where it differs from the one here.
- **References.** The text refers to "Figure G1", "Eq. (5a.3)", "Table 5a.1" and "Appendix C" in
  plain words, without a link. The page can turn each of these into a link, because every equation
  carries its number in a `\tag{}` and every figure and table opens its caption with its own.
- **Names.** Labels take the plain names of the brief's table, never a code alone: "ePNP-NS", "the
  consistent model", "Einstein relation restored".
- **Colours.** Na⁺ and Cl⁻ keep the same two colours in every figure, and so do the three models of
  the chapters on Spikes 5a and 5b.
- **Frames.** The pore's axis is $z$, with *cis* at positive $z$ and drawn at the top. The bias is
  the potential of *trans* against *cis*.
- **Data paths** are relative to a spike's folder, at the commit that Table E.3 of the
  report gives.

A figure solved anew says in its caption that it is an illustration solved for this report. For the
figures kept from the old report, [the old specification](../figures.md) still gives the data, the
number that the drawn data must return and what would mislead. This list repeats none of that. It
gives the new caption and what changes.

## Common ground

### G1 — the domain, its equations and its boundary conditions

- **Purpose.** The reader sees what is solved where before meeting an equation.
- **What it must show.** The $(r, z)$ half-plane of the base pore: the lumen, of radius 2 nm; the
  membrane, 6 nm thick; and a reservoir on each side, a quarter disc of radius 20 nm centred on the
  axis in the plane of its membrane face. Each region is labelled with the equations that hold in
  it: Poisson, Nernst–Planck and Navier–Stokes in the electrolyte, and Poisson alone in the
  membrane, with a relative permittivity of 3.2. Every boundary carries its conditions:
  - *cis* arc: $\phi = 0$, $c_i = c_\mathrm{bulk}$, no stress;
  - *trans* arc: $\phi = V$, $c_i = c_\mathrm{bulk}$, no stress;
  - pore wall: surface charge $\sigma_s = -0.05$ C/m², no ion flux, no slip;
  - membrane faces: uncharged, no ion flux, no slip;
  - outer edge of the membrane: no electric displacement across it;
  - axis: $u_r = 0$, the rest by symmetry.
- **An inset** at the wall marks the Debye length at 0.1 M and at 1 M, 0.96 and 0.30 nm, against the
  radius.
- **Data.** `cases/k1.case.yaml` of Spike 5a; a drawing to scale, except that the reservoirs may be
  cut.
- **Would mislead.** A charge drawn on the membrane's faces, which carry none.
- **Caption.** The base pore, drawn in the half-plane $(r, z)$ that is rotated about the axis. All
  three sets of equations are solved in the electrolyte and Poisson's equation alone in the
  membrane. The charge sits on the wall of the lumen, and the membrane's flat faces carry none.
- **Text alternative.** A half section of a cylindrical pore through a membrane between two
  quarter-disc reservoirs, with the equations written in each region and the conditions on each
  boundary.

### G2 — the mesh of the base pore

- **What it must show.** The mesh that the runs used, in three panels: the whole domain, one mouth
  with its sharp rim, and the wall of the lumen with a bar of one Debye length at 0.1 M and at 1 M
  beside the elements. The size of the elements at the wall is 0.05 nm at both concentrations.
- **Data.** The mesh of `cases/k1.case.yaml` with `maxh_nm: 4` and `wall_h_nm: auto`, generated in a
  worktree at `35b72a9c6`, the commit of Spike 5a's runs. The caption gives the number of triangles
  as the mesh returns it.
- **Caption.** The working mesh of the base pore, with 2,890 triangles: (a) the whole domain, (b)
  one mouth, and (c) the wall of the lumen with the Debye lengths at 0.1 M and 1 M. The triangles
  are 0.05 nm wide at the wall and grow to 4 nm in the reservoirs.
- **Text alternative.** Three views of a triangular mesh that grows finer towards the pore wall.

### G3 — the solved fields of the base pore

- **What it must show.** Potential, Na⁺ concentration, Cl⁻ concentration and axial velocity at
  +50 mV, for 0.1 M and 1 M, with a common colour scale for the two salts where the quantity allows
  it. The reader should be able to compare the reach of the ion cloud with the radius at the two
  concentrations, and the shape of the velocity profile with it.
- **Data.** ePNP-NS on the working mesh, solved anew with Spike 5a's scripts. The solve must return
  the recorded current and flow: 0.0771 nA and 0.460 nm³/ns at 0.1 M, 0.514 nA and 0.399 nm³/ns at
  1 M.
- **Caption.** The base pore under a bias of +50 mV, solved with ePNP-NS at 0.1 M (top) and 1 M
  (bottom) NaCl: electric potential, the concentrations of Na⁺ and Cl⁻ relative to their bulk
  values, and the axial velocity. Only the right half was solved, and the left half is its mirror
  image. The fields are an illustration solved for this report.
- **Text alternative.** Eight coloured maps of a pore, four quantities at two concentrations.

## Spike 1: the adjoint gradient

### 1-a — the parameters drawn on the pore

- **What it must show.** The base pore with the ring of fixed charge in the membrane (centre at
  $r$ = 3.0 nm and $z$ = +1.5 nm, width 0.4 nm, charge −4 e); the five displacements of the shape,
  drawn as displaced walls with an exaggerated amplitude that the figure states; the six charge
  parameters as labels; and one mesh before and after its deformation by the constriction.
- **Data.** `cases/T-0.1M.case.yaml`, `shape.py`, and the tables *Shape parameters* and *Charge
  parameters* of the brief.
- **Caption.** The eleven parameters of the gradient. (a) Five displace the pore's boundary, drawn
  here by 0.7 nm, far more than the small changes that the gradient describes. (b) Six change its
  fixed charge, which sits on the wall and in a ring inside the membrane. (c) The mesh before and
  after the wall is drawn in by 0.6 nm at the centre of the pore.
### S1-1 — the error of the gradient

- **Caption.** The error of the adjoint gradient, measured against a central difference, for each of
  the 117 combinations of state, direction and quantity. The dashed line is the limit of
  10⁻⁶ that we had set.

### S1-2 — the gradient against freshly meshed pores

- **Caption.** The current through pores that were each meshed afresh, nine along the radius and nine
  along the membrane's thickness, with a quadratic fit. The straight line is the adjoint gradient
  at the base pore, which knows nothing of the other meshes. The two series share the base pore, so
  they hold 17 pores in all.

### A1-1 — sensitivity along the wall (animation)

- **Caption.** How the current responds to a small outward displacement of the wall and to a small
  change in its charge, at each height along the wall and as the bias changes. At the rims the
  values belong to the mesh as much as to the pore. An illustration solved for this report.

## Spikes 2 and 2b: one-dimensional models for screening

### 2-a — the design space

- **What it must show.** The levels of radius, wall charge, concentration and thickness of both
  studies: the 450 designs of the first, the 360 of the second and the block of 48 beyond the first
  study's ranges, distinguished by marker. Beside them, the narrowest and the widest pore and the
  thinnest and thickest membrane, drawn to one scale with the Debye length at the lowest and the
  highest concentration.
- **Data.** `results/reference.csv` of Spike 2; `designs.py` and `results/` of Spike 2b.
- **Caption.** The cylindrical pores of the two studies. (a) The levels of the four parameters. The
  second study shares no concentration with the first, so none of its designs had been seen when the
  two corrected mouth terms were chosen. (b) Three extreme pores, drawn to one scale with the
  longest and the shortest Debye length.
### 2-b — the three mouth terms as circuits

- **What it must show.** Three resistor circuits, each drawn over the same pore. In the *original
  mouth term* Na⁺ and Cl⁻ each have a path of their own through mouth, lumen and mouth, and the
  mouths hold bulk electrolyte. In the *single series* the lumen's total conductance is in series
  with mouths that conduct with both ions together. In the *corrected ion-specific mouth term* each
  ion keeps its path, its mouth conductance is raised or lowered by the ion cloud, and the charge
  carried by the flow has a branch of its own outside the series.
- **Caption.** The three ways of joining the lumen to its two mouths, drawn as circuits. The bars
  give the resistances for one strongly charged pore at low salt, where the terms differ most. The
  mouths then resist far more than the lumen, and the original mouth term overestimates them. It
  predicts a conductance of 0.09 nS where the 2D model gives 0.22 nS. The single series gives 0.22
  nS and the corrected ion-specific term 0.19 nS.
### S2-1 — how the first model ranks the conductance

- **Caption.** Rank correlation (Spearman's $\rho$) between the conductance of the 1D model with the
  original mouth term and that of the 2D reference, in each group of 15 pores that share a
  concentration and a radius. Groups whose reference values are too close to rank are hatched.
  The criterion required at least 0.50 in every group.

### S2-2 — the conductance itself

- **Caption.** Conductance over its bulk value, by the 1D model with the original mouth term and by
  the 2D reference, coloured by concentration. The pores with the strongest wall charge are marked.

### A2-1 — the ion cloud at the mouth (animation)

- **Caption.** The counter-ion's concentration around a mouth as the wall charge rises at low salt,
  beside what the original and the corrected mouth terms assume there. An illustration solved for
  this report.

### S2b-1 — how the corrected models rank the conductance

- **Caption.** The rank correlation of Figure S2-1 for the pores of the second study, for the model
  with a single series, for the one with the corrected ion-specific mouth term and for the original
  mouth term as a control. The two groups at 0.6 M and radii of 4 and 5 nm were not scored, and
  their values are shown apart.

### S2b-2 — how the outcome depends on the assumed error

- **Caption.** Whether each corrected model passes, by the uncertainty that is assigned to the 2D
  reference. The nominal errors were fixed beforehand and give the verdict. The smaller ones are
  those that we measured afterwards.

## Spike 3: the force from the open pore

### 3-a — the sphere in the pore

- **What it must show.** The pore of radius 4.5 nm through a 13 nm membrane with the sphere's fifteen
  positions on the axis, from −14 to +14 nm; the five sizes to scale, at 0.1, 0.2, 0.3, 0.5 and 0.7
  of the pore's radius; and the mesh around one sphere.
- **Data.** `brief.md`, `blocked_pore.py` and `reference.py`.
- **Caption.** The geometry of the reference solves. (a) The sphere sits on the axis of a
  cylindrical pore at one of fifteen positions. (b) It has one of five sizes, given as a share of
  the pore's radius. (c) The mesh around a sphere of 0.3 of the pore's radius, beside the Debye
  length.
### 3-b — the explicit solve beside the open-pore estimate

- **What it must show.** Left, the fields of a pore that holds a charged sphere, from which the force
  is an integral over the sphere. Right, the fields of the open pore with the sphere's outline
  dashed, over whose volume the velocity and the field are averaged. One quantity on both sides, at
  the ratio 0.3 and +50 mV, for −4 e.
- **Caption.** Two ways to the force on an analyte, here a sphere of 0.3 of the pore's radius with a
  charge of −4 $e$ at +50 mV. The colour gives the axial velocity. (a) The pore is solved with the
  sphere in it, once for every size, position, charge and bias. (b) The open pore is solved once for
  each bias, and the force follows from averages over the volume that the sphere would occupy and
  from its drag. An illustration solved for this report.
### S3-1 — the error of the energy landscape

- **Caption.** The largest difference between the energy landscape estimated from the open pore and
  the one from explicit solves, against the ratio of the sphere's radius to the pore's, for each
  combination of bias and charge. The allowed error is drawn for each, with the band of 0.1 kT in
  which we call the outcome undecided.

### S3-2 — the current blockade

- **Caption.** Current blockade against the position of the sphere, for ratios of 0.1 and 0.3 at
  +50 mV, uncharged and with −4 e: explicit solves, the excluded-volume estimate and the slice
  estimate.

## Spike 4: molecular dynamics of the bulk electrolyte

### 4-a — the simulated boxes (rendering)

- **What it must show.** The equilibrated boxes at 1 mol/kg and 0.1 mol/kg and the 8 nm box, to one
  scale with a scale bar, with the ions drawn large over faint water.
- **Data.** `results/equil/equil-M-b1.npz`, `equil-M-b01.npz` and `equil-M-large.npz`, with the atom
  order of `topology()` in `runtime/md.py`.
- **Caption.** The simulated boxes at the end of their equilibration, from which production started:
  1 mol/kg, 0.1 mol/kg, and the larger box used to test the correction for finite size. Na⁺ and Cl⁻
  are drawn enlarged, and they fade with their depth in the box. Of the water, only the molecules
  within 1.6 nm of the visible faces are drawn.
### 4-b — a closer look at the solution (rendering)

- **What it must show.** Part of the 1 mol/kg box with several ions and the waters of their first
  shell, which shows water's oxygen turned towards Na⁺ and its hydrogen towards Cl⁻.
- **Caption.** The box at 1 mol/kg in the scaled model, at the end of its equilibration. (a) The
  whole box. The waters of the first shells are drawn as spheres and the others as thin sticks. (b)
  and (c) One Na⁺ and one Cl⁻ with their first shells. A shell reaches to the first minimum of the
  distribution of oxygen around the ion, at 0.29 nm for Na⁺ and 0.355 nm for Cl⁻. These two ions
  have 4 and 5 waters in it. The averages over the 200 ns of production are 4.4 and 5.3.
### 4-c — the slit between charged walls (rendering)

- **What it must show.** The slit from the side, with its water, ions and the two walls; and one face
  of each wall seen face-on, with its charged sites: 18 of −1 e, 24 of −0.75 e and 18 of −0.75 e.
- **Data.** `results/equil/equil-wall-W1.npz`, `equil-wall-W2p.npz` and `equil-wall-W2.npz`; the
  class `Wall` and the function `slab()` of `runtime/md.py`.
- **Caption.** The slit between two charged walls. (a) From the side, with 18 whole charges on each
  face. The two faces belong to one slab, which the box repeats periodically, and their charged
  layers are 4.33 nm apart. (b) The charged sites of the three walls seen face-on. The first two
  walls carry the same total charge, in 18 whole charges or in 24 scaled ones. The third keeps the
  18 sites and scales their charge, so it carries a quarter less.
### 4-d — the two water models and their ions

- **What it must show.** The four-site geometry of TIP4P/2005 and OPC with distances, angle and
  charges, and the ions of each with their charges and Lennard-Jones diameters.
- **Data.** `runtime/md.py`; `amber14/opc.xml` of OpenMM 8.6.1.
- **Caption.** The two models of the electrolyte. Both waters have four sites. The ions of
  Madrid-Transport carry 0.75 of a charge, and those used with OPC a whole one. The
  circles below touch where the Lennard-Jones energy between an ion and the oxygen of a water is
  zero, and the distances between their centres are given.
### 4-e — from a trajectory to a property

- **What it must show.** The mean-square displacement of Na⁺ from a committed series, with the
  window of lag times over which its slope is fitted and the fitted line.
- **Data.** `results/series/`, `scripts/analyse.py`.
- **Caption.** How a diffusivity is read from a simulation. (a) The mean-square displacement of Na⁺
  grows linearly once the ion has forgotten its initial velocity, and the slope is fitted over the
  shaded window. The scaled model at 1 mol/kg is shown. (b) A sixth of the slope is the diffusivity
  in the periodic box, to which the correction of Eq. (4.1) for the finite box is added.
### S4-1 — the bulk properties against their targets

- **Caption.** Each bulk property from the two force fields, as its difference from the measured
  value that ePNP-NS was fitted to, divided by the tolerance we had set for it. Bars are two
  standard errors.

### S4-2 — the cost of a property

- **Caption.** GPU time, in hours of a T4, that each force field needs to bring a state point and the
  friction share to their target uncertainty, with the limits of the classes "cheap" and "rentable".

### S4-3 — the charged wall

- **Caption.** Left, the share of the wall's charge that the ions within 0.575 nm compensate, at the
  three walls. Right, the distortion against the distance to which ions are counted. The distance of
  0.575 nm was fixed beforehand, and the values at all others were read after the result.

## Spike 5a: the consistent model

### 5a-a — the permittivity across the wall

- **What it must show.** Along $r$ through the wall at $z = 0$, the solid fraction $\chi$ and the
  relative permittivity for the sharp wall and for the blend 0.15 nm wide, with the wall at 2 nm and
  the bulk permittivity at 0.1 M. The part of the blend that lies in the electrolyte is shaded.
- **Data.** `write_solid_fraction` in `scripts/lab.py`; the permittivity of the electrolyte as
  solved, on Spike 5a's blended pore.
- **Caption.** Solid fraction and relative permittivity across the wall of the lumen. With a sharp
  wall the permittivity jumps from 3.2 in the membrane to that of the electrolyte. With the blend it
  changes over 0.15 nm, half of which lies in the electrolyte. The program blends the side of the
  membrane towards water without ions and that of the electrolyte towards the local electrolyte,
  which leaves a small step at 2 nm.
- **Text alternative.** Two curves against radius, one a step at 2 nm and one a smooth rise about it.

### 5a-b — where the residual force sits

- **What it must show.** A map around one rim of the magnitude of the unbalanced force
  $-\sum_i c_i \nabla\tilde{\mu}_i$ at zero bias and 0.1 M, for the consistent model with the sharp
  wall and with the blend, on the same logarithmic scale, with a circle of 0.05 nm about the rim.
- **Data.** Solved anew with `scripts/after_check.py`, on the mesh with 0.025 nm at the wall. The
  share of the squared force within 0.05 nm of a rim must return `results/after-check-source.csv`:
  98.5 % with the sharp wall and 15 % with the blend.
- **Caption.** The part of the body force that no pressure can balance, around the rim of one mouth
  at zero bias and 0.1 M, with triangles of 0.025 nm at the wall. (a) With a sharp wall 98.5% of its
  square lies within 0.05 nm of the rims. (b) With the permittivity blended across the wall the
  force is weaker and reaches further along the wall, and the same region holds 15%. An illustration
  solved for this report.
- **Text alternative.** Two maps around a corner. In the first a bright spot sits on the corner, and
  in the second it is fainter and runs along the wall.

### S5a-1 — the residual flow at zero bias

- **Changes.** Labels only. The fifth mesh stays marked as run afterwards.
- **Caption.** Residual flow at zero bias on the base pore, as the norm of the velocity over the
  fluid, for ePNP-NS and the consistent model on successively finer meshes. Below, their ratio, with
  the limit of 3 that we had set. The open symbols mark a fifth mesh, which was run after the
  verdict.

### S5a-2 — the variation of the electrochemical potential

- **Caption.** Root-mean-square variation of the electrochemical potential of Na⁺ in the lumen at
  zero bias, at 0.1 M (left) and 1 M (right), against the size of the elements at the wall, for
  ePNP-NS, for ePNP-NS with the Einstein relation restored, and for the consistent model. At
  equilibrium it should vanish. The line is the limit of 0.01 RT that we had set.

## Spike 5b: friction between the ions

### 5b-a — an unresolved double layer

- **What it must show.** The mesh of the long pore at its wall, with elements of 1.0 nm and of
  0.2 nm, each with the Debye length at 0.5 M beside it and the profile of Cl⁻ that the mesh can
  carry.
- **Data.** `cases/p.case.yaml` and `scripts/lab.py`.
- **Caption.** Cl⁻ in the long pore near its wall, by the coupled-flux model without stabilisation
  at a wall charge of −0.08 C/m², and below it the mesh on which it was computed, beside the Debye
  length at 0.5 M. (a) With elements of 1.0 nm the whole double layer lies inside one element. The
  concentration falls to −1.5% of its bulk value at the wall, and the solve stops. (b) With elements
  of 0.2 nm it stays positive. An illustration solved for this report.
### 5b-b — friction between two ions

- **What it must show.** Left, two ions dragged through water, each with its own friction and a third
  one between them. Right, the fluxes: under a field the ions move in opposite directions and the
  friction slows both, and under a gradient of salt they move together and it does nothing.
- **Caption.** Friction between the ions. (a) A field pulls Na⁺ and Cl⁻ in opposite directions, and
  their mutual friction slows both. At 1 M it makes up 26% of the resistance in the values that we
  used. (b) A gradient of salt moves them together, and it has no effect. A schematic.
### S5b-1 — the error added by the stabilisation

- **Caption.** Change of the current of the long pore caused by streamline stabilisation, against the
  size of the elements at the wall, for ePNP-NS, for the consistent model and for the coupled-flux
  model. Bars are the disagreement between two ways of computing the current. The exact distance to
  the wall was supplied in every solve.

### S5b-2 — converging on a mesh that is too coarse

- **Caption.** Newton iterations needed to reach the full wall charge and bias on three meshes that do
  not resolve the double layer, with streamline stabilisation alone and with the crosswind term
  added. A path that stalled is marked. The first case is the one we had fixed beforehand, and the
  other two were run afterwards.

### A5b-1 — stabilisation at work (animation)

- **Caption.** The coupled-flux model on a mesh too coarse for its double layer, as the wall charge
  rises. Without stabilisation the concentration of Cl⁻ turns negative at the wall and the solve
  stops. With the streamline term it reaches the full charge. The exact distance to the wall was
  supplied, and the currents on this mesh are not accurate. An illustration solved for this report.

## Spike 5c: further species and the buffer

### 5c-a — the buffer's species and reactions

- **What it must show.** The four reacting species H⁺, OH⁻, the acid and its base, with the two
  reactions between them, and how adding their balances cancels the reactions and leaves two
  equations, one for the total buffer and one for the protons in excess.
- **Caption.** From four reacting species to two equations. (a) The buffer's reaction and that of
  the water share the proton. (b) What each reaction adds to each species. In the total buffer and
  in the excess of protons these contributions cancel. When the reactions are fast, each equilibrium
  ties two concentrations together, and only these two conserved sums are left to solve for.
### S5c-1 — the cost of a Newton step

- **Caption.** Time of one Newton step relative to its reference, with each limit that we had set.
  Left, with one and two dilute tracers and with one and two further ions of a salt, relative to two
  ions. Right, the consistent model with each flux assembled once, relative to ePNP-NS and to
  ePNP-NS with its own dielectric forces.

### S5c-2 — pH along the pore

- **Caption.** pH along the axis of the base pore at +100 and −100 mV, with 10 mM of an acetate-like
  buffer at pH 4: at local equilibrium, with the reactions at their published rate, and with no
  reaction.

### A5c-1 — pH as the bias changes (animation)

- **Caption.** The profiles of Figure S5c-2 as the bias changes. The two-equation model at local
  equilibrium is the one that was judged. An illustration solved for this report.
