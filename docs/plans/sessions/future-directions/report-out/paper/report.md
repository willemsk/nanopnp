# What the spikes taught us about nanopnp after version 1

**Status:** report of the eight studies, or *spikes*, that prepared the replan, written as a
paper under [brief-paper.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/brief-paper.md). It is planning only and sets no requirement:
`SPECIFICATION.md` always governs. The sources of its numbers and equations are in
[sources.md](sources.md), and the figures are listed in [figures.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/paper/figures.md).
The branches and commits that it cites are in
[willemsk/nanopnp-spikes](https://github.com/willemsk/nanopnp-spikes), with every script and result.

## Summary

nanopnp computes the current, the flow and the forces in a biological nanopore with the ePNP-NS
model of Willems *et al.* (2020). The replan describes what should follow after version 1 of the
program, in several waves. The first wave replaces the electrolyte model by one that respects
thermodynamics, extends it to several salts and to pH buffers, and simulates how an analyte moves
through the pore. The second builds a tool that designs pores. The third obtains missing material
data from molecular dynamics. Each of these plans rested on an assumption that nobody had tested.
We tested them in eight short studies, which we call *spikes*. The questions and the criteria of
each were fixed before its runs.

### What we learned

**A model that respects equilibrium works, and it needs a second step.** At zero bias nothing
should drive the ions or the water. In ePNP-NS this holds only approximately, because its
diffusivities and mobilities were fitted separately and no longer obey the Einstein relation. The
electrochemical potential of Na⁺, which should be uniform, varies by 0.32 $RT$ across the pore.
We derived all driving forces from one free energy and call the result the *consistent model*. It
reduces the variation to less than 0.01 $RT$ and solves as easily as ePNP-NS, with the same
current to within 1% (Spike 5a). It has two weaknesses. At the sharp rims of the pore a small
spurious flow remains, which decreases more slowly with mesh refinement than in ePNP-NS. And with
one mobility per ion it transports about a quarter less salt between unequal reservoirs than
ePNP-NS does. The missing ingredient is the friction between Na⁺ and Cl⁻. The *coupled-flux
model* includes it and restores the salt flux to within 0.01% (Spike 5b). The numerical
stabilisation of the program works for it unchanged, one ion at a time, but a step of the
iterative solver (a *Newton step*) takes 2 to 4 times as long as in ePNP-NS. The author has
accepted this on condition that the plan contains work to reduce it.

**Further species are affordable, and a buffer need not be in equilibrium inside the pore.** A
dilute additional species costs about a quarter of a Newton step, one further ion of a salt about
half a step and two about 1.3 steps (Spike 5c). A buffer can be described by two equations if its
reactions are fast compared with the passage through the pore. These equations are correct. They
failed one of our criteria, because the solver stopped on the way to a reservoir without buffer
when the concentration became slightly negative, and the author ruled that they are sound for
planning. The more important finding is physical. In the pore that we studied, 10 mM of an
acetate-like buffer passes almost without reacting, and the assumption of fast reactions misses
the fluxes by 16 to 19%.

**The force on an analyte can be estimated from the empty pore, and the current cannot.** One
solve of the empty pore gives the force on a sphere with up to 0.2 of the pore's radius well
enough to predict its motion, at least for weakly charged analytes at low bias (Spike 3). It does
not give the change of the current, because a charged sphere changes the current through its ion
cloud and not only through its volume. For the current, and for larger analytes, the program has
to solve the pore with the sphere in it, position by position.

**The design tool can use both of its planned levels.** The first level sorts out poor candidates
with a one-dimensional model that needs less than a millisecond. The first version ranked the
conductance of strongly charged pores wrongly (Spike 2), since it left out that the counter-ions
also enhance the conduction in front of the mouths. With a corrected mouth term it ranks them
nearly as the full model does (Spike 2b). The author chose this version, with the condition that
no hard threshold is placed on its conductance. The second level improves a candidate by
following the gradient of its current. An adjoint calculation gives this gradient exactly, for
any number of parameters, for about two thirds of the time of one solve (Spike 1).

**Molecular dynamics is affordable and does not yet replace measurements.** The diffusivities,
the conductivity, the transport number and the permittivity of a salt solution at one
concentration can be simulated in 10 to 72 hours of an inexpensive rented GPU, without anyone at
the screen (Spike 4). The friction between its ions needs 25 to 192 hours, and the cost of a
viscosity is not known. But neither of the two force fields that we tested reproduces the
measured diffusivities, conductivity and transport number of NaCl within our tolerances, which
were about 10%. The simulations also showed that ions with scaled charges, as modern force fields
use them, gather about a third more strongly at a wall with whole charges than at one with the
same charge in scaled units.

Table S.1 lists the conclusions with the reservation that matters most for each. The verdicts in
their original words and the author's rulings are in Appendix A.

**Table S.1.** What the replan may plan on the basis of the spikes.

| Item of the replan | Conclusion | What may be planned | Main reservation |
|---|---|---|---|
| First wave: the thermodynamic electrolyte model (5a) | Sound | The consistent model in the program's present formulation | The limit on the residual flow is met on the planned meshes and would probably be exceeded one or two levels further, because of the sharp rims |
| First wave: friction between the ions (5b) | Can be stabilised ion by ion. The author accepted the cost | The coupled-flux model with the existing stabilisation, and work to reduce its cost | The rescue on coarse meshes was fixed beforehand for one case and tried on two more, always with an exact wall distance that the program does not have. The value of the friction is a stand-in |
| First wave: several salts and other species (5c) | The cost scales as hoped | A quarter of a step for each dilute species, half a step for one further ion and 1.2 to 1.3 steps for two | The input files cannot describe them yet |
| First wave: the buffer (5c) | Not sound by one criterion; ruled "sound for planning" by the author | The two equations, with a rule for concentrations near zero | In the case that we ran the buffer is far from equilibrium |
| First wave: cost of the consistent model (5c) | Bounded | About three times the cost of ePNP-NS | Our ratio is 2.70 and the checker's 2.83, against a limit of 3. By the fastest times the checker found 3.04 |
| First wave: motion of an analyte (3) | Force up to a ratio of 0.2 of the radii, undecided at 0.3; current at no ratio | The simple estimate of the force for weakly charged analytes at low bias, and explicit solves for everything else | Valid for one pore, salt and wall charge. The model's forces have not been validated by experiment |
| Second wave: the fast filter (2, 2b) | The original version failed. Two corrected ones pass with the nominal errors, but the chosen one fails for radii of 1 nm and above | The filter with the corrected ion-specific mouth term, chosen by the author, with a margin at every threshold | Uniformly charged cylinders and at most 0.6 M. With the smaller errors that we measured, neither version passes everything |
| Second wave: the gradient (1) | Feasible | A design tool for the shape and the charge of the wall, at 0.67 of a solve for each gradient | Shown on one straight cylinder, without an optimiser |
| Third wave: molecular dynamics (4) | Usable unattended if code is executed at each visit. Cheap at 1 mol/kg, rentable at 0.1 mol/kg. Neither force field is calibrated. The charged wall distorts | Bulk simulations on rented GPUs under a supervising process. Measured data remain the reference for NaCl | Two classes are narrow: the failure of the scaled model at 1 mol/kg depends on how the error is estimated, and the distortion on the distance to which ions are counted |

Two results also serve phases of the program that were planned before. The sensitivity of a pore
to single charges needs the same adjoint calculation as the design tool, for which nothing in the
program had to be changed, although we did not vary the charge of an atom. And the tables that
the simulation of an analyte needs come from the series of solves over positions that is planned
anyway. The costs above are all relative to ePNP-NS and must not be multiplied with each other:
the coupled-flux model takes 1.2 to 1.4 times as long as the consistent model.

### The open decisions

Eleven questions remain that the spikes could inform but not decide. The first five belong to the
plan of the first wave, the sixth to that of the design tool's second level and the eleventh to
that of simulated pores. For numbers 7 to 10 no plan has been named yet.

1. **What to do with a species whose concentration is zero or nearly zero** (Spike 5c). The
   program stops a solve when a concentration becomes negative. This protects against nonsense,
   but on the way to a reservoir without buffer it stopped a solve at $-2.5\times10^{-9}$ of the
   salt concentration that would have converged to the right answer in five iterations. The rule
   could test the converged solution only, or allow an iterate a small negative value in
   proportion to the last concentration. Without a new rule no species can be set to zero.
2. **How to treat the sharp rims of the pore** (Spike 5a). In the consistent model the jump of
   the permittivity at the rims produces a localised spurious force, and the resulting flow at
   zero bias, relative to that of ePNP-NS, reaches 2.63 on the finest mesh. It is below a
   thousandth of the flow under a bias, so the question matters only where equilibrium itself is
   of interest. A permittivity that changes smoothly across the wall removes the trend. A rounded
   rim or a mesh refined at the rims alone might do the same, but both are untested.
3. **Whether to describe a buffer by equilibrium or by explicit reactions** (Spike 5c). The two
   equations at equilibrium are cheaper and need no rate constants, but they are wrong by 16 to
   19% in the fluxes of the case that we ran. Explicit reactions describe both fast and slow
   buffers. They need the rate constants and two further fields. The choice depends on the
   buffer, its concentration and the length of the pore, and Eq. (5c.7) gives an estimate.
4. **Which concentration sets the material properties in a mixture of salts** (Spike 5c). The
   fits of ePNP-NS read one number at each point, the mean concentration of the two ions. With
   several salts there is no unique counterpart, and the ionic strength is only one candidate.
   All sensible choices cost the same, so the decision has to rest on physics or on data for
   mixtures.
5. **Up to which charge, bias and pore the force may be estimated from the empty pore**
   (Spike 3). The limit of 0.2 for the ratio of the radii is not sufficient, since the error
   grows with the charge and the bias. At a ratio of 0.2 with −8 $e$ it passes 1 $kT$ near
   +70 mV, by extrapolation. The plan has to state a range in all these quantities, or a test
   with a few explicit solves for each pore.
6. **How the design tool deforms a pore** (Spike 1). Three choices belong together. When the wall
   moves, one has to say how the material behind it moves, and with it the charges; two
   extensions gave gradients that differ by 0.17%. One has to decide when a deformed mesh is
   replaced. And the rims need a rounding or a smoothed gradient, because otherwise the optimiser
   will shape them according to the mesh.
7. **Whether the comparison with experiment should include a measured flow** (Spike 5a). The
   replan wants to validate the new model by the conductance and the transport number of the pore
   ClyA. In our cylinder these change by less than 1% and by about 0.01, too little to tell the
   models apart. The electro-osmotic flow falls by 4 to 12% and could do so. How much it changes
   in ClyA with the charge of the protein is unknown.
8. **Which cost the implementation of the consistent model must not exceed** (Spike 5c). An
   earlier suggestion of three times ePNP-NS was withdrawn, since the measured ratio is so close
   to it that a test could fail through noise alone. We suggest 1.25 times the step of ePNP-NS
   with its own dielectric forces switched on. This model evaluates the same expensive terms, and
   the measured ratio is about 1.
9. **Whether the distance to the wall should also be available on coarse meshes** (Spike 5b). The
   corrections near the wall need this distance, and the way in which the program computes it
   fails on meshes that do not resolve the double layer, so the program refuses such meshes. A
   user can therefore not use the stabilisation on the very meshes for which it is meant. The
   field could be made more robust, or the refusal could be kept as a protection against
   inaccurate results.
10. **Where the viscosity of a new electrolyte and the friction between its ions should come
    from** (Spikes 4 and 5b). The simulated viscosity of water was 19% too low for an unknown
    reason, and two force fields gave friction shares of 0.10 and 0.25 at 1 mol/kg. Both could be
    taken from measurements where these exist. Otherwise the viscosity needs another method or an
    explanation of the error, and the friction needs longer simulations and a better force field.
11. **Which charges a simulated wall should carry beside scaled ions** (Spike 4). Whole charges
    follow the usual protein force fields and hold a third more ions close to the wall than
    scaled ones. We cannot say which is closer to reality. A test on a wall that resembles a
    protein should come before the simulations of pores.

## Common ground

Seven of the eight studies in this report solve the same equations, on pores that differ only in
their dimensions. This chapter introduces those equations, the way they are solved and the pore
that several chapters share. The eighth study, on molecular dynamics, needs only the first part.

### The equations of ePNP-NS

An ion in a nanopore moves for four reasons. It diffuses down its own concentration gradient, the
electric field pulls it, crowding by the other ions pushes it away from places that are already
full, and the water carries it along. Its charge in turn shapes the field, and the force that the
field exerts on the ions sets the water in motion. ePNP-NS, the extended
Poisson–Nernst–Planck–Navier–Stokes model of Willems *et al.* (2020), describes these effects in
one coupled system, in which the properties of the electrolyte depend on the salt concentration
and on the distance to the pore wall. It is the model that nanopnp solves by default, and every
spike takes it as its starting point.

**The electric potential** $\phi$ follows from Poisson's equation, which is solved in the
electrolyte and in the solids around it:

$$\nabla\cdot\left(\varepsilon_0\varepsilon_r\nabla\phi\right)
= -\rho_\mathrm{fix} - F\sum_i z_i c_i. \tag{G.1}$$

Here $\varepsilon_0$ is the vacuum permittivity and $\varepsilon_r$ the relative permittivity,
$c_i$ and $z_i$ are the concentration and the valence of ion $i$, $F$ is Faraday's constant, and
$\rho_\mathrm{fix}$ is the density of the charge fixed inside the solids. The mobile charge
exists only in the electrolyte.

**Each ion** obeys a steady conservation law, $\nabla\cdot\mathbf{J}_i = 0$, with the flux

$$\mathbf{J}_i = -D_i\nabla c_i - z_i F\mu_i c_i\nabla\phi - D_i c_i\boldsymbol{\beta}_i
+ c_i\mathbf{u}. \tag{G.2}$$

The first term is diffusion, with the diffusivity $D_i$. The second is migration in the electric
field. We write $\mu_i$ for the *molar mobility*, the velocity that an ion reaches per unit of
force on a mole of ions, so that $F\mu_i$ is the mobility in m² V⁻¹ s⁻¹ found in tables. The
third term accounts for the finite size of the ions, and the last is the motion with the water,
whose velocity is $\mathbf{u}$. The steric vector is

$$\boldsymbol{\beta}_i = \frac{a_i^3}{a_0^3}\,
\frac{\sum_j N_A a_j^3\nabla c_j}{1-\Phi},\qquad \Phi = N_A\sum_j a_j^3 c_j, \tag{G.3}$$

in which $a_i = 0.5$ nm is the diameter assigned to an ion, $a_0 = 0.311$ nm that of a water
molecule, $N_A$ is Avogadro's number and $\Phi$ is the fraction of the volume that the ions fill.
This term diverges as $\Phi$ approaches one. It therefore keeps the ions near a charged wall from
reaching the unphysical concentrations that point charges would.

**The water** obeys the steady Navier–Stokes equations for a fluid whose mass density $\varrho$
and viscosity $\eta$ vary in space:

$$\varrho\,(\mathbf{u}\cdot\nabla)\mathbf{u} = -\nabla p
+ \nabla\cdot\left[\eta\left(\nabla\mathbf{u} + (\nabla\mathbf{u})^{\mathsf T}\right)\right]
- \left(F\sum_i z_i c_i\right)\nabla\phi, \tag{G.4}$$

$$\varrho\,\nabla\cdot\mathbf{u} = 0. \tag{G.5}$$

The last term of Eq. (G.4) is the force that the field exerts on the mobile charge. Close to a
charged wall this charge has one sign, so a field along the pore drags the water with it. The
resulting electro-osmotic flow is one of the three quantities that the report follows. Equation
(G.5) sets the divergence of the velocity to zero. For a fluid of varying density, conservation
of mass would strictly read $\nabla\cdot(\varrho\mathbf{u}) = 0$. The difference is small: adding
the missing term changed the electro-osmotic flow by at most $2.3\times10^{-4}$ of its value on
the pores where it was tested, and the currents by less than $5\times10^{-6}$. We solved
Eq. (G.5) as it stands, because it is what the program does by default.

**The properties of the electrolyte** carry most of what the word "extended" stands for. Each is
the product of its value at infinite dilution, a factor that depends on the local salt
concentration and a factor that depends on the distance $d$ to the pore wall:

$$X(\langle c\rangle, d) = X^0\, f_X^c(\langle c\rangle)\, f_X^w(d),\qquad
\langle c\rangle = \tfrac{1}{n}\sum_{i=1}^{n} c_i. \tag{G.6}$$

The concentration that enters is the average over the $n$ ions present, which for a single salt
is the mean of the two. The factors are fits to measurements on NaCl at 25 °C. For the
diffusivity and the mobility of each ion they have the form

$$f^c = \left(1 + P_1 c^{1/2} + P_2 c + P_3 c^{3/2} + P_4 c^2\right)^{-1},\qquad
f^w = 1 - \exp\left[-P_w\,(d + d_w)\right], \tag{G.7}$$

with $c$ in mol/L. The forms for the viscosity, the density and the permittivity, and all
coefficients, are in Appendix C. Their effect is easily summarised.

- **With concentration,** the ions slow down, the water becomes more viscous, and its
  permittivity falls from 78.2 at infinite dilution to 77.0 at 0.1 M and 67.0 at 1 M.
- **Near the wall,** ions and water are both less mobile. At the wall the diffusivities and
  mobilities fall to 6% of their bulk values, and they recover to 99% within 0.75 nm. The
  viscosity is 2.6 times that of the bulk at the wall and returns to within 1% of it at 1.5 nm.
  The density and the permittivity do not depend on the distance to the wall.

One feature of these fits matters throughout the report. The diffusivities were fitted to
measurements of self-diffusion, and the mobilities to measurements of conductivity. In an ideal
solution the two are bound by the Einstein relation, $D_i = \mu_i RT$. The fits respect it at
infinite dilution only. With increasing concentration the mobility falls faster than the
diffusivity, and the ratio $D_i/(\mu_i RT)$ rises: for Na⁺ to 1.17 at 0.1 M and 1.47 at 1 M, and
for Cl⁻ to 1.11 and 1.22. Physically this is no error of the measurements, because in a
concentrated solution an ion that diffuses among its neighbours and an ion that drifts against
them do not meet the same resistance. It does have consequences for equilibrium, which are the
subject of the chapter on Spike 5a.

### Boundary conditions

The pore connects two reservoirs, *cis* (at positive $z$) and *trans*. Everything is rotationally
symmetric about the pore's axis, so the equations are solved in the half-plane $(r, z)$ shown in
Figure G1.

![A half section of a cylindrical pore through a membrane between two quarter-disc reservoirs, with
the equations written in each region and the conditions on each boundary.](figures/G1.svg)

**Figure G1.** The base pore, drawn in the half-plane $(r, z)$ that is rotated about the axis.
All three sets of equations are solved in the electrolyte and Poisson's equation alone in the
membrane. The charge sits on the wall of the lumen, and the membrane's flat faces carry none.

**Table G.1.** Boundary conditions. The vector $\mathbf{n}$ is normal to the boundary, and on the
pore wall it points into the electrolyte.

| Boundary | Potential | Ions | Flow |
|---|---|---|---|
| Outer arc of *cis* | $\phi = 0$ | $c_i = c_{i,\mathrm{cis}}$ | no stress |
| Outer arc of *trans* | $\phi = V$, see Eq. (G.9) | $c_i = c_{i,\mathrm{trans}}$ | no stress |
| Pore wall | surface charge, Eq. (G.8) | no flux | $\mathbf{u} = 0$ |
| Faces of the membrane | continuous displacement | no flux | $\mathbf{u} = 0$ |
| Outer edge of the membrane | no displacement across it | not solved | not solved |
| Axis | by symmetry | by symmetry | $u_r = 0$, the rest by symmetry |

A charge of density $\sigma_s$ on the wall makes the electric displacement jump there:

$$\mathbf{n}\cdot\left(\varepsilon_0\varepsilon_m\nabla\phi_m
- \varepsilon_0\varepsilon_r\nabla\phi\right) = \sigma_s, \tag{G.8}$$

where the subscript $m$ denotes the membrane, whose relative permittivity is 3.2.

The bias $V$ is the potential applied to *trans* against *cis*. When the two reservoirs hold
different concentrations, the electrodes add a contribution of their own. We assume Ag/AgCl
electrodes, whose potential against the solution depends on the concentration of Cl⁻, so that the
potential in the *trans* reservoir becomes

$$\phi_\mathrm{trans} = V + \frac{RT}{F}\ln\frac{c_{\mathrm{Cl,trans}}}{c_{\mathrm{Cl,cis}}}.
\tag{G.9}$$

With 1 M in *cis* and 0.15 M in *trans* the second term is −49 mV. A pore between unequal
reservoirs therefore carries a current even when no bias is applied.

### Current, transport number and flow

Three numbers describe how a pore conducts. The *current* $I$ is what an experiment records. The
*transport number* of the cation, $t_+$, is the share of the current that the cation carries, and
it measures the selectivity of the pore. The *electro-osmotic flow* $Q$ is the volume of water
that passes per unit of time.

In principle each follows from the flux through any cross-section of the pore. In a
finite-element solution, however, the flux is conserved over the domain as a whole and not at
every point, so the current computed on one cross-section differs slightly from that on another.
We avoid this by averaging over all of them. Let $\psi$ be a smooth function that equals one in
the *cis* reservoir and zero in *trans*. Then

$$I_i = 2\pi z_i F\int \mathbf{J}_i\cdot\nabla\psi\; r\,\mathrm{d}r\,\mathrm{d}z,\qquad
Q = 2\pi\int \mathbf{u}\cdot\nabla\psi\; r\,\mathrm{d}r\,\mathrm{d}z, \tag{G.10}$$

and $I = I_+ + I_-$ and $t_+ = I_+/I$. A positive current flows from *trans* to *cis*, which is
its direction under a positive bias. The program also computes the current in a second way, from
the residual of the discrete equations at the electrode, and stops if the two differ by more than
0.1%.

### Discretisation and solution

**Finite elements.** The equations are multiplied by test functions and integrated over the
half-plane with the weight $r$ of the cylindrical coordinates. For the potential and for each ion
the resulting weak forms are

$$\int\varepsilon_0\varepsilon_r\nabla\phi\cdot\nabla v\; r\,\mathrm{d}r\,\mathrm{d}z
= \int\Big(\rho_\mathrm{fix} + F\sum_i z_i c_i\Big)v\; r\,\mathrm{d}r\,\mathrm{d}z
+ \int_\mathrm{wall}\sigma_s\,v\; r\,\mathrm{d}s, \qquad
\int\mathbf{J}_i\cdot\nabla w\; r\,\mathrm{d}r\,\mathrm{d}z = 0. \tag{G.11}$$

The boundary terms that partial integration leaves behind express the conditions of Table G.1: a
wall without a flux of ions, for example, contributes nothing. The potential, the concentrations
and the velocity are approximated by quadratic polynomials on triangles, and the pressure by
linear ones. This choice for velocity and pressure, known as the Taylor–Hood pair (Taylor and
Hood, 1973), is stable without further measures. By default the ion equations are not stabilised
either, for the reason discussed in the chapter on Spike 5b.

**Newton's method.** All fields are solved together. Each Newton step linearises the complete
system, solves it with a sparse direct method (UMFPACK) and takes a fraction of the step. The
fraction starts at 0.2, doubles after each step that reduces the residual and is cut after one
that does not. A step that would change the potential by more than $RT/F = 25.7$ mV anywhere is
also cut, because over a larger change the exponential response of the ions is no longer close to
linear. The solve has converged when a full step would change every field by less than $10^{-6}$
of its norm. After every step the program verifies that no concentration is negative and that the
ions fill less than the whole volume. It stops if either check fails, and we call these the
*positivity check* and the *packing check*.

**From one state to the next.** The equations are strongly nonlinear, and a solve that starts
from uniform concentrations at a high bias often fails. The program normally approaches its
target through a ladder of simpler models. A modified model cannot use that ladder, so the spikes
that modify the equations started each case at zero bias and raised the bias in steps, with each
converged state as the starting point for the next.

**The distance to the wall.** The wall factors of Eq. (G.7) need the distance $d$ to the pore
wall at every point. It is found from an auxiliary field $w$ that decays away from the wall
(Varadhan, 1967):

$$w - \ell^2\nabla^2 w = 0,\qquad w = 1 \text{ on the wall},\qquad d = -\ell\ln w, \tag{G.12}$$

with $\ell = 0.2$ nm and $d$ capped at 3 nm. This construction needs a mesh that resolves $\ell$.
On a coarser one $d$ can become negative near the wall, where Eq. (G.7) would then give a
negative diffusivity, and the program refuses to continue. This limit plays a part in Spike 5b.

### The base pore

Four spikes, 1, 5a, 5b and 5c, work on the same pore, which we call the *base pore*. It is a
cylinder with a radius of 2 nm through a membrane 6 nm thick, between reservoirs with a radius of
20 nm. Its wall carries a uniform charge of −0.05 C/m², or one elementary charge per 3.2 nm². The
electrolyte is NaCl at 0.1 M or at 1 M.

The *working mesh* of the base pore has 2,890 triangles (Figure G2). They are 0.05 nm wide at the
wall and grow to 4 nm in the reservoirs. The wall size follows the program's own rule, a fifth of
the Debye length and at most 0.05 nm.

![Three views of a triangular mesh that grows finer towards the pore wall.](figures/G2.svg)

**Figure G2.** The working mesh of the base pore, with 2,890 triangles: (a) the whole domain, (b)
one mouth, and (c) the wall of the lumen with the Debye lengths at 0.1 M and 1 M. The triangles
are 0.05 nm wide at the wall and grow to 4 nm in the reservoirs.

These two concentrations place the pore in two different regimes. The charge of the wall attracts
a cloud of Na⁺ whose thickness is set by the Debye length,

$$\lambda_D = \sqrt{\frac{\varepsilon_0\varepsilon_r RT}{2F^2 c_\mathrm{bulk}}}, \tag{G.13}$$

which is 0.96 nm at 0.1 M and 0.30 nm at 1 M with the permittivity at infinite dilution. At 0.1 M
the clouds of opposite walls meet in the middle of the pore. To balance its wall, the lumen has
to hold about 0.5 M more Na⁺ than Cl⁻ on average, which is five times the concentration of the
salt outside. Sodium then carries 87% of the current. At 1 M the same excess is only half the
salt, the clouds cover a thin layer at the wall, and sodium's share is 51% (Table G.2 and
Figure G3).

**Table G.2.** The base pore under a bias of +50 mV, as ePNP-NS describes it on the working mesh.

| Salt | Current | Transport number of Na⁺ | Electro-osmotic flow | Na⁺ at the wall |
|---|---|---|---|---|
| 0.1 M | 0.0771 nA | 0.869 | 0.460 nm³/ns | 0.885 M |
| 1 M | 0.514 nA | 0.511 | 0.399 nm³/ns | 1.972 M |

![Eight coloured maps of a pore, four quantities at two concentrations.](figures/G3.svg)

**Figure G3.** The base pore under a bias of +50 mV, solved with ePNP-NS at 0.1 M (top) and 1 M
(bottom) NaCl: electric potential, the concentrations of Na⁺ and Cl⁻ relative to their bulk
values, and the axial velocity. Only the right half was solved, and the left half is its mirror
image. The fields are an illustration solved for this report.

### How the prototypes were built and judged

nanopnp assembles each equation from a list of terms, and an extension can add terms to an
existing model without touching the program. All prototypes in this report were built in this way
or by scripts that call the program, and the published model stayed as it was. The one exception
is a repair that Spike 1 made for its own runs, which the chapter *What we learned beside the
questions* describes.

Every spike began with a written brief that fixed the question, the cases and the criteria before
the runs that they judge. A result that we obtained or read afterwards is called *exploratory*.
When a spike was finished, someone who had taken no part in it tried to refute the result, by
recomputing its numbers and by solving some of its cases again. What this independent check found
is part of each discussion, and Appendix D lists it in full. The spikes and their checks were
carried out by separate AI agents, as Appendix E describes. The verdicts in the words of the
briefs, together with the short codes under which the models and criteria appear in the spikes'
own files, are in Appendix A.

### Notation

**Table G.3.** Symbols used in more than one chapter.

| Symbol | Meaning | Unit |
|---|---|---|
| $\phi$, $\mathbf{E} = -\nabla\phi$ | electric potential and field | V, V m⁻¹ |
| $c_i$, $z_i$ | concentration and valence of ion $i$ | mol m⁻³, – |
| $\mathbf{J}_i$ | molar flux of ion $i$ | mol m⁻² s⁻¹ |
| $\mathbf{u}$, $p$ | velocity and pressure of the water | m s⁻¹, Pa |
| $D_i$, $\mu_i$ | diffusivity and molar mobility | m² s⁻¹, mol m² J⁻¹ s⁻¹ |
| $\tilde\mu_i$ | electrochemical potential | J mol⁻¹ |
| $\eta$, $\varrho$, $\varepsilon_r$ | viscosity, mass density, relative permittivity | Pa s, kg m⁻³, – |
| $\sigma_s$ | surface charge density of the pore wall | C m⁻² |
| $d$, $\lambda_D$ | distance to the wall, Debye length | nm |
| $R$, $L$ | radius and length of the pore, where no $T$ follows $R$ | nm |
| $V$, $I$, $Q$, $t_+$ | bias, current, electro-osmotic flow, transport number of the cation | V, A, m³ s⁻¹, – |
| $RT$, $F$, $N_A$ | molar thermal energy at 298.15 K (2.479 kJ/mol), Faraday's and Avogadro's constants | |

A mobility $\mu_i$ never carries a tilde and a potential $\tilde\mu_i$ always does.

## Spike 1: the gradient that shows how to reshape a pore

### Motivation

nanopnp computes the current through a given pore. A designer asks the opposite question: which
pore gives a wanted current, flow or selectivity? One can answer it by trial, changing the radius
or the charge a little and solving again. With three to fifteen parameters a good search
algorithm finds its way like this, and the replan foresees such a search as the first level of
its design tool. A wall that may take any shape, and that carries an arbitrary pattern of charge,
has many more parameters. If each has to be varied by itself, one step of the search costs as
many solves as there are parameters.

A method from optimal control avoids this. It obtains the derivative of one result, for instance
the current, with respect to all parameters together, for roughly the price of one additional
linear solve. This is the *adjoint method*, and the replan wants to build the second level of its
design tool on it, for problems with 20 to 200 parameters or more. The same method would tell how
strongly the current of a protein pore depends on each of its charged atoms, which is planned for
a later phase.

The method is well known (Giles and Pierce, 2000). The doubt was whether our program allows it. A
finite-element package can differentiate the equations that it is given, but it is not given
everything. In nanopnp the distance to the wall is computed beforehand and handed to the
equations as a finished field, so an automatic derivative does not notice that the distance
changes when the wall moves. A fixed charge that is stored on a grid is a table of numbers, and
its derivative comes out as zero without a warning. When the mesh is deformed, the charge inside
each element should move with the material, and by default it does not. In each of these cases
the program returns a gradient that looks reasonable and is wrong.

We therefore asked whether one adjoint solve can give the exact derivative with respect to the
shape of the wall and to the fixed charge, with the program as it is, and whether this derivative
also describes a pore that is meshed anew. The spike did not optimise a pore.

### Theory

**One solve for all parameters.** After discretisation the solution is a long vector $\mathbf u$,
which holds the values of all fields at the nodes, and the equations are a vector of residuals
that must vanish. Let $p$ stand for the parameters. We are interested in a number $J$, such as
the current, so that

$$\mathbf R(\mathbf u;p) = 0,\qquad J = J(\mathbf u;p). \tag{1.1}$$

When a parameter changes, the solution follows, and the residual stays zero. Differentiating both
relations gives

$$\frac{\partial\mathbf R}{\partial\mathbf u}\frac{\mathrm d\mathbf u}{\mathrm dp} = -\frac{\partial\mathbf R}{\partial p},\qquad
\frac{\mathrm dJ}{\mathrm dp} = \frac{\partial J}{\partial p} + \frac{\partial J}{\partial\mathbf u}\frac{\mathrm d\mathbf u}{\mathrm dp}. \tag{1.2}$$

This is the direct, or *tangent*, route. It needs one linear solve for every parameter, because
each has its own right-hand side. The matrix, however, is always the same: it is the one that
Newton's method uses. We can therefore do the solve once, with the transposed matrix, for the
vector $\boldsymbol\lambda$ that belongs to $J$:

$$\left(\frac{\partial\mathbf R}{\partial\mathbf u}\right)^{\!\top}\boldsymbol\lambda = -\left(\frac{\partial J}{\partial\mathbf u}\right)^{\!\top},\qquad
\frac{\mathrm dJ}{\mathrm dp} = \frac{\partial J}{\partial p} + \boldsymbol\lambda^{\top}\frac{\partial\mathbf R}{\partial p}. \tag{1.3}$$

The two routes give the same number, since both equal
$-\frac{\partial J}{\partial\mathbf u}\big(\frac{\partial\mathbf R}{\partial\mathbf u}\big)^{-1}\frac{\partial\mathbf R}{\partial p}$
plus the direct term. The vector $\boldsymbol\lambda$, the *adjoint state*, has a physical
meaning: each entry tells how much $J$ would change if a small source were placed in the equation
of that node. A source of charge near the mouth changes the current by a certain amount, whatever
parameter caused it. Once this response is known, a further parameter costs only the evaluation
of $\partial\mathbf R/\partial p$, which involves no solve.

The current, in the second of the two ways described below Eq. (G.10), is itself a residual: it
is what the equations of the ions leave over at the electrode when the electrode's condition is
dropped. Its partial derivatives are therefore those of the residual, and no separate formula is
needed.

**Moving the wall.** To change the shape we do not draw a new mesh. We displace the nodes of the
existing one by a smooth field,

$$\mathbf x(\mathbf X) = \mathbf X + \sum_k s_k\,\boldsymbol\chi_k(\mathbf X), \tag{1.4}$$

where $\mathbf X$ is the original position and $s_k$ the amplitude of the $k$-th change of shape.
At the wall $\boldsymbol\chi_k$ is prescribed, for example one unit outwards for a change of
radius. Elsewhere it is an extension that lets the mesh follow smoothly. The nodal values of the
fields travel with the nodes, and the change of the integrals can be written down exactly. For a
contribution of the form of the electric energy, with a constant coefficient $\kappa$, it is

$$\frac{\mathrm d}{\mathrm ds}\int\kappa\,\nabla\phi\cdot\nabla v\;r\,\mathrm dr\,\mathrm dz
= \int\kappa\left[\Big(\nabla\cdot\boldsymbol\chi+\frac{\chi_r}{r}\Big)\nabla\phi\cdot\nabla v
- \nabla\phi\cdot\big(\nabla\boldsymbol\chi+\nabla\boldsymbol\chi^{\top}\big)\nabla v\right] r\,\mathrm dr\,\mathrm dz, \tag{1.5}$$

as Appendix B.1 shows. The first bracket is the growth of the volume element, which contains a
term $\chi_r/r$ because a ring grows when its radius does. The second accounts for the gradients:
on a stretched element the same nodal values make a flatter field. The finite-element package
forms such expressions by itself for every term of the equations (Gangl et al., 2021). One detail
turned out to matter. An integral over a triangle is evaluated at a finite number of sampling
points, and the derivative belongs to the discrete problem only if it uses the same points as the
term it came from.

**The distance to the wall.** The mobilities near the wall depend on the distance $d$, and $d$
depends on the shape. The package does not see this dependence, so we added it by hand. The
distance comes out of a short chain of operations, Eq. (G.12): solve a linear equation
$\mathbf A\mathbf w=\mathbf b$ for the auxiliary field $w$, limit $w$ to the range that belongs
to distances between 0 and 3 nm, take $d=-\ell\ln w$, project the result onto the finite
elements, and set it to zero on the wall. Only the first operation knows the geometry. Let
$\mathbf g_d$ be the sensitivity of $J$ to the nodal values of the distance, which the adjoint
state supplies as
$\partial J/\partial\mathbf d+\boldsymbol\lambda^\top\partial\mathbf R/\partial\mathbf d$, and
let $\mathbf P$ be the linear map that the other operations amount to when $w$ changes a little.
The contribution that is missing from the derivative is then

$$\left(\frac{\mathrm dJ}{\mathrm ds}\right)_{\!d} = -\boldsymbol\eta^{\top}\,\frac{\partial(\mathbf A\mathbf w-\mathbf b)}{\partial s},\qquad
\mathbf A^{\top}\boldsymbol\eta = \mathbf P^{\top}\mathbf g_d. \tag{1.6}$$

It is the adjoint trick a second time: the operations are passed through in reverse order, each
transposed, and one small extra solve serves all shapes.

**Fixed charge.** The charge of the wall enters the equations as a formula, and its derivative is
no problem. Charge inside the membrane can be of two kinds, and the difference is physical. A
charge that is *fixed in space* stays where it is when the wall moves. A charge that is *carried
with the material* belongs to the atoms, as in a protein whose wall is pushed outwards. Its
amount in each piece of material must then stay the same. In a cylindrical geometry the amount is
$\rho_\mathrm{fix}\,r\,\mathrm dr\,\mathrm dz$ up to a factor $2\pi$, so the density has to
change to

$$\rho_\mathrm{fix} = \rho_\mathrm{fix}^{0}\,\frac{r_0}{r\,\det\mathbf F},\qquad \mathbf F = \frac{\partial\mathbf x}{\partial\mathbf X}, \tag{1.7}$$

where $\rho_\mathrm{fix}^0$ and $r_0$ are the density and the radius before the deformation. The
factor $\det\mathbf F$ is the growth of the area in the half-plane, and $r/r_0$ that of the
circumference. With this rule the term of the fixed charge does not depend on the deformation at
all, because the changes of density and volume cancel. If the density of each element is kept
instead, a stretched element gains charge that nobody added.

**How to tell a right gradient from a wrong one.** Let $\boldsymbol\delta$ be a direction in the
space of the parameters and $\mathbf g$ the computed gradient. If $\mathbf g$ is right, the
straight line that it defines touches the true curve, and the distance between the two,

$$T(\varepsilon) = \big|J(p+\varepsilon\boldsymbol\delta) - J(p) - \varepsilon\,\mathbf g\cdot\boldsymbol\delta\big|, \tag{1.8}$$

falls with the square of the step $\varepsilon$. If $\mathbf g$ is wrong by any amount, $T$ falls
only in proportion to $\varepsilon$ once the step is small enough. Halving the step again and
again therefore exposes even a small error. This comparison is known as a Taylor test.

### Methods

**The pore and its parameters.** We used the base pore and added a ring of fixed charge inside
the membrane, 1 nm behind the wall. The ring carries −4 $e$, is centred at $r=3.0$ nm and
$z=+1.5$ nm, and has a Gaussian profile 0.4 nm wide. Eleven parameters describe small changes
(Figure 1-a). Five of them displace the wall. They change the radius, tilt the wall into a cone,
draw a constriction at the centre, raise a bump at the *cis* mouth, and change the thickness of
the membrane. In the last case both faces move outwards and take their reservoirs with them. The
other six change the charge: the mean charge of the wall and its slope along the pore, and the
charge, height, radius and width of the ring. Table C.1a gives the formulas.

![A pore cross-section with five displaced walls, the charge parameters labelled, and a mesh before and after its
deformation.](figures/1-a.svg)

**Figure 1-a.** The eleven parameters of the gradient. (a) Five displace the pore's boundary,
drawn here by 0.7 nm, far more than the small changes that the gradient describes. (b) Six change
its fixed charge, which sits on the wall and in a ring inside the membrane. (c) The mesh before
and after the wall is drawn in by 0.6 nm at the centre of the pore.

We computed the gradients of three quantities, the current $I$, the part of it that Na⁺ carries,
and the electro-osmotic flow $Q$, in three states: 0.1 M NaCl at +100 mV and at −100 mV, and 1 M
at +100 mV. The equations were those of ePNP-NS with all its corrections and without
stabilisation, and the bias was raised in steps of 50 mV. The working mesh leads to 23,190
unknowns. A finer mesh with 6,063 triangles and a coarse one with 482 served for comparisons.

**How the gradient was built.** The scripts call the program as a library. They assemble every
term of the residual again with an explicit rule for its sampling points, which was found by
matching the program's own result term by term. They then take the matrix of the last Newton
step, solve once with its transpose, form the derivatives of the terms with respect to the
displacement, and pass once backwards through the chain of the wall distance. The displacement
inside the mesh is the solution of

$$-\nabla\cdot\left(\frac{1}{h}\nabla\chi_r\right) = 0, \tag{1.9}$$

with the prescribed value on the wall and zero on the axis, at the electrodes and at the outer
boundary. The size $h$ of each element enters so that the small triangles at the wall move almost
rigidly. With a constant coefficient instead the working mesh would become unusable from 0.3 nm.
For the ring we wrote its density as a formula, which can be differentiated, and compared it with
the two forms that the program uses: a table on a grid, and a charge deposited on the elements
from the positions of atoms. The flow $Q$ is an integral over the pore, weighted with an
indicator function that belongs to the mesh. We held the indicator while the mesh deformed, which
for the membrane's thickness is also what the program does.

Nothing in the program had to be changed for the gradient. One fault had to be repaired before
pores with other radii could be compared, and the chapter *What we learned beside the questions*
describes it.

**The criteria,** fixed before the runs, followed the possible errors one by one.

- *The transposition.* The adjoint and the tangent of Eqs. (1.2) and (1.3) must agree to a
  relative $10^{-10}$. This tests the algebra of the transposed solve and cannot find a term that
  both routes miss.
- *The charge and the shape.* For each parameter, and for one random combination of the charge
  parameters and one of the shape parameters, the remainder of Eq. (1.8) must fall with an order
  of at least 1.9 over three consecutive halvings, and the gradient must agree with a central
  difference to $10^{-6}$. The steps went from $2\times10^{-3}$ of each parameter's unit down to
  a 64th of that. Every perturbed state was solved again, far beyond the program's normal
  tolerance.
- *The validity of the deformed meshes.* All safety checks of the program must pass on them.
- *The visibility of the distance.* If the wall-distance chain is left out, the gradient must be
  wrong by at least $10^{-3}$. This is a control. If it did not fail, the Taylor test would say
  nothing about the chain.
- *The carried charge.* Deforming the mesh by 0.1 nm must change neither the total charge nor
  that of any element by more than $10^{-10}$, and the gradient must pass the Taylor test with a
  carried charge as well.
- *The fresh mesh.* The gradient must lie within 2% of the slope that is obtained from nine
  pores, each meshed from its own input file, with changes of the radius or the thickness of up
  to ±0.2 nm. A gradient can be exact for one deforming mesh and still not be that of the pore,
  if the mesh has a say in the result. This is the only criterion that tests the pore itself.
- *The cost.* One gradient with respect to all eleven parameters must not take longer than one
  solve of a slightly changed pore.

After these we built several gradients that were wrong on purpose, to see whether the test would
find them. If the shape criterion had failed while that for the charge held, only the charge
would have been offered to a gradient-based search.

### Results

**The gradient is exact.** Adjoint and tangent agree to $2.2\times10^{-12}$. All 117 combinations
of a state, a direction and a quantity pass the Taylor test. One of them, the flow and the charge
of the ring at 1 M, passes because its remainder is too small to have an order: the flow is
almost exactly linear in that charge. The largest error against a central difference is
$1.0\times10^{-7}$, for the flow and the height of the ring at 0.1 M and +100 mV, and the largest
one for a change of shape is $2.7\times10^{-8}$ (Figure S1-1). No safety check failed on any
deformed mesh. With a carried charge the error is $2.5\times10^{-8}$ at most, and every element
keeps its charge to $8\times10^{-16}$.

![Errors of the gradient for all directions, states and quantities on a logarithmic axis, all below the
limit.](figures/S1-1.svg)

**Figure S1-1.** The difference between the adjoint gradient and a central difference, for every
direction, state and quantity. The line at $10^{-6}$ is the limit that we had set.

**It is also the gradient of the pore.** Table 1.1 compares the gradient with the slope through
nine freshly meshed pores (Figure S1-2). They agree far better than the 2% that we had asked for,
and each difference is within one standard error of the fitted slope.

**Table 1.1.** The adjoint gradient and the slope of a quadratic fit through nine freshly meshed
pores, at 0.1 M and +100 mV. The membrane grows by twice the displacement of its faces.

| Quantity | Parameter | Adjoint | Slope of the fit | Difference | Standard error of the slope |
|---|---|---|---|---|---|
| Current | radius | 110.08 pA/nm | 110.06 pA/nm | 0.019% | 0.024% |
| Flow | radius | 1.2508 nm²/ns | 1.2505 nm²/ns | 0.022% | 0.023% |
| Current | displacement of the faces | −20.13 pA/nm | −20.17 pA/nm | 0.16% | 0.17% |
| Flow | displacement of the faces | −0.10739 nm²/ns | −0.10725 nm²/ns | 0.13% | 0.28% |

![Two panels with the current of freshly meshed pores against radius and thickness, with a fitted curve and the tangent of the
adjoint.](figures/S1-2.svg)

**Figure S1-2.** The current of 17 freshly meshed pores, nine for the radius and nine for the
thickness of the membrane with one in common, with the quadratic fit and the tangent that the
adjoint predicts for the base pore.

**What the gradients say about the pore.** The numbers can be read as physics (Table 1.2). A
cylinder filled with a uniform electrolyte would have a resistance of the lumen that falls with
the square of its radius, and a resistance of the mouths that falls with the radius itself. At
1 M we find $\mathrm d\ln I/\mathrm d\ln R=1.84$, close to the square. At 0.1 M the exponent is
1.43, because much of the current is carried by the counter-ions of the wall, and their number
grows with the circumference and not with the area. The thickness tells the same story: a
membrane that is 1% thicker lowers the current by 0.67% at 1 M and by 0.39% at 0.1 M, where the
well-conducting lumen contributes less to the total resistance. The charge of the wall matters at
0.1 M and hardly at all at 1 M. To first order, removing it would cost 29% of the current in the
first case and 0.2% in the second. For comparison, a uniform electrolyte in a pore of this shape
would give exponents of 1.66 for the radius and −0.66 for the thickness. The larger exponent of
the radius at 1 M fits the slow layer of ions at the wall, which takes up less of a wider pore.
The exponents and percentages are our reading of the gradients. We did not test these
explanations.

**Table 1.2.** Some gradients on the working mesh. The bases are 154.5, −159.1 and 1,024 pA.
Table C.1b lists all of them.

| Change | 0.1 M, +100 mV | 0.1 M, −100 mV | 1 M, +100 mV |
|---|---|---|---|
| Current per nm of radius | 110.1 pA | −113.5 pA | 943.8 pA |
| Current per nm by which each face moves out | −20.13 pA | 23.76 pA | −230.3 pA |
| Current per +0.05 C/m² of wall charge | −44.82 pA | 42.47 pA | −2.10 pA |
| Current per +4 $e$ of the ring | −2.34 pA | 6.73 pA | 2.53 pA |

On the finer mesh most of the gradients change by less than 0.3%. The exceptions are small
numbers: the current's response to the wall charge at 1 M changes by 1.5%, and the flow's
response to the height of the ring at 0.1 M and +100 mV, where contributions nearly cancel, by
16%.

**The distance to the wall cannot be left out.** Without its chain the gradient of the current
with respect to the radius is wrong by 2.1% at 0.1 M and 1.9% at 1 M. This is 20 times more than
our limit for the control, and $10^9$ times the error with the chain. At 0.1 M and +100 mV its
share is 1.9 to 2.6% for the four changes that move the wall radially, and 0.6% for the
thickness. It reaches 14.5% for the conical wall at 1 M, whose total effect is small
(Table C.1c). The share is not a property of the pore. It is the part that the moving mesh does
not already account for, and another extension gives another share.

**The deliberately wrong gradients were found** (Table 1.3). With the package's own choice of
sampling points the error is about $10^{-4}$. With the ring stored on a grid it is 0.1 to 2%, and
no message tells the user. Keeping the density of a deposited charge instead of its amount costs
up to 10%, because each element then gains or loses charge: 0.1 nm of the radius or of the
thickness changes the total by about 3%. In one case the control did not reach its limit. At 1 M
this mistake changes the gradient along the radius by only $7.8\times10^{-4}$, probably because
the salt screens the ring. The criterion for a carried charge was judged at 0.1 M, where the
control did fail.

**Table 1.3.** Relative errors of gradients of the current that were built wrong on purpose.

| Mistake | Parameter | Limit | 0.1 M, +100 mV | 0.1 M, −100 mV | 1 M, +100 mV |
|---|---|---|---|---|---|
| Other sampling points | radius | above $10^{-5}$ | $2.1\times10^{-4}$ | $2.4\times10^{-4}$ | $1.0\times10^{-4}$ |
| Ring on a grid | radius | above $10^{-3}$ | $4.8\times10^{-3}$ | $2.3\times10^{-2}$ | $2.7\times10^{-3}$ |
| Ring on a grid | bump at the mouth | above $10^{-3}$ | $1.3\times10^{-3}$ | $6.0\times10^{-3}$ | $2.6\times10^{-3}$ |
| Deposited charge held | radius | above $10^{-3}$ | $6.0\times10^{-3}$ | $1.7\times10^{-2}$ | $7.8\times10^{-4}$ |
| Deposited charge held | thickness | above $10^{-3}$ | $3.8\times10^{-2}$ | 0.10 | $3.7\times10^{-3}$ |

**It is cheap.** On the working mesh the gradient of the current with respect to all eleven
parameters took 1.10 s, against 2.76 s for a solve that starts from the neighbouring pore: 0.40
of a solve. On the finer mesh the ratio was 0.39. Most of the time goes into assembling the
matrix, factorising it and assembling the derivatives, and the transposed solve takes only 0.08
s. If the matrix of the last Newton step is kept, the ratio falls to 0.23 (Table C.1e). The peak
memory was 308 MB, compared with 300 MB for the solve alone.

**Where along the wall the shape matters.** The adjoint also gives the derivative at every point
of the wall, from the same solve (Figure A1-1). At 0.1 M about half of the response of the
current to a displacement comes from the wall within 0.5 nm of a rim, which is only 17% of the
wall's length. At 1 M it is 31%, and 67% for the flow. The two nodes on the rims alone hold 7 to
34%. We think the reason is that the current crowds at a sharp corner, so that moving it has a
large effect. A sharp corner is also where the solution is singular, and the value at its node
says as much about the mesh as about the pore.

![An animation of the sensitivity of the current along the wall as the bias changes.](figures/A1-1.svg)

**Figure A1-1.** How the current responds to a small outward displacement of the wall and to a
small change in its charge, at each height along the wall and as the bias changes. At the rims
the values belong to the mesh as much as to the pore. An illustration solved for this report.

### Discussion

**Why exactness is worth the trouble.** One could object that a gradient within 2% would be good
enough for a search. The errors of the usual shortcuts are not constant, however. In Table 1.3
they range from 0.01 to 10%, they change with the salt, and near an optimum, where the gradient
becomes small, they can turn its sign. The alternative without an adjoint is to compare two
freshly meshed pores, and it is not better. For radii 0.02 nm apart the quotients missed the true
gradient by +0.86 and −0.92%, due to the curvature of $I(R)$. A centred difference removes the
curvature and was still off by 0.70%, since two meshes differ by 0.015 pA more than the two pores
do. Only at a distance of 0.04 nm did the error fall to 0.03%. An exact gradient does not have to
balance these two errors against each other.

**How far a mesh can be deformed.** An optimiser changes the pore step by step, and at some point
the deformed mesh has to be replaced. On the working mesh no direction failed before 0.75 nm, and
then because of badly shaped triangles (Table C.1d). Up to there the deformed mesh and a fresh
one gave the same current to $1.7\times10^{-4}$ when the radius was changed, and to
$2.6\times10^{-4}$ at 1 nm inwards. On the coarse mesh the distance to the wall failed first for
the radius and the bump, from 0.4 nm, while the triangles still looked healthy. A design tool
must therefore test both, and test them on the displaced nodes. At present the program reads the
original coordinates and finds nothing wrong with any deformation.

**What the independent check confirmed and corrected.** Before the spike began, the reviewer of
the brief had built an adjoint of their own. It agrees with ours to $1.4\times10^{-12}$ for all
eleven parameters in two of the states. The later check repeated a large part of the Taylor tests
with its own solves and found orders of 1.99 to 2.00. It also fed wrong gradients to our test,
and they failed. It changed the reading of the results in four places.

- *Fresh meshes were tried for two of the five shapes, in one state.* The cone, the constriction
  and the bump were never compared with a freshly meshed pore. For the radius the evidence is
  strong, also in the other two states, where five more pores agree to 0.043%. For the thickness
  the 0.16% is partly luck, because a cubic fit gives 0.57% for the current and 0.96% for the
  flow. The comparison is good to about 1% there.
- *The cost depends on the solve one compares with.* The 0.40 refers to a solve that starts with
  small Newton steps, as the program does by default. From a neighbouring solution one can start
  with full steps, and the ratio is then 0.67, to about a tenth. This is the number for planning
  an optimiser.
- *The largest error looks larger when it is measured against the derivative itself.* The flow
  hardly depends on the height of the ring, and we had divided by a minimum size. Without it the
  error is $2.2\times10^{-7}$, which still passes.
- *For the charges of atoms less was shown than we had written.* The agreement of adjoint and
  tangent was tested for the wall charge and the radius only, and no atom's charge was varied.

One further test concerned a variant of the chain in which the distance is smoothed, which the
program does not use. Our first measure of the agreement between its tangent and its transpose
came out at $1.02\times10^{-10}$, just above the $10^{-10}$ that we had asked for. That measure
divided rounding errors by a number that happened to be nearly zero. Two measures that we added
after seeing it gave $8\times10^{-14}$ and $2\times10^{-14}$. The brief had not said how the
difference should be normalised. The test was read as passed, and the author confirmed this
reading on 23 December 2026. It does not affect the verdict.

**A carried charge brings a choice of its own.** If the material moves, the positions of the
charges depend on how the displacement of the wall is continued into the membrane. With a second
extension, which dies away 1 nm behind the wall, the gradient with respect to the radius changed
by 0.17%, from 109.66 to 109.85 pA/nm. For the ring that is fixed in space the same change of
extension made a difference of $4\times10^{-5}$ only. Both gradients are exact, each for its own
assumption. In a protein the charges lie closer to the wall, and the effect may be larger. How a
protein deforms when its wall moves is a modelling question, and the adjoint does not answer it.

**What was not tested.** We showed that a gradient is exact and affordable on one straight
cylinder. We did not show that a design tool built on it works. A curved wall or a real protein
pore, a stabilised solve and the logarithmic variables were not tried. The limits on the
concentration and the distance in the fits were either inactive or without weight: only the cap
of the distance at 3 nm was active, at 13.5% of the sampling points, where the corrections have
already reached their bulk values. A limit that carries weight would leave a kink in the current,
and the gradient would be one-sided there. Moving a solution to a new mesh, meshing again within
a loop and the optimiser itself are open as well.

### Consequences for the replan

The verdict is that the gradient is feasible, and that the second level of the design tool may be
planned (Appendix A). It may be planned for the shape of the wall and for its charge, without
stabilisation.

- **The plan should budget 0.67 of a solve for one gradient,** whatever the number of parameters.
  Each further quantity, such as the flow beside the current, costs about half as much as the
  first, because the matrix can be kept.
- **Three questions come with it** (open decision 6). The plan has to choose how a displacement
  is continued into the membrane when the charge moves with the material. It needs a rule for
  when to mesh again, with safety checks that see the moved nodes. And it has to treat the rims,
  either by rounding them or by a measure of the gradient that smooths it, because a free contour
  would otherwise be shaped by the mesh.
- **The program needs a few openings, and no repair.** The wall distance should be available
  together with its derivative, each term should tell which sampling points it uses, a fixed
  charge should come with a formula that can be differentiated, and the tests of the mesh and of
  a deposited charge should notice a deformation.
- **The sensitivity to single atoms can use the same adjoint state.** What it adds is the map
  from an atom's charge to the elements, which is linear. Its own tests have still to be run.

## Spikes 2 and 2b: a one-dimensional model to screen pores

### Motivation

The search for a good pore, the first level of the design tool of the previous chapter, has to
look at many candidates. Each of them costs a solve of the full equations on a two-dimensional
mesh, which takes seconds to minutes. A much simpler model might be good enough to discard the
poor candidates at once, so that the expensive one is only asked about the rest. Such a filter
does not have to predict the current. It is enough if it puts the pores in the right order.

For a straight pore with a uniform charge the simple model almost suggests itself. Far from its
ends the pore looks the same at every height, and the ions arrange themselves in the field of the
wall as a function of the radius only. This is a one-dimensional problem that a computer solves
in less than a millisecond. From the radial profile follow the conductance of the lumen per unit
length and the flow that a field drives through it. What remains are the two ends. The current
has to converge from the wide reservoir into the narrow mouth, and this adds a resistance that is
well known for an uncharged pore. The whole pore is then a small electrical circuit: mouth,
lumen, mouth.

We asked whether this model ranks cylindrical pores in the same order as ePNP-NS in two
dimensions, closely enough that a search may discard candidates on its word alone. The answer of
the first study, Spike 2, was no, and the reason turned out to be the mouths. A second study,
Spike 2b, tested two corrected descriptions of the mouths on pores that had not been computed
before. We describe the two together.

### Theory

**The lumen.** We consider an infinitely long pore of radius $R$ with a surface charge $\sigma$.
At equilibrium in the radial direction each ion follows a Boltzmann distribution in the potential
$\varphi(r)$ of the double layer, and the potential follows from the charge of the ions:

$$\frac{\varepsilon}{r}\frac{\mathrm d}{\mathrm dr}\left(r\frac{\mathrm d\varphi}{\mathrm dr}\right) = -F\,(c_+-c_-),\qquad
c_\pm = c_0\,\mathrm e^{\mp\varphi/V_\pm},\qquad
\varepsilon\left.\frac{\mathrm d\varphi}{\mathrm dr}\right|_R = \sigma. \tag{2.1}$$

Here $c_0$ is the concentration in the reservoirs. The voltage $V_i=D_i/(F\mu_i)$ would be $RT/F$
for both ions if the Einstein relation held. In ePNP-NS it does not, and we use the values that
the model gives each ion at $c_0$. An axial field pulls on the net charge and drags the water
along. Per unit field the balance of this force and the viscous friction gives the velocity

$$u_1(r) = -\int_r^R\frac{\varepsilon\,\varphi'(s)}{\eta(s)}\,\mathrm ds,\qquad q_1 = \int u_1\,\mathrm dA, \tag{2.2}$$

which vanishes at the wall. The field moves an ion in two ways, by its own migration and by
carrying it along with the water. Per unit length the conductances of the lumen for the two ions
are

$$g_\pm = m_\pm \pm a_\pm,\qquad m_i = F^2\int c_i\,\mu_i\,\mathrm dA,\qquad a_i = F\int c_i\,u_1\,\mathrm dA. \tag{2.3}$$

The water moves both ions in the same direction, and because their charges are opposite it adds
to the current of one and subtracts from that of the other.

**The mouths.** Outside the pore the current converges from all sides. If the reservoir were a
set of hemispherical shells around the mouth, the resistance of all shells from the radius $R$
outwards would be $\int_R^\infty\mathrm d\rho/(2\pi\rho^2\kappa)=1/(2\pi R\kappa)$, where
$\kappa$ is the conductivity of the electrolyte. The exact result for a flat circular opening is
$1/(4R\kappa)$ (Hall, 1975). For an uncharged pore in a uniform electrolyte the conductance is
therefore

$$G_\mathrm{bulk} = \kappa_0\left[\frac{L}{\pi R^2}+\frac{1}{2R}\right]^{-1}. \tag{2.4}$$

The second term, the *access resistance* of both mouths, dominates as soon as the pore is wider
than it is long. We divide all conductances by $G_\mathrm{bulk}$ with the conductivity at
infinite dilution, $\kappa_0$. This removes the trivial effect of the size and leaves what the
charge does.

**Joining the parts.** The question is how lumen and mouths combine when the lumen is charged.
Three answers play a role in this chapter (Figure 2-b). In the first study every ion had a
circuit of its own. We call this the *original mouth term*:

$$G = G_++G_-,\qquad G_i = \left[\frac{L}{g_i}+\frac{1}{2R\kappa_i}\right]^{-1}, \tag{2.5}$$

where $\kappa_i$ is the part of the bulk conductivity that ion $i$ contributes. The idea is that
Na⁺ and Cl⁻ do not exchange charge on the way, so each has to pass both mouths by itself. The
transport number is $t_+=G_+/G$. The second possibility is a *single series* for the total
current, in which the mouths conduct with both ions together:

$$G = \left[\frac{L}{g_++g_-}+\frac{1}{2R\kappa}\right]^{-1},\qquad \kappa=\kappa_++\kappa_-. \tag{2.6}$$

The two differ when the pore passes only one of the ions. If only Na⁺ gets through, its mouths
have to do without the help of Cl⁻ in Eq. (2.5), and their resistance is $\kappa/\kappa_+$ times
that of Eq. (2.6), or 2.55 times at 0.01 M. The transport number of the model with a single
series was taken from Eq. (2.5).

![Three circuits drawn over the same pore: a separate path for each ion, a single path for both, and separate paths with changed mouths
and an extra branch for the flow.](figures/2-b.svg)

**Figure 2-b.** The three ways of joining the lumen to its two mouths, drawn as circuits. The
bars give the resistances for one strongly charged pore at low salt, where the terms differ most.
The mouths then resist far more than the lumen, and the original mouth term overestimates them.
It predicts a conductance of 0.09 nS where the 2D model gives 0.22 nS. The single series gives
0.22 nS and the corrected ion-specific term 0.19 nS.

**A corrected ion-specific mouth term.** The third possibility keeps a circuit for each ion and
repairs two things in it. The first is the composition of the mouths. The cloud of counter-ions
does not end sharply at the end of the pore. It spills out, so the mouth conducts Na⁺ better than
the bulk does. We describe this with a concentration that relaxes from the mouth to the
reservoir. With $\bar c_i$ the average concentration in the lumen, the resistance of the two
mouths for ion $i$ becomes

$$\varrho_i = \frac{f_i}{2R\kappa_i},\qquad
f_i = R\int_R^\infty\mathrm e^{-\psi_i(\rho)}\,\frac{\mathrm d\rho}{\rho^2},\qquad
\psi_i(\rho) = \frac12\ln\frac{\bar c_i}{c_0}\;\frac R\rho\,\mathrm e^{-(\rho-R)/\lambda}. \tag{2.7}$$

This is again the picture of the hemispherical shells, now filled with an electrolyte whose
concentration of ion $i$ is $c_0\mathrm e^{\psi_i}$. At the mouth it equals $\sqrt{\bar c_ic_0}$,
the geometric mean of the values inside and outside, and further out it falls to $c_0$ as a
screened potential does, over the screening length $\lambda$. The factor ½ is an assumption. It
is the result at small potentials for the end of a long charged cylinder in a uniform medium,
where two half-cylinders add up to an infinite one, so that the potential at the end is half of
that far inside. The factor $f_i$ is 1 for an uncharged pore, smaller than 1 for the counter-ion
and larger for the co-ion.

The second repair concerns the flow. In a wide pore at high salt the water carries bulk
electrolyte, equal amounts of Na⁺ and Cl⁻, and this is no net current. In Eq. (2.3) it raises
$g_+$ and lowers $g_-$ by the same amount. If each is then put in series with its own mouths, the
two changes no longer cancel, and the model invents a loss of conductance. The water, however,
brings the same salt through the mouths without any resistance. We therefore write for each ion
that migration alone needs a drop of voltage. Let the flow through the pore per applied volt be
$q_1e$, where $e$ is the effective field in the lumen. In the lumen the current that migrates is
$I_i\mp a_ie$, and in the mouths it is $I_i\mp Fc_0q_1e$. Both drops together make up one volt,
which gives

$$I_\pm = \frac{1 \pm a_\pm e\,\dfrac{L}{m_\pm} \pm Fc_0\,q_1e\,\varrho_\pm}{\dfrac{L}{m_\pm}+\varrho_\pm},\qquad
G = I_++I_-,\qquad t_+=\frac{I_+}{G}. \tag{2.8}$$

**The flow through the whole pore** is the same in all three versions. The mouths take a part of
the voltage and also hinder the water, so

$$Q = q_1\,e\,V,\qquad e = \frac{s\,h}{L},\qquad s = \frac{L/g}{L/g+1/(2R\kappa)},\qquad h = \frac{1}{1+3\pi R/(8L)}, \tag{2.9}$$

with $g=g_++g_-$. The factor $h$ compares the resistance to flow of the lumen with that of the
two mouths (Appendix B.2).

**A rule on one line.** Before building a model one should ask whether a simple number does the
same job. The wall needs $2|\sigma|/(FR)$ counter-ions per volume of the pore, while the
reservoir offers $c_0$. The ratio $|\sigma|/(c_0R)$ thus says how strongly the charge of the wall
dominates the pore. We used it as an *index* that ranks the normalised conductance, as
$-\sigma/(c_0R)$ it ranks the transport number, and $-\sigma R$ ranks the flow. A one-dimensional
model is worth having only if it does better.

### Methods

**The pores.** Both studies used uniformly charged cylinders between two reservoirs of NaCl at
+50 mV (Figure 2-a). The first covered all 450 combinations of five concentrations from 0.01 to
1 M, six radii from 0.5 to 5 nm, five wall charges from −0.1 to +0.03 C/m² and three thicknesses
of 4, 6 and 12 nm. The second covered 360 combinations of four concentrations from 0.02 to 0.6 M,
six radii from 0.6 to 5 nm, five charges from −0.1 to +0.02 C/m² and thicknesses of 5, 8 and
12 nm (Table C.2a). None of its concentrations occurs in the first study, so every pore was new.
This was necessary because both corrected mouth terms had been chosen with the results of the
first study in view. A further block of 48 pores had a membrane of 20 nm or a wall charge of
−0.15 C/m², both beyond the ranges of the first study.

![A chart of the levels of radius, charge, concentration and thickness in both studies, with the narrowest and the widest pore drawn to
scale.](figures/2-a.svg)

**Figure 2-a.** The cylindrical pores of the two studies. (a) The levels of the four parameters.
The second study shares no concentration with the first, so none of its designs had been seen
when the two corrected mouth terms were chosen. (b) Three extreme pores, drawn to one scale with
the longest and the shortest Debye length.

**The reference** was ePNP-NS in two dimensions with all its corrections and the program's own
rule for the size of the triangles at the wall. The charge was raised from zero in steps, with
each solution as the start for the next. The finite size of the reservoir needs care: at low salt
a pore feels its surroundings over a long distance. A first test on twelve pores showed that the
conductance still changed by up to 2% when the reservoir was doubled. We therefore made it three
times as large, with a radius of at least 60 nm and up to 630 nm. In the second study we also
corrected for the remaining part. The shells beyond the radius $R_\mathrm{res}$ add a resistance
that the model leaves out,

$$\frac{1}{G_i^\infty} = \frac{1}{G_i}+\frac{1}{\pi\kappa_iR_\mathrm{res}}, \tag{2.10}$$

which lowered the conductance by 0.36% in the median and by 2.5% at most. All pores in both
studies could be solved.

**The one-dimensional models.** Equation (2.1) was solved with finite volumes on 400 intervals
and Newton's method. In the most complete version of the first study the local properties are
those of ePNP-NS: inside the integrals of Eqs. (2.2) and (2.3) the mobilities and the viscosity
depend on the local concentration and on the distance to the wall. Two simpler versions used
constant properties, at infinite dilution or at the concentration of the reservoir. No version
contains a steric term or a permittivity that varies in space. No parameter was fitted to the
reference. The second study took over the most complete version, changed the mouths, and kept the
original mouth term as a control.

**How a ranking is judged.** We used Spearman's rank correlation $\rho$, which is 1 if two lists
have the same order and 0 if they have nothing to do with each other. The criteria were the same
in both studies.

- *Conductance.* For $G/G_\mathrm{bulk}$ the correlation must reach 0.90 over all pores together.
  A search usually compares pores that are alike, so we also looked at groups of 15 pores with
  the same concentration and radius. There the median must reach 0.80, and no group may fall
  below 0.50.
- *Transport number and flow.* For $t_+$ the limits were 0.90 overall and 0.80 in the median
  group. For $Q$ they were 0.85 and 0.70, and they decide only whether a search for the flow may
  use the filter.
- *Filtering.* The model has to work as a filter. At each concentration it keeps the best three
  tenths of the pores by its own values, and we look how many of the truly best tenth are among
  them. On average it must keep 90% of them, and at no concentration may the best pore that it
  keeps fall short of the best of all by more than 5% of the range. This was asked for the
  largest conductance, for the largest transport number, and for the largest transport number
  among the pores whose conductance is at least the median. The last is the most realistic,
  because a good design has to satisfy a condition as well. We call it the *conditional
  objective*.
- *Advantage.* The correlation for the conductance must exceed that of the index by at least
  0.03, beyond statistical doubt.
- *Cost.* One evaluation must take at most 50 ms.

Every criterion was applied to all pores and again to those with radii of 1 nm and above, which
gives two verdicts for each model. Two rules depend on how accurate the reference is. We had
assigned it an uncertainty beforehand, 1% of the conductance, 0.005 for the transport number and
3% of the flow, and we call these the *nominal errors*. A group counts only if its conductances
span at least five nominal errors, since otherwise their order could be noise. In the filter a
pore that lies within one nominal error of the last of the best may stand in for it. Appendix C.2
gives the exact rules.

### Results

**The first study: the model fails, and only at one point.** The most complete version ranks the
transport number and the flow almost perfectly, with correlations of 0.996 and 0.997, and it
needs 0.46 ms. It also ranks the conductance clearly better than the index, by 0.163 over all
pores. But it fails two criteria (Table 2.1). In five of the 28 groups that count, the
correlation of the conductance is below 0.50, down to 0.09 (Figure S2-1). Table C.2b lists all
versions and the index. All five have radii of 3.5 or 5 nm and at most 0.3 M salt. In the
conditional objective it keeps only three quarters of the best pores. The simpler versions fail
as well, and by more.

**Table 2.1.** The original mouth term in the first study. Failed criteria are in bold.

| | Conductance: all, median group, lowest group | Conditional objective: share of the best kept | Advantage over the index |
|---|---|---|---|
| Limit | 0.90, 0.80, 0.50 | 0.90 | 0.03 |
| All pores | 0.938, 0.864, **0.093** | **0.76** | 0.163 |
| Radii of 1 nm and above | **0.874**, **0.705**, **0.093** | **0.80** | 0.138 |

![A map of rank correlations over concentration and radius, with low values for wide pores at low salt.](figures/S2-1.svg)

**Figure S2-1.** Rank correlation (Spearman's $\rho$) between the conductance of the 1D model
with the original mouth term and that of the 2D reference, in each group of 15 pores that share a
concentration and a radius. Groups whose reference values are too close to rank are hatched. The
criterion required at least 0.50 in every group.

**The reason lies at the mouths.** We looked for it after the outcomes were known. We solved each
pore for three thicknesses, and the resistance grows in a straight line with the thickness, to
within 3.6%. The slope belongs to the lumen and the intercept to the mouths, so the two parts can
be compared one by one. At −0.1 C/m² and 0.01 M the mouths hold 90 to 97% of the resistance of a
6 nm pore, and the model makes them 1.8 to 2.7 times too resistive. The lumen is up to 1.9 times
too resistive, but hardly matters there. Without charge, lumen and mouths are right within 3 and
16% (Table C.2c).

This explains the wrong order. In the reference a stronger wall charge almost always raises the
conductance: going from 0 to −0.1 C/m² raises it in 83 of 90 pores. The model lowers it in 28 of
these. It has made the pore selective for Na⁺ and then sends the Na⁺ through mouths in which it
is as dilute as in the reservoir. The strongly charged pores end up at the bottom of their group
where they should be near the top (Figure S2-2). Without the pores at −0.1 C/m² the lowest group
would reach 0.59.

![Two-dimensional reference against one-dimensional model on logarithmic axes, coloured by concentration, with the strongly charged pores
below the diagonal.](figures/S2-2.svg)

**Figure S2-2.** Conductance over its bulk value, by the 1D model with the original mouth term
and by the 2D reference, coloured by concentration. The pores with the strongest wall charge are
marked.

The two-dimensional solutions show what the model misses. On the axis at the mouths of a strongly
charged pore at 0.01 M, Na⁺ is 20 to 29 times as concentrated as in the reservoir for a radius of
1 nm, and 3 to 4 times for 5 nm (Figure A2-1). The ion cloud spills out of the pore and carries
current there.

![An animation of the concentration of the counter-ion around a mouth as the wall charge grows.](figures/A2-1.svg)

**Figure A2-1.** The counter-ion's concentration around a mouth as the wall charge rises at low
salt, beside what the original and the corrected mouth terms assume there. An illustration solved
for this report.

**The second study: both corrections repair the ranking.** On the new pores the original mouth
term fails again, with a lowest group of −0.15. The failure is thus reproducible, and passing
means something. The model with a single series meets all criteria on both ranges. The one with
the corrected ion-specific mouth term meets them for all pores and fails for radii of 1 nm and
above, where it keeps nine of the twelve best pores of the conditional objective instead of the
eleven that 90% requires (Table 2.2 and Figure S2b-1).

**Table 2.2.** The second study with the nominal errors. Failed criteria are in bold. All models
meet the criteria on the transport number (0.997 to 0.998 over all pores), the flow and the cost,
and lose nothing in the other two objectives, with one exception: the original term keeps 92% for
the largest conductance at 1 nm and above.

| Mouth term, range | Conductance: all, median group, lowest group | Conditional objective: share of the best kept | Advantage over the index | Outcome |
|---|---|---|---|---|
| Limit | 0.90, 0.80, 0.50 | 0.90 | 0.03 | |
| Single series, all pores | 0.980, 0.898, 0.718 | 1.00 | 0.174 | passes |
| Single series, 1 nm and above | 0.973, 0.868, 0.718 | 1.00 | 0.219 | passes |
| Corrected ion-specific, all pores | 0.991, 0.952, 0.854 | 0.90 | 0.185 | passes |
| Corrected ion-specific, 1 nm and above | 0.992, 0.948, 0.854 | **0.75** | 0.238 | fails |
| Original, all pores | 0.925, 0.812, **−0.146** | **0.80** | 0.119 | fails |
| Original, 1 nm and above | **0.826**, **0.568**, **−0.146** | **0.75** | **0.073** | fails |

![Three maps of rank correlation over concentration and radius for the three mouth terms.](figures/S2b-1.svg)

**Figure S2b-1.** The rank correlation of Figure S2-1 for the pores of the second study, for the
model with a single series, for the one with the corrected ion-specific mouth term and for the
original mouth term as a control. The two groups at 0.6 M and radii of 4 and 5 nm were not
scored, and their values are shown apart.

The outcomes are the same with and without the correction for the reservoir. When the charge goes
from 0 to −0.1 C/m² the conductance rises in 71 of 72 pores of the reference. The original term
lowers it in 28 of them, the corrected one in a single pore and the single series in none. The
pores of the additional block were ranked well by both corrected models, with correlations of at
least 0.97. The original term and the index also exceed the limit of 0.80 there, so the block
shows that the corrections still work for a thicker membrane and a stronger charge, and does not
separate them from the rest.

**One of the two also predicts.** The values themselves were not part of the criteria, but they
matter for what the filter can be used for. The corrected ion-specific term gives the conductance
within 20% for 91% of all pores and 98% of those with radii of 1 nm and above. Its median error
is +4%, and the worst one is a factor of 1.68, for a radius of 0.6 nm with a weak charge at low
salt. The model with a single series is too high for every one of the 360 pores, by 15% in the
median and by up to a factor of 2.1. For the transport number 95% of the errors are below about
0.051 in all versions.

### Discussion

**Which outcome should one believe?** Both corrected models pass with the nominal errors, which
we had fixed beforehand. The second study then showed that the reference is more accurate than
this. The doubling of the reservoir changes the corrected conductance by at most 0.05% and the
transport number by at most 0.00005, and the mesh contributes at most 0.16%. If these smaller
errors are used in the same rules, neither model passes (Table 2.3 and Figure S2b-2).

**Table 2.3.** The outcome for each choice of the errors in the rules, with the criterion that
fails and its value. The first row gives the verdict.

| Error of conductance, transport number | Single series, all pores | Single series, 1 nm and above | Corrected ion-specific, all pores | Corrected ion-specific, 1 nm and above |
|---|---|---|---|---|
| 1%, 0.005 (nominal) | passes | passes | passes | fails, conditional objective 0.75 |
| 0.16%, 0.005 | fails, lowest group 0.454 | fails, lowest group 0.454 | passes | fails, 0.75 |
| 1%, 0.0002 | passes | passes | fails, conditional objective 0.85 | fails, 0.75 |
| 0.16%, 0.0002 (measured) | fails, lowest group 0.454 | fails, lowest group 0.454 | fails, 0.85 | fails, 0.75 |

![A chart of pass and fail for the two corrected models against the assumed error of the reference.](figures/S2b-2.svg)

**Figure S2b-2.** Whether each corrected model passes, by the uncertainty that is assigned to the
2D reference. The nominal errors were fixed beforehand and give the verdict. The smaller ones are
those that we measured afterwards.

The two models fail for different reasons. For the single series it is one group, the widest
pores at 0.6 M. Their conductances differ by only 3 to 4%, which is 3.1 nominal errors and less
than the five that we had required, so the group had not counted. We now know that these small
differences are real, since a finer mesh gives the same order, and that the model gets them wrong
with a correlation of 0.454. It has the same weakness at 1 M in the first study. The corrected
ion-specific term ranks this group with 0.64. In the second group that had not counted, at 4 nm
and with a range of 4.1 nominal errors, the two reach 0.56 and 0.74. It fails for all pores
through the transport number: one of the best pores it loses is replaced by a substitute whose
transport number lies 0.0031 below the last of the best, which the nominal error of 0.005 allows
and the measured one does not. In numbers, the single series fails once the error of the
conductance is taken as 0.63% or less, and the corrected ion-specific term once that of the
transport number is taken as less than 0.0031. The verdicts of the second study therefore hold
with the nominal errors, and neither model has earned an unqualified pass. The mistakes that the
smaller errors reveal are real and, in size, small.

**Why a hard threshold is dangerous.** The pores that the corrected ion-specific term loses have
one thing in common. All carry −0.1 C/m² at 0.02 or 0.06 M, and their conductance lies just above
the median, by at most 14%. The model puts them just below its own median, and a threshold
exactly there throws them out, including the pore with the highest transport number at each of
the two concentrations. Any model with an error of a few per cent will lose good candidates that
lie so close to a limit. The remedy is a limit with a margin. We had fixed one before the runs,
as an additional result outside the criteria: the model admits every pore whose conductance
reaches 0.8 of its median. Both corrected models then keep all of the best pores on both ranges.
The choice of 0.8 is not critical. In an exploratory scan every value from 0.30 to 0.90 kept all
of them.

**Why is the original term wrong?** The independent check of the first study corrected our
explanation. We had blamed the access resistance of an uncharged pore. That resistance,
$1/(2R\kappa)$, is roughly right for the most strongly charged pores at 0.01 M, where the mouths
of the reference have 0.94 to 1.36 times this value. What is too large is the resistance for Na⁺
alone, by the factor of 2.55. The checker saw this as a fault of the brief, which had prescribed
separate circuits. We think that separate circuits are right in principle and that the enhanced
conduction near the mouth was missing. Two observations support this. Far from the pore the ions
do conduct separately: the change of the conductance with the size of the reservoir follows
Eq. (2.10) with an error of 0.028%, against 0.125% for a formula with the total conductivity. And
with rising salt the resistance of the mouths of a narrow, strongly charged pore moves from
$1/(2R\kappa)$ to that of Na⁺ alone. At high charge and low salt the enrichment happens to
compensate the missing chloride. The success of the corrected term fits this picture without
proving it. The factor ½ in Eq. (2.7) was not derived for a pore in a membrane, and the current
that the flow carries in the cloud outside the pore, estimated at 1.5 to 12% of that of Na⁺, is
left out. For a very narrow, weakly charged pore at low salt the correction overshoots, which is
where the largest errors occur. Lee et al. (2012) discuss a related enhancement by the conduction
along charged surfaces. We could read only the abstract of that paper.

The single series works for a different reason. It gives every pore too high a conductance,
because at −0.1 C/m² its mouths have only 0.35 to 0.9 of the true resistance. The errors seem to
be similar for pores that compete with each other, so that the order survives, but we did not
analyse this further. This makes it a good index and a poor prediction.

**What the second study does and does not add.** Its pores were new, but they lie between those
of the first study. Interpolating the old results would have predicted the three outcomes, and
the reviewer of the brief had done so before the runs. The study thus mainly shows that the
success does not hang on the old grid of parameters. The additional block goes beyond it only in
thickness and charge.

**What else the independent checks found.** Both checks wrote the one-dimensional models anew and
reproduced all values and all outcomes. In the first study they found that the nominal error of
1% is not a bound for its reference. For one pore the doubling of the reservoir changed the
conductance by 1.4%, and by our estimate 35 of the 450 pores differ by more than 1% from the
limit of an unbounded reservoir, the worst by 2.75%. No outcome changes, and in the second study
this error was removed by Eq. (2.10). A single series applied to the first study would have met
every criterion there, but it was tried after the results were known. The checker of the second
study solved ten of the pores again, and corrected our count: the corrected ion-specific term
keeps 17 of the 20 best pores and one acceptable substitute, and not 18 of the best. They also
noted that the 0.16% for the mesh comes from two pores of the additional block, whose sequence of
meshes had not reached a regular order of convergence. The estimate was widened by a factor of
three for this reason. The rule for the conditional objective has a second reading, in which the
threshold applies to $G/G_\mathrm{bulk}$. The corrected term would then pass on both ranges, and
the original one would pass this criterion for all pores of the first study, though it would
still fail the one on the conductance.

**Limits.** Both studies cover straight cylinders with a uniform charge, in NaCl, at +50 mV. A
shaped pore, a charge that varies along the axis, charged outer faces of the membrane and a
current that differs between the two signs of the bias were not studied, and a chain of
resistances cannot describe the last of these at all. Within wide pores at 0.02 M the flow is
ranked poorly, with correlations of 0.26 to 0.46, although the criterion is met. At 1 M and a
radius of 5 nm none of the three mouth terms ranks the conductance: the corrected one reaches
0.31. This lies outside the 0.6 M of the second study. The independent checks did not test the
physics of the reference itself, because they used the same program.

### Consequences for the replan

The first study failed, and its consequence, a search without a filter, has been superseded by
the second. There the single series passes on both ranges. The corrected ion-specific term passes
for all pores and fails for radii of 1 nm and above. All of this holds with the nominal errors
(Appendix A).

The brief had foreseen a rule for each outcome, but not that the two ranges would name different
models. The author decided on 23 December 2026, in the words "W2, tolerant threshold", where W2
is the corrected ion-specific term. The question was put twice, because its first wording had
wrongly said that the margin of 0.8 was found after the runs, and the answer was the same.

- **The filter can be planned with the corrected ion-specific mouth term.** It describes the
  conductance better: it ranks it better in every summary and predicts its value, which the
  single series does not. The single series leads or ties on the other criteria. It passes the
  conditional objective with the hard threshold, ranks the transport number better by 0.001 to
  0.004, and costs 0.74 ms instead of 0.80 ms.
- **No hard threshold on a conductance should be placed on it.** A condition is applied with a
  margin, and the errors above say how wide it has to be. The margin of 0.8 of the median counts
  as tested once on new cylinders.
- **The limits belong in the plan:** uniformly charged cylinders and at most 0.6 M. When the
  filter first meets shaped pores, it has to be checked again.
- **For the largest transport number alone no model is needed.** The index $-\sigma/(c_0R)$ ranks
  it with a correlation of 0.98 and loses none of the best pores in either study.

## Spike 3: the force on an analyte from the open pore alone

### Motivation

In a nanopore experiment one watches single molecules. An analyte wanders into the pore, stays
for some time, and lowers the current while it is there. How long it stays depends on the forces
along its path, and how it changes the current depends on its position. The replan foresees a
simulation of this motion in which the analyte performs a random walk under these forces
(Brownian dynamics). It needs the force and the current at every position, for every bias and
every charge of the analyte that a user asks for.

ePNP-NS can deliver both. One places a sphere in the pore, solves all equations around it and
integrates the stresses on its surface. Each such *explicit* solve gives one position at one bias
for one charge, so a map of the forces takes many of them. There is an obvious shortcut. The
empty pore, which we call the *open pore*, is solved once for each bias. Its solution tells how
fast the water flows and how strong the field is at every point. If the analyte is small it
should hardly disturb either, and the force on it should follow from the flow and the field at
the place where it would sit.

The shortcut must fail when the sphere fills the pore. The planning note for the simulation
guessed that it works up to a sphere of 0.3 of the pore's radius, and gave no source for this
number. We set out to measure it, for the force and for the current.

### Theory

**What the force consists of.** Figure 3-b shows the two ways to it. Consider a negatively
charged pore that contains a sphere, with a field along the axis. Two forces act on the sphere.
The field pulls on its charge, and the water drags it along. In a pore with a negative wall the
water follows the Na⁺ ions and flows with the field. A negative sphere is therefore pulled one
way by the field and pushed the other way by the water, and the two can be equally strong. In
addition the sphere carries an ion cloud of its own. The field pulls the cloud in the opposite
direction, and the cloud holds the sphere back.

![Left, the fields of a pore with a charged sphere in it. Right, the fields of the open pore with the outline of the sphere
dashed.](figures/3-b.svg)

**Figure 3-b.** Two ways to the force on an analyte, here a sphere of 0.3 of the pore's radius
with a charge of −4 $e$ at +50 mV. The colour gives the axial velocity. (a) The pore is solved
with the sphere in it, once for every size, position, charge and bias. (b) The open pore is
solved once for each bias, and the force follows from averages over the volume that the sphere
would occupy and from its drag. An illustration solved for this report.

In the explicit solve the total force is the integral of the electric and the viscous stress over
the surface of the sphere,

$$F = F^\mathrm{em}+F^\mathrm{hd} = \oint\mathbf e_z\cdot(\mathbf T_M+\mathbf T_H)\cdot\mathbf n\,\mathrm dS,\qquad
\begin{aligned}
\mathbf T_M &= \varepsilon\big(\mathbf E\mathbf E-\tfrac12\lvert\mathbf E\rvert^2\mathbf I\big),\\
\mathbf T_H &= -p\,\mathbf I+\eta\,(\nabla\mathbf u+\nabla\mathbf u^{\top}).
\end{aligned} \tag{3.1}$$

**The drift estimate.** A small sphere that is free to move drifts with the water and, in
addition, moves relative to it in the field, with a velocity $\mu_eE$. The *electrophoretic
mobility* $\mu_e$ contains both the pull of the field on the charge and the brake of the ion
cloud. The force that holds the sphere in place is the force that would be needed to drag it
backwards at this velocity. If $\gamma(z)$ is the friction coefficient of the sphere at height
$z$ in the pore, the force of the surroundings on it is

$$F(z) = \gamma(z)\left[\bar u_z+\mu_e\bar E_z\right], \tag{3.2}$$

where the bars denote averages over the volume that the sphere would occupy in the open pore. The
friction coefficient comes from one additional, linear solve: the sphere moves along the axis
with unit velocity through the resting electrolyte, without any electric force, and $\gamma$ is
the drag. It includes the hindrance by the pore wall, which raises it above the value
$6\pi\eta a$ of a sphere of radius $a$ in open water (Table C.3b).

**The mobility** of a sphere with the surface potential $\zeta$ was derived by Henry (1931):

$$\mu_e = \frac{2\varepsilon\zeta}{3\eta}\,f(\kappa a),\qquad
f(\kappa a) = 1+\frac12\left[1+\frac{2.5}{\kappa a\,(1+2\,\mathrm e^{-\kappa a})}\right]^{-3}. \tag{3.3}$$

The function $f$, here in the approximation of Ohshima (1994), depends on the radius of the
sphere in units of the Debye length $1/\kappa$. It grows from 1 for a sphere much smaller than
its ion cloud to 3/2 for one much larger. The formula assumes a small potential, a uniform field
and no walls.

**The reciprocal estimate.** The part of the force that comes from the flow can be had more
carefully. Let $\hat{\mathbf u}$ be the velocity field of the additional solve, in which the
sphere moves with unit velocity. The *reciprocal theorem* for slow viscous flow connects two
flows in the same geometry. Applied to this one and to the flow that a body force $\mathbf f$
drives past the sphere at rest, it gives (Appendix B.3)

$$F^\mathrm{hd}_z = \int\mathbf f\cdot\hat{\mathbf u}\;\mathrm dV. \tag{3.4}$$

The force on the sphere is thus the body force, weighted at each point with the velocity that the
water there would have if the sphere moved. This is exact for the body force of the blocked pore.
The estimate uses the electric body force of the open pore,
$\mathbf f=\rho_\mathrm{ion}\mathbf E$, in place of $\gamma\bar u_z$ in Eq. (3.2) and keeps the
second term.

**From the force to a landscape.** For the motion along the pore the work done by the force
counts. We integrate it into an energy

$$\Delta U(z) = -\int_{z_0}^{z}F(z')\,\mathrm dz', \tag{3.5}$$

starting 7.5 nm outside one mouth. Its change across the whole pore is called the *step*. The
time that an analyte needs to escape over a barrier grows exponentially with its height. An error
of 1 $kT$ therefore changes a dwell time by a factor of 2.7.

**The current.** The sphere takes away cross-section from the electrolyte. If the lumen is cut
into thin slices, each loses the area of the sphere at that height, and the resistance grows by

$$\Delta R = \frac{1}{\kappa_L}\int\left[\frac{1}{\pi\,(R^2-a(z')^2)}-\frac{1}{\pi R^2}\right]\mathrm dz',\qquad
\frac{\Delta I}{I} = \frac{\Delta R}{V/I+\Delta R}. \tag{3.6}$$

Here $a(z')$ is the radius of the sphere's cross-section at height $z'$, $\kappa_L$ the effective
conductivity of the lumen in the open pore, and $\Delta I/I$ the *blockade*. This is the
*excluded-volume estimate*. It assumes that the current spreads evenly over what remains of each
slice. In reality the field lines have to bend around the sphere. For a small insulating sphere
in a uniform field Maxwell's classical result says that this makes the added resistance larger by
a factor of 3/2. The *slice estimate* is $\frac32\Delta R$ in place of $\Delta R$. Both count
only the part of the sphere that is inside the lumen, and neither knows whether the sphere is
charged.

### Methods

**The pore and the sphere.** The pore had a radius of 4.5 nm in a membrane 13 nm thick, a wall
charge of −0.02 C/m² and 0.3 M NaCl, where the Debye length is 0.54 nm. We placed spheres with
0.1, 0.2, 0.3, 0.5 and 0.7 of the pore's radius at fifteen positions on the axis, from −14 to
+14 nm (Figure 3-a). The mouths are at ±6.5 nm, with the *cis* side at positive $z$. There were
five combinations of bias and charge: +50 mV with 0, −4 and −8 $e$, and −4 $e$ also at +25 and
+100 mV. For the smallest sphere −8 $e$ was left out, because its ion cloud would exceed the
closest packing. This makes 360 explicit solves of ePNP-NS, all of which converged. The charge
was distributed evenly over the volume of the sphere, whose permittivity was 20.

![A pore with fifteen positions of a sphere on its axis, the five sizes of the sphere to scale, and the mesh around one of
them.](figures/3-a.svg)

**Figure 3-a.** The geometry of the reference solves. (a) The sphere sits on the axis of a
cylindrical pore at one of fifteen positions. (b) It has one of five sizes, given as a share of
the pore's radius. (c) The mesh around a sphere of 0.3 of the pore's radius, beside the Debye
length.

**Accuracy of the reference.** The triangles were 0.03 nm wide at the sphere, 0.12 nm at the wall
and at most 3 nm in the reservoirs, which had a radius of 30 nm. The program computes the force
of Eq. (3.1) as an integral over a shell of electrolyte around the sphere and, as a test,
directly on its surface. The two agree within 0.045 pN everywhere. Halving all triangles changed
the landscape by at most 0.005 $kT$ and the blockade by less than 0.0001. Doubling the reservoir
changed the force by 1.3 to 1.6%, but the estimates use the same reservoir, so this error is
common to both sides.

**The estimates.** For each size and position we solved the Stokes problem of the moving sphere
once, with the viscosity of the open pore at +50 mV. It reproduces the known drag of a sphere in
a long closed tube: our 2.370 and 5.947 times $6\pi\eta a$ at the ratios 0.3 and 0.5 compare with
2.371 and 5.970 in the tables of Haberman and Sayre (1958). The surface potential $\zeta$ came
from a separate solve of ePNP-NS for each charged sphere alone in the electrolyte. It is −100 mV
for the smallest sphere with −4 $e$ and −3.9 mV for the largest (Table C.3a). Equation (3.4),
evaluated with the body force of an explicit solve, returned its force to 0.007%. No parameter
was fitted. The estimates were computed and stored before the first reference solve started.

**The criteria** were applied at each ratio of the sphere's radius to that of the pore.

- *The landscape.* For every combination of bias and charge the estimated landscape may differ
  from the explicit one by at most half of the largest value of the latter, but always by 0.5
  $kT$ and never by more than 1 $kT$. The lower limit exists because a landscape that is almost
  flat could otherwise not be tested.
- *The trends.* The step must have the right sign wherever it exceeds 0.5 $kT$. If the charge or
  the bias is changed, the steps must come out in the right order wherever they differ by more
  than 0.5 $kT$. A user who compares two analytes needs at least this.
- *The current.* Wherever the whole sphere is inside the lumen, the blockade must be right to a
  fifth of its value, or to 0.4% of the open current if it is below 2%.

An outcome close to a limit, within 0.1 $kT$ for the landscape, counts as *undecided*. The
largest ratio at which an estimate holds, with all smaller ones holding too, is its range of
validity. If a ratio is undecided, the plan takes the next smaller one.

Before the criteria were set, the reviewer of the brief had solved a few cases at the centre of
the pore and near a mouth. These solves influenced the limits, and they suggested to try the
factor of 3/2. No landscape had been compared at that time.

### Results

**The force can be estimated up to a ratio of 0.2.** Table 3.1 and Figure S3-1 show the largest
error of the landscape for the drift estimate. At 0.1 and 0.2 it holds in all cases. At 0.5 and
0.7 it fails. At 0.3 a single case is undecided: at +100 mV with −4 $e$ the error is 0.511 $kT$
and the limit 0.5. The reciprocal estimate gives the same picture with 0.525 $kT$ in this case,
and with a charged sphere it is worse at 0.5 and 0.7. The range of both is therefore 0.2, with
0.3 undecided.

**Table 3.1.** Largest difference between the landscape of the drift estimate and that of the
explicit solves, in $kT$, with the allowed difference after the slash.

| Ratio | +50 mV, 0 $e$ | +25 mV, −4 $e$ | +50 mV, −4 $e$ | +100 mV, −4 $e$ | +50 mV, −8 $e$ | Outcome |
|---|---|---|---|---|---|---|
| 0.1 | 0.000 / 0.50 | 0.192 / 0.95 | 0.383 / 1.00 | 0.761 / 1.00 | not solved | holds |
| 0.2 | 0.007 / 1.00 | 0.107 / 0.50 | 0.213 / 0.98 | 0.425 / 1.00 | 0.735 / 1.00 | holds |
| 0.3 | 0.033 / 1.00 | 0.127 / 0.50 | 0.254 / 0.50 | 0.511 / 0.50, undecided | 0.640 / 1.00 | undecided |
| 0.5 | 0.204 / 1.00 | 0.250 / 1.00 | 0.503 / 1.00 | 1.036 / 1.00, undecided | **1.225 / 0.84** | fails |
| 0.7 | 0.618 / 1.00 | 0.482 / 1.00 | 0.978 / 1.00, undecided | **2.070 / 1.00** | **2.546 / 1.00** | fails |

![The largest error of the energy landscape against the ratio of the radii, for each bias and charge, with the
limits.](figures/S3-1.svg)

**Figure S3-1.** The largest difference between the energy landscape estimated from the open pore
and the one from explicit solves, against the ratio of the sphere's radius to the pore's, for
each combination of bias and charge. The allowed error is drawn for each, with the band of 0.1
$kT$ in which we call the outcome undecided.

**The flow is easy and the charge is difficult.** The force on the uncharged sphere comes from
the flow alone. The drift estimate gives its landscape to 0.033 $kT$ up to a ratio of 0.3 and to
0.20 $kT$ at 0.5, and the more careful reciprocal estimate is hardly better. If we subtract this
part, what remains is the effect of the charge, and there both estimates are the same and too
large (Table 3.2). Its step is 6 to 10% too large up to 0.3, 20% at 0.5 and 40% at 0.7. The error
grows in proportion to the bias and at least in proportion to the charge.

**Table 3.2.** The step of the landscape at +50 mV, in $kT$, divided into the part of the flow
and that of the charge.

| Ratio | Flow, explicit | Flow, drift estimate | Charge of −4 $e$, explicit | Charge of −4 $e$, estimate | Error |
|---|---|---|---|---|---|
| 0.1 | −0.85 | −0.85 | 4.65 | 5.03 | +8% |
| 0.2 | −2.00 | −2.01 | 3.96 | 4.18 | +6% |
| 0.3 | −3.58 | −3.61 | 3.67 | 3.95 | +8% |
| 0.5 | −8.73 | −8.93 | 3.54 | 4.24 | +20% |
| 0.7 | −18.84 | −19.40 | 3.81 | 5.34 | +40% |

**The trends are right in direction and wrong in size.** Every sign and every order that the
criterion looks at is correct, for both estimates and at all five ratios. The change of the step
with the charge comes out 6 to 14% too large up to 0.3, 20% at 0.5 and 41% at 0.7. The force
itself can have the wrong sign although the step is right: at the centre with −8 $e$ and a ratio
of 0.5 the estimate is −0.29 pN, where the explicit solve gives +0.08 pN.

**The current cannot be estimated at any ratio in general.** For the uncharged sphere at +50 mV
the slice estimate works at every ratio inside the lumen. At the centre it gives a blockade of
1.33% at a ratio of 0.3 and 6.75% at 0.5, where the explicit solves give 1.41 and 6.74%. The
excluded-volume estimate reaches only 60 to 68% of the true value up to 0.5, as one expects
without the factor of 3/2. The agreement of the slice estimate at the centre is no independent
evidence, because solves at that position had suggested the factor. As soon as the sphere is
charged, small spheres become the problem (Figure S3-2). At a ratio of 0.1 a sphere with −4 $e$
*raises* the current on one side of the membrane and lowers it on the other. No excluded volume
can do this. Both estimates fail at 0.2 and 0.3, and at 0.1 a few positions are undecided. At 0.7
the volume dominates and the slice estimate holds in all cases, but a method that works for large
spheres only has no range in our sense. The formal result is "none", with an upper end of 0.1
(Table C.3d).

![Blockade against position for two ratios, uncharged and charged, with two estimates.](figures/S3-2.svg)

**Figure S3-2.** Current blockade against the position of the sphere, for ratios of 0.1 and 0.3
at +50 mV, uncharged and with −4 $e$: explicit solves, the excluded-volume estimate and the slice
estimate.

The effect of the charge at the mouths is between 0.21 and 0.33% of the open current for −4 $e$
at +50 mV, whatever the size of the sphere. Up to a ratio of 0.3 it grows in proportion to the
bias. It exceeds the effect of the volume at 0.1, equals it roughly at 0.2 and +100 mV, and is a
small correction for large spheres.

### Discussion

**Why the effect of the charge is overestimated.** We see two reasons, one at each end of the
range, and tested neither. The smallest sphere has a surface potential of −100 mV, four times
$RT/F$, whereas Henry's formula assumes a small potential. We also computed the force of the
charge in a second way outside the criteria, as the pull on the sphere's charge plus the drag of
its true ion cloud, weighted as in Eq. (3.4). At a ratio of 0.1 this removes most of the error,
−1.2% instead of +8%, which fits this reading. For large spheres it fails in the opposite
direction, by −16% at 0.5 and −26% at 0.7. The drift estimate is too large there probably because
Eq. (3.2) multiplies the mobility of a sphere in open water by the friction inside the pore,
although the walls hinder the electrophoretic motion as well. The second calculation avoids this
and comes out too small, which fits a field that is squeezed into the gap between sphere and wall
and becomes stronger. Neither calculation takes that into account.

**Small is not the same as safe.** The table should not be read as if the error grew steadily
with the size. At +100 mV with −4 $e$ it is 0.76 $kT$ at a ratio of 0.1 and smaller at 0.2 and
0.3. The case at 0.3 is undecided for another reason. There the flow and the charge almost
cancel, the landscape is nowhere higher than 0.61 $kT$, and the limit is therefore 0.5 instead of
1 $kT$. How the fifteen points are integrated is enough to move the error across that limit: a
smooth curve through the forces instead of straight lines gives 0.499 $kT$. Since the error is
proportional to the bias, the drift estimate for the smallest sphere with −4 $e$ passes 1 $kT$
near +130 mV, and at a ratio of 0.2 with −8 $e$ already near +70 mV. Both numbers are
extrapolations.

**The ratio is not the only variable.** We varied the size of the sphere and kept everything
else. With the size its surface potential and its radius in units of the Debye length change as
well, from −100 to −3.9 mV and from 0.83 to 5.8. The error also adds up along the lumen, so a
longer pore gives a larger one. The limit of 0.2 belongs to this pore, this salt, this wall
charge and the biases and charges that we tested. It is not a law about sizes.

**The force is less accurate than the landscape.** The errors quoted for the charge are those of
the step, in which deviations at different positions partly cancel. Point by point the effect of
the charge is off by up to 10% at a ratio of 0.1, 13% at 0.2, 16% at 0.3, 45% at 0.5 and 190% at
0.7, with the worst values near the *cis* mouth. A simulation of the motion uses the force at
each point and feels these errors.

**Differences between analytes do not cancel the error.** The replan argues that trends are more
reliable than absolute values, since common errors drop out. For this error that is not true,
because it lies in the response to the charge itself. From −4 to −8 $e$ the estimates exaggerate
the change by 11 to 41%. An error of 0.7 $kT$, as at a ratio of 0.2 with −8 $e$, corresponds to a
factor of 2 in a dwell time.

**Where the charge changes the current.** A likely cause of the rise on one side and the fall on
the other is that the negative sphere and its cloud of Na⁺ let cations pass more easily than
anions. Under a bias the salt then piles up on one side and is depleted on the other. We did not
test this. The independent check showed that the effect is not purely antisymmetric: with −4 $e$
there is also a part of 0.03 to 0.36% that is the same on both sides, and 0.68% at 0.7 with −8
$e$. A correction with an antisymmetric term alone would not be enough. Outside the mouths both
estimates give no blockade at all, while the explicit solves still show 0.9% at a ratio of 0.5
and 2.7% at 0.7 at a distance of 3.5 nm from the mouth. A trace of the current from these
estimates would let every event begin too late and end too early.

**What the independent check found.** The checker repeated ten explicit solves on other meshes
and found forces within 0.0008 pN and blockades within 0.008% of the open current. The estimates
were recomputed with an independent program, and so were all outcomes. The result stands. The
points above on small spheres, on the other variables, on the force at single positions and on
the symmetric part of the current are the checker's. We had also skipped three safety checks of
the program without saying so. Run afterwards on all 76 meshes, they pass. Finally, we withdrew
the statement that a charged analyte needs an explicit solve "at every ratio". Inside the lumen
the slice estimate holds for all cases at 0.7. What stands is that neither estimate has a range
that a plan can use.

**Limits.** Both sides of the comparison are the same model. Whether its forces agree with an
experiment is not yet known, so the result is provisional until the forces are validated in a
later phase. Only spheres on the axis of one cylinder were studied. The charge of the wall was
not varied, so a trend with pH is untested. The uncharged sphere was solved at +50 mV only.

### Consequences for the replan

The result is a range of 0.2 for the force, with 0.3 undecided, and none for the current
(Appendix A).

- **Below a ratio of 0.2 the force can come from the open pore,** with the simpler drift
  estimate, which does as well as the reciprocal one. Above it the simulation of the motion needs
  tables from explicit solves, which the planned series over positions supplies. The guess of 0.3
  was close.
- **The ratio alone does not bound the method** (open decision 5). The part of the flow is
  reliable over a wide range, that of the charge only for weakly charged analytes at low bias.
  How weak and how low depends on the pore. At +25 mV the drift estimate for −4 $e$ held up to
  0.7, although at 0.2 and 0.3 the landscape was too flat for a test, and at +50 mV up to 0.5.
  With −8 $e$ at +50 mV it held only up to 0.3. The plan should state its range in charge, bias
  and pore as well, and compare a few points with explicit solves for each pore in which the
  method is used.
- **For the direction of a trend the estimates can be used up to a ratio of 0.7.** For its size
  they cannot.
- **The current of a charged analyte has to come from explicit solves.** For an uncharged one the
  slice estimate serves inside the lumen.
- **To extend the range one has to improve the effect of the charge.** The second calculation
  with the true ion cloud is not by itself the solution, since it fails for large spheres.

## Spike 4: molecular dynamics of the bulk electrolyte

### Motivation

The corrections that ePNP-NS applies to the diffusivities, the mobilities, the viscosity and the
permittivity were fitted to measurements on NaCl. For another salt, or for a mixture, such
measurements are often incomplete, and inside a pore they do not exist at all. The replan
therefore foresees a package that obtains these properties from molecular dynamics (MD). One
simulates a small box of water and ions atom by atom and reads the transport coefficients from
the motion of the particles. The replan distinguishes two uses: boxes of bulk solution (*Mode
A*), and pores or slits with walls (*Mode B*).

Whether this is a good plan depends on three things that the replan had only guessed. The first
is the cost. A transport coefficient is an average over random motion, and its uncertainty falls
slowly with the length of the simulation. The planning note expected 20 to 200 ns for each
composition. The second is the quality of the *force field*, the set of charges and distances
that describes how the atoms interact. A simulation can be long enough and still converge to the
wrong value. The third is practical. The author has no cluster, but a subscription to Google
Colab, which rents GPUs by the hour. We had to find out whether a program can use them for days
without a person at the screen.

There was a fourth question, about walls. Many modern force fields give an ion less than its full
charge, for reasons explained below, while the usual force fields of proteins give a charged
residue a whole one. The planning note warned that a mixture of both would distort the double
layer. We asked by how much.

The study is a pilot. We simulated NaCl at 0.1 and 1 mol/kg with two force fields and a slit
between two artificial walls. It leaves the correction file of the program as it is.

### Theory

**Self-diffusion.** An ion in water is pushed about by its neighbours. After a few picoseconds it
has forgotten its velocity, and from then on its mean-square displacement grows in proportion to
time. The slope is the diffusivity $D_i$ (Figure 4-e). A simulated box is small and is repeated
periodically in all directions, and this slows the ion down: when it moves, it drags the water
along, and so do all its periodic images. Yeh and Hummer (2004) derived the correction for a
cubic box with edge $L$,

$$D_i = \frac16\,\frac{\mathrm d}{\mathrm dt}\big\langle\lvert\Delta\mathbf r_i(t)\rvert^2\big\rangle+\frac{2.837\,k_BT}{6\pi\eta L}, \tag{4.1}$$

where $\Delta\mathbf r_i(t)$ is the displacement of an ion of species $i$ in the time $t$, the
angle brackets denote the average over all ions and starting times, $k_B$ is Boltzmann's constant
and $\eta$ the viscosity. The correction is not small. In our box at 1 mol/kg it amounts to 0.20
× 10⁻⁹ m²/s, or 15% of the diffusivity of Na⁺.

![Mean-square displacement of Na⁺ against the lag time, with a shaded window and a fitted straight line.](figures/4-e.svg)

**Figure 4-e.** How a diffusivity is read from a simulation. (a) The mean-square displacement of
Na⁺ grows linearly once the ion has forgotten its initial velocity, and the slope is fitted over
the shaded window. The scaled model at 1 mol/kg is shown. (b) A sixth of the slope is the
diffusivity in the periodic box, to which the correction of Eq. (4.1) for the finite box is
added.

**Collective transport.** The conductivity is not simply the sum of the two diffusivities, since
ions do not move independently. A cation drags the anions around it along. Such correlations are
described by the *Onsager coefficients* $L_{ij}$. They relate the flux $\mathbf N_i$ of each
species relative to the water to the gradients of the electrochemical potentials of all species
(Onsager, 1931),

$$\mathbf N_i = -\sum_jL_{ij}\nabla\tilde\mu_j,\qquad
L_{ij} = \frac{1}{6N_A^2k_BT\,V}\,\frac{\mathrm d}{\mathrm dt}\big\langle\Delta\mathbf R_i(t)\cdot\Delta\mathbf R_j(t)\big\rangle. \tag{4.2}$$

The second equation is the counterpart of Eq. (4.1) for a whole species (Kubo, 1957; Fong *et
al.*, 2020; Appendix B.4). $\mathbf R_i$ is the sum of the positions of all ions of species $i$,
measured from the centre of mass of the water, $V$ is the volume of the box and $N_A$ Avogadro's
constant. If all ions moved independently, $L_{+-}$ would vanish and $L_{ii}$ would be
$c_iD_i/RT$. The coefficients in Eq. (5b.2) of Spike 5b are the same ones multiplied by $RT$.

Three measurable quantities follow for a salt of two monovalent ions with the concentration $c$.
They are the conductivity $\kappa$, the transport number $t_+$ of the cation, which is its share
of the current, and the coefficient $D_s$ with which the salt diffuses when no current flows:

$$\begin{aligned}
\kappa &= F^2\,(L_{++}+L_{--}-2L_{+-}), &
t_+ &= \frac{L_{++}-L_{+-}}{L_{++}+L_{--}-2L_{+-}},\\
D_s &= \frac{2RT\,(L_{++}L_{--}-L_{+-}^2)}{c\,(L_{++}+L_{--}-2L_{+-})}. & &
\end{aligned} \tag{4.3}$$

As in Spike 5b, $D_s$ refers to the gradient of the ideal part of the chemical potential and has
to be multiplied by a thermodynamic factor to give the diffusivity that one measures.

**The friction share.** A field pulls cations and anions in opposite directions, and the friction
between them adds to the resistance of the solution. When the salt diffuses, both ions travel
together and this friction does not act. A comparison of the two situations gives the part of the
electrical resistance that is due to friction between the ions,

$$1-\frac{2t_+t_-\,\kappa RT}{F^2c\,D_s} = \frac{L_{+-}\,(L_{++}+L_{--}-2L_{+-})}{L_{++}L_{--}-L_{+-}^2}. \tag{4.4}$$

It is zero when the two species move independently and positive when they drag each other along.
This is the quantity $\xi(m_++m_-)$ in the law of Spike 5b, which took it from the fits of
ePNP-NS because there were no other data. The fits put it at 0.13 at 0.1 M and at 0.26 at 1 M. A
simulation can measure it independently.

**Permittivity and viscosity.** The other two properties come from fluctuations of the box as a
whole. Water has a high permittivity because its dipoles turn into the direction of a field, and
how easily they do so can be seen from the way the total dipole moment $\mathbf M$ of the water
fluctuates without a field. The viscosity measures how fast a shear stress relaxes, and follows
from the time for which a fluctuation of the stress $P$ persists:

$$\varepsilon_r = 1+\frac{\langle\mathbf M^2\rangle-\langle\mathbf M\rangle^2}{3\varepsilon_0Vk_BT},\qquad
\eta = \frac{V}{k_BT}\int_0^{\infty}\langle P(0)\,P(t)\rangle\,\mathrm dt. \tag{4.5}$$

The second is a *Green–Kubo* relation. Its integral over the stress takes the place of the slope
in Eq. (4.2). The first leaves out a contribution of the moving ions, called the kinetic
decrement, which a measured permittivity contains. At 1 M we estimate it at about 5 units.

**From the uncertainty to the cost.** In a box with twenty ions of each kind, each ion
contributes to the average in Eq. (4.1). There is, however, only one sum $\mathbf R_i$ for the
whole box. The precision of collective quantities therefore depends on the length of the
simulation and hardly on the number of ions, and one should simulate small boxes for a long time.
The standard error falls with the square root of the length. If a simulation of length $T$ gave
the standard error $\mathrm{SE}$, the target $\mathrm{SE}^*$ requires the length

$$t^* = T\left(\frac{\mathrm{SE}}{\mathrm{SE}^*}\right)^2. \tag{4.6}$$

Divided by the speed of the simulation this is a number of GPU hours. We call the simulation of
both diffusivities, the conductivity, the transport number and the permittivity at one
composition a *state point*. The friction share and the viscosity are counted separately.

**Why ions with less than a whole charge?** The electrons of a real water molecule shift in the
field of an ion and screen it. Models with fixed charges lack this part of the response. It
corresponds to a permittivity of about 1.78, the square of water's refractive index. In a uniform
medium with this permittivity two charges attract each other as if each were reduced by a factor
of $1/\sqrt{1.78} = 0.75$ (Leontyev and Stuchebrukhov, 2011). An ion with 0.75 of a charge thus
includes the missing screening in an average way.

**The ions at a wall.** For the wall we ask how much of its charge the nearest ions compensate.
If $n_+(z)$ and $n_-(z)$ are the numbers of cations and anions per unit length at a distance $z$
from the charged plane, $q$ is the charge of an ion and $Q_w$ that of the wall, the *compensated
share* up to the distance $z_c$ is

$$s(z_c) = \frac{q}{\lvert Q_w\rvert}\int_0^{z_c}\big[n_+(z)-n_-(z)\big]\,\mathrm dz,\qquad
d = \frac{s_\text{whole}-s_\text{scaled}}{s_\text{scaled}}. \tag{4.7}$$

The *distortion* $d$ compares two walls that carry the same total charge, one in whole charges
and one in scaled ones. If the ions are counted out to the middle of the slit, every wall is
fully compensated, $s$ is 1 and $d$ is zero. The distortion is thus a statement about the
structure of the double layer, and its size depends on the *counting distance* $z_c$, which we
had to fix beforehand.

### Methods

**Two force fields.** The first combines the water model TIP4P/2005 (Abascal and Vega, 2005) with
the Madrid-Transport ions, which carry ±0.75 of a charge and were designed to reproduce transport
(Blazquez *et al.*, 2023). We call it the *scaled* model. The second combines the water model OPC
(Izadi *et al.*, 2014) with Na⁺ and Cl⁻ of whole charge by Sengupta *et al.* (2021). We call it
the *unscaled* model. Both water molecules are rigid and have four sites, with the negative
charge a little in front of the oxygen (Figure 4-d, Table C.4a). The author chose
Madrid-Transport over its better-known relative Madrid-2019, whose published diffusivity of Cl⁻,
18% too low, already misses our tolerance, and whose solution is 7% too viscous (Appendix D).

![The four sites of the two water molecules with distances, angle and charges, beside the ions used with each.](figures/4-d.svg)

**Figure 4-d.** The two models of the electrolyte. Both waters have four sites. The ions of
Madrid-Transport carry 0.75 of a charge, and those used with OPC a whole one. The circles below
touch where the Lennard-Jones energy between an ion and the oxygen of a water is zero, and the
distances between their centres are given.

**The boxes.** Figure 4-a shows the simulated boxes and Figure 4-b a detail. At 1 mol/kg the box
contained 20 pairs of ions and 1,110 water molecules and was 3.24 nm wide. At 0.1 mol/kg it held
8 pairs and 4,441 water molecules in 5.11 nm. The molar concentrations are 0.976 and 0.0995 M.
For each state and each model we ran five independent simulations, called *replicas*, of 40 ns,
or 200 ns in all. A larger box at 0.1 mol/kg, 7.94 nm wide, ran once for 20 ns in the scaled
model to test whether the small one introduces an error. Pure water was simulated first.

![Three cubic boxes to scale with ions as spheres and pale water between them.](figures/4-a.png)

**Figure 4-a.** The simulated boxes at the end of their equilibration, from which production
started: 1 mol/kg, 0.1 mol/kg, and the larger box used to test the correction for finite size.
Na⁺ and Cl⁻ are drawn enlarged, and they fade with their depth in the box. Of the water, only the
molecules within 1.6 nm of the visible faces are drawn.

![A box of water and ions, and beside it one sodium and one chloride ion with the water molecules around each.](figures/4-b.png)

**Figure 4-b.** The box at 1 mol/kg in the scaled model, at the end of its equilibration. (a) The
whole box. The waters of the first shells are drawn as spheres and the others as thin sticks. (b)
and (c) One Na⁺ and one Cl⁻ with their first shells. A shell reaches to the first minimum of the
distribution of oxygen around the ion, at 0.29 nm for Na⁺ and 0.355 nm for Cl⁻. These two ions
have 4 and 5 waters in it. The averages over the 200 ns of production are 4.4 and 5.3.

**The protocol** was the same for both models. We used OpenMM 8.6.1 on GPUs with a time step of 2
fs at 298.15 K. Electrostatic forces were calculated by particle-mesh Ewald summation, and the
short-range forces were cut off at 1.0 nm with a correction for the missing tail. Water and ions
were placed at random, relaxed, and equilibrated for 2 ns at a pressure of 1 bar. The mean volume
of the second nanosecond then fixed the box. Each replica started from this configuration with
velocities of its own, ran for 200 ps without being recorded, and then continued at constant
volume. The temperature in production was controlled by a Nosé–Hoover thermostat, which acts on
all particles together and leaves the transport unchanged. A Langevin thermostat, which we used
only for the equilibration, damps each particle and would falsify every transport property.

**Reading the properties.** Positions were recorded every picosecond and the dipole moment every
0.1 ps. The slope of Eq. (4.1) was fitted over lag times from 20 to 200 ps, with the viscosity in
the correction taken from the literature. For the Onsager coefficients the window has to be
longer. Around each ion an atmosphere of opposite charge builds up in roughly the time that ions
need to diffuse over a Debye length, about 0.07 ns at 1 mol/kg and 0.6 ns at 0.1 mol/kg. We used
50 to 300 ps and 100 to 500 ps respectively. For comparison all results were also evaluated from
5 to 50 ps, where we expected a conductivity that is a few per cent too high.

**Uncertainties.** We divided the 200 ns of each state into 100 blocks of 2 ns. The scatter of
the blocks gives the standard error. Quantities such as the transport number are ratios of
averages, and calculating them block by block would introduce a bias. We therefore calculated
them from the average over all blocks, and obtained the error by leaving out one block at a time
(the *jackknife* method). The scatter between the five replicas served as a second estimate.

**The slit.** For the question about the walls we used the scaled model between two flat walls of
uncharged spheres on a lattice, 7.6 nm square and with 4 nm of water between them. In the
outermost layer some of the spheres were charged (Figure 4-c). The first wall has 18 whole
charges on each face, which corresponds to −0.05 C/m². It represents an unscaled protein beside
scaled ions. The second has the same total charge in 24 sites of −0.75. The third keeps the 18
sites and scales their charge to −0.75, so that it carries a quarter less. The slit also
contained 20 pairs of added salt. Each wall was simulated in five replicas of 10 ns.

![The slit from the side, and the charged sites of the three walls seen face-on.](figures/4-c.png)

**Figure 4-c.** The slit between two charged walls. (a) From the side, with 18 whole charges on
each face. The two faces belong to one slab, which the box repeats periodically, and their
charged layers are 4.33 nm apart. (b) The charged sites of the three walls seen face-on. The
first two walls carry the same total charge, in 18 whole charges or in 24 scaled ones. The third
keeps the 18 sites and scales their charge, so it carries a quarter less.

**How the simulations were run.** A simulation on Colab lives in a *runtime*, a rented virtual
machine with one GPU. A program in a separate cloud session started the runtimes over Google's
programming interface, gave them a queue of jobs and copied the results back. Each runtime
watched for signs of life from that program and released itself when they stopped, so that no
forgotten machine could use up the subscription. A checkpoint was written every nanosecond.
nanopnp itself has no part in this. It runs no molecular dynamics, the scripts of the spike stand
on their own, and its correction file can at present hold a single salt only.

**The criteria,** fixed before the runs.

- *Unattended use.* A run of two hours survives, a stopped run continues exactly where it was,
  files arrive undamaged, and an abandoned runtime releases itself.
- *The set-up.* Pure water, and for the scaled model also the solution at 1 mol/kg, must
  reproduce published values of the same models. Otherwise the model has been set up wrongly and
  its later results are void. The viscosity from Eq. (4.5) must come within 15% of the published
  one.
- *The cost.* The target uncertainties are 3% for the diffusivities, the conductivity and the
  permittivity, 0.01 for the transport number and 0.02 for the friction share. The cost is
  counted in hours of the T4, a common older GPU, for the more expensive of the two models. Up to
  50 hours are *cheap*, up to 500 *rentable*, and anything above needs a *cluster*.
- *The quality of the force fields.* We compared each model with the fits of ePNP-NS to measured
  data. The tolerances are 0.5% for the density, 10% for each diffusivity, 10% for the
  conductivity at 1 mol/kg and 15% at 0.1 mol/kg, and 0.04 and 0.05 for the transport number. At
  0.1 mol/kg the permittivity must agree within 10%. At 1 mol/kg it is not judged, because
  Eq. (4.5) leaves out the kinetic decrement. The tolerances at 0.1 mol/kg are wider because the
  planned length could not decide narrower ones. A property *holds* if the range of two standard
  errors lies wholly inside the tolerance, *fails* if it lies wholly outside, and is *undecided*
  otherwise. One failure in the density or a transport property makes a model "not calibrated".
  The permittivity only decides whether a model that passes all of these is calibrated in full or
  for transport alone.
- *The wall.* It *distorts* the double layer if $\lvert d\rvert$ exceeds 0.15 by more than two
  standard errors. The counting distance is the first minimum of the density of Na⁺ at the second
  wall, where the first layers of ions end.

### Results

**Rented GPUs can be used unattended if one keeps them busy in the right way.** Our first two
test runs were lost. Google took back the first runtime somewhere between 19 and 64 minutes after
we had last executed code in it, and the second between 19 and 37 minutes, although the
simulations were still running and we kept reading their files. In the third attempt we also
executed one trivial line of code at each visit, about every 18 minutes, and this run survived
its two hours. With this call none was lost in 50.6 hours, 48.4 of them in production, and one
runtime lived for 22.4 hours. All other tests of the first criterion passed.

**The set-up is right, except for the viscosity.** Neither model fails a test on pure water, and
the scaled model reproduces the published density, diffusivities and distances between ions and
water at 1 mol/kg (Table C.4d). The viscosity of its water, however, came out at 0.691 mPa s, 19%
below the published 0.855 mPa s and outside the tolerance of 15%. We do not know why. The
shortfall appears in all three runs and in all components of the stress. By our rule this voids
only the estimate of what a viscosity costs, since nothing else in the study uses the stress.

**A state point can be rented, and at 1 mol/kg it is cheap.** Table 4.1 gives the costs, and
Figure S4-2 compares them with our limits. Diffusivities and the permittivity converge within 4
to 17 ns. The transport number takes longest, 270 ns at 1 mol/kg and up to 610 ns at 0.1 mol/kg,
and it alone determines the cost of a state point in both models. The friction share needs 660 to
1,640 ns. A dilute solution is expensive for two reasons: it needs about twice the length, and
the larger box takes three times as long per nanosecond.

**Table 4.1.** GPU time to reach the target uncertainties, in hours of a T4. The class refers to
the more expensive model.

| | 1 mol/kg, scaled | 1 mol/kg, unscaled | Class | 0.1 mol/kg, scaled | 0.1 mol/kg, unscaled | Class |
|---|---|---|---|---|---|---|
| A state point | 10.5 | 10.0 | cheap | 60 | 72 | rentable |
| The friction share | 42 | 25 | cheap | 178 | 192 | rentable |

![Hours of a T4 for a state point and the friction share, for each model and concentration, with the limits of the
classes.](figures/S4-2.svg)

**Figure S4-2.** GPU time, in hours of a T4, that each force field needs to bring a state point
and the friction share to their target uncertainty, with the limits of the classes "cheap" and
"rentable".

The costs themselves are uncertain. A hundred blocks determine a length $t^*$ only to within a
factor of 0.77 to 1.35 at 95% confidence (Appendix B.4). For the friction share at 1 mol/kg this
means 32 to 57 hours, so its class is not certain.

**Neither force field reproduces the measured bulk properties.** Table 4.2 and Figure S4-1 show
the comparison. The scaled model gives the conductivity to 3% at both concentrations. Its Na⁺ is
too fast, however, and its Cl⁻ too slow. The two errors cancel in the conductivity and add up in
the transport number, which is 0.065 too high. The unscaled model is too slow for both ions, and
its conductivity at 1 mol/kg is a third too low. The permittivity is the other way round: OPC has
the right one, and that of the scaled model is a quarter too low.

**Table 4.2.** Bulk properties of the two models, with one standard error and the difference from
the fits of ePNP-NS to measured data. The conductivity is calculated with whole charges for both
models. Diffusivities in 10⁻⁹ m²/s.

| | Measured | Scaled model | Outcome | Unscaled model | Outcome |
|---|---|---|---|---|---|
| **1 mol/kg** | | | | | |
| Density (kg/m³) | 1035.8 | 1033.4 ± 0.5 | holds | 1032.7 ± 0.4 | holds |
| $D$ of Na⁺ | 1.231 | 1.316 ± 0.006 (+7%) | holds | 0.908 ± 0.004 (−26%) | **fails** |
| $D$ of Cl⁻ | 1.774 | 1.597 ± 0.008 (−10%) | undecided | 1.409 ± 0.007 (−21%) | **fails** |
| Conductivity (S/m) | 8.41 | 8.20 ± 0.25 (−3%) | holds | 5.75 ± 0.19 (−32%) | **fails** |
| Transport number of Na⁺ | 0.366 | 0.432 ± 0.012 | **fails** | 0.332 ± 0.011 | undecided |
| Permittivity | 67.3 | 50.2 ± 0.3 | not judged | 63.2 ± 0.4 | not judged |
| **0.1 mol/kg** | | | | | |
| Density (kg/m³) | 1001.0 | 1001.2 ± 0.1 | holds | 1000.7 ± 0.2 | holds |
| $D$ of Na⁺ | 1.283 | 1.452 ± 0.013 (+13%) | **fails** | 1.011 ± 0.007 (−21%) | **fails** |
| $D$ of Cl⁻ | 1.948 | 1.760 ± 0.013 (−10%) | undecided | 1.737 ± 0.015 (−11%) | undecided |
| Conductivity (S/m) | 1.062 | 1.027 ± 0.045 (−3%) | holds | 0.876 ± 0.036 (−17%) | undecided |
| Transport number of Na⁺ | 0.385 | 0.450 ± 0.016 | undecided | 0.340 ± 0.018 | undecided |
| Permittivity | 77.0 | 57.5 ± 0.3 (−25%) | fails | 76.4 ± 0.4 (−1%) | holds |

![Each property as a point with an error bar, in units of its tolerance, for both models and
concentrations.](figures/S4-1.svg)

**Figure S4-1.** Each bulk property from the two force fields, as its difference from the
measured value that ePNP-NS was fitted to, divided by the tolerance we had set for it. Bars are
two standard errors.

**The friction share comes out positive, clearly so in one case only, and its size is uncertain**
(Table 4.3). At 1 mol/kg the unscaled model agrees with the value from the fits of ePNP-NS, and
the scaled model gives less than half of it. At 0.1 mol/kg neither model distinguishes it from
zero.

**Table 4.3.** The part of the electrical resistance that is due to friction between the ions.
The short window was evaluated after the results were known.

| | Scaled model | Unscaled model | Fits of ePNP-NS |
|---|---|---|---|
| 1 mol/kg, window fixed beforehand | 0.097 ± 0.047 | 0.251 ± 0.036 | 0.255 |
| 1 mol/kg, 5 to 50 ps | 0.151 ± 0.012 | 0.292 ± 0.011 | 0.255 |
| 0.1 mol/kg, window fixed beforehand | 0.072 ± 0.055 | 0.112 ± 0.057 | 0.125 |
| 0.1 mol/kg, 5 to 50 ps | 0.047 ± 0.016 | 0.093 ± 0.016 | 0.125 |

**Whole charges on the wall hold a third more ions close to it.** The counting distance came out
at 0.575 nm. Up to there the ions compensate 0.846 ± 0.004 of the charge of the first wall and
0.638 ± 0.005 of that of the second, which carries the same charge in scaled sites (Figure S4-3).
The distortion is 0.326 ± 0.012, more than twice our limit. At the third wall, scaled throughout,
the share is 0.587 ± 0.009.

![Left, the compensated share at the three walls. Right, the distortion against the counting distance with the limit of
0.15.](figures/S4-3.svg)

**Figure S4-3.** Left, the share of the wall's charge that the ions within 0.575 nm compensate,
at the three walls. Right, the distortion against the distance to which ions are counted. The
distance of 0.575 nm was fixed beforehand, and the values at all others were read after the
result.

### Discussion

**What the kernel call shows, and what it does not.** That a regular call keeps a runtime alive
rests on one controlled comparison, the second test run against the third, and on 48.4 hours of
production without a loss. We do not know Google's rule. The two losses were not caused by our
own release mechanism, and the author had not touched either runtime. In production the calls had
to come from a second cloud session, woken by five scheduled tasks, because the first could not
keep a background process alive for days. That session was designed to call every 12 minutes. Its
log was not stored in the repository, so this interval cannot be verified. The calls that are
recorded, from the first session, lie about 100 minutes apart. A subscription like the author's
also allows only one GPU at a time.

**Why the scaled model misses the split between the ions.** This is a property of the force field
and not of our simulations. Its authors publish 1.31 and 1.59 × 10⁻⁹ m²/s for Na⁺ and Cl⁻ at 1
mol/kg, and we find 1.32 and 1.60. A good conductivity does not reveal such an error, because an
ion that is too fast can make up for one that is too slow. The conductivity also depends on a
convention. Following the authors of the model, we let the ions move as scaled charges and count
whole charges for the current. With the charges that were simulated the conductivity at 1 mol/kg
would be 4.62 ± 0.14 S/m instead of 8.20, far below the measured 8.41. All other properties in
the table are independent of this choice.

**Why the unscaled model conducts badly.** We had expected its ions to form too many pairs,
because whole charges attract each other too strongly without the screening by the electrons.
This is part of the explanation. Each cation has on average 0.163 anions within 0.36 nm, against
0.063 in the scaled model, and the correlations between the ions reduce the conductivity more
than in the measured solution. The larger part, however, is that the ions are slow on their own.
Their diffusivities alone would put the conductivity 23% too low, and the correlations take off
another 11%. A likely reason is that whole charges also bind the surrounding water too tightly
and have to drag it along. We did not test this.

**The permittivity** of TIP4P/2005 is known to be low, about 57 for pure water. The dipole moment
of its molecule is smaller than in OPC, 2.31 D against 2.48 D, and it enters Eq. (4.5) as a
square. This accounts for about half of the difference. The rest must come from how strongly
neighbouring molecules align, which we did not examine. Neither of the two models has both the
transport and the permittivity right.

**How firm is the failure of the scaled model?** It is narrow. At 1 mol/kg the transport number
is 0.065 too high. After two standard errors have been subtracted 0.042 remains, where 0.040 is
allowed. If the simulation is divided into longer blocks, of 4 to 40 ns, this becomes 0.029 to
0.038 and the property is undecided. The model then still fails because of the diffusivity of Na⁺
at 0.1 mol/kg, with blocks of up to 20 ns. Only if every replica of 40 ns is taken as a single
block do both become undecided, and with them the verdict on the model. If the scatter between
the replicas is taken as the error, the transport number fails more clearly and the diffusivity
is undecided. The short window, evaluated afterwards, gives a transport number of 0.429 ± 0.004,
a clear failure. We think that the failure is real. The unscaled model fails in four properties
by a wide margin.

One should also know how well such numbers can be reproduced at all. Two groups have published
conductivities for the same model that differ by 11%, which is as much as our tolerance.

**The uncertainties at 0.1 mol/kg are probably too small.** There the variance between the
replicas is 1.68 times what the blocks predict, which would happen by chance with a probability
of 0.006. Longer blocks do not explain it. With this factor the two costs at 0.1 mol/kg become
120 and 320 hours, which is still rentable. At 1 mol/kg the two estimates agree.

**The choice of the window dominates the cost.** With lag times of 5 to 50 ps the transport
number would need only 26 to 41 ns, a sixth to a twentieth of the length. In our data the two
windows agree within 1.1 joint standard errors for the transport number, the conductivity and the
friction share. The bias of a few per cent that theory predicts for a short window would be too
small for us to see. We read this after the results were known, so it changes no outcome, but a
later study should decide it beforehand.

**The friction between the ions.** The two force fields disagree by more than their errors, so
the size of the friction depends on the force field and is not settled by these simulations. Its
sign is clear only in the unscaled model at 1 mol/kg, where two standard errors cover the range
from 0.18 to 0.32. In the scaled model they cover 0.00 to 0.19. The difference between the models
has the direction that one expects, because scaled ions attract each other less and drag each
other along less, but we did not test this explanation. The short window narrows the range to
about 0.1 to 0.3 for both models together and resolves the friction at 0.1 mol/kg as well, again
as an exploratory result.

**Does the small box introduce an error?** We compared the box of 5.1 nm at 0.1 mol/kg with that
of 7.9 nm. The conductivity and the diffusivity of Na⁺ agree. The diffusivity of Cl⁻ is 2.5%
higher in the small box, which is 2.1 joint standard errors and thus just outside our limit of
two. By our rule the small box is biased in this quantity. The evidence is thin, since one of
three such tests fails by chance in about one study in seven, and the large box was simulated
only once. An error in the correction of Eq. (4.1) is not a likely reason, because the correction
would have to be 87% too large. No verdict depends on it.

**What holds the ions at the wall.** At the whole charges about 11 Na⁺ per face sit within
0.22 nm of the charged plane, for 18 sites. At the scaled sites of the second wall it is 0.45,
for 24 sites, and the first layer has its maximum at 0.345 nm instead of 0.185 nm. The distances
suggest that Na⁺ gives up part of its water to touch a whole charge and keeps it at a scaled one.
This is an inference from the distance to the plane. We did not record where along the wall the
ions were.

**The distortion depends on what one counts as near.** With a larger counting distance it becomes
smaller, as Eq. (4.7) implies. By the same rule the wall distorts for counting distances up to
0.80 nm, the outcome is undecided from 0.85 nm, and at 1.0 nm the wall "does not distort". The
effect is one of the first two layers of ions. Beyond 1 nm the two walls look alike. The size
also depends on the comparison. The third more refers to the second wall, with the same total
charge. Compared with the third wall, whose charges are scaled like those of the ions, the share
is 44% higher, and the ionic charge near the wall is 1.92 times as large, since that wall also
carries less.

An earlier version of our report concluded that scaled ions must not be put beside an unscaled
wall. We withdrew this. The simulation shows that the two walls differ, and it does not show
which of them is closer to a real one. Our wall is a lattice of point charges, whereas a
carboxylate group of a protein spreads its charge over several atoms.

**What the independent check found.** The checker computed all properties, costs and shares again
from the stored series with an independent program and obtained the same values. The caveats
above on the length of the blocks, the counting distance, the uncertainties at 0.1 mol/kg, the
friction and the log of the calls are the checker's. The simulations could not be repeated, since
we had not kept the trajectories.

**Limits.** KCl, concentrations above 1 mol/kg or below 0.1 mol/kg, mixtures and other
temperatures were not simulated. We expect that a state point of another salt of small ions
between 0.1 and 1 mol/kg costs about the same, because the lengths for our two models differ by
at most a factor of 1.3 at the same concentration, but this is an inference. The viscosity of a
salt solution was not measured. The wall was studied at one charge and with the scaled model
only.

### Consequences for the replan

The verdict consists of four statements (Appendix A). Colab can be used unattended, provided that
code is executed at each visit. A state point and the friction share are cheap at 1 mol/kg and
rentable at 0.1 mol/kg, and the viscosity has no class. Neither force field is calibrated. Scaled
ions beside whole charges distort the double layer.

- **Simulations of bulk solutions can be planned on rented GPUs.** A state point at both
  concentrations costs 85 to 98 of Colab's *compute units* for one model. Simulations that are
  long enough for the friction share take about 260 units for one model, and they contain the
  state points. The plan needs a supervising process that executes code at each visit and that
  keeps running when the cloud session that started it has ended. The lengths are 270 to 610 ns
  for a state point and 1,100 to 1,600 ns for the friction share, not the 20 to 200 ns of the
  planning note.
- **The measured data stay the reference for NaCl.** Neither force field replaces them at the
  level of 10%. The diffusivities are off by 7 to 13% with the scaled model and by 11 to 26% with
  the unscaled one, and for a salt without data one should not hope for less. Of the two, the
  family of the scaled model is the one to continue with for transport.
- **The friction of Spike 5b keeps its stand-in.** The simulations support its sign at 1 mol/kg
  with one model and do not determine its size. Whether it should come from measurements or from
  longer simulations is part of open decision 10.
- **No viscosity should be taken from the stress tensor of OpenMM** until the missing 19% is
  explained on a liquid of known viscosity. This is the other part of open decision 10.
- **The charges of a simulated wall need a test of their own** (open decision 11). Before the
  simulations of pores begin, a wall that resembles a protein more closely should be simulated
  with whole and with scaled charges.

## Spike 5a: a model that respects equilibrium

### Motivation

Leave a pore between two identical reservoirs without a bias, and nothing should happen: no ion
crosses it and the water stands still. Inside the pore the ions still arrange themselves in the
field of the charged wall, and in equilibrium they do so in one particular way. The
electrochemical potential of each ion, the free energy it costs to add one more, takes the same
value everywhere. If it did not, moving ions from one place to another would release energy, and
they would move.

ePNP-NS does not have this property. Its diffusivities and mobilities come from two different
sets of data, so the Einstein relation $D_i = \mu_i RT$ holds only at infinite dilution. The
consequence can be read from Eq. (G.2). Where the flux of an ion vanishes, diffusion balances
migration, and the concentration follows $\exp[-z_iF\phi\,\mu_i/D_i]$ instead of the Boltzmann
distribution $\exp[-z_iF\phi/RT]$. When $D_i/(\mu_i RT)$ is 1.5, a potential of −2 $RT/F$
enriches a cation 3.8-fold, where equilibrium requires 7.4-fold.

The permittivity raises a similar issue. Water polarises in an electric field, and this lowers
its energy. An ion that enters a strong field displaces some of that water, or binds it so firmly
that it no longer responds. This is why the permittivity decreases with salt concentration, and
it means that the ion pays an energy cost wherever the field is strong. ePNP-NS uses the reduced
permittivity in Poisson's equation and leaves the cost to the ion out.

ePNP-NS was validated against experiments on ClyA with both simplifications in place. They become
a concern when the model is to be extended. The next stage of the project, the first wave of the
replan, is to add further salts, buffers and wall charges that respond to pH. All of these rest
on chemical equilibria, and they need a transport model that has an equilibrium. We therefore
asked whether the measured data behind ePNP-NS can be placed in a thermodynamically consistent
model, with the program as it stands. We also asked what this does to the convergence of Newton's
method, and how far it moves the quantities on which ePNP-NS was validated.

We did not ask whether the new model agrees better with experiment. A consistent model can be
inaccurate, and only measurements can decide that.

### Theory

**One free energy.** The remedy is to stop writing the equations one by one and to derive them
from a single expression for the free energy. For an electrolyte in a field the convenient
quantity is the density

$$\tilde f = RT\sum_i c_i\left(\ln\frac{c_i}{c^\circ}-1\right) + f_\mathrm{st}
- \tfrac12\varepsilon_0\varepsilon_r\lvert\nabla\phi\rvert^2,\qquad
f_\mathrm{st} = \frac{RT}{N_A a_0^3}\Big[(1-\Phi)\ln(1-\Phi)+\Phi\Big]. \tag{5a.1}$$

The first term is the entropy of ideally mixed ions, with $c^\circ$ a reference concentration.
The second is the entropy that is lost when ions of finite size crowd out the water, following
Borukhov *et al.* (1997). The third is the energy of the polarised medium. It carries a minus
sign because we hold the potential fixed, not the charge (Landau *et al.*, 1984). We assume that
the permittivity depends on the concentrations and possibly on the position, but not on the
strength of the field.

**The electrochemical potential.** Differentiating with respect to the concentration of an ion
and adding its electrical energy gives

$$\tilde\mu_i = \frac{\partial\tilde f}{\partial c_i} + z_iF\phi
= RT\ln\frac{c_i}{c^\circ} + z_iF\phi - RT\,\frac{a_i^3}{a_0^3}\ln(1-\Phi)
+ \tilde\mu_i^\mathrm{diel}, \qquad
\tilde\mu_i^\mathrm{diel} = -\tfrac12\varepsilon_0\frac{\partial\varepsilon_r}{\partial c_i}
\lvert\nabla\phi\rvert^2. \tag{5a.2}$$

The four terms are the ideal part, the electrical energy, the cost of finding room among the
other ions, and the dielectric cost. The last is positive, because the permittivity falls as ions
are added. It grows with the square of the field, so that it pushes both cations and anions out
of the strong field at a charged wall.

**The flux.** An ion moves down the gradient of its electrochemical potential, at a speed set by
its mobility:

$$\mathbf{J}_i = -\mu_i c_i\nabla\tilde\mu_i + c_i\mathbf{u}
= -\mu_iRT\left(\nabla c_i + c_i\boldsymbol\beta_i\right) - z_iF\mu_ic_i\nabla\phi
- \mu_ic_i\nabla\tilde\mu_i^\mathrm{diel} + c_i\mathbf{u}. \tag{5a.3}$$

The gradient of the steric potential returns exactly the vector $\boldsymbol\beta_i$ of Eq. (G.3)
(Appendix B.5a). Compared with Eq. (G.2), two things have changed. The factor in front of the
diffusive and steric terms is $\mu_iRT$ in place of the separately fitted $D_i$, and there is one
new term, the drift down the gradient of the dielectric cost.

We could have restored the Einstein relation the other way round, by keeping $D_i$ and setting
the mobility to $D_i/RT$. The mobility is the better choice, because it was fitted to the
conductivity, and the current through a pore depends mainly on conduction. The results below
confirm this.

**The force on the water.** The force must follow from the same free energy, or the water would
move at equilibrium although the ions do not. It consists of the electric force on the ions and a
second part that belongs to the dielectric cost:

$$\mathbf{f} = -\Big(F\sum_i z_ic_i\Big)\nabla\phi + \sum_i\tilde\mu_i^\mathrm{diel}\nabla c_i.
\tag{5a.4}$$

The reason for this form becomes visible when the electrochemical potentials are put back in. A
few lines of algebra (Appendix B.5a) give

$$\mathbf{f} = \nabla\Pi - \sum_i c_i\nabla\tilde\mu_i,\qquad
\Pi = RT\sum_ic_i - \frac{RT}{N_Aa_0^3}\Big[\ln(1-\Phi)+\Phi\Big]
+ \sum_ic_i\tilde\mu_i^\mathrm{diel}. \tag{5a.5}$$

The first part is the gradient of a scalar, the osmotic pressure $\Pi$ of the ions. A gradient
cannot set a closed volume of water in motion, because the hydrostatic pressure adjusts and
cancels it. Only the second part can drive a flow, and it vanishes when the electrochemical
potentials are uniform. At equilibrium the water is therefore at rest.

ePNP-NS already offers a dielectric force as an option, in the form
$-\tfrac12\varepsilon_0\lvert\nabla\phi\rvert^2\nabla\varepsilon_r$. In a homogeneous electrolyte
this is the same force as in Eq. (5a.4), because the permittivity varies only through the
concentrations. It differs where the permittivity also changes from the electrolyte to the solid,
as in the smoothed wall described below. That part of the gradient acts on the wall and not on
the water. If it is kept in the force on the water, it drives a flow at equilibrium. We therefore
cancelled it.

**Why equilibrium is the only state at zero bias.** The structure guarantees more than the
existence of an equilibrium. If Eqs. (5a.3) and (5a.4) hold, the reservoirs are identical, no
bias is applied and the inertia of the water is neglected, every steady state satisfies

$$\int\sum_i\mu_ic_i\lvert\nabla\tilde\mu_i\rvert^2\,\mathrm{d}V
+ \int\tfrac{\eta}{2}\left\lvert\nabla\mathbf{u}+(\nabla\mathbf{u})^{\mathsf T}\right\rvert^2
\mathrm{d}V = 0 \tag{5a.6}$$

(Appendix B.5a). The first integral is the energy dissipated by ions that move through the water,
and the second the energy dissipated by viscosity. Neither can be negative, so both must vanish,
and with them every gradient of an electrochemical potential and every motion of the water. For
ePNP-NS no such statement can be made, because its fluxes are not driven by the gradient of any
potential.

**What the discretisation adds.** Equation (5a.6) holds for the exact solution. On a mesh, the
pressure is a piecewise linear function and cannot balance the force $\nabla\Pi$ perfectly, so a
small flow remains that disappears as the mesh is refined (John *et al.*, 2017). Every model in
this chapter, ePNP-NS included, shows such a residual flow at zero bias. What we can ask of the
consistent model is that its residual flow becomes smaller with refinement and is not much larger
than that of ePNP-NS.

**The rims of the mouths** need particular attention. There the wall of the lumen meets the flat
face of the membrane at a right angle, and the permittivity jumps from that of water to 3.2. At
such an edge the field grows without limit as the distance to the edge goes to zero, and the
dielectric cost, with its square of the field, grows faster still. The new drift in Eq. (5a.3)
contains the second derivatives of the potential, which are the hardest to resolve there. We
therefore also studied a smoothed wall, in which the permittivity is a blend of the values of the
membrane and of the electrolyte,

$$\varepsilon_r = \chi\,\varepsilon_m + (1-\chi)\,\varepsilon_{r,\mathrm{f}}(\langle c\rangle),\qquad
\chi = S\!\left(\frac{s}{\delta}+\frac12\right),\qquad S(x) = 3x^2-2x^3, \tag{5a.7}$$

where $s$ is the distance to the surface of the membrane, positive inside it, $S$ is set to zero
below $x = 0$ and to one above $x = 1$, and $\delta = 0.15$ nm is the width of the transition
(Figure 5a-a). In the dielectric cost of Eq. (5a.2) the derivative of the permittivity then
carries the factor $1-\chi$.

![Two curves against radius, one a step at 2 nm and one a smooth rise about it.](figures/5a-a.svg)

**Figure 5a-a.** Solid fraction and relative permittivity across the wall of the lumen. With a
sharp wall the permittivity jumps from 3.2 in the membrane to that of the electrolyte. With the
blend it changes over 0.15 nm, half of which lies in the electrolyte. The program blends the side
of the membrane towards water without ions and that of the electrolyte towards the local
electrolyte, which leaves a small step at 2 nm.

### Methods

**The models.** We call the model of Eqs. (5a.2) to (5a.4) the *consistent model* (C). To see
which part of it does what, we solved it beside ePNP-NS and four variants (Table 5a.1).

**Table 5a.1.** The models compared. All of them use the same coefficients and Poisson's
equation.

| Model | Code | Factor of the diffusive and steric terms | Dielectric cost in the flux | Dielectric force on the water |
|---|---|---|---|---|
| ePNP-NS | A | $D_i$ | none | none |
| ePNP-NS with its own dielectric forces switched on | B | $D_i$ | yes, with $D_i/RT$ as its mobility | whole gradient of $\varepsilon_r$ |
| ePNP-NS with the Einstein relation restored | E | $\mu_iRT$ | none | none |
| The consistent model | C | $\mu_iRT$ | yes | gradients of the concentrations alone |
| The consistent model with the force on the wall left in | C_S | $\mu_iRT$ | yes | whole gradient of $\varepsilon_r$ |
| The consistent model with the mobility taken from the diffusivity | C_D | $D_i$, and mobility $D_i/RT$ | yes, with $D_i/RT$ as its mobility | gradients of the concentrations alone |

**Implementation.** Each variant is an extension of ePNP-NS that adds one or two terms and leaves
the program unchanged. An extension can add terms to a model but cannot remove any. We therefore
switched on the program's own dielectric forces and added two corrections. The first adds
$(\mu_iRT - D_i)$ times the diffusive, steric and dielectric gradients to each flux, which turns
the factor $D_i$ into $\mu_iRT$. The second adds
$\tfrac12\varepsilon_0\lvert\nabla\phi\rvert^2[(\varepsilon_m-\varepsilon_{r,\mathrm f})\nabla\chi +\chi\nabla\varepsilon_m]$
to the force, which cancels the part that acts on the wall. The result is exact, but it computes
some terms twice, and that shows in the cost.

**Verification.** Before the runs that count, we confirmed that the construction is right. With
its two corrections multiplied by zero, the consistent model returned the current, transport
number and flow of ePNP-NS to the last digit, with and without the dielectric forces. On the
smoothed wall we compared the assembled flux with $\mu_ic_i\nabla\tilde\mu_i$, differentiated
numerically, and the assembled force with Eq. (5a.4). They agreed to about $10^{-9}$ and
$10^{-14}$ of their size.

**The cases.** All runs used NaCl, no stabilisation, and biases of up to 150 mV.

- The *base pore* (K1), with its sharp wall, at 0.1 M and 1 M.
- The *base pore with a smoothed wall* (K2), at the same concentrations, with the blend of
  Eq. (5a.7) on the lumen's wall and on the faces of the membrane.
- The *uncharged pore between unequal reservoirs* (K3): the same cylinder without a wall charge,
  with 1 M in *cis* and 0.15 M in *trans*, and no applied bias.
- *ClyA* (K4), the biological pore on which ePNP-NS was validated, at 0.5 M and +50 mV. The case
  is the program's own example, which does not include the fixed charge of the protein.

**The meshes.** Besides the working mesh, we used a series in which the size of the elements is
halved from one level to the next (Table 5a.2). The refinement acts mainly on the wall, and the
number of triangles grows by less than a factor of four per level. The series can show whether a
quantity converges, but it does not give an order of convergence. The smoothed wall was solved on
levels 3 and 4 only, because a coarser mesh does not resolve the transition.

**Table 5a.2.** The meshes of the base pore.

| Mesh | Size at the wall | Size in the reservoirs | Triangles |
|---|---|---|---|
| Working mesh | 0.05 nm | 4 nm | 2,890 |
| Level 1 | 0.2 nm | 4 nm | 855 |
| Level 2 | 0.1 nm | 2 nm | 1,689 |
| Level 3 | 0.05 nm | 1 nm | 4,251 |
| Level 4 | 0.025 nm | 0.5 nm | 12,145 |
| Level 5, run afterwards | 0.0125 nm | 0.25 nm | 38,236 |

**What we measured.** Two numbers describe how close a solution at zero bias is to equilibrium.
The first is the variation of the electrochemical potential in the pore,

$$\delta_i = \frac{1}{RT}\left[\frac{1}{\Omega_c}\int_{\Omega_c}
\left(\tilde\mu_i-\tilde\mu_i^\mathrm{res}\right)^2\mathrm{d}V\right]^{1/2}, \tag{5a.8}$$

where $\tilde\mu_i^\mathrm{res}$ is the value in the reservoirs and $\Omega_c$ is the lumen
without the outermost 0.5 nm at each mouth. It was evaluated with the full expression (5a.2) for
every model. The second is the *residual flow*, the root of the integrated square of the velocity
over all of the electrolyte.

**The criteria.** We fixed the following criteria before the runs that they judge. The first
three ask whether the structure is realised, the next two protect against errors that the others
could miss, and the sixth concerns the solver.

- *The electrochemical potentials are uniform* on the base pore (S1) and on the smoothed wall
  (S2): $\delta_i$ is at most 0.01 for each ion, and at most a tenth of its value in ePNP-NS.
  Where it is still above 0.005 on the finest mesh, it must also have stopped growing. The base
  pore is judged on the working mesh and on levels 3 and 4.
- *The residual flow is a discretisation error* (S3): it falls at every refinement and never
  exceeds three times that of ePNP-NS. On the smoothed wall it is also at most a third of what it
  is when the force on the wall is left in.
- *The residual flow is small in practice* (G2): on the working mesh it is at most 1% of the flow
  at +50 mV.
- *No osmotic pressure has crept into the force* (G3). A mistake in the treatment of $\Pi$ would
  push water through the pore between unequal reservoirs, at a rate near
  $Q_\Pi = 2RT\Delta c\, \pi R^4/(8\eta_0L)$ divided by $1+3\pi R/(8L)$, the rate at which the
  full osmotic pressure would drive water through this pore. The flow must stay below a tenth of
  that.
- *Newton's method converges as before* (N1): along the path from zero to ±150 mV every solve
  converges, in at most 1.5 times as many iterations as ePNP-NS needs.

A seventh, on solving for the logarithm of the concentrations, could not change the verdict (L1).

### Results

**The electrochemical potentials become uniform.** In ePNP-NS the potential of Na⁺ varies by 0.32
$RT$ in the lumen at 0.1 M, and refining the mesh does not change this: it is a property of the
model (Figure S5a-2). Restoring the Einstein relation reduces the variation to 0.022 $RT$. Adding
the dielectric cost reduces it further, to between 0.005 and 0.007 $RT$ on the working mesh and
the two finest levels. The mismatch between diffusivity and mobility is therefore by far the
larger of the two departures from equilibrium. Table 5a.3 shows that the same holds for Cl⁻ and
at 1 M, and that on the smoothed wall the variation falls to 0.0005 $RT$. All values meet the
criterion. On level 1, which the criterion leaves out because its wall is too coarse, the
consistent model comes close to the limit, with 0.0097 $RT$ for Na⁺ at 0.1 M.

**Table 5a.3.** Variation of the electrochemical potential at zero bias, $\delta_i$ of
Eq. (5a.8), on level 4.

| Pore | Salt | Ion | ePNP-NS | Einstein relation restored | Consistent model |
|---|---|---|---|---|---|
| Base pore | 0.1 M | Na⁺ | 0.319 | 0.022 | 0.0049 |
| Base pore | 0.1 M | Cl⁻ | 0.250 | 0.022 | 0.0015 |
| Base pore | 1 M | Na⁺ | 0.134 | 0.018 | 0.0027 |
| Base pore | 1 M | Cl⁻ | 0.105 | 0.018 | 0.0014 |
| Smoothed wall | 0.1 M | Na⁺ | 0.317 | 0.025 | 0.0005 |
| Smoothed wall | 0.1 M | Cl⁻ | 0.251 | 0.025 | 0.0005 |
| Smoothed wall | 1 M | Na⁺ | 0.132 | 0.022 | 0.0005 |
| Smoothed wall | 1 M | Cl⁻ | 0.107 | 0.022 | 0.0005 |

![Two panels, at 0.1 M and 1 M, each with three nearly flat lines on a logarithmic axis. ePNP-NS lies highest,
the Einstein relation restored below it, and the consistent model lowest, under the limit of 0.01.](figures/S5a-2.svg)

**Figure S5a-2.** Root-mean-square variation of the electrochemical potential of Na⁺ in the lumen
at zero bias, at 0.1 M (left) and 1 M (right), against the size of the elements at the wall, for
ePNP-NS, for ePNP-NS with the Einstein relation restored, and for the consistent model. At
equilibrium it should vanish. The line is the limit of 0.01 $RT$ that we had set.

**The water comes to rest as the mesh is refined.** The residual flow of the consistent model
falls at every level, as it should if it is an error of the discretisation (Figure S5a-1). On the
working mesh it is less than 0.1% of the flow at +50 mV. The residual flow of ePNP-NS falls as
well, and somewhat faster, so that at 0.1 M the ratio between the two rises from 1.24 on the
coarsest mesh to 1.79 on level 4, and at 1 M from 1.26 to 1.55. This is within the limit of three
that we had set, but the trend is not reassuring, and we return to it in the discussion.

![Two line charts over five wall sizes. The residual flow falls for both models. Its ratio rises from
about 1.2 to 2.63 at 0.1 M, below the limit of 3.](figures/S5a-1.svg)

**Figure S5a-1.** Residual flow at zero bias on the base pore, as the norm of the velocity over
the fluid, for ePNP-NS and the consistent model on successively finer meshes. Below, their ratio,
with the limit of 3 that we had set. The open symbols mark a fifth mesh, which was run after the
verdict.

On the smoothed wall the residual flow of the consistent model is 0.84 to 1.08 times that of
ePNP-NS. There the correction of the force shows its use. If the part of the dielectric force
that acts on the wall is left in, the residual flow is 10.8 to 26 times that of ePNP-NS, and it
does not disappear with refinement.

Between unequal reservoirs the consistent model carried a flow of 0.4% of $Q_\Pi$, so no osmotic
pressure had entered the force. The small flow that remains is real. It is driven by the
potential of −49 mV that the electrodes contribute.

**Newton's method does not notice the difference.** Along the path to ±150 mV the consistent
model took 45 iterations at 0.1 M and 42 at 1 M, exactly as many as ePNP-NS. Solving for the
logarithm of the concentrations gave the same current, transport number and flow to within
$3\times10^{-5}$.

**The current hardly changes, and the flow does.** Table 5a.4 compares the models under a bias.
The consistent model keeps the current of ePNP-NS to within 0.8% at all biases, and it lowers the
transport number by about 0.01. Its electro-osmotic flow is 4 to 6% lower at 0.1 M and 12% lower
at 1 M. Restoring the Einstein relation alone produces nearly the same shifts, so they come from
the Einstein relation and not from the dielectric term.

**Table 5a.4.** Shift from ePNP-NS on the base pore at +50 mV, on the working mesh. For the
transport number the difference is given.

| Salt | Model | Current | Transport number | Flow | Na⁺ at the wall |
|---|---|---|---|---|---|
| 0.1 M | Own dielectric forces switched on | −0.2% | +0.002 | +0.6% | −2.5% |
| 0.1 M | Einstein relation restored | +0.0% | −0.013 | −4.7% | +16.5% |
| 0.1 M | **Consistent model** | −0.2% | −0.011 | −4.1% | +13.6% |
| 0.1 M | Mobility taken from the diffusivity | +17.0% | −0.009 | −5.2% | +13.6% |
| 1 M | Own dielectric forces switched on | −0.1% | +0.002 | +1.1% | −2.8% |
| 1 M | Einstein relation restored | +0.6% | −0.013 | −13.0% | +12.8% |
| 1 M | **Consistent model** | +0.5% | −0.012 | −12.1% | +9.8% |
| 1 M | Mobility taken from the diffusivity | +33.2% | +0.017 | −12.0% | +9.8% |

A likely reason for the weaker flow is the shape of the ion cloud. The charge of the wall fixes
how much excess Na⁺ the lumen holds. With the Boltzmann distribution restored, more of it sits
directly at the wall, where its concentration rises by 10 to 14%. The water is most viscous
there, and the no-slip condition holds it back, so the same charge drags less of it along. We did
not test this explanation.

The last model in the table shows why we took the diffusivity from the mobility. The opposite
choice raises the current by 15 to 33%, because the mobility is then no longer the one that was
fitted to the conductivity.

**The salt flux between unequal reservoirs falls.** On the uncharged pore between 1 M and 0.15 M,
the consistent model carries 24% less salt than ePNP-NS. (The salt flux is half the difference
between the currents of the two ions, divided by $F$.) This is the price of the Einstein
relation. A salt in water has three independent transport coefficients: its conductivity, the
transport number, and the diffusivity of the neutral salt. A model with one mobility per ion can
match only two of them. Ours matches the first two, and the third comes out lower than in
ePNP-NS. An estimate for NaCl made before the spike put the deficit at 16% at 0.1 M and 29% at
1 M, which agrees in sign and size with what we found. Restoring the third coefficient is the
subject of Spike 5b.

**ClyA.** Started from the solution of ePNP-NS, the consistent model converged on the biological
pore in 6 iterations. The current changed by 0.01% and the transport number by 0.0001. The flow
was 19% lower, but this number says little about the pore as published. Without the protein's
charge almost nothing drives the water, and the flow is about 200 times smaller than in the base
pore.

**The cost.** One Newton step of the consistent model took 3.2 to 6.3 times as long as one of
ePNP-NS, and a complete path, with the program's diagnostics, about 7 times as long. Part of this
is the way the prototype was put together. Spike 5c measures the cost of a clean implementation.

### Discussion

**How good is the limit of three?** The independent check solved the base pore on a fifth, still
finer mesh. The residual flow of the consistent model decreased again, but at 0.1 M its ratio to
that of ePNP-NS rose to 2.63. If both kept falling at the rates of the last two meshes, a sixth
level would pass three. Our criterion is therefore met on the meshes for which we had set it, and
would probably fail one or two levels further on. At 1 M the ratio does not climb steadily: it
was 1.55 on level 4 and 1.34 on level 5.

The cause lies at the sharp rims of the mouths. By Eq. (5a.5) the part of the force that can
drive a flow is $-\sum_ic_i\nabla\tilde\mu_i$, which is zero at equilibrium. In the discrete
solution it is not zero, and with each refinement it gathers more closely around the rims. On the
finest mesh, 99.7% of its square lies within 0.05 nm of a rim (Figure 5a-b). This is the place
where the field grows without limit and where the dielectric term asks for its second
derivatives. Two observations support this reading. Without the dielectric term, when the
Einstein relation alone is restored, the effect is absent. With the smoothed wall, where the
permittivity no longer jumps, the unbalanced force becomes smaller with refinement instead of
larger.

![Two maps around a corner. In the first a bright spot sits on the corner, and in the second it is
fainter and runs along the wall.](figures/5a-b.svg)

**Figure 5a-b.** The part of the body force that no pressure can balance, around the rim of one
mouth at zero bias and 0.1 M, with triangles of 0.025 nm at the wall. (a) With a sharp wall 98.5%
of its square lies within 0.05 nm of the rims. (b) With the permittivity blended across the wall
the force is weaker and reaches further along the wall, and the same region holds 15%. An
illustration solved for this report.

The velocity itself is not concentrated at the rims. Only 7% of its square lies within 0.5 nm of
them at 0.1 M, and 13 to 19% at 1 M, because water that is pushed at one point moves everywhere.
Looking at the flow alone would therefore have misled us about its origin, as it did at first.

**Would another form of the equations do better?** One could solve for a reduced pressure
$p-\Pi$, so that only the unbalanced force remains on the right-hand side. That would remove the
error in balancing $\nabla\Pi$, but not the force at the rims. We estimated the outcome by
driving a flow with the unbalanced force alone, with the ions held as they were. The residual
flow would become 12 to 19% smaller at 0.1 M and five to six times larger at 1 M, where the two
errors happen to cancel in the present form. We did not solve the reduced form itself. For a
sharp rim the first remedy to consider is therefore the smoothed permittivity, which we tested,
or a rounded rim, which we did not. A mesh refined at the rims alone is also untested. Refining
the whole wall made the ratio worse.

**What the criteria do and do not test.** The uniformity of the electrochemical potential on the
base pore is a sharp test of the Einstein relation and a blunter one of the dielectric term. The
entire contribution of the dielectric term is about 0.022 $RT$ there, so a limit of 0.01 $RT$
would pass a term that is wrong by almost half. The variation left in the consistent model is 20
to 30% of that contribution according to the independent check and 22 to 30% according to our own
report. The smoothed wall gives the stronger evidence, because there the variation falls to
between 2 and 8% of that with the Einstein relation alone. The checker went further and wrote the
equations of the consistent model out by hand and inserted our solutions into them. They were
satisfied to $10^{-9}$ of the migration term for the ions and $10^{-6}$ of the ionic force for
the water. With the dielectric term left out the misfit was 0.2.

ePNP-NS at zero bias is itself nearly without flux and without flow on this pore. The current
densities that remain are errors of the mesh in every model, and they are in fact somewhat larger
in the consistent model than in ePNP-NS, for a reason that we did not pursue. What ePNP-NS lacks
is not an equilibrium that one would notice in the current, but the right distribution of ions in
it. The dielectric term also leaves a small net current at zero bias, about 0.04% of the current
at +50 mV on the working mesh. It does not decrease steadily with refinement.

**A loss of salt flux, but relative to what?** The 24% is the difference between two models, and
no measured diffusivity of the salt entered the comparison. It does not show which of the two is
closer to the truth. In this case the total current changed as well, by −4.4%. Our finding that
the consistent model leaves the current alone therefore holds between equal reservoirs only.

**Limits.** The study covers one radius, one wall charge and one salt at two concentrations, at
up to 150 mV and without stabilisation. The shift of the flow in ClyA with its charge, which is
the number that matters for the published pore, is still unknown. The unequal reservoirs, ClyA,
the logarithmic variables, the path of Newton iterations and all biases other than zero were
recomputed by the independent check from our stored records but not solved again. The history of
the repository shows when each file was committed. It cannot show that nobody looked at a result
earlier.

### Consequences for the replan

The verdict is that the consistent model is sound (Appendix A). The first wave can plan its new
electrolyte model on this basis, with the program's present formulation of the pressure and its
present finite elements. Four points should go into the plan.

- **The implementation should build its own terms.** Ours corrected those of ePNP-NS and computed
  parts of them twice.
- **The rims need a decision** (open decision 2). The residual flow is at most $8\times10^{-4}$
  of the flow at +50 mV on the working mesh, so nothing has to change for ordinary use. Where the
  equilibrium at zero bias matters in itself, the plan should choose between the smoothed
  permittivity, a rounded rim and a mesh refined at the rims.
- **A model with one mobility per ion has a price.** If the work were to stop before the friction
  between the ions is added, the plan would have to state that the salt flux between unequal
  reservoirs is about a quarter lower than in ePNP-NS, and the electro-osmotic flow 4 to 12%
  lower.
- **The planned comparison with experiment cannot settle the flow** (open decision 7). The
  validation of the new model on ClyA lists the conductance and the transport number, and these
  hardly distinguish the two models. A measured flow, or a quantity that follows it, would have
  to be added.

## Spike 5b: friction between the ions

### Motivation

The consistent model of the previous chapter gives each ion one mobility, and we saw the price:
between unequal reservoirs it transports about a quarter less salt than ePNP-NS. The missing
ingredient has a simple physical meaning. In a solution with two kinds of ion there are three
pairs that can rub against each other: the cation and the water, the anion and the water, and the
cation and the anion. A model with one mobility per ion describes the first two and has no room
for the third.

The third friction does not act equally in all situations. An electric field pulls Na⁺ and Cl⁻ in
opposite directions, so they have to pass each other, and their mutual friction slows both. When
a salt diffuses, the two ions travel together as a neutral pair, and there is nothing to slow
(Figure 5b-b). The same ions therefore conduct less well than their diffusion would suggest. This
is the difference between the diffusivities and the mobilities of ePNP-NS, which breaks the
Einstein relation there. With an explicit friction between the ions, the difference can be
described without breaking it.

![Two panels with a cation and an anion. In the first they move in opposite directions and a spring-like
link between them is stretched. In the second they move together.](figures/5b-b.svg)

**Figure 5b-b.** Friction between the ions. (a) A field pulls Na⁺ and Cl⁻ in opposite directions,
and their mutual friction slows both. At 1 M it makes up 26% of the resistance in the values that
we used. (b) A gradient of salt moves them together, and it has no effect. A schematic.

The replan foresees such a law as the last step of the new electrolyte model, on the condition
that it can be solved. There were three reasons for doubt. The flux of each ion now contains the
gradients of both, and the program was designed for equations in which each flux has its own
driving force. The stabilisation that rescues a solve on a coarse mesh was derived for a single
equation of transport. And all of this could make each Newton step expensive. We therefore asked
whether the coupled law can be assembled and solved with the program as it is, whether the
existing stabilisation still works for it, and what it costs.

We did not ask what the right value of the friction is. For that one needs measurements of three
transport coefficients as a function of concentration. Here we used a stand-in, derived from the
fits of ePNP-NS, that has a realistic size.

### Theory

**A balance of forces.** Each ion moves at the speed at which the thermodynamic force on it is
balanced by friction with everything that it moves through. Let $\mathbf{N}_i$ be the flux of ion
$i$ relative to the water, so that the total flux is
$\mathbf{J}_i = \mathbf{N}_i + c_i\mathbf{u}$. For a cation (+) and an anion (−) the balance
reads

$$-\frac{c_+}{RT}\nabla\tilde\mu_+ = \frac{\mathbf{N}_+}{\mathcal{D}_+}
+ \frac{\xi}{\langle c\rangle}\left(c_-\mathbf{N}_+ - c_+\mathbf{N}_-\right),\qquad
-\frac{c_-}{RT}\nabla\tilde\mu_- = \frac{\mathbf{N}_-}{\mathcal{D}_-}
+ \frac{\xi}{\langle c\rangle}\left(c_+\mathbf{N}_- - c_-\mathbf{N}_+\right). \tag{5b.1}$$

The potentials $\tilde\mu_i$ are those of the consistent model, Eq. (5a.2). The first term on
each right-hand side is the friction with the water, expressed through a diffusivity
$\mathcal{D}_i$. The second is the friction with the other ion, of strength $\xi$. Since
$c_-\mathbf N_+ - c_+\mathbf N_-$ equals $c_+c_-$ times the difference between the velocities of
the two ions, it vanishes when they move together, and it enters the two equations with opposite
signs, as action and reaction must. Laws of this type are known as Stefan–Maxwell equations
(Newman and Thomas-Alyea, 2004).

**Solving for the fluxes.** The two equations are linear in the two fluxes and can be inverted by
hand:

$$\mathbf{N}_i = -\frac{1}{RT}\sum_j L_{ij}\nabla\tilde\mu_j,\qquad
L_{++} = \frac{c_+(b+xc_+)}{\Delta},\quad L_{--} = \frac{c_-(a+xc_-)}{\Delta},\quad
L_{+-} = L_{-+} = \frac{x\,c_+c_-}{\Delta}, \tag{5b.2}$$

with $a = 1/\mathcal{D}_+$, $b = 1/\mathcal{D}_-$, $x = \xi/\langle c\rangle$ and
$\Delta = ab + x(ac_+ + bc_-)$. The matrix of the coefficients $L_{ij}$ is symmetric, which is
Onsager's condition on coupled transport (Onsager, 1931). It is also positive definite as long as
$\xi\ge0$ and both concentrations are positive. The energy dissipated by the ions, the first term
of Eq. (5a.6), then becomes $\sum_{ij}L_{ij}\nabla\tilde\mu_i\cdot\nabla\tilde\mu_j/RT$, which
cannot be negative. The coupled model therefore inherits the equilibrium of the consistent model,
and at zero bias it has no other steady state.

**The three coefficients.** We need values for $\mathcal{D}_+$, $\mathcal{D}_-$ and $\xi$. In a
neutral bulk solution three measurable quantities determine them: the conductivity, the transport
number of the cation, and the diffusivity of the salt. Let $m_i = \mu_iRT$ be the diffusivity
that belongs to the mobility of ion $i$. ePNP-NS then has the conductivity that corresponds to
$m_+ + m_-$, and in the absence of a current it transports salt with the coefficient $D_s$:

$$t_\pm = \frac{m_\pm}{m_++m_-},\qquad D_s = t_-D_+ + t_+D_-. \tag{5b.3}$$

Requiring that Eq. (5b.1) return the same three quantities gives (Appendix B.5b)

$$\mathcal{D}_+ = \frac{D_s}{2t_-},\qquad \mathcal{D}_- = \frac{D_s}{2t_+},\qquad
\xi = \frac{1}{m_++m_-} - \frac{2t_+t_-}{D_s}. \tag{5b.4}$$

No new number enters: all four quantities on the right come from the fits of ePNP-NS, evaluated
at the local concentration and wall distance. For NaCl, $D_s$ is 1.54, 1.48 and 1.43 × 10⁻⁹ m²/s
at 0.1, 0.5 and 1 M. The consistent model has $2m_+m_-/(m_++m_-)$ in its place, which is 0.87,
0.79 and 0.74 of these values: this is where its salt flux is lost. The friction between the ions
accounts for 13% of the electrical resistance of the solution at 0.1 M and for 26% at 1 M.

One should not read $D_s$ as the measured diffusivity of the salt. A measurement gives this
coefficient multiplied by a thermodynamic factor, which describes how the chemical potential of
the salt rises with its concentration. In all three models that factor comes from the steric term
alone and is 1.06, 1.34 and 1.74 at the three concentrations. ePNP-NS thus implies a diffusivity
of 1.6, 2.0 and 2.5 × 10⁻⁹ m²/s, whereas a handbook value, which we did not verify, is close to
1.5 × 10⁻⁹ m²/s throughout this range. At 1 M the consistent model, with 1.8, is even the closer
of the two. The spike can therefore show that the coupled law returns the transport of ePNP-NS,
and it cannot show that this transport is right.

**What changes near a charged wall.** In a neutral bulk the coupled law conducts exactly as
ePNP-NS does. In the ion cloud at a charged wall there are hardly any co-ions, and with $c_-\to0$
the friction term in the first of Eqs. (5b.1) disappears. The counter-ion then has only the water
to overcome and moves with the diffusivity $\mathcal{D}_+$, which exceeds $m_+$ by 14% at a local
concentration of 0.1 M and by 34% at 1 M. The law thus predicts that a double layer conducts
better than the bulk mobility suggests. Whether real double layers do so is an open question, to
which we return.

**Stabilisation.** Near a strongly charged wall the concentrations change over a Debye length. If
an element is wider than that, a polynomial cannot follow the profile. It overshoots, the
concentration of the co-ion becomes negative at the wall, and the positivity check ends the solve
(Figure 5b-a). What decides is the cell Péclet number, which compares drift and diffusion over
one element. For ion $i$ we write the flux as a scalar diffusion with a drift,

$$\mathbf{J}_i = -\mathbb{D}_i\nabla c_i - c_i\mathbf{b}_i,\qquad
\mathrm{Pe}_K = \frac{\lvert\mathbf{b}_i\rvert h_K}{2\mathbb{D}_i}, \tag{5b.5}$$

in which $h_K$ is the size of the element and $\mathbf{b}_i$ collects every part of the flux
other than diffusion: the electric, steric and dielectric drifts and the motion with the water.
Oscillations are expected where $\mathrm{Pe}_K>1$.

![Two curves of concentration, each above the triangular mesh on which it was computed. On the coarse mesh
the curve dips below zero at the wall.](figures/5b-a.svg)

**Figure 5b-a.** Cl⁻ in the long pore near its wall, by the coupled-flux model without
stabilisation at a wall charge of −0.08 C/m², and below it the mesh on which it was computed,
beside the Debye length at 0.5 M. (a) With elements of 1.0 nm the whole double layer lies inside
one element. The concentration falls to −1.5% of its bulk value at the wall, and the solve stops.
(b) With elements of 0.2 nm it stays positive. An illustration solved for this report.

The classical remedy is to add a little diffusion where the mesh needs it. The program offers two
terms. The *streamline* term acts along the drift, and the *crosswind* term across it (Galeão and
Dutra do Carmo, 1988; Dutra do Carmo and Galeão, 1991). Together they add to the flux

$$\mathbf{J}_i^\mathrm{stab} = -\tau_i\left(\mathbf{b}_i\cdot\nabla c_i\right)\mathbf{b}_i
- \nu_i\left(\mathbf{I}-\hat{\mathbf{b}}_i\otimes\hat{\mathbf{b}}_i\right)\nabla c_i, \tag{5b.6}$$

$$\tau_i = \begin{cases} h_K^2/(4\mathbb{D}_i) & \mathrm{Pe}_K\le1\\
h_K/(2\lvert\mathbf{b}_i\rvert) & \mathrm{Pe}_K>1\end{cases},\qquad
\nu_i = \max\left(0,\ \frac{h_K\lvert\mathbf{b}_i\cdot\nabla c_i\rvert}{2\lvert\nabla c_i\rvert}
- \mathbb{D}_i\right). \tag{5b.7}$$

The streamline term increases the diffusivity along the drift from $\mathbb{D}_i$ to
$\mathbb{D}_i(1+\mathrm{Pe}_K^2)$ on a fine mesh, so the error that it introduces vanishes as
$h_K^2$. The crosswind term is zero wherever $\mathrm{Pe}_K\le1$. Both errors change the current,
which is why the program uses neither term by default.

These formulas were derived for one equation with one unknown. For the coupled law we made the
simplest choice and applied them to each ion separately. The diffusivity is the part of the flux
that multiplies the ion's own gradient, $\mathbb{D}_i = L_{ii}/c_i$, and everything else, the
whole gradient of the other ion included, is counted as drift. Both remain finite when an ion is
absent. Whether this suffices, or whether the two equations have to be stabilised together, was
the main numerical question of the spike.

### Methods

**The models** are ePNP-NS (A), the consistent model of Spike 5a (C⁺) and the *coupled-flux
model* (S), which is the consistent model with the fluxes of Eq. (5b.2). For this spike we
rebuilt the consistent model so that each flux is assembled once, with the results of Spike 5a
unchanged to $10^{-15}$. All three are extensions, and the program itself was not modified. An
extension can hand the program one diffusivity per ion, and the program uses it in the flux, in
the stabilisation and in the Péclet number. This one entry point was enough to feed Eqs. (5b.6)
and (5b.7) with $L_{ii}/c_i$.

**Verification.** Before measuring anything we checked the coefficients against Eq. (5b.1), by
substitution and not through the inverse, at concentrations from 0.01 to 2 M and close to and far
from a wall. They satisfied it to $2\times10^{-15}$. The bulk values of ePNP-NS came back to
$3\times10^{-16}$, and with the friction switched off the coupled model returned the consistent
one to rounding. In every measured solution the matrix was positive definite at all integration
points.

**The cases** all use NaCl.

- The *base pore*, at 0.1 M and 1 M, for the equilibrium, the path of Newton's method and the
  shift from ePNP-NS.
- The *same pore without a wall charge*, at 0.1 M and 1 M and +50 mV. Its electrolyte is neutral
  nearly everywhere, so the coupled model must return the current of ePNP-NS.
- The *uncharged pore between unequal reservoirs*, 1 M in *cis* and 0.15 M in *trans*, at the
  bias where the total current is zero. Only salt then passes, and the coupled model must
  transport as much as ePNP-NS.
- The *long pore*, with a radius of 2 nm through a membrane of 13 nm, at 0.5 M and +50 mV, for
  the stabilisation. The Debye length is 0.43 nm there. With a wall charge of −0.05 C/m² and
  elements of 0.8, 0.4 and 0.2 nm at the wall, it shows how the error of the stabilisation
  vanishes. With elements of 1.0 nm and −0.12 C/m² it is a case that ePNP-NS cannot solve without
  stabilisation. We found this second configuration by going down a list of five fixed
  beforehand, using ePNP-NS alone, and took the first that served.

We compared three modes: no stabilisation, the streamline term alone, and both terms.

**A supplied wall distance.** The program refused the long pore on its coarse meshes. The
auxiliary field from which it computes the distance to the wall, Eq. (G.12), cannot be resolved
there, and the distance became negative by up to 1.2 nm. This has nothing to do with the coupled
law, since it happens with ePNP-NS as well. Faced with the choice, the author ruled that all
models should use the exact distance to the pore wall, capped at 3 nm, for every solve on this
pore. Where the program accepts the mesh, the substitution changes the current of ePNP-NS by
+0.7% at 0.4 nm and by −0.6% at 0.2 nm. On the same pore we read the current from the residual at
the electrode, because the program's two ways of computing it differ by more than the 0.1% that
it tolerates on the coarsest meshes. We carried the difference as an uncertainty.

**The criteria,** fixed before the runs, were these.

- *Equilibrium* (R1): the variation of the electrochemical potentials, Eq. (5a.8), is at most
  0.01 $RT$, and the residual flow at most 1.5 times that of the consistent model and lower on
  the finest mesh than on the one before.
- *Bulk transport* (R2, R3): the current of the uncharged pore is within 0.1% of that of ePNP-NS
  and the transport number within 0.001, and the salt flux at zero current is within 1%.
- *Newton's method* (N1): the path to ±150 mV converges in at most 1.5 times the iterations of
  the consistent model.
- *The error of the stabilisation vanishes* (T1): the change that it causes in the current falls
  from each mesh to the next, and is at most 1.5 times what it is in ePNP-NS. On the coarsest
  mesh it must be at least half of that, so that a term which is almost switched off would not
  pass.
- *The stabilisation rescues a solve* (T2): with both terms the coupled model converges in the
  case that fails without them, in at most 1.5 times the iterations of ePNP-NS and 1.2 times
  those of the consistent model.
- *Cost* (T4): a Newton step takes at most 2.5 times as long as one of the consistent model, or 3
  times with both terms of the stabilisation.

### Results

**The coupled model keeps the equilibrium and the solver's path.** At zero bias the potentials
vary by at most 0.0068 $RT$, practically as in the consistent model. The residual flow is 4 to 6%
larger than there at 0.1 M and 14 to 25% larger at 1 M, and it falls as the mesh is refined.
Newton's method needs 45 iterations to reach ±150 mV at 0.1 M and 42 at 1 M, the same numbers as
for the other two models.

**It restores the salt flux.** Without wall charge the current agrees with that of ePNP-NS to
within $7\times10^{-5}$. Between unequal reservoirs the current vanishes at a bias of 33.71 mV
for ePNP-NS, 32.87 mV for the consistent model and 32.91 mV for the coupled one. At that bias the
consistent model transports 21.9% less salt than ePNP-NS, and the coupled model the same amount
to within 0.01%. (The 24% of the previous chapter is the same loss at zero applied bias.) In a
neutral bulk this agreement is built into Eq. (5b.4), so it confirms that the equations were
assembled correctly and says nothing about their truth.

**A charged pore conducts better at low salt.** On the base pore at 0.1 M and +50 mV the coupled
model carries 6.4% more current than ePNP-NS (Table 5b.1). All of the increase is found close to
the wall: within 0.5 nm of it the current rises by 16%, and in the rest of the lumen it stays
within 0.1%. This is the effect expected from Eq. (5b.1) for a cloud without co-ions. At 1 M,
where the cloud carries less of the current, the increase is 1.1%.

**Table 5b.1.** Shift from ePNP-NS on the base pore, on the working mesh without stabilisation.
For the transport number the difference is given. The last column is the share of the current
carried within 0.5 nm of the wall, which is 0.41 in ePNP-NS at 0.1 M and 0.35 at 1 M.

| Salt | Bias | Model | Current | Transport number | Flow | Na⁺ at the wall | Share near the wall |
|---|---|---|---|---|---|---|---|
| 0.1 M | +50 mV | Consistent | −0.2% | −0.011 | −4.1% | +13.6% | 0.421 |
| 0.1 M | +50 mV | **Coupled flux** | +6.4% | +0.013 | −6.3% | +13.6% | 0.444 |
| 0.1 M | +150 mV | Consistent | −0.7% | −0.013 | −5.6% | +13.5% | 0.418 |
| 0.1 M | +150 mV | **Coupled flux** | +4.5% | +0.014 | −7.6% | +13.1% | 0.442 |
| 1 M | +50 mV | Consistent | +0.5% | −0.012 | −12.1% | +9.8% | 0.348 |
| 1 M | +50 mV | **Coupled flux** | +1.1% | +0.010 | −12.2% | +9.8% | 0.355 |
| 1 M | +150 mV | Consistent | +0.4% | −0.012 | −12.2% | +9.7% | 0.348 |
| 1 M | +150 mV | **Coupled flux** | +1.0% | +0.010 | −12.3% | +9.8% | 0.355 |

**The error of the stabilisation vanishes.** On the long pore the streamline term changes the
current of the coupled model by 13.6% with elements of 0.8 nm, by 4.4% at 0.4 nm and by 1.1% at
0.2 nm (Figure S5b-1). Between the two finer meshes the error falls with the square of the
element size, as Eq. (5b.7) lets us expect. At 0.8 nm it is 1.355 ± 0.091 times that of ePNP-NS,
against the limit of 1.5, and on the finer meshes 1.34 and 1.33 times. The consistent model has
the same excess, to within 2%. It therefore comes from the Einstein relation and not from the
coupling: the streamline term adds a diffusivity proportional to
$\lvert\mathbf b_i\rvert^2/\mathbb D_i$, and in both models $\mathbb D_i$ is smaller than the
$D_i$ of ePNP-NS.

![Three lines falling steeply towards finer elements on logarithmic axes.](figures/S5b-1.svg)

**Figure S5b-1.** Change of the current of the long pore caused by streamline stabilisation,
against the size of the elements at the wall, for ePNP-NS, for the consistent model and for the
coupled-flux model. Bars are the disagreement between two ways of computing the current. The
exact distance to the wall was supplied in every solve.

**It also rescues the solve.** With elements of 1.0 nm and a wall charge of −0.12 C/m², all three
models stop at the positivity check when they are solved without stabilisation: ePNP-NS when the
charge has reached −0.10 C/m², the other two one step earlier. With both terms of the
stabilisation the coupled model converges in 121 iterations, against 86 for ePNP-NS and 122 for
the consistent model. With the streamline term alone it needs only 92, against 81 and 93.
Figure S5b-2 shows this case together with two others that we added later, and Figure A5b-1 shows
the wall charge being raised.

![Bars of iteration counts for three models in three cases, with two of them marked as stalled.](figures/S5b-2.svg)

**Figure S5b-2.** Newton iterations needed to reach the full wall charge and bias on three meshes
that do not resolve the double layer, with streamline stabilisation alone and with the crosswind
term added. A path that stalled is marked. The first case is the one we had fixed beforehand, and
the other two were run afterwards.

![An animation of the concentration of Cl⁻ near the wall as the wall charge rises, without and with
stabilisation.](figures/A5b-1.svg)

**Figure A5b-1.** The coupled-flux model on a mesh too coarse for its double layer, as the wall
charge rises. Without stabilisation the concentration of Cl⁻ turns negative at the wall and the
solve stops. With the streamline term it reaches the full charge. The exact distance to the wall
was supplied, and the currents on this mesh are not accurate. An illustration solved for this
report.

**The cost.** A Newton step of the coupled model takes 1.2 to 1.4 times as long as one of the
consistent model. Compared with ePNP-NS it takes 2.1 to 3.7 times as long without stabilisation
and 5.6 to 6.4 times with both terms (Table 5b.2). About two thirds of the extra time over
ePNP-NS is already spent by the consistent model. Nearly all of it goes into evaluating the
integrals of the ion equations. Solving the linear system takes equally long for all three
models, because the coupling adds no unknowns.

**Table 5b.2.** Time of a Newton step of the coupled-flux model relative to the two others, as
the ratio of medians in two separate runs. The first run turned out to be unsteady, and the
second is the more reliable.

| Pore | Stabilisation | Relative to the consistent model | Relative to ePNP-NS |
|---|---|---|---|
| Base pore, 0.1 M | none | 1.66, then 1.25 | 2.8, then 2.4 |
| Base pore, 0.1 M | both terms | 1.92, then 1.36 | 5.6, then 5.8 |
| Long pore, 0.2 nm | none | 1.06, then 1.24 | 2.1, then 2.7 |
| Long pore, 0.2 nm | both terms | 1.29, then 1.33 | 5.7, then 5.8 |

### Discussion

**How far does the rescue reach?** The case that we had fixed beforehand is a single
configuration, and the independent check asked what happens elsewhere (Figure S5b-2). With a
stronger wall charge of −0.16 C/m² all three models converge in both modes. With coarser elements
of 1.2 nm and both terms, the coupled model stalls at −0.10 C/m² and ePNP-NS at −0.12 C/m², while
the consistent model converges. With the streamline term alone, all three converge in every case.
The crosswind term thus costs iterations everywhere, and near its limit it can prevent the
convergence that it is meant to help. We conclude that the streamline term alone is the more
robust rescue, for ePNP-NS as well as for the coupled law.

The total number of iterations also hides where the difficulty lies. Over the whole path the
coupled model needs 1.41 times as many iterations as ePNP-NS, which is close to the limit of 1.5.
On the last three solves, at the full charge, it needs 67 against 41, or 1.63 times as many. The
consistent model needs 67 as well, so this is again a property of the restored Einstein relation
and not of the coupling.

**A converged solution is not an accurate one.** On the mesh with 1.0 nm elements the crosswind
term changes the current of the coupled model by 23% compared with the streamline term alone.
Stabilisation provides a solution from which a finer mesh can be started, not a current to be
reported. A user cannot reach even this today: with the wall corrections switched on, the program
refuses such meshes because of the distance to the wall, whatever the transport law. Nor would
the record of these runs reveal that the distance was supplied, because the file that nanopnp
stores with each result has no entry for it.

**Stabilisation and equilibrium.** At zero bias on the base pore, stabilisation lowers the
residual flow of the consistent and the coupled model by 4 to 12% and the variation of the
potential of Na⁺ by 2 to 38%. The stored results also show an effect that neither the spike nor
its check discussed. At 0.1 M the variation of the potential of Cl⁻, which is nearly absent from
the pore, rises from 0.0014 to 0.021 $RT$ in the coupled model on the working mesh and from
0.0019 to 0.020 $RT$ in the consistent one. It is still 0.014 and 0.013 $RT$ on the finest mesh.
Our limit of 0.01 $RT$ applied to solutions without stabilisation, so no criterion is touched and
the verdict does not change. The numbers are a reminder that the added diffusion does not respect
equilibrium, also when only the streamline term is used.

**Is the enhanced conduction near the wall real?** The 6.4% depends directly on the value of
$\xi$ and on the assumption that the friction between the ions vanishes with the co-ions. The
first came from the fits of ePNP-NS and the second is a hypothesis. The first can be tested by
simulating the ions in a bulk solution. Spike 4 did so. Its two force fields both gave a positive
friction, but not the same size, and one of the values can hardly be distinguished from zero. The
second needs a simulation of transport in a charged slit, which no spike has run.

**What was not tested.** The spike covers one radius for each pore, one salt of two monovalent
ions, biases up to 150 mV and a wall with a sharp edge in the permittivity. For salts such as
CaCl₂ the fitted friction may become negative, and the matrix of coefficients could then lose its
positive definiteness. We did not test such a salt. The independent check confirmed the equations
with a weak form written separately and solved most of the cases again. It did not repeat the
path beyond +50 mV, the base pore at 1 M away from zero bias, the long pore at 0.2 nm, or the
third mesh level at zero bias. How busy the machine was during our timings is not recorded.

### Consequences for the replan

The verdict is that the coupled flux can be stabilised ion by ion (Appendix A). The condition
that the replan had set for friction between the ions is therefore met on the cases of this
spike.

- **The existing stabilisation can be planned for.** No method that treats the two equations
  together is needed. Production runs continue without stabilisation, and the streamline term is
  the one to rely on when a coarse mesh has to be rescued.
- **The cost has been accepted.** We asked the author whether a step that takes 2 to 4 times as
  long as in ePNP-NS, and about 6 times with the crosswind term, is acceptable. The ruling of 23
  December 2026 was "Acceptable, plan a cost item": the first wave carries a work item to reduce
  the time spent on evaluating the integrals. Spike 5c examined how.
- **The friction needs data.** Its value should come from the measured conductivity, transport
  number and diffusivity of the salt, together with activity data for the thermodynamic factor.
  Its behaviour inside a double layer has to be tested separately (open decision 10).
- **The wall distance on coarse meshes** is a limit of the present program that has to be lifted
  before any stabilisation can help a user (open decision 9).

## Spike 5c: further ions, buffers and their cost

### Motivation

An experiment with a nanopore is seldom done in pure NaCl. It contains a buffer that holds the
pH, and often a second salt. The replan wants to describe both, and also a protein whose charge
responds to the pH next to it. Every further species adds an unknown field to the equations, and
a buffer adds chemical reactions. This spike asked three practical questions about these
extensions.

1. How much longer does a Newton step take when a third and a fourth species are solved for?
2. A buffer reacts quickly, so one may assume that it is in chemical equilibrium everywhere and
   solve two equations in place of four. Is this reduction formulated soundly, and is the
   assumption true in a pore a few nanometres long?
3. Spike 5a found that the consistent model took several times longer to solve than ePNP-NS, but
   its prototype computed some terms twice. What does a clean implementation cost?

We treat them in this order throughout the chapter. No experiment entered: the spike does not
test whether a computed pH is right, only whether the equations are, and what they cost.

### Theory

**Why cost depends on the kind of species.** Newton's method solves for all fields together, so
each additional ion adds its concentration at every node of the mesh to the unknowns. On our
finest mesh this turns 109,007 unknowns into 128,581 for one further species and 148,155 for two.
How much work an unknown causes depends on what reads it. We distinguish two kinds. A *tracer* is
so dilute that it does not affect the properties of the solution. Its concentration enters
Poisson's equation and the force on the water, if it is charged, and its own transport equation.
A buffer species is of this kind. A *further ion of the salt*, for example K⁺ added to NaCl,
changes the average concentration $\langle c\rangle$ on which all properties in Eq. (G.6) depend,
and it takes up space. Every equation then depends on every ion, and many more integrals have to
be evaluated.

**A buffer and its reactions.** Consider one weak acid HB with its base B, in water:

$$\mathrm{HB}\rightleftharpoons\mathrm{B}+\mathrm{H}^+,\qquad
\mathrm{H_2O}\rightleftharpoons\mathrm{H}^++\mathrm{OH}^-. \tag{5c.1}$$

The four species that react are H⁺, OH⁻, HB and B. (We leave out the charges of HB and B, because
the acid can be the charged form, as in Tris, or the base, as in acetate.) Each is dilute, and
its flux is

$$\mathbf{J}_s = -D_s\left(\nabla c_s + z_sc_s\frac{F}{RT}\nabla\phi\right) + c_s\mathbf{u}. \tag{5c.2}$$

At steady state, the amount of a species that flows out of a small volume equals the amount that
the reactions produce there. With $R_\mathrm b$ and $R_\mathrm w$ for the net rates at which the
buffer and the water dissociate,

$$\nabla\cdot\mathbf J_\mathrm{HB} = -R_\mathrm b,\quad \nabla\cdot\mathbf J_\mathrm{B} = R_\mathrm b,\quad
\nabla\cdot\mathbf J_\mathrm{H} = R_\mathrm b+R_\mathrm w,\quad \nabla\cdot\mathbf J_\mathrm{OH} = R_\mathrm w,
\tag{5c.3}$$

$$R_\mathrm b = s\,k_\mathrm d\left(c_\mathrm{HB}-\frac{c_\mathrm Bc_\mathrm H}{K_a}\right),\qquad
R_\mathrm w = s\,k_\mathrm r\left(K_w-c_\mathrm Hc_\mathrm{OH}\right). \tag{5c.4}$$

Here $k_\mathrm d$ is the rate constant for the dissociation of the acid and $k_\mathrm r$ that
for the recombination of H⁺ and OH⁻. The rates of the two reverse reactions follow from the
equilibrium constants $K_a$ and $K_w$. We introduced the factor $s$ to vary the speed of the
reactions without touching the equilibrium: $s=1$ is the real buffer, $s=0$ a mixture that does
not react, and $s\to\infty$ one that is always in equilibrium.

**From four equations to two.** Reactions convert species into one another, but they conserve two
sums. The total buffer, HB and B together, stays the same when an acid dissociates. So does the
excess of protons, H⁺ minus OH⁻ plus those bound to the buffer. Adding Eqs. (5c.3) accordingly,
the rates cancel:

$$\nabla\cdot\left(\mathbf J_\mathrm{HB}+\mathbf J_\mathrm B\right) = 0,\qquad
\nabla\cdot\left(\mathbf J_\mathrm H-\mathbf J_\mathrm{OH}+\mathbf J_\mathrm{HB}\right) = 0. \tag{5c.5}$$

These two laws hold for any speed of the reactions. If the reactions are fast, the two brackets
in Eq. (5c.4) also vanish at every point, and all four concentrations follow from two unknowns,
the total buffer $T$ and the pH:

$$c_\mathrm H = c^\circ\,10^{-\mathrm{pH}},\quad c_\mathrm{OH} = \frac{K_w}{c_\mathrm H},\quad
c_\mathrm{HB} = T\,\frac{c_\mathrm H}{c_\mathrm H+K_a},\quad
c_\mathrm B = T\,\frac{K_a}{c_\mathrm H+K_a}, \tag{5c.6}$$

with $c^\circ=1$ M. Equations (5c.5) and (5c.6) together are the *two-equation buffer model* (Bf,
Figure 5c-a). This reduction is well established for microfluidic channels (Persat *et al.*,
2009). It avoids rate constants, which are often unknown, and it saves two fields. The *model
with explicit buffer reactions* (F4) solves Eqs. (5c.3) and (5c.4) as they are.

![Four species joined by two reactions on the left, and two boxes for the conserved sums on the
right.](figures/5c-a.svg)

**Figure 5c-a.** From four reacting species to two equations. (a) The buffer's reaction and that
of the water share the proton. (b) What each reaction adds to each species. In the total buffer
and in the excess of protons these contributions cancel. When the reactions are fast, each
equilibrium ties two concentrations together, and only these two conserved sums are left to solve
for.

**When are the reactions fast enough?** They compete with the time that a species spends in the
pore. Suppose a small disturbance pushes the buffer out of equilibrium somewhere. Linearising
Eqs. (5c.3) and (5c.4), and leaving out the field and the flow, shows that it decays over the
distance (Appendix B.5c)

$$\ell_\mathrm r = \left[\frac{k_\mathrm ac_\mathrm B}{D_\mathrm H}+\frac{k_\mathrm ac_\mathrm H}{D_\mathrm B}
+\frac{k_\mathrm d}{D_\mathrm{HB}}\right]^{-1/2},\qquad k_\mathrm a = \frac{k_\mathrm d}{K_a}. \tag{5c.7}$$

A pore much longer than this *reaction length* is in equilibrium over most of its length, and in
a much shorter one the species cross before they can react. For 10 mM of an acetate buffer at pH
4 the reaction length is 9 nm with the concentrations of the reservoir and about 7 nm with those
in the lumen, in both cases longer than our membrane of 6 nm. A strong field carries the ions
further before they react, so the formula is only a first estimate. The corresponding times give
the same picture. A field of 100 mV across the membrane carries H⁺ through in about 1 ns and an
acetate ion in about 8 ns. A proton needs 15 ns to meet a base, and an acid molecule needs
1,280 ns to dissociate. Before the runs we had expected that the reduction would not hold in the
base pore, from a rougher estimate of 14 nm. The numbers given here were worked out afterwards
and point the same way.

**What must hold at zero bias.** At zero bias every species follows the Boltzmann distribution.
The local pH and the total buffer are then known once the potential is:

$$\mathrm{pH} = \mathrm{pH}_\mathrm{res} + \frac{F\phi}{RT\ln10},\qquad
T = c_\mathrm{HB}^\mathrm{res}\,\mathrm e^{-z_\mathrm{HB}F\phi/RT}
+ c_\mathrm B^\mathrm{res}\,\mathrm e^{-z_\mathrm BF\phi/RT}. \tag{5c.8}$$

A negatively charged pore attracts protons and is more acidic than the reservoirs, by one pH unit
for every −59 mV.

**A wall that responds to the pH.** Many of the charges of a protein are acidic groups that lose
their proton with increasing pH. A wall of identical groups with the constant $\mathrm pK_s$
carries the charge

$$\sigma_s = \frac{\sigma_0}{1+10^{\,\mathrm pK_s-\mathrm{pH}}}, \tag{5c.9}$$

where the pH is that at the wall itself. The charge determines the potential, the potential the
pH, and the pH the charge, so this condition couples back on itself (Ninham and Parsegian, 1971).

**Where the consistent model spends its time.** Its additional term is the drift down the
gradient of the dielectric cost, Eq. (5a.3). The cost contains the square of the field, so the
drift contains the second derivatives of the potential, and these have to be evaluated and
differentiated for each ion at every integration point.

### Methods

**The pore and the solver.** The first two parts used the base pore, now with 0.15 M NaCl, on the
working mesh and on finer ones. For the cost of the consistent model we used the base pore at
0.1 M and the mesh of ClyA. There was no stabilisation. Each model was built in a script or
extension, without a change to the program. This was necessary because the program's input files
cannot express most of these cases. They accept no concentration for an individual species, no
reservoir of a given composition and no acid–base pair, and a further species is accepted and
then ends the run with an internal error.

**Further species.** We solved ePNP-NS with its two ions, with one and two tracers, and with one
and two further ions of the salt. Each additional species had a concentration of 15 mM. For more
than one salt it is not obvious which concentration the fits of Eq. (G.6) should read. We took
half the sum of the concentrations of all ions, which equals the usual average for a single salt.
Each model was solved at 0, +50 and +100 mV with the direct solver, and again with an iterative
one. The latter, which the program provides for three-dimensional problems, solves the linear
system by GMRES iterations and preconditions them by treating the electrochemical fields and the
flow in turn.

**The buffer.** Two buffers with different character were used (Table 5c.1). In both, H⁺, OH⁻, HB
and B are tracers with the Einstein relation exact, and a change of Na⁺ or Cl⁻ keeps the
reservoirs neutral. Most rate constants and diffusivities come from the literature, some of them
by way of secondary sources, and two values for Tris had to be assumed (Table C.5c2).

**Table 5c.1.** The two buffers.

| Buffer | Acid and base | $\mathrm pK_a$ | Total | pH of the reservoirs | Dissociation rate |
|---|---|---|---|---|---|
| Like Tris | HB⁺ and B | 8.07 | 15 mM | 7.5 | 340 s⁻¹, assumed |
| Like acetate | HB and B⁻ | 4.76 | 10 mM | 4.0 | 7.8 × 10⁵ s⁻¹ (Jackopin and Yeager, 1972) |

We solved the two-equation model for both buffers from −150 to +150 mV. With the acetate-like
buffer we also lowered the total from 10 to 1, 0.1 and 0 mM, and let the wall respond to the pH
through Eq. (5c.9), with $\sigma_0$ = −0.05 C/m² and $\mathrm pK_s$ = 4.5, while the reservoirs
went from pH 7 to 3.5. Finally we solved the model with explicit reactions at ±100 mV with $s=0$,
$s=1$ and then $s$ raised in steps of ten to $10^6$. If the reduction is right, the two models
must agree at the end of this series. The acetate-like buffer is the one that can tell: at a
neutral pH there are so few free protons that the two forms of Tris are conserved separately,
whether they react or not.

**The cost of the consistent model.** We rebuilt the model so that each flux and each force is
assembled once (C⁺), and compared it with ePNP-NS (A) and with ePNP-NS with its own dielectric
forces switched on (B), which contains the same second derivatives. The new build returned the
results of the Spike 5a prototype to $10^{-11}$.

**Timing.** The assembly of the residual, the assembly of the matrix and the linear solve were
each repeated at least 11 and up to 61 times at a converged state, with the models taking turns
so that a change in the speed of the machine affected all of them. We compare medians. As a
control, a second copy of the reference model was timed as if it were another model. If its ratio
to the first deviated from one by more than 5%, the whole set was discarded and repeated, which
happened to three sets that count.

**The criteria** were fixed before the runs.

- *Further species* (X1 to X3): every solve converges. With the direct solver, a step takes at
  most 1.4 and 1.8 times as long with one and two tracers and at most 1.8 and 2.6 times with one
  and two further ions. The iterative solver needs at most 1.15 times its iterations for two
  ions, and agrees with the direct one to $10^{-8}$.
- *Equilibrium* (Q1): at zero bias, the pH agrees with Eq. (5c.8) to 0.002 and the total to 0.5%
  everywhere.
- *Path in bias* (Q2): the two-equation model converges up to ±150 mV within 1.5 times the
  iterations of ePNP-NS, and both conserved fluxes leave the pore as they entered it, to
  $10^{-8}$.
- *Path in concentration* (Q3): it converges at each total, zero included, within 12 iterations.
- *Regulated wall* (Q4): it converges at each pH within 12 iterations.
- *Limit of fast reactions* (Q6): at an $s$ of at least $10^5$ the model with explicit reactions
  agrees with the two-equation model to 0.2% in the conserved fluxes and 0.002 in pH along the
  axis. Without reactions at least one flux differs by more than 5%.
- *Cost of the buffer* (Q5): a step takes at most 1.3 times as long as with two tracers.
- *Cost of the consistent model* (Y1, Y2): a step takes at most 1.25 times as long as in ePNP-NS
  with its own dielectric forces and at most 3 times as long as in ePNP-NS.

If Q1, Q2, Q3 or Q6 failed, the brief called the formulation of the buffer "not sound".

### Results

**A dilute species costs a quarter of a Newton step and a further ion at least half.** One tracer
makes a step 1.24 to 1.26 times as long and two make it 1.49 to 1.56 times as long, most of which
is time in the linear solver. One further ion of the salt costs about half a step, and a cation
and an anion together make the step 2.2 to 2.3 times as long (Table 5c.2, Figure S5c-1). Here the
assembly dominates: building the matrix takes 2.7 times as long with two further ions as with
none, against 1.2 times with two tracers. All ratios are within the limits and hardly depend on
the mesh. Newton's method always took six iterations per bias, and the iterative solver needed 42
to 43 iterations for every model. In two dimensions it is slower than the direct one, by 14 to
44% per step.

**Table 5c.2.** Time of a Newton step with further species, relative to two ions, with the direct
solver.

| Further species | Working mesh | Finest mesh | Limit |
|---|---|---|---|
| One tracer | 1.24 | 1.26 | 1.4 |
| Two tracers | 1.49 | 1.56 | 1.8 |
| One ion of the salt | 1.51 | 1.55 | 1.8 |
| Two ions of the salt | 2.33 | 2.24 | 2.6 |

![Bars of step times against their limits. Tracers add about a quarter of a step each, one further ion about half and two about 1.3.](figures/S5c-1.svg)

**Figure S5c-1.** Time of one Newton step relative to its reference, with each limit that we had
set. Left, with one and two dilute tracers and with one and two further ions of a salt, relative
to two ions. Right, the consistent model with each flux assembled once, relative to ePNP-NS and
to ePNP-NS with its own dielectric forces.

**The two-equation model is correct where it can be tested.** At zero bias the pH deviates from
Eq. (5c.8) by at most $1.7\times10^{-4}$ and the total by at most 0.22%. In the lumen the pH is
0.60 (Tris-like) and 0.65 (acetate-like) below that of the reservoirs. Along the path to ±150 mV
the model needs 45 and 42 iterations, against 42 for ePNP-NS, and the conserved fluxes balance to
$7\times10^{-14}$. The regulated wall converges in six iterations at each pH (Table 5c.3). A step
takes 1.11 times as long as with two tracers.

**Table 5c.3.** The wall that responds to the pH, at +50 mV. The last column is the share of the
flux of excess protons that free H⁺ carries. The rest moves bound to the buffer.

| pH of the reservoirs | Charge of the wall, relative to $\sigma_0$ | Share of free H⁺ |
|---|---|---|
| 7 | 0.968 | 0.31 |
| 6 | 0.813 | 0.30 |
| 5 | 0.483 | 0.37 |
| 4.5 | 0.309 | 0.55 |
| 4 | 0.168 | 0.81 |
| 3.5 | 0.076 | 0.95 |

**It is the limit of fast reactions.** When the reactions are accelerated from the real rate to a
million times that rate, the largest difference between the conserved fluxes of the two models
falls from 19% to $3\times10^{-5}$. It hardly changes at first, and between $s=10^3$ and $10^5$
it falls eight- to tenfold with each tenfold increase of the rates. The difference in pH falls to
$4\times10^{-4}$.

**One step fails.** With totals of 10, 1 and 0.1 mM the two-equation model converges in six
iterations each. On the last step, from 0.1 mM to a reservoir without any buffer, the solve
stops. One of Newton's iterates contains a slightly negative total, $-2.5\times10^{-9}$ of the
salt concentration, and we had told the solver to stop if the total fell below $-10^{-12}$ of it.
By the rule of the brief this makes the formulation "not sound". When we replaced the stop by a
record, the same step converged in five iterations to the correct solution.

**In a pore of this length the buffer is not in equilibrium.** For the acetate-like buffer at the
published rate, the conserved fluxes at +100 mV differ from those of the two-equation model by
+19.0% for the total buffer and −15.9% for the excess protons (Table 5c.4). They are within 1.4%
of what they would be without any reaction. The pH along the axis differs by up to 0.152
(Figures S5c-2 and A5c-1). In the total current the buffer is a small contribution, and the
difference is only 0.23%.

**Table 5c.4.** The acetate-like buffer in the base pore at +100 mV, with 10 mM at pH 4.

| Quantity | Two equations (equilibrium) | Explicit reactions, published rate | No reaction |
|---|---|---|---|
| Flux of total buffer (mol/s) | 5.31 × 10⁻¹⁸ | 6.32 × 10⁻¹⁸ | 6.36 × 10⁻¹⁸ |
| Flux of excess protons (mol/s) | 2.20 × 10⁻¹⁷ | 1.85 × 10⁻¹⁷ | 1.83 × 10⁻¹⁷ |
| Mean pH in the lumen | 3.304 | 3.407 | 3.415 |
| Largest difference in pH on the axis | – | 0.152 | 0.165 |

![Two panels of pH along the axis. In each, the curves with reactions and without them lie close together, away from
the curve for equilibrium.](figures/S5c-2.svg)

**Figure S5c-2.** pH along the axis of the base pore at +100 and −100 mV, with 10 mM of an
acetate-like buffer at pH 4: at local equilibrium, with the reactions at their published rate,
and with no reaction.

![An animation of the three pH profiles as the bias is changed.](figures/A5c-1.svg)

**Figure A5c-1.** pH along the axis of the base pore as the bias changes, for the same three
models as in Figure S5c-2. An illustration solved for this report.

With the Tris-like buffer the conserved fluxes agree to $1.2\times10^{-4}$, with or without
reactions, as expected. The free protons do lag behind there: the pH computed from their
concentration differs from equilibrium by 0.052 on the axis, whereas the pH computed from the
ratio of base to acid agrees to $4\times10^{-4}$. Because the rate constant was assumed, this
number is only an indication.

Solving with explicit reactions is feasible. After a first solve of 18 to 20 iterations, each
step takes six, and a step takes 1.4 to 1.6 times as long as with two tracers.

**The consistent model costs about three times ePNP-NS.** Built cleanly, one of its steps takes
2.7 times as long on both meshes of the base pore and 2.24 times as long on ClyA (Table 5c.5).
This is no more than ePNP-NS itself needs once its own dielectric forces are switched on, which
is 2.67 and 2.72 times on the two meshes and 2.08 times on ClyA. Without the drift down the
dielectric cost, the assembly would fall from 1.60 s to 0.59 s, close to the 0.44 s of ePNP-NS,
so the second derivatives account for nearly all of the difference. On ClyA the ratio is smaller
because the linear solve, which costs every model the same, is a larger part of the step.

**Table 5c.5.** Time of a Newton step of the consistent model with each flux assembled once.

| Mesh | Triangles | ePNP-NS | Relative to ePNP-NS (limit 3) | Relative to ePNP-NS with its own dielectric forces (limit 1.25) |
|---|---|---|---|---|
| Base pore, working | 2,890 | 0.485 s | 2.70 | 1.01 |
| Base pore, finest | 12,145 | 3.43 s | 2.70 | 0.99 |
| ClyA | 44,316 | 21.6 s | 2.24 | 1.02 |

### Discussion

**Does the failed step condemn the two equations?** The independent check went into this in
detail and found that it does not. The total enters the equations linearly, so a small negative
value does no harm to them. The matrix is as well conditioned at a total of zero as at 10 mM, and
the solution at zero is the one that a model without a buffer gives. The overshoot is not special
to the reduction either. When an ordinary charged tracer is taken from 0.1 mM to zero, one of
Newton's iterates also becomes negative, by $1.6\times10^{-9}$, whereas a neutral tracer stays at
zero. The reason is that Newton's method linearises the product of a concentration and the
potential, and a charged species changes both. What failed is therefore the combination of a
strict stop and a path that ends at exactly zero. The checker examined this for the base pore at
+50 mV only. The program's own positivity check is stricter still, so ePNP-NS cannot at present
be given a concentration of zero for any species.

The criterion had been fixed beforehand, and we did not move it afterwards. The formal verdict on
the buffer thus remains "not sound", on this one criterion alone. The author was asked how it
should count for planning and ruled on 23 December 2026: "Sound for planning".

**Equilibrium or no reaction?** The reduction and the mixture without reactions are two limits,
and the true buffer lies between them. For the case that we ran, it lies close to the second. We
expected a longer pore to move it towards equilibrium, and at first our results seemed to confirm
this: at +100 mV the largest difference in pH falls from 0.152 to 0.085 when the membrane grows
from 6 to 30 nm (Table 5c.6). The independent check then solved the longer pores without any
reaction and found almost the same decrease, 0.066 against 0.067. What the reactions contribute
stays at about 0.014 pH units for all three lengths. The profiles probably come closer in a
longer pore because the field in it is weaker, and not because the reactions have more time. We
did not test this explanation.

**Table 5c.6.** Largest difference in pH on the axis from the two-equation model at +100 mV, and
difference of the conserved fluxes at the published rate, for the acetate-like buffer.

| Membrane | pH, no reaction | pH, published rate | Flux of total buffer | Flux of excess protons |
|---|---|---|---|---|
| 6 nm | 0.165 | 0.152 | +19.0% | −15.9% |
| 13 nm | 0.145 | 0.131 | +9.6% | −14.2% |
| 30 nm | 0.099 | 0.085 | +3.9% | −9.6% |

This finding concerns one buffer, one pH and one pore. Equation (5c.7) shows how strongly it
depends on them: at a higher concentration of base or a higher rate the reaction length shrinks,
and each case needs its own estimate or solve. How much does an error of 0.15 in pH matter? From
the titration curve of a single group, whose charge changes by at most 0.58 per pH unit, we
estimate up to 0.09 of an elementary charge per group.

**An open detail.** The difference in pH between the two models stops falling at $4\times10^{-4}$
when the reactions are made very fast. This is below our limit of 0.002. The cause is unknown. It
may be the spacing of the mesh along the axis, 0.5 to 0.7 nm, which our refined meshes left
almost unchanged inside the membrane.

**How firm are the costs?** The consistent model stays below three times ePNP-NS by a small
margin. The independent check measured a median of 2.83 and a ratio of the fastest times of 3.04,
and by our own estimate of the scatter the ratio on the finest mesh lies between 2.27 and 2.99
with 95% probability. A plan should therefore count with three times. These numbers cover the
assembly and the linear solve. They do not include the calculation of the cell Péclet number
after each solve, which the program did in an inefficient way that lengthened a whole run by a
third to two thirds. This has since been corrected in the program.

**What was not tested.** All solves used one radius, one wall charge and one salt, at up to
150 mV and between equal reservoirs. A buffer with several protons, such as phosphate, was not
included, and no pH series was compared with a measurement. The longer pores were solved on the
working mesh, at positive bias and with the acetate-like buffer only. The independent check did
not repeat the regulated wall, the iterative solver, the timings on ClyA or the acetate-like
buffer at positive bias along the path of Q2, and it did not trace the constants to their primary
sources. Before our measurements we had not tested the reaction terms separately. The checker did
so afterwards and confirmed them to $3\times10^{-6}$.

### Consequences for the replan

The verdicts are that further species scale, that the consistent model's cost is bounded, and
that the buffer's two equations count as sound for planning by the author's ruling, although they
failed one criterion (Appendix A).

- **Several salts.** A plan can count a quarter of a step for each dilute species, half a step
  for one further ion and 1.2 to 1.3 steps for two, which is what a second salt brings if it
  shares no ion with the first. Which concentration the fits should read in a mixture has to be
  decided for physical reasons (open decision 4), since every sensible choice couples all ions
  and costs the same. A dilute species has to be scaled by its own reservoir concentration,
  because the solver's tests do not notice it otherwise. Most of the work lies in the input
  files, which can state none of this yet.
- **The buffer.** The plan may take up the two equations. It has to include a rule for species
  whose concentration is at or near zero (open decision 1), for instance by testing the converged
  solution only, or by allowing an iterate a small negative value in proportion to the last
  concentration.
- **Equilibrium or explicit reactions** has to be chosen by buffer and pore (open decision 3).
  Explicit reactions contain the reduction as a limit and converge equally well. They cost two
  more fields, need a rate constant for every buffer, and in our form cannot describe a reservoir
  without buffer.
- **The cost of the consistent model** should be planned at about three times ePNP-NS. As an
  acceptance test for the later implementation we suggest at most 1.25 times ePNP-NS with its own
  dielectric forces, a ratio that noise is unlikely to exceed (open decision 8). If the cost has
  to come down, the second derivatives are the place to start, for example by recovering them
  from a smoothed field.
- **Three dimensions.** Further species do not make the iterative solver less effective. No
  three-dimensional mesh was solved.

## What we learned beside the questions

Solving hundreds of pores in unusual ways also tested the program. Three faults came to light.
They have since been corrected in nanopnp.

**A mouth of the pore was taken for an electrode.** To apply a bias the program has to know which
edges of the domain are electrodes. For some combinations of the pore's radius and the membrane's
thickness it gave the label of an electrode to a short edge at the mouth, due to a rounding
error. The solve then converged without a message, to a wrong current. At a radius of 1.95 nm it
gave 90.7 pA, and at 1.96 nm, where the labels were right, 76.6 pA. In Spike 1 this affected 7 of
17 pores: the radii of 1.95, 2.02 and 2.1 nm and the thicknesses of 5.8, 5.96, 6.04 and 6.2 nm.
We solved them with a repair of four lines of our own, which stayed with the spike. None of the
geometries of Spikes 2 and 2b was affected. The brief of Spike 2 had assumed that such a solve
always stops with an error, which is wrong. The program itself was corrected separately (pull
request 1033).

**A diagnostic took more time than it should.** After each solve the program computes the cell
Péclet number. The expression was evaluated in an inefficient form, which with the consistent
model lengthened a run by a third to two thirds (pull request 1031).

**A missing species led to an obscure error.** If a case named an ion that the file of the
corrections does not contain, the program stopped with an internal error. It now says what is
missing (pull request 1032).

Other limitations of version 1 remain. Some are choices that protect the user, and a plan that
needs the opposite has to change them.

- The wall corrections cannot be used on a mesh that is coarse compared with the double layer,
  because the test of the wall distance refuses it (open decision 9).
- No species can have a concentration of zero (open decision 1).
- The convergence test and the damping of Newton's method measure the change of a concentration
  relative to that of the salt. They do not notice a species that is far more dilute, unless it
  is scaled by its own concentration.
- The safety checks of the mesh read the original coordinates and do not see a deformation.

The spikes also corrected three statements in the planning notes. The two equations for the
buffer were described as generally valid; they are the limit of a reaction that is fast compared
with the passage through the pore, which our 6 nm pore does not reach. The guess that the force
on an analyte can be taken from the empty pore up to a ratio of 0.3 became 0.2. And bulk
simulations need 270 to 610 ns for each composition, not 20 to 200 ns.

## What remains untested

Each chapter ends with the limits of its own study. Some gaps concern the spikes together.

**Parts of the original questions were not run.** The plan for Spike 4 had included KCl, a
concentration of 2 M, the force field Madrid-2019, the viscosity of a salt solution and a wall
made of protein. The pilot left them out. The coupled-flux model was not run with the smoothed
permittivity of Spike 5a, nor for the logarithms of the concentrations. Nobody solved a mesh in
three dimensions.

**The new parts were never run together.** The further species, the buffer and the adjoint were
built on ePNP-NS, without stabilisation. The reference solutions of Spikes 2, 2b and 3 come from
ePNP-NS too. How well the fast filter ranks pores when the reference is the consistent or the
coupled-flux model is therefore unknown, and so is the accuracy of the estimated force. The cost
of the coupled-flux model was not judged with the streamline term alone, which is the form of the
stabilisation that we recommend.

**The spikes build on each other.** Spikes 5b and 5c use the consistent model of Spike 5a,
Spike 2b uses the one-dimensional model of Spike 2, and Spike 4 examined the friction between the
ions that Spike 5b had assumed. A change in one of the first would have to be carried through to
the others.

**No spike was compared with an experiment on a pore.** Every conclusion about accuracy compares
one calculation with another, except in Spike 4, where bulk properties were compared with fits to
measured data. The validation of the models remains the task of the planned phases.

## Appendix A: verdicts, rulings and codes

### Spike 1

**Verdict, as registered:** "feasible. Level 2 may be planned". By the brief this is the outcome
when "A1, C1, S1, G1, N1 and M1 hold. Wave 2b may be planned."

**Rulings:**

- 22 December 2026, the brief: approved by the session that led the spikes, under the author's
  delegation of that evening.
- 23 December 2026, the diagnostic D2: read as holding by the same session, under the same
  delegation.
- 23 December 2026, the author, on both decisions: "Confirm both".

**Table A.1.** The names of the chapter and the codes of the spike's files. Other spikes use the
codes C1, S1, M1, N1 and K1 for other criteria.

| Name in the text | Code |
|---|---|
| The base pore with the ring as a formula, on a grid, as a deposited charge | T, T-grid, T-dep |
| Radius, cone, constriction, bump at the mouth, displacement of the faces | s1 to s5 |
| Wall charge, its slope, the ring's charge, height, radius, width | q1 to q6 |
| The transposition | A1 |
| The charge; the shape | C1; S1 |
| The validity of the deformed meshes | G1 |
| The visibility of the distance | N1 |
| The carried charge | E1, E2 |
| The fresh mesh | M1 |
| The cost | K1 |
| The chain of the distance by itself; the chain with a smoothed distance | D1; D2 |
| First and second level of the design tool; the part of the replan that builds the second | Level 1, Level 2; Wave 2b |
| The sensitivity to the charges of single atoms | `FR-47` |

The criteria A1, C1, S1, G1, N1, M1, E1, E2 and K1 all held, and so did D1 and, as read above,
D2.

### Spikes 2 and 2b

**Verdict of Spike 2, as registered:** "fail" on both ranges, "the whole set and the radii of
1 nm and above".

**Verdicts of Spike 2b, as registered:**

- W1: "pass", "and outside the ranges", on both ranges.
- W2: "pass", "and outside the ranges", on the whole set, and "fail", "on M4's fourth objective",
  on radii of 1 nm and above.
- V3, the control: "fail" on both ranges.
- After the independent check: "The passes hold at the registered nominal reference error; at the
  measured error W1 misses M1's floor and W2 misses M4."

**Rulings:**

- 23 December 2026, the author, when approving the brief of Spike 2b, on the conditional
  objective: "Keep Spike 2's mark". The objective with a margin is therefore an additional
  result.
- 23 December 2026, the author, asked which one-dimensional model the filter should be planned
  with: "W2, tolerant threshold". It is the second answer of that day. The first, with the same
  words, had been given to a question that contained an error, and when told of it the author
  asked to "Reconsider the term". The terms are these: the registered classes do not change; the
  filter is planned with W2, for ranking and for values with a stated tolerance, and without a
  hard threshold on a conductance; admission at 0.8 of the median counts as tested once on
  cylinders not seen before; and the plan records the limits and a new check for shaped pores.

**Table A.2.** The names of the chapter and the codes of the spikes' files. Other spikes use the
codes M1 to M6 for other criteria.

| Name in the text | Code |
|---|---|
| The bulk formula, Eq. (2.4) | V0 |
| The two simpler versions: properties at infinite dilution, properties at the concentration of the reservoir | V1; V2 |
| The original mouth term with local properties | V3 |
| The single series; the corrected ion-specific mouth term | W1; W2 |
| All pores; radii of 1 nm and above | The whole set; the second range |
| A group of 15 pores; a group that counts | A cell; a scored cell |
| The criterion on the conductance; its lower limit for a single group | M1; M1's floor |
| The criteria on the transport number and on the flow | M2; M3 |
| The criterion on filtering; the conditional objective | M4; its fourth objective |
| The advantage over the index; the cost | M5; M6 |
| The share of the best kept; the shortfall of the best pore kept | Recall; regret |
| The additional block | The block outside |

### Spike 3

**Verdict, in the words of the overview:** "Force: up to a ratio of 0.2, undecided at 0.3.
Current: at no ratio". The spike's brief defines no class in words. It gives each estimate a
*crossover*: 0.2 to 0.3 for both estimates of the force, of which the plan takes 0.2, and "none"
to 0.1 for both estimates of the current, of which the plan takes none.

**Rulings:** the author approved the brief on 22 December 2026. The result needed no ruling. How
the plan bounds the method is open decision 5.

**Table A.3.** The names of the chapter and the codes of the spike's files. In Spike 1 the code
C1 stands for a criterion.

| Name in the text | Code |
|---|---|
| The drift estimate; the reciprocal estimate | O1; O2 |
| The excluded-volume estimate; the slice estimate | C1; C2 |
| The second calculation of the charge's effect | The diagnostic route |
| The criteria on the landscape, the trends and the current | L1; L2; L3 |
| An explicit solve; the reference | A blocked-pore solve |
| The friction coefficient; the additional Stokes solve | $\gamma(z)$; the unit solve |
| The range of validity | The crossover |
| The simulation of the analyte's motion | BD-1 |
| The planned series over positions | `FR-22` |

### Spike 4

**Verdict, as registered,** in four statements. Each after the first holds under the condition
*held by a kernel call at each poll*:

- "Colab is usable unattended (G0 passes), held by a kernel call at each poll";
- "A state point: *cheap* at 1 mol/kg, *rentable* at 0.1 mol/kg. The friction share: *cheap* at 1
  mol/kg, *rentable* at 0.1 mol/kg. The viscosity: no class, because its set-up mark failed";
- "Model M, TIP4P/2005 with Madrid-Transport: *not calibrated*. Model O, OPC with unscaled ions:
  *not calibrated*";
- "*distorts*".

**Rulings:**

- 22 December 2026, the author, at the approval of the brief: the scaled model is
  Madrid-Transport, and the budget is 110 hours of a T4.
- Rulings 1 to 3 of 23 December 2026 were taken on the author's behalf while the author was away.
  The first allows a third test run, held by a kernel call at each visit. The second lets
  production run on one GPU at a time, of the faster type L4 if it is at least 1.5 times as fast
  as the T4, and gives the calls to a separate small session. The third allows production to
  start and requires the price of the L4 to be measured.
- Ruling 4 of 23 December 2026, the author: "Confirm all" for rulings 1 to 3, "Raise to 240
  units" for the budget, and "No, I touched neither" about the two lost runtimes.

**Table A.4a.** The names of the chapter and the codes of the spike's files.

| Name in the text | Code |
|---|---|
| The scaled model; the unscaled model | M; O |
| The wall of whole charges; the wall of the same charge in scaled sites; the wall scaled throughout | W1; W2′; W2. In Spike 2b W1 and W2 are models of the pore |
| The boxes at 1 mol/kg, at 0.1 mol/kg and of 7.9 nm | `b1`; `b01`; `large` |
| The criterion on unattended use; the set-up on pure water; the set-up on the solution | G0; G1; G2 |
| Executing a line of code at each visit | A kernel call at each poll |
| Simulations of bulk solutions; of pores and slits | MD-2's Mode A; Mode B |

**Table A.4b.** What the brief expected, outside the criteria, and what we found.

| Expectation | Outcome |
|---|---|
| The scaled model misses the permittivity | As expected |
| The unscaled model misses the conductivity at 1 mol/kg because its ions pair too strongly | It misses it, by 32%. The correlations explain only about a third of this |
| The diffusivity of Cl⁻ in the scaled model is undecided | As expected, at both concentrations |
| The transport number of the scaled model, near 0.43, fails | As expected at 1 mol/kg, with 0.432. Undecided at 0.1 mol/kg |
| The friction share at 1 mol/kg lies between 0.15 and 0.40 in both models | So in the unscaled model, with 0.251 ± 0.036. Not so in the scaled one, with 0.097 ± 0.047, where 0.15 is within two standard errors |
| A state point is cheap | At 1 mol/kg only |
| The friction share at 0.1 mol/kg is rentable | As expected, with 192 hours |
| Whole charges on the wall compensate more at contact than scaled ones | As expected, 0.846 against 0.638 |

### Spike 5a

**Verdict, as registered:** "sound". By the brief this is the outcome when "S1, S2, S3, G2, G3
and N1 hold. Wave 1 plans Phase A's free-energy model on the kernel's present formulation, and
Spikes 5b and 5c build on C."

**Rulings:** none.

**Table A.5a.** The names of the chapter and the codes of the spike's files.

| Name in the text | Code |
|---|---|
| ePNP-NS; the same with its own dielectric forces switched on; with the Einstein relation restored | A, or v1; B; E |
| The consistent model; with the force on the wall left in; with the mobility taken from the diffusivity | C; C_S; C_D |
| The consistent model solved for the logarithm of the concentrations | C_L |
| The base pore; with a smoothed wall; the uncharged pore between unequal reservoirs; ClyA | K1; K2; K3; K4 |
| Variation of the electrochemical potential | The spread |
| Residual flow at zero bias | The rest norm |
| Uniform electrochemical potentials, on the base pore and on the smoothed wall | S1; S2 |
| The residual flow as a discretisation error | S3 |
| The residual flow against the flow at +50 mV; no osmotic pressure in the force | G2; G3 |
| Newton's method; the logarithmic variables | N1; L1 |

### Spike 5b

**Verdict, as registered:** "stabilised per species". By the brief this is the outcome when R1,
R2, R3 and N1 hold and "P passes T1 and T2. v1's per-species operators serve, fed the model's own
diffusivity and wind." T4 held as well.

**Rulings:**

- 22 December 2026, on the wall distance of the long pore: "Exact wall distance (Recommended)".
- 23 December 2026, on the cost of a Newton step: "Acceptable, plan a cost item".

**Table A.5b.** The names of the chapter and the codes of the spike's files.

| Name in the text | Code |
|---|---|
| ePNP-NS; the consistent model with each flux assembled once; the coupled-flux model | A, or v1; C⁺; S |
| The coupled-flux model with its friction switched off | S₀ |
| No stabilisation; the streamline term alone; both terms | `none`; `sl`; `slcw` |
| The base pore; the same pore without a wall charge; the uncharged pore between unequal reservoirs; the long pore | K1; U; K3; P |
| The case solved only with stabilisation | The pinned configuration |
| Equilibrium; bulk current and transport number; bulk salt flux; Newton's method | R1; R2; R3; N1 |
| The error of the stabilisation vanishes; the stabilisation rescues a solve; cost | T1; T2; T4 |
| Stabilising each ion separately; a composite form, which was not built | Candidate P; candidate M |

### Spike 5c

**Verdicts, as registered:**

- Part I, further species: "Scales". By the brief, "X1, X2 and X3 hold."
- Part II, the buffer's two equations: "Not sound, by the brief's rule". After the independent
  check: "not sound, as registered, on Q3 alone". By the brief, "Q1, Q2, Q3 or Q6 fails". Q1, Q2,
  Q4, Q5 and Q6 hold.
- Part III, the cost of the consistent model: "Bounded". By the brief, "Y2 holds". Y1 holds as
  well.

**Ruling,** 23 December 2026, on how Part II counts for the planning of the first wave: "Sound
for planning". The registered verdict is unchanged.

**Table A.5c.** The names of the chapter and the codes of the spike's files.

| Name in the text | Code |
|---|---|
| ePNP-NS with two ions; with one and two tracers; with one and two further ions of the salt | A₂; A₃, A₄; A₃ᵐ, A₄ᵐ |
| The two-equation buffer model; the same with a wall that responds to the pH; the model with explicit buffer reactions | Bf; Bf-R; F4 |
| ePNP-NS; the same with its own dielectric forces; the prototype of Spike 5a; the consistent model with each flux assembled once | A; B; C; C⁺ |
| Direct solver; iterative solver | `umfpack`; `SplitGmres` |
| Time of a step, iterations and fields with further species | X1; X2; X3 |
| Equilibrium; path in bias; path in concentration; regulated wall; cost of the buffer; limit of fast reactions | Q1; Q2; Q3; Q4; Q5; Q6 |
| Cost relative to ePNP-NS with its own dielectric forces; relative to ePNP-NS | Y1; Y2 |

## Appendix B: algebra that the derivations leave out

### B.1 Derivatives with respect to the shape

**Adjoint and tangent.** Solving the first of Eqs. (1.2) for $\mathrm d\mathbf u/\mathrm dp$ and
inserting it into the second gives

$$\frac{\mathrm dJ}{\mathrm dp} = \frac{\partial J}{\partial p}
-\frac{\partial J}{\partial\mathbf u}\left(\frac{\partial\mathbf R}{\partial\mathbf u}\right)^{-1}\frac{\partial\mathbf R}{\partial p}.$$

The tangent route evaluates the product from the right and the adjoint route from the left. The
first of Eqs. (1.3) defines
$\boldsymbol\lambda^\top = -\frac{\partial J}{\partial\mathbf u}\big(\frac{\partial\mathbf R}{\partial\mathbf u}\big)^{-1}$,
and with it the second follows.

**An integral on a moving mesh.** Let $\mathbf x=\mathbf X+s\boldsymbol\chi(\mathbf X)$ and
$\mathbf F=\partial\mathbf x/\partial\mathbf X=\mathbf I+s\nabla\boldsymbol\chi$, with
$(\nabla\boldsymbol\chi)_{ij}=\partial\chi_i/\partial X_j$. Written over the undeformed domain,
the integral of Eq. (1.5) is

$$\int\kappa\,\big(\mathbf F^{-\top}\nabla\phi\big)\cdot\big(\mathbf F^{-\top}\nabla v\big)\,(r+s\chi_r)\,\det\mathbf F\;\mathrm dr\,\mathrm dz.$$

The nodal values, and with them $\phi$ and $v$ as functions of $\mathbf X$, do not change. To
first order in $s$, $\det\mathbf F = 1+s\nabla\cdot\boldsymbol\chi$ and
$\mathbf F^{-1}\mathbf F^{-\top} = \mathbf I - s(\nabla\boldsymbol\chi+\nabla\boldsymbol\chi^\top)$.
Collecting the terms in $s$ gives Eq. (1.5).

**The chain of the distance.** A small change of shape changes $w$ by $\delta\mathbf w$ with
$\mathbf A\,\delta\mathbf w = -\delta s\,\partial(\mathbf A\mathbf w-\mathbf b)/\partial s$,
where $\mathbf w$ is held in the derivative. The nodal distances change by
$\delta\mathbf d=\mathbf P\,\delta\mathbf w$. The matrix $\mathbf P$ multiplies by $-\ell/w$
where $w$ is within its limits and by zero elsewhere, projects each element's values onto its
polynomials, averages over the elements that share a node, and drops the nodes on the wall. The
change of $J$ through the distance is
$\mathbf g_d^\top\mathbf P\,\delta\mathbf w = -\delta s\,\mathbf g_d^\top\mathbf P\mathbf A^{-1}\,\partial(\mathbf A\mathbf w-\mathbf b)/\partial s$.
With $\boldsymbol\eta=\mathbf A^{-\top}\mathbf P^\top\mathbf g_d$ this is Eq. (1.6).

**A carried charge.** Its amount in a piece of material is
$\rho_\mathrm{fix}\,r\,\det\mathbf F\,\mathrm dR\,\mathrm dZ$ up to $2\pi$. Setting this equal to
$\rho^0_\mathrm{fix}\,r_0\,\mathrm dR\,\mathrm dZ$ gives Eq. (1.7). In the weak form of
Eq. (G.11) the term $\int\rho_\mathrm{fix}\,v\,r\,\mathrm dr\,\mathrm dz$ becomes
$\int\rho^0_\mathrm{fix}\,v\,r_0\,\mathrm dR\,\mathrm dZ$, which does not contain the
deformation. On the deformed mesh the package returns the gradient of the displacement with
respect to $\mathbf x$, and there $1/\det\mathbf F=\det(\mathbf I-\nabla_{\!x}\mathbf u)$, with
$\mathbf u=\mathbf x-\mathbf X$.

### B.2 The one-dimensional model

**The flow in the lumen.** The axial balance of forces on the water is
$\frac1r\frac{\mathrm d}{\mathrm dr}\big(r\eta\frac{\mathrm du}{\mathrm dr}\big) = -F(c_+-c_-)E$.
By Eq. (2.1) the right-hand side equals
$\frac{\varepsilon E}{r}\frac{\mathrm d}{\mathrm dr}\big(r\frac{\mathrm d\varphi}{\mathrm dr}\big)$.
Both sides can be integrated once from the axis, where the derivatives vanish, which gives
$\eta u'=\varepsilon E\varphi'$. A second integration from the wall, where $u=0$, gives Eq. (2.2)
for $E=1$.

**The hindrance of the mouths.** A pressure difference $\Delta p$ drives a flow
$\pi R^4\Delta p/(8\eta L)$ through a long cylinder and $R^3\Delta p/(3\eta)$ through a circular
hole in a thin wall (Weissberg, 1962). In series the resistances add up to
$8\eta L/(\pi R^4)+3\eta/R^3$. The share of the lumen is $h=[1+3\pi R/(8L)]^{-1}$. The
electro-osmotic force acts in the lumen only, so the flow is reduced by this factor.

**The mouths filled with an enriched electrolyte.** For shells with a conductivity
$\kappa_i\mathrm e^{\psi_i(\rho)}$ the resistance is
$\int_R^\infty\mathrm e^{-\psi_i}\mathrm d\rho/(2\pi\rho^2\kappa_i)$. Relative to its value for
$\psi_i=0$, which is $1/(2\pi R\kappa_i)$, it equals $f_i$ of Eq. (2.7). We applied this ratio to
the exact result for a flat opening. With the enrichment $\bar c_i/c_0$ of 100, a radius of 1 nm
and $\lambda=3$ nm it is 0.506, and for the inverse enrichment 3.27.

**The currents with the flow taken apart.** For Na⁺, per volt applied, the drops over the lumen
and over the mouths are $(I_+-a_+e)L/m_+$ and $(I_+-Fc_0q_1e)\varrho_+$. Setting their sum to one
volt and solving for $I_+$ gives Eq. (2.8), and for Cl⁻ the flow enters with the opposite sign.
If the pore is uncharged except for an imposed flow, $a_+=a_-=Fc_0q_1$, and Eq. (2.8) becomes
$I_\pm=1/(L/m_\pm+\varrho_\pm)\pm Fc_0q_1e$. The flow then changes the currents of the two ions
by opposite amounts and leaves their sum alone, as it should.

**The unbounded reservoir.** The hemispherical shells beyond $R_\mathrm{res}$ on both sides have
the resistance
$2\int_{R_\mathrm{res}}^\infty\mathrm d\rho/(2\pi\rho^2\kappa_i)=1/(\pi\kappa_iR_\mathrm{res})$,
which is the term added in Eq. (2.10).

### B.3 Forces and currents of a sphere in a pore

**The reciprocal theorem.** Let $\mathbf u$ and $\boldsymbol\tau$ be the velocity and the stress
of the water that a body force $\mathbf f$ drives past the sphere at rest, and $\hat{\mathbf u}$
and $\hat{\boldsymbol\tau}$ those of the flow around the sphere moving with unit velocity
$\mathbf e_z$ without a body force. For slow flow $\nabla\cdot\boldsymbol\tau=-\mathbf f$ and
$\nabla\cdot\hat{\boldsymbol\tau}=0$. Both fluids are incompressible and have the same viscosity,
so $\boldsymbol\tau:\nabla\hat{\mathbf u}=\hat{\boldsymbol\tau}:\nabla\mathbf u$, and therefore

$$-\int\mathbf f\cdot\hat{\mathbf u}\,\mathrm dV
= \int\big[(\nabla\cdot\boldsymbol\tau)\cdot\hat{\mathbf u}-(\nabla\cdot\hat{\boldsymbol\tau})\cdot\mathbf u\big]\mathrm dV
= \oint\big[(\boldsymbol\tau\cdot\mathbf n)\cdot\hat{\mathbf u}-(\hat{\boldsymbol\tau}\cdot\mathbf n)\cdot\mathbf u\big]\mathrm dS,$$

with $\mathbf n$ pointing out of the water. On the wall both velocities vanish, and on the outer
boundaries both stresses do. On the sphere $\mathbf u=0$ and $\hat{\mathbf u}=\mathbf e_z$, and
$\mathbf n$ points into the sphere. What remains is minus the force of the water on the sphere,
and Eq. (3.4) follows.

**The factor 3/2.** Outside an insulating sphere of radius $a$ in a uniform field $E_0$ the
potential is $-E_0\cos\theta\,(\rho+a^3/2\rho^2)$, because the radial field must vanish on the
surface. The second term is the field of a dipole. In a tube of cross-section $A$, which is much
wider than the sphere, a dipole changes the potential difference between the two ends by the
amount that corresponds to its strength divided by $A$: here $2\pi a^3E_0/A$. With the current
$I=\kappa AE_0$ the additional resistance is $2\pi a^3/(\kappa A^2)=\frac32\,v/(\kappa A^2)$,
where $v=\frac43\pi a^3$. For a small sphere $\Delta R$ of Eq. (3.6) is
$\int\pi a(z')^2\,\mathrm dz'/(\kappa A^2)=v/(\kappa A^2)$. The ratio is 3/2.

### B.4 Transport coefficients from fluctuations

**The Onsager coefficients.** Let a weak force $\mathbf X_j = -\nabla\tilde\mu_j$ per mole act on
every ion of species $j$. The theory of linear response (Kubo, 1957) gives the mean of the summed
velocity $\mathbf V_i = \mathrm d\mathbf R_i/\mathrm dt$ of species $i$ from the fluctuations of
the undisturbed system,

$$\langle\mathbf V_i\rangle = \sum_j\frac{\mathbf X_j}{3N_Ak_BT}\int_0^\infty\langle\mathbf V_i(0)\cdot\mathbf V_j(t)\rangle\,\mathrm dt.$$

The flux is $\mathbf N_i = \langle\mathbf V_i\rangle/(N_AV)$, so the integral divided by
$3N_A^2k_BTV$ is $L_{ij}$. For lag times much longer than the memory of the velocities,
$\langle\Delta\mathbf R_i(t)\cdot\Delta\mathbf R_j(t)\rangle$ grows as $2t$ times the same
integral, which gives Eq. (4.2). The velocities have to be measured relative to the water, since
$\mathbf N_i$ is. The conductivity does not depend on this choice, whereas the friction share
does. Relative to the centre of mass of the whole solution, the fits of ePNP-NS at 1 M would give
0.153 instead of 0.256.

**Conductivity and transport number.** In a uniform solution in a field $\mathbf E$ the forces
are $\mathbf X_\pm = \pm F\mathbf E$. The fluxes are $\mathbf N_+ = (L_{++}-L_{+-})F\mathbf E$
and $\mathbf N_- = -(L_{--}-L_{+-})F\mathbf E$. The current density $F(\mathbf N_+-\mathbf N_-)$
and the share of the cation in it are the first two of Eqs. (4.3).

**Salt diffusion.** Without a current $\mathbf N_+ = \mathbf N_- = \mathbf N$, which requires
$(L_{++}-L_{+-})\mathbf X_+ = (L_{--}-L_{+-})\mathbf X_-$. Let $S = L_{++}+L_{--}-2L_{+-}$ and
$\mathbf X = \mathbf X_++\mathbf X_-$. Then $\mathbf X_+ = (L_{--}-L_{+-})\mathbf X/S$, and

$$\mathbf N = \frac{L_{++}L_{--}-L_{+-}^2}{S}\,\mathbf X.$$

For an ideal solution $\mathbf X = -2RT\nabla c/c$, and the coefficient of $-\nabla c$ is the
$D_s$ of Eqs. (4.3).

**The friction share.** With these expressions

$$1-\frac{2t_+t_-\kappa RT}{F^2cD_s} = 1-\frac{(L_{++}-L_{+-})(L_{--}-L_{+-})}{L_{++}L_{--}-L_{+-}^2},$$

and expanding the product gives the right-hand side of Eq. (4.4). It has the sign of $L_{+-}$.
For the scaled model at 1 mol/kg the coefficients of Table C.4e, before rounding, give 0.097, as
in Table 4.3. To see that it is the quantity of Spike 5b, note that in its notation
$\kappa = F^2c\,(m_++m_-)/RT$. Equation (5b.4) then gives
$\xi(m_++m_-) = 1-2t_+t_-(m_++m_-)/D_s$, which is the left-hand side of Eq. (4.4).

**How well a length is known.** If $n = 100$ independent blocks scatter normally, $(n-1)$ times
the estimated variance over the true one follows a $\chi^2$ distribution with 99 degrees of
freedom. It lies between 73.4 and 128.4 with a probability of 95%. The true variance, and with it
$t^*$ in Eq. (4.6), is therefore between 99/128.4 = 0.77 and 99/73.4 = 1.35 times the estimate.

### B.5a The consistent model

**The steric potential.** The free energy of Eq. (5a.1) depends on the concentrations through
$\Phi = N_A\sum_ja_j^3c_j$, and

$$\frac{\partial f_\mathrm{st}}{\partial\Phi}
= \frac{RT}{N_Aa_0^3}\big[-\ln(1-\Phi)-1+1\big],\qquad
\frac{\partial f_\mathrm{st}}{\partial c_i}
= N_Aa_i^3\,\frac{\partial f_\mathrm{st}}{\partial\Phi}
= -RT\,\frac{a_i^3}{a_0^3}\ln(1-\Phi).$$

Its gradient, divided by $RT$, is

$$\frac{a_i^3}{a_0^3}\,\frac{\nabla\Phi}{1-\Phi}
= \frac{a_i^3}{a_0^3}\,\frac{\sum_jN_Aa_j^3\nabla c_j}{1-\Phi} = \boldsymbol\beta_i,$$

which is Eq. (G.3).

**The body force.** We multiply the gradient of Eq. (5a.2) by $c_i$ and sum over the ions. The
ideal part gives $RT\,\nabla\sum_ic_i$. For the steric part,

$$\sum_ic_i\nabla\frac{\partial f_\mathrm{st}}{\partial c_i}
= \nabla\Big(\sum_ic_i\frac{\partial f_\mathrm{st}}{\partial c_i}\Big)
- \sum_i\frac{\partial f_\mathrm{st}}{\partial c_i}\nabla c_i
= \nabla\Big(\sum_ic_i\frac{\partial f_\mathrm{st}}{\partial c_i} - f_\mathrm{st}\Big),$$

and with $\sum_ic_iN_Aa_i^3 = \Phi$ the bracket is
$-\frac{RT}{N_Aa_0^3}\left[\ln(1-\Phi)+\Phi\right]$. For the dielectric part,
$\sum_ic_i\nabla\tilde\mu_i^\mathrm{diel} = \nabla\sum_ic_i\tilde\mu_i^\mathrm{diel} -\sum_i\tilde\mu_i^\mathrm{diel}\nabla c_i$.
Together,

$$\sum_ic_i\nabla\tilde\mu_i = \nabla\Pi + \Big(F\sum_iz_ic_i\Big)\nabla\phi
- \sum_i\tilde\mu_i^\mathrm{diel}\nabla c_i = \nabla\Pi - \mathbf f,$$

which is Eq. (5a.5) with the force of Eq. (5a.4). The derivation nowhere assumes that the
permittivity depends on the concentrations alone. It therefore also holds on the smoothed wall,
provided that the flux and the force contain the same $\tilde\mu_i^\mathrm{diel}$.

**The dissipation.** At steady state $\nabla\cdot\mathbf J_i=0$, and no ion crosses a wall.
Between identical reservoirs without a bias, $\tilde\mu_i$ has the same value on both electrodes,
so that

$$\int\mathbf J_i\cdot\nabla\tilde\mu_i\,\mathrm dV
= \tilde\mu_i^\mathrm{res}\oint\mathbf J_i\cdot\mathbf n\,\mathrm dA = 0.$$

With $\mathbf J_i = -\mu_ic_i\nabla\tilde\mu_i + c_i\mathbf u$ this reads
$\int\mu_ic_i\lvert\nabla\tilde\mu_i\rvert^2\mathrm dV = \int c_i\mathbf u\cdot\nabla\tilde\mu_i\,\mathrm dV$.
We next multiply Eq. (G.4), without its inertia and with the force of Eq. (5a.5), by $\mathbf u$
and integrate. The pressure and $\nabla\Pi$ do no work, because the velocity has no divergence
and vanishes on the walls, and because $\Pi$ is the same in both reservoirs, which are free of
stress. What is left is

$$\int\tfrac\eta2\left\lvert\nabla\mathbf u+(\nabla\mathbf u)^{\mathsf T}\right\rvert^2\mathrm dV
= -\int\sum_ic_i\mathbf u\cdot\nabla\tilde\mu_i\,\mathrm dV.$$

Adding the two results for all ions gives Eq. (5a.6).

### B.5b The coefficients of the coupled law

We consider a neutral bulk, where $c_+=c_-=\langle c\rangle=c$, and write
$\mathbf X_i = -\nabla\tilde\mu_i/RT$ for the force on ion $i$ in units of $RT$. Equation (5b.1)
then becomes

$$c\,\mathbf X_+ = \frac{\mathbf N_+}{\mathcal D_+} + \xi(\mathbf N_+-\mathbf N_-),\qquad
c\,\mathbf X_- = \frac{\mathbf N_-}{\mathcal D_-} - \xi(\mathbf N_+-\mathbf N_-).$$

**Salt transport.** Without a current $\mathbf N_+=\mathbf N_-=\mathbf N$. The friction between
the ions drops out, and the sum of the two equations gives
$\mathbf N = -D\,\frac{c}{2RT}\nabla(\tilde\mu_++\tilde\mu_-)$ with
$2/D = 1/\mathcal D_++1/\mathcal D_-$. In ePNP-NS the condition of zero current fixes the
electric field from $-D_+\nabla c + m_+c\,\mathbf E^* = -D_-\nabla c - m_-c\,\mathbf E^*$, with
$\mathbf E^* = -F\nabla\phi/RT$. Inserting it leaves the flux
$-\frac{D_+m_-+D_-m_+}{m_++m_-}\nabla c$, whose coefficient is $D_s$ of Eq. (5b.3). The steric
term multiplies $\nabla c$ by the same factor in both models.

**Conduction.** With uniform concentrations and a field, $\mathbf X_+=-\mathbf X_-=\mathbf E^*$.
Adding the two equations gives $\mathbf N_+/\mathcal D_+ = -\mathbf N_-/\mathcal D_-$, so that
the cation carries the share $\mathcal D_+/(\mathcal D_++\mathcal D_-)$ of the current. This
share equals $t_+ = m_+/(m_++m_-)$ if $\mathcal D_+/\mathcal D_- = t_+/t_-$. Together with
$1/\mathcal D_++1/\mathcal D_- = 2/D_s$ this gives the first two of Eqs. (5b.4). The first
equation, with $\mathbf N_+ = t_+(\mathbf N_+-\mathbf N_-)$, then reads

$$c\,\mathbf E^* = \Big(\frac{2t_+t_-}{D_s}+\xi\Big)(\mathbf N_+-\mathbf N_-),$$

and ePNP-NS has $\mathbf N_+-\mathbf N_- = (m_++m_-)\,c\,\mathbf E^*$. Equating the two gives
$\xi$. The product $\xi(m_++m_-)$ is the share of the resistance that the friction between the
ions causes. It vanishes, and with it the difference between the models, when $D_i=m_i$.

**The inverse.** In general, Eq. (5b.1) is the linear system

$$\begin{pmatrix} a+xc_- & -xc_+\\ -xc_- & b+xc_+\end{pmatrix}
\begin{pmatrix}\mathbf N_+\\ \mathbf N_-\end{pmatrix}
= \begin{pmatrix}c_+\mathbf X_+\\ c_-\mathbf X_-\end{pmatrix},$$

whose determinant is $(a+xc_-)(b+xc_+)-x^2c_+c_- = ab+x(ac_++bc_-) = \Delta$. Cramer's rule gives
Eq. (5b.2). The determinant of $L$ is $c_+c_-/\Delta$, which is positive when both concentrations
are, and so are its diagonal elements when $\xi\ge0$.

### B.5c The reaction length of a buffer

We consider small deviations $\delta_s$ of the concentrations from an equilibrium that is
uniform, and leave out the field and the flow. With $k_\mathrm a = k_\mathrm d/K_a$, the net rate
of dissociation is to first order

$$R = k_\mathrm d\delta_\mathrm{HB} - k_\mathrm a\left(c_\mathrm H\delta_\mathrm B+c_\mathrm B\delta_\mathrm H\right).$$

Equations (5c.3), without the water's reaction, become
$D_\mathrm{HB}\nabla^2\delta_\mathrm{HB} = R$, $D_\mathrm B\nabla^2\delta_\mathrm B = -R$ and
$D_\mathrm H\nabla^2\delta_\mathrm H = -R$. We apply $\nabla^2$ to $R$ and insert them:

$$\nabla^2R = \left[\frac{k_\mathrm d}{D_\mathrm{HB}}+\frac{k_\mathrm ac_\mathrm H}{D_\mathrm B}
+\frac{k_\mathrm ac_\mathrm B}{D_\mathrm H}\right]R = \frac{R}{\ell_\mathrm r^2},$$

which is Eq. (5c.7). For the acetate-like reservoir, $K_a$ = 1.74 × 10⁻⁵ M, $k_\mathrm a$ = 4.5 ×
10¹⁰ M⁻¹ s⁻¹, $c_\mathrm H$ = 0.1 mM and $c_\mathrm B$ = 1.48 mM. The three terms in the bracket
are then 6.4 × 10¹⁴, 4.1 × 10¹⁵ and 7.1 × 10¹⁵ m⁻², and $\ell_\mathrm r$ = 9.2 nm. The
independent check found 7 to 9 nm by an estimate of its own. With the concentrations in the
lumen, where the pH is 0.65 lower, Eq. (5c.7) gives 7.0 nm. The brief had estimated 14 nm.
Equation (5c.7) without its proton term gives 14.5 nm.

The times in the text follow from the same constants: $1/(k_\mathrm ac_\mathrm B)$ = 15 ns for a
proton that meets a base and $1/k_\mathrm d$ = 1,280 ns for an acid that dissociates. An ion that
drifts through a membrane of thickness $L$ under a bias $V$ needs $L^2RT/(DFV)$, which is 1.0 ns
for H⁺ and 8.5 ns for acetate at 100 mV.

## Appendix C: parameters

### The electrolyte

**Table C.G1.** Forms of the factors in Eq. (G.6). Concentrations $c$ are in mol/L and distances
$d$ in nm. $\mathcal L(x) = \coth x - 1/x$ is the Langevin function.

| Property | Factor of the concentration | Factor of the wall distance |
|---|---|---|
| $D_i$, $\mu_i$ | $(1+P_1c^{1/2}+P_2c+P_3c^{3/2}+P_4c^2)^{-1}$ | $1-\exp[-P_w(d+d_w)]$ |
| $\eta$ | $1+P_1c^{1/2}+P_2c+P_3c^2+P_4c^{7/2}$ | $1+\exp[-P_w(d-d_w)]$ |
| $\varrho$ | $1+P_1c+P_2c^2$ | none |
| $\varepsilon_r$ | $1-(1-P_1/P_0)\,\mathcal L\big(3P_2c/(P_0-P_1)\big)$ | none |

**Table C.G2.** Coefficients for NaCl at 298.15 K, from the program's correction file
`willems2020_nacl`. The mobilities are given as $F\mu_i$. For the permittivity $P_0$ is the value
at infinite dilution.

| Quantity | Value at infinite dilution | $P_1$ | $P_2$ | $P_3$ | $P_4$ |
|---|---|---|---|---|---|
| $D$ of Na⁺ | 1.334 × 10⁻⁹ m² s⁻¹ | 0.202 | −0.3048 | 0.219 | −0.03124 |
| $D$ of Cl⁻ | 2.032 × 10⁻⁹ m² s⁻¹ | 0.149 | −0.04933 | 0.03392 | 0.01431 |
| $F\mu$ of Na⁺ | 5.192 × 10⁻⁸ m² V⁻¹ s⁻¹ | 0.7907 | −0.3529 | 0.1459 | 0.009241 |
| $F\mu$ of Cl⁻ | 7.909 × 10⁻⁸ m² V⁻¹ s⁻¹ | 0.6289 | −0.4286 | 0.2123 | −0.01068 |
| $\eta$ | 8.904 × 10⁻⁴ Pa s | 0.007558 | 0.07769 | 0.01192 | 5.951 × 10⁻⁴ |
| $\varrho$ | 997.0 kg m⁻³ | 0.04047 | −6.149 × 10⁻⁴ | – | – |
| $\varepsilon_r$ | 78.15 | 30.08 | 11.5 | – | – |

The wall factor of $D_i$ and $\mu_i$ has $P_w$ = 6.2 nm⁻¹ and $d_w$ = 0.01 nm, and that of $\eta$
has $P_w$ = 3.36 nm⁻¹ and $d_w$ = 0.147 nm. A concentration above 5.3 M enters the factors as
5.3 M, and one below $10^{-6}$ M as $10^{-6}$ M. The steric diameters are 0.5 nm for both ions
and 0.311 nm for water. The relative permittivity of the membrane is 3.2.

### The solver

**Table C.G3.** Settings common to the continuum spikes, except where a chapter says otherwise.

| Setting | Value |
|---|---|
| Elements for $\phi$ and $c_i$; for $\mathbf u$; for $p$ | quadratic; quadratic; linear |
| Unknowns | scaled by $RT/F$ for the potential, by the reservoir's concentration, and by 1 nm |
| Linear solver | UMFPACK, a sparse direct method |
| Fraction of a Newton step | starts at 0.2, doubles after an accepted step, at least 0.01 |
| Largest change of the potential in one step | $RT/F$ |
| Convergence | relative update of every field below $10^{-6}$, or residual below $10^{-12}$ |
| Largest number of iterations | 100 |
| Stabilisation | none |
| Length $\ell$ of the distance field; cap of the distance | 0.2 nm; 3 nm |
| Smallest distance accepted | $-10^{-3}$ nm |

### Spike 1

**Table C.1a.** The parameters. $L=6$ nm is the thickness of the membrane, $\delta R(z)$ the
displacement of the lumen's wall, and the scale is the change for which the gradients of
Table C.1b are given.

| Parameter | Definition | Scale |
|---|---|---|
| Radius (s1) | $\delta R = s_1$ | 1 nm |
| Cone (s2) | $\delta R = s_2\,z/(L/2)$ | 1 nm |
| Constriction (s3) | $\delta R = s_3\exp[-(z/1\,\mathrm{nm})^2]$ | 1 nm |
| Bump at the *cis* mouth (s4) | $\delta R = s_4\exp[-((z-L/2)/1\,\mathrm{nm})^2]$, which moves the rim | 1 nm |
| Displacement of the faces (s5) | axial displacement $s_5\,\mathrm{clamp}(2z/L,-1,1)$ over the whole mesh, so that $L$ grows by $2s_5$ | 1 nm |
| Wall charge (q1) | $\sigma_0$ in $\sigma_s=\sigma_0+\sigma_1z/(L/2)$, base value −0.05 C/m² | 0.05 C/m² |
| Its slope (q2) | $\sigma_1$, base value 0 | 0.05 C/m² |
| Charge of the ring (q3) | base value −4 $e$ | 4 $e$ |
| Height, radius and width of the ring (q4, q5, q6) | base values $z$ = +1.5, $r$ = 3.0 and 0.4 nm | 1 nm |

**Table C.1b.** All gradients on the working mesh, per unit of the scale of Table C.1a. In
brackets the relative change on the finer mesh.

| | $I$ (pA), 0.1 M, +100 mV | $I$, 0.1 M, −100 mV | $I$, 1 M, +100 mV | $Q$ (nm³/ns), 0.1 M, +100 mV | $Q$, 0.1 M, −100 mV | $Q$, 1 M, +100 mV |
|---|---|---|---|---|---|---|
| s1 | 110.1 (−0.00%) | −113.5 (−0.00%) | 943.8 (+0.01%) | 1.251 (+0.03%) | −1.253 (−0.03%) | 0.8449 (+0.07%) |
| s2 | −21.22 (+0.05%) | −18.93 (+0.09%) | −7.476 (+0.12%) | −0.09637 (−0.09%) | −0.06547 (+0.20%) | −0.04264 (+0.10%) |
| s3 | 16.65 (+0.06%) | −17.44 (−0.07%) | 225.4 (+0.06%) | 0.2185 (+0.09%) | −0.217 (−0.09%) | 0.09738 (+0.29%) |
| s4 | 22.46 (−0.04%) | −45.13 (+0.04%) | 189.5 (−0.05%) | 0.306 (−0.02%) | −0.3871 (+0.01%) | 0.2988 (+0.01%) |
| s5 | −20.13 (−0.06%) | 23.76 (+0.07%) | −230.3 (−0.06%) | −0.1074 (−0.13%) | 0.1188 (+0.13%) | −0.1346 (−0.22%) |
| q1 | −44.82 (−0.02%) | 42.47 (+0.04%) | −2.104 (−1.47%) | −0.398 (+0.01%) | 0.4072 (+0.00%) | −0.7969 (−0.06%) |
| q2 | 18.68 (+0.01%) | 14.18 (−0.02%) | 26.09 (+0.09%) | 0.05066 (+0.01%) | 0.01116 (−0.30%) | −0.017 (+0.15%) |
| q3 | −2.338 (−0.06%) | 6.728 (+0.04%) | 2.529 (+0.03%) | −0.03331 (−0.00%) | 0.04452 (+0.01%) | −0.07052 (−0.06%) |
| q4 | −0.4445 (−0.15%) | −2.986 (−0.01%) | −1.23 (−0.20%) | 0.0000418 (−15.72%) | −0.01002 (+0.02%) | −0.01524 (−0.08%) |
| q5 | −0.4407 (−0.10%) | 2.447 (−0.03%) | 2.535 (+0.03%) | −0.01601 (+0.01%) | 0.01732 (−0.05%) | −0.05039 (−0.06%) |
| q6 | 0.02937 (+0.01%) | −0.1645 (+0.09%) | −0.1734 (−0.02%) | 0.001087 (−0.03%) | −0.00117 (+0.10%) | 0.00345 (+0.06%) |

**Table C.1c.** The share of each gradient that passes through the distance to the wall, in per
cent.

| | $I$, 0.1 M, +100 mV | $I$, 0.1 M, −100 mV | $I$, 1 M, +100 mV | $Q$, 0.1 M, +100 mV | $Q$, 0.1 M, −100 mV | $Q$, 1 M, +100 mV |
|---|---|---|---|---|---|---|
| s1 | 2.09 | 2.11 | 1.90 | 2.14 | 2.18 | 2.88 |
| s2 | 2.60 | 2.50 | 14.49 | 1.02 | 0.26 | 1.30 |
| s3 | 1.89 | 1.94 | 1.60 | 2.89 | 2.99 | 6.04 |
| s4 | 2.50 | 2.56 | 2.39 | 1.60 | 1.50 | 1.68 |
| s5 | 0.62 | 0.54 | 0.33 | 0.67 | 0.62 | 0.60 |

**Table C.1d.** The first displacement at which a safety check fails, in steps of 0.05 nm up to
1 nm. The shape of a triangle is judged by two measures, SICN and γ, which must stay above 0.3.
The solve converged at every step, and the comparison of the two routes to the current and the
positivity check never failed.

| Mesh | Displacement | Outwards | Inwards |
|---|---|---|---|
| Working | radius | none up to 1 nm | γ at 0.75 nm, SICN at 1 nm |
| Working | constriction | none up to 1 nm | none up to 1 nm |
| Working | bump at the mouth | γ at 0.85 nm, SICN at 0.9 nm | SICN and γ at 0.85 nm |
| Coarse | radius | distance to the wall at 0.5 nm | distance to the wall at 0.75 nm |
| Coarse | constriction | γ at 1 nm | γ at 0.9 nm, SICN at 1 nm |
| Coarse | bump at the mouth | distance to the wall at 0.4 nm | distance to the wall at 0.55 nm, SICN and γ at 0.9 nm |

On the coarse mesh a deformed and a fresh pore differ by up to 7% in the current, and six of the
40 fresh coarse meshes fail a safety check themselves, so that this comparison says little about
the deformation.

**Table C.1e.** The parts of the cost of one gradient of the current, and the solve with which it
is compared, in seconds on one thread.

| Part | Working mesh | Finer mesh |
|---|---|---|
| Assembly of the matrix | 0.239 | 0.513 |
| Its factorisation | 0.223 | 0.561 |
| Transposed solve with one refinement | 0.081 | 0.203 |
| Shape derivative | 0.425 | 0.878 |
| Chain of the wall distance | 0.112 | 0.223 |
| Six charge parameters | 0.008 | 0.015 |
| Whole gradient, median of five | 1.100 | 2.395 |
| One solve from the base pore to a radius larger by 0.02 nm | 2.763 | 6.121 |
| Gradient with the matrix kept | 0.63 | 1.32 |

The peak memory on the finer mesh was 431 MB for the gradient and 420 MB for the solve.

**Numerical settings.** The working, finer and coarse meshes have elements of 0.05, 0.025 and
0.35 nm at the wall and of 4, 2 and 4 nm in the reservoirs. The displacement field is linear on
each triangle, so the triangles stay straight, and Eq. (1.9) was solved without the weight $r$.
The eleven terms of the residual were integrated exactly for polynomials of degree 3, 3, 8, 4, 3,
3, 3, 7, 7, 7 and 3. The solves of the Taylor test took undamped steps until every field changed
by less than $10^{-11}$ of its norm. The error of the gradient was taken relative to the central
difference, or to $10^{-4}\lvert J\rvert$ where that is larger. A remainder counted for the order
only if it exceeded a hundred times the change of $J$ between two solves that start differently.
A direction could also pass if the remainder stayed below $10^{-6}$ of the gradient times the
step. The ring on a grid used a spacing of 0.02 nm for $r$ from 1 to 5 nm and $z$ from −0.5 to
3.5 nm. The flow's indicator, if computed again for every deformed mesh on a band that follows
the membrane, changed no gradient by more than $3\times10^{-11}$. On a band fixed in space it
changed the flow's response to the thickness by $3\times10^{-5}$.

### Spikes 2 and 2b

**Table C.2a.** The levels of the two studies. Each study used every combination.

| | First study | Second study | Additional block |
|---|---|---|---|
| Concentration (M) | 0.01, 0.03, 0.1, 0.3, 1 | 0.02, 0.06, 0.2, 0.6 | 0.06, 0.2 |
| Radius (nm) | 0.5, 0.75, 1, 2, 3.5, 5 | 0.6, 0.85, 1.5, 2.5, 4, 5 | 1.5, 2.5, 4 |
| Wall charge (C/m²) | −0.1, −0.03, −0.01, 0, +0.03 | −0.1, −0.06, −0.02, 0, +0.02 | −0.15, and at 20 nm also the second study's levels |
| Thickness (nm) | 4, 6, 12 | 5, 8, 12 | 20; 5 and 12 at −0.15 C/m² |
| Pores | 450 | 360 | 48 |

**The reference.** The relative permittivity of the membrane was 3.2, and the triangles at the
wall were $\min(0.05\ \mathrm{nm},\lambda_D/5)$ wide. The radius of the reservoir was three times
the largest of 20 nm, $10\lambda_D$ and $(100/\pi)[L/(\pi R^2)+1/(2R)]^{-1}$, and the triangles
there were as wide as a fortieth of that radius and at least 4 nm. In narrow pores (radii up to
1 nm in the first study and below 1 nm in the second) additional charges were solved as
intermediate steps. On twelve pores of the first study the doubling of the reservoir and the
error of the mesh moved the conductance by at most 0.65 and 0.68%, the transport number by at
most 0.0004 and the flow by at most 0.48 and 0.44%. On four pores of the second study the
doubling moved the corrected conductance by at most 0.045%, the transport number by 0.00005 and
the flow by 0.88%. In 28 of the 663 solves of the second study the start from the neighbouring
charge failed, and the program reached the solution from the beginning.

**The exact rules.** The conductance is ranked after division by Eq. (2.4). Pores without charge
are left out for the flow. A group counts if at least ten of its pores could be solved and its
values span five nominal errors, where the error is 1% of the group's median conductance, 0.005
of the transport number or 3% of the median flow. In the first study 28 of 30 groups counted for
the conductance and in the second 22 of 24. At radii of 1 nm and above it was 18 of 20 and 14
of 16. All groups counted for the other quantities. For the filter the pores of one concentration
are taken together. The reference admits those that satisfy the condition by its own values and
median, and the model does the same with its own. The *best* are the first tenth of the admitted
pores by the reference, rounded up. The model keeps the first three tenths of those that it
admits, rounded up. A kept pore counts if it is one of the best, or if the reference admits it
and it lies within one nominal error of the last of the best. The share of the best kept is the
number of these divided by the number of the best, and at most 1. The advantage over the index
was tested with 2,000 bootstrap samples, whose 95% interval had to exclude zero.

**Table C.2b.** All models over all pores, and for radii of 1 nm and above after the semicolon.
The conductance is given as in Table 2.1. The conditional objective is the share of the best
kept.

| Study, model | Conductance: all, median group, lowest group | Transport number: all | Flow: all | Conditional objective | Advantage over the index |
|---|---|---|---|---|---|
| First, infinite dilution | 0.509, 0.790, 0.190; 0.369, 0.731, 0.190 | 0.991; 0.991 | 0.993; 0.985 | 0.76; 0.80 | −0.266; −0.368 |
| First, properties of the reservoir | 0.730, 0.860, −0.043; 0.727, 0.679, −0.043 | 0.994; 0.995 | 0.993; 0.985 | 0.76; 0.80 | −0.045; −0.009 |
| First, original mouth term | 0.938, 0.864, 0.093; 0.874, 0.705, 0.093 | 0.996; 0.997 | 0.997; 0.992 | 0.76; 0.80 | 0.163; 0.138 |
| First, index | 0.774, 0.722, 0.006; 0.737, 0.646, 0.006 | 0.984; 0.985 | 0.926; 0.919 | 0.76; 0.80 | |
| Second, single series | 0.980, 0.898, 0.718; 0.973, 0.868, 0.718 | 0.998; 0.998 | 0.998; 0.993 | 1.00; 1.00 | 0.174; 0.219 |
| Second, corrected ion-specific | 0.991, 0.952, 0.854; 0.992, 0.948, 0.854 | 0.997; 0.997 | 0.998; 0.993 | 0.90; 0.75 | 0.185; 0.238 |
| Second, original mouth term | 0.925, 0.812, −0.146; 0.826, 0.568, −0.146 | 0.998; 0.998 | 0.998; 0.993 | 0.80; 0.75 | 0.119; 0.073 |
| Second, index | 0.806, 0.716, 0.252; 0.754, 0.672, 0.252 | 0.984; 0.987 | 0.940; 0.910 | 0.80; 0.75 | |

For the largest conductance or flow alone the original mouth term keeps at least 97% of the best
pores of the first study. In the conditional objective the best pore that it keeps falls short of
the best by at most 0.024 of the range. In the second study this shortfall is at most 0.007 (all
pores) and 0.022 (1 nm and above) for the corrected ion-specific term.

**Table C.2c.** The original mouth term compared with the reference at −0.1 C/m²: ratio of the
resistances of the lumen and, after the comma, of the mouths.

| Concentration | 0.5 nm | 0.75 nm | 1 nm | 2 nm | 3.5 nm | 5 nm |
|---|---|---|---|---|---|---|
| 0.01 M | 1.22, 2.71 | 1.32, 2.63 | 1.36, 2.52 | 1.86, 2.14 | 1.57, 1.86 | 1.14, 1.78 |
| 0.1 M | 1.05, 1.43 | 1.12, 1.42 | 1.14, 1.39 | 1.18, 1.32 | 1.18, 1.36 | 1.27, 1.38 |
| 1 M | 0.98, 0.75 | 0.98, 0.88 | 0.99, 0.98 | 1.02, 1.04 | 1.04, 1.01 | 1.06, 0.99 |

At −0.1 C/m² and 0.02 M in the second study, the original term makes the mouths 1.6 to 2.2 times
too resistive. The single series gives them 0.7 to 0.9 and the corrected ion-specific term 1.0 to
1.15 times the resistance of the reference.

**Tests of the one-dimensional models.** Without charge they return Eq. (2.4) to $10^{-9}$ or
better. At small potentials the profile agrees with the linear solution to 0.4%, and in a very
wide pore the flow with the Helmholtz–Smoluchowski formula to 0.2%. Doubling the radial intervals
changes no result by more than $6\times10^{-5}$. Equation (2.7) was integrated with 4,000
intervals of $R/\rho$. The mean concentration that drives the corrections is limited to 5.3 M per
ion, as in the program. This limit acts in 12 of the 360 pores and 18 of the 48, and changes the
conductance by at most 0.09% and 0.52%.

### Spike 3

**Table C.3a.** The spheres. The surface potential $\zeta$ is that of the sphere alone in 0.3 M
NaCl, and $\kappa a$ is its radius over the Debye length of 0.542 nm.

| Ratio | Radius (nm) | $\kappa a$ | $f(\kappa a)$ | $\zeta$ with −4 $e$ (mV) | $\zeta$ with −8 $e$ (mV) |
|---|---|---|---|---|---|
| 0.1 | 0.45 | 0.83 | 1.028 | −100.4 | not solved |
| 0.2 | 0.90 | 1.66 | 1.055 | −34.3 | −68.7 |
| 0.3 | 1.35 | 2.49 | 1.078 | −17.6 | −35.2 |
| 0.5 | 2.25 | 4.15 | 1.126 | −7.2 | −14.4 |
| 0.7 | 3.15 | 5.81 | 1.172 | −3.9 | −7.8 |

**Table C.3b.** The friction coefficient $\gamma(z)$ divided by $6\pi\eta_0a$, with the viscosity
$\eta_0$ of pure water. The values on both sides of the membrane agree within 0.1% and are
averaged.

| Ratio | 0 | ±2 nm | ±4 nm | ±5.5 nm | ±6.5 nm | ±7.5 nm | ±10 nm | ±14 nm |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 1.20 | 1.20 | 1.20 | 1.21 | 1.21 | 1.21 | 1.16 | 1.10 |
| 0.2 | 1.43 | 1.43 | 1.44 | 1.45 | 1.46 | 1.45 | 1.32 | 1.18 |
| 0.3 | 1.73 | 1.73 | 1.74 | 1.77 | 1.79 | 1.77 | 1.53 | 1.27 |
| 0.5 | 2.60 | 2.60 | 2.63 | 2.73 | 2.79 | 2.74 | 2.12 | 1.48 |
| 0.7 | 4.25 | 4.24 | 4.23 | 4.40 | 4.53 | 4.41 | 3.09 | 1.78 |

**Table C.3c.** Forces at the centre of the pore at +50 mV, in pN.

| Ratio, charge | Electric | Hydrodynamic | Sum | Drift estimate | Reciprocal estimate |
|---|---|---|---|---|---|
| 0.1, 0 $e$ | 0.000 | 0.148 | 0.148 | 0.148 | 0.148 |
| 0.1, −4 $e$ | −1.461 | 0.544 | −0.917 | −1.002 | −1.002 |
| 0.2, −8 $e$ | −2.949 | 1.559 | −1.390 | −1.567 | −1.566 |
| 0.3, 0 $e$ | 0.002 | 0.644 | 0.646 | 0.649 | 0.651 |
| 0.3, −4 $e$ | −1.713 | 1.526 | −0.188 | −0.261 | −0.259 |
| 0.5, 0 $e$ | 0.016 | 1.638 | 1.654 | 1.669 | 1.657 |
| 0.5, −8 $e$ | −3.625 | 3.705 | 0.080 | −0.285 | −0.297 |
| 0.7, 0 $e$ | 0.108 | 3.770 | 3.878 | 3.902 | 3.541 |

**Table C.3d.** The criterion on the current: number of positions and conditions at which an
estimate holds, is undecided and fails, and its worst case.

| Estimate, ratio | Holds, undecided, fails | Largest error and its limit (% of the open current) | Where |
|---|---|---|---|
| Excluded volume, 0.1 | 23, 5, 0 | 0.46, 0.40 | +100 mV, −4 $e$, +5.5 nm |
| 0.2 | 21, 9, 5 | 0.71, 0.40 | +100 mV, −4 $e$, +4 nm |
| 0.3 | 3, 6, 16 | 1.10, 0.40 | +50 mV, −8 $e$, +4 nm |
| 0.5 | 1, 0, 24 | 2.90, 1.50 | +50 mV, −8 $e$, +2 nm |
| 0.7 | 0, 0, 15 | 6.45, 4.31 | +50 mV, −8 $e$, +2 nm |
| Slice, 0.1 | 24, 4, 0 | 0.47, 0.40 | +100 mV, −4 $e$, −5.5 nm |
| 0.2 | 24, 7, 4 | 0.58, 0.40 | +100 mV, −4 $e$, +4 nm |
| 0.3 | 15, 6, 4 | 0.66, 0.40 | +50 mV, −8 $e$, +4 nm |
| 0.5 | 24, 1, 0 | 1.14, 1.12 | +100 mV, −4 $e$, −4 nm |
| 0.7 | 15, 0, 0 | 1.46, 3.92 | +100 mV, −4 $e$, −2 nm |

At a ratio of 0.1 the blockade of the explicit solves never exceeds 0.49%, so an estimate that
predicts no blockade at all would also be undecided there.

**Each bias by itself,** outside the verdict. The range of the drift estimate is 0.7 at +25 mV,
0.3 at +50 mV and 0.3 to 0.5 at +100 mV. That of the reciprocal estimate is 0.5 to 0.7, 0.3 and
0.3. At +25 and +100 mV only −4 $e$ was solved, and the landscapes at 0.2 and 0.3 (+25 mV) and at
0.3 (+100 mV) stay below 1 $kT$, which counts as holding without a test.

**Numerical details.** The membrane had a relative permittivity of 3.2. The wall factors used the
distance to the wall of the pore and not to the sphere. The force was integrated over shells from
0.25 nm to 2.0 nm outside the sphere, or to 1.6 and 1.05 nm (from 0.26 nm) for the two largest
ratios. The Stokes problem was solved with third-order velocities, a free outer boundary and the
same mesh as the explicit solve. The fields of the open pore were transferred to that mesh with
an error of less than 0.02%. The averages of Eq. (3.2) used 48 by 48 points. The potential
$\zeta$ was the mean over the surface of the sphere at the centre of a ball of electrolyte with a
radius of ten sphere radii, or of the sphere's radius plus fifteen Debye lengths if that is
larger. The permittivity and the viscosity in Eq. (3.3) are the bulk values of ePNP-NS at 0.3 M.
The undecided band of the criterion on the current is 0.1% of the open current or a tenth of the
limit, whichever is larger.

### Spike 4

**Table C.4a.** The force fields. $\sigma$ and $\epsilon$ are the diameter and the depth of the
Lennard-Jones potential. For the unscaled model the terms between unlike particles follow from
the Lorentz–Berthelot rules, the arithmetic mean for $\sigma$ and the geometric one for
$\epsilon$. The scaled model prescribes each pair.

| | Scaled model | Unscaled model |
|---|---|---|
| Water | TIP4P/2005 | OPC |
| Distance O–H; O–M (nm); angle H–O–H | 0.09572; 0.01546; 104.52° | 0.08724; 0.0159; 103.6° |
| Charge of H; of the site M ($e$) | 0.5564; −1.1128 | 0.6791; −1.3583 |
| Dipole moment (D) | 2.31 | 2.48 |
| Charge of the ions ($e$) | ±0.75 | ±1 |
| O–O: $\sigma$ (nm); $\epsilon$ (kJ/mol) | 0.31589; 0.7749 | 0.31666; 0.8904 |
| Na–O | 0.238725; 0.793388 | 0.28902; 0.3321 |
| Cl–O | 0.407631; 0.061983 | 0.36858; 1.5902 |
| Na–Cl | 0.258012; 1.438894 | 0.34095; 0.5931 |
| Na–Na | 0.221737; 1.472356 | 0.26139; 0.1239 |
| Cl–Cl | 0.469906; 0.076923 | 0.42050; 2.8401 |

**Table C.4b.** The systems. The edges are those after equilibration, except for pure water,
where the initial one is given.

| System | Contents | Edge (nm) | Production |
|---|---|---|---|
| Water | 1,430 H₂O | 3.5 | 3 × 10 ns, each model |
| 1 mol/kg | 20 NaCl, 1,110 H₂O | 3.24 | 5 × 40 ns, each model |
| 0.1 mol/kg | 8 NaCl, 4,441 H₂O | 5.11 | 5 × 40 ns, each model |
| 0.1 mol/kg, large | 30 NaCl, 16,650 H₂O | 7.94 | 1 × 20 ns, scaled model |
| Water, stress every 10 fs | 1,430 H₂O | 3.5 | 3 × 5 ns, scaled model |
| Slit | 7,508 H₂O, 20 Cl⁻, 68 Na⁺ (56 at the third wall) | 7.6 × 7.6, 4.33 between the charged planes | 5 × 10 ns for each wall, scaled model |

**Table C.4c.** The protocol.

| Setting | Value |
|---|---|
| Program | OpenMM 8.6.1, CUDA, mixed precision, two jobs at a time on one GPU |
| Electrostatics; short range | Particle-mesh Ewald, tolerance 5 × 10⁻⁴; cut-off at 1.0 nm without a switch, with the long-range correction for the dispersion |
| Step; temperature | 2 fs; 298.15 K |
| Start | Random sites of a lattice, 500 steps of minimisation |
| Equilibration | 2 ns with a Langevin thermostat (1 ps⁻¹) and a Monte Carlo barostat (1 bar); no barostat in the slit |
| Production | Constant volume, one Nosé–Hoover chain (1 ps⁻¹), 200 ps discarded first |
| Motion of the centre of mass | Removed at every step in bulk, not in the slit |
| Sampling | Positions 1 ps, dipole 0.1 ps, distances between particles 2 ps, stress 10 fs |
| Fits | Least-squares line with an intercept, lag times of 1 to 10 ps in steps of 1, to 50 ps in steps of 5 and to 500 ps in steps of 10 |
| Viscosity in Eq. (4.1) (mPa s) | Scaled model: 0.855 in water, 0.97 at 1 mol/kg. Unscaled: 0.79 and 0.867. At 0.1 mol/kg 1.01 times the value in water |
| Viscosity from the stress | Integral to 10 ps, blocks of 200 ps, five components of the stress tensor |
| Error of the density | Ten blocks of 100 ps of the second nanosecond of the equilibration |
| Wall | Three layers of 24 × 24 spheres at 0.3165 nm, 0.3 nm apart, $\sigma$ = 0.34 nm, $\epsilon$ = 0.36 kJ/mol, fixed in space |
| Density profile at the wall | Bins of 0.01 nm. Smoothed over five bins to find the first minimum |

The number of water molecules in the slit was chosen at the second wall, so that the density in
the middle 2 nm agrees with that of the bulk within 0.3%. With the same number the first wall has
1007.3 kg/m³ for a wanted 1004.7, and the third 1010.0 for 1005.8, within the 1% that we allowed.

**Table C.4d.** The tests of the set-up. The range is the published value with its tolerance.

| | Scaled model | Range | Unscaled model | Range |
|---|---|---|---|---|
| Water: density (kg/m³) | 996.5 ± 0.2 | 997 ± 5.0 | 996.9 ± 0.4 | 997.5 ± 5.0 |
| Water: $D$ (10⁻⁹ m²/s) | 2.316 ± 0.007 | 2.30 ± 0.14 | 2.414 ± 0.005 | 2.38 ± 0.14 |
| Water: permittivity | 59.4 ± 1.0, undecided | 57 ± 3.4 | 76.4 ± 1.2 | 78 ± 4.7 |
| 1 mol/kg: density (kg/m³) | 1033.4 ± 0.5 | 1035.2 ± 3.1 | | |
| 1 mol/kg: first maximum of Na–O; Cl–O (nm) | 0.2121; 0.2930 | 0.212; 0.294 ± 0.003 | | |
| 1 mol/kg: $D$ of Na⁺; Cl⁻ (10⁻⁹ m²/s) | 1.316 ± 0.006; 1.597 ± 0.008 | 1.31 ± 0.16; 1.59 ± 0.19 | | |
| Water: viscosity (mPa s), shear components; normal components | 0.713 ± 0.023; 0.669 ± 0.022 | mean 0.855 ± 0.128 | | |

The terms between all pairs of particles, read back from the built system, equal the published
ones to 5 parts in 10¹⁴. Three published values could not be confirmed at their source: the
diffusivity and the viscosity of OPC water and the permittivity of TIP4P/2005. We used those of
the brief.

**Table C.4e.** The Onsager coefficients in 10⁻¹¹ mol² J⁻¹ m⁻¹ s⁻¹, and the coefficient of salt
diffusion in 10⁻⁹ m²/s.

| | $L_{++}$ | $L_{--}$ | $L_{+-}$ | $D_s$ |
|---|---|---|---|---|
| 1 mol/kg, scaled | 40.4 ± 1.2 | 52.4 ± 1.6 | 2.3 ± 1.2 | 1.215 ± 0.043 |
| 1 mol/kg, unscaled | 25.1 ± 0.8 | 45.8 ± 1.4 | 4.6 ± 0.8 | 0.929 ± 0.029 |
| 0.1 mol/kg, scaled | 5.18 ± 0.23 | 6.29 ± 0.28 | 0.21 ± 0.17 | 1.466 ± 0.065 |
| 0.1 mol/kg, unscaled | 3.46 ± 0.17 | 6.48 ± 0.29 | 0.27 ± 0.14 | 1.185 ± 0.052 |

With the charges as simulated the conductivity of the scaled model is 4.62 ± 0.14 S/m at 1 mol/kg
and 0.578 ± 0.025 S/m at 0.1 mol/kg.

**Table C.4f.** Standard errors from the 100 blocks and from the scatter of the five replicas.

| Blocks; replicas | 1 mol/kg, scaled | 1 mol/kg, unscaled | 0.1 mol/kg, scaled | 0.1 mol/kg, unscaled |
|---|---|---|---|---|
| $D$ of Na⁺ (10⁻¹² m²/s) | 6.2; 5.0 | 3.8; 2.5 | 12.6; 21.7 | 6.8; 9.9 |
| $D$ of Cl⁻ (10⁻¹² m²/s) | 7.8; 8.2 | 6.9; 2.8 | 13.0; 11.2 | 14.8; 16.6 |
| Conductivity (S/m) | 0.247; 0.242 | 0.187; 0.226 | 0.045; 0.058 | 0.036; 0.056 |
| Transport number | 0.0116; 0.0067 | 0.0115; 0.0120 | 0.0159; 0.0233 | 0.0175; 0.0161 |
| Permittivity | 0.28; 0.32 | 0.40; 0.41 | 0.34; 0.37 | 0.40; 0.56 |
| Friction share | 0.047; 0.049 | 0.036; 0.035 | 0.055; 0.056 | 0.057; 0.076 |

**Table C.4g.** The length $t^*$ of Eq. (4.6) in ns.

| Property | Target | 1 mol/kg, scaled; unscaled | 0.1 mol/kg, scaled; unscaled |
|---|---|---|---|
| $D$ of Na⁺ | 3% | 5; 4 | 17; 10 |
| $D$ of Cl⁻ | 3% | 5; 5 | 12; 16 |
| Permittivity | 3% | 7; 9 | 8; 6 |
| Conductivity | 3% | 202; 236 | 427; 381 |
| Transport number | 0.01 | 271; 263 | 507; 614 |
| Friction share | 0.02 | 1,082; 662 | 1,495; 1,637 |

One hour of a T4 with two jobs at a time yields 25.7 and 26.3 ns at 1 mol/kg and 8.4 and 8.5 ns
at 0.1 mol/kg, for the scaled and the unscaled model. These speeds come from tests of 60 s with
the scaled model, converted to the unscaled one by tests of two minutes with a single job. Two
jobs together yield 39% more than one at 1 mol/kg, 15% more at 0.1 mol/kg and 11% more in the
slit. On the box of 7.9 nm a single job makes 72 ns a day on the T4, 165 on the L4 and 233 on the
A100. Google refused a fourth type, the G4, twice, and it was not timed.

In Colab's compute units, of which a T4 uses about 1.2 an hour, a state point costs about 13 at 1
mol/kg and 86 at 0.1 mol/kg, and the friction share 50 and 230. The L4 uses 2.73 an hour. It is
1.6 times as fast at 1 mol/kg and 2.3 times at 0.1 mol/kg, and takes 18 and 86 units for a state
point and 72 and 230 for the friction share. For both concentrations together the friction share
costs 264 units with the scaled model and 261 with the unscaled one, or 280 with the more
expensive model at each concentration.

**Table C.4h.** Results of the two windows of lag time.

| | 1 mol/kg, scaled | 1 mol/kg, unscaled | 0.1 mol/kg, scaled | 0.1 mol/kg, unscaled |
|---|---|---|---|---|
| Conductivity (S/m), window fixed beforehand | 8.20 ± 0.25 | 5.75 ± 0.19 | 1.027 ± 0.045 | 0.876 ± 0.036 |
| Conductivity (S/m), 5 to 50 ps | 8.13 ± 0.09 | 5.62 ± 0.06 | 1.065 ± 0.012 | 0.852 ± 0.009 |
| Transport number, window fixed beforehand | 0.432 ± 0.012 | 0.332 ± 0.011 | 0.450 ± 0.016 | 0.340 ± 0.018 |
| Transport number, 5 to 50 ps | 0.429 ± 0.004 | 0.319 ± 0.005 | 0.450 ± 0.004 | 0.344 ± 0.004 |

**Table C.4i.** The test of the size of the dilute box, scaled model.

| | 5.1 nm | 7.9 nm | Difference | In joint standard errors |
|---|---|---|---|---|
| Conductivity, 5 to 50 ps (S/m) | 1.065 ± 0.012 | 1.118 ± 0.034 | +5.0% | 1.5 |
| $D$ of Na⁺ (10⁻⁹ m²/s) | 1.452 ± 0.013 | 1.462 ± 0.016 | +0.7% | 0.5 |
| $D$ of Cl⁻ (10⁻⁹ m²/s) | 1.760 ± 0.013 | 1.717 ± 0.016 | −2.5% | 2.1 |

The correction of Eq. (4.1) differs by 0.050 × 10⁻⁹ m²/s between the two boxes. If 2.5% were
subtracted, the diffusivity of Cl⁻ in the scaled model at 0.1 mol/kg would fail instead of being
undecided.

**Table C.4j.** The distortion against the counting distance. Only the value at 0.575 nm belongs
to the criterion.

| Counting distance (nm) | 0.45 | 0.50 | 0.575 | 0.70 | 0.80 | 0.85 | 1.0 | 1.5 |
|---|---|---|---|---|---|---|---|---|
| $d$ | 0.45 | 0.40 | **0.33** | 0.24 | 0.19 | 0.17 | 0.12 | 0.05 |
| Outcome by the same rule | distorts | distorts | **distorts** | distorts | distorts | undecided | does not | does not |

The shares of the five replicas lie between 0.839 and 0.852 at the first wall, 0.627 and 0.651 at
the second and 0.563 and 0.607 at the third. Relative to the third wall the first has $d$ = 0.442
± 0.023, with an ionic charge of 15.2 against 7.9 $e$ per face.

### Spike 5a

**Table C.5a.** The cases. All have a radius of 2 nm, a membrane of 6 nm and reservoirs of 20 nm,
except ClyA.

| Case | Wall charge | Salt, *cis* / *trans* | Bias | Meshes |
|---|---|---|---|---|
| Base pore | −0.05 C/m² | 0.1 M; 1 M | 0, ±50, ±100, ±150 mV on the working mesh; 0 on levels 1 to 5 | working, 1 to 5 |
| Smoothed wall | −0.05 C/m² | 0.1 M; 1 M | 0 | 3, 4 |
| Unequal reservoirs | none | 1 M / 0.15 M | 0 | working, 3 |
| ClyA, the program's example | none | 0.5 M | +50 mV | 44,316 triangles |

The solid fraction of the smoothed wall was tabulated on a grid of 0.01 nm. The integrals of
Eq. (5a.8) were evaluated with a quadrature of order 5.

### Spike 5b

**Table C.5b.** The cases. The long pore has reservoirs with a radius of 25 nm, elements of 5 nm
there and a membrane with a relative permittivity of 2.0. The other pores are those of
Table C.5a.

| Case | Wall charge | Salt | Bias | Mesh (triangles) |
|---|---|---|---|---|
| Base pore | −0.05 C/m² | 0.1 M; 1 M | 0, ±50, ±100, ±150 mV; 0 on levels 3 and 4 | working (2,890); 3 (4,251); 4 (12,145) |
| Base pore without wall charge | none | 0.1 M; 1 M | +50 mV | working |
| Unequal reservoirs | none | 1 M / 0.15 M | 0 and the bias of zero current | working |
| Long pore, error of the stabilisation | −0.05 C/m² | 0.5 M | +50 mV | 0.8 nm (346); 0.4 nm (708); 0.2 nm (1,491) |
| Long pore, rescue | −0.12 C/m² | 0.5 M | +50 mV | 1.0 nm (313) |
| Long pore, added afterwards | −0.16 C/m² at 1.0 nm; −0.12 C/m² at 1.2 nm | 0.5 M | +50 mV | 1.0 nm; 1.2 nm |

On the long pore the wall charge was raised from zero in steps of at most 0.02 C/m² without a
bias, and the bias was then raised to 25 and 50 mV. The bias of zero current was found with a
secant iteration, to $10^{-3}$ of the current at zero applied bias. The integrals of the
streamline and crosswind terms were evaluated with quadratures at least 4 and 6 orders higher
than the program's estimate for the integrand. The coefficient $\xi$ reads the average
concentration between the limits of the fits, as all other coefficients do.

### Spike 5c

**Table C.5c1.** The cases, all on the geometry of the base pore unless stated.

| Purpose | Salt and further species | Bias | Meshes |
|---|---|---|---|
| Further species | 0.15 M Na⁺; a neutral tracer and a monovalent cation, or a second cation and a second anion, of 15 mM each; Cl⁻ or Na⁺ adjusted for neutrality | 0, +50, +100 mV | working, level 4 |
| Buffers, zero bias | 0.15 M; Cl⁻ raised by 11.8 mM (Tris-like) or Na⁺ by 1.4 mM (acetate-like) | 0 | working, level 3 |
| Buffers, path in bias | the same | 0, ±50, ±100, ±150 mV | working |
| Path in concentration | acetate-like, 10, 1, 0.1 and 0 mM | +50 mV | working |
| Regulated wall | acetate-like, reservoirs at pH 7, 6, 5, 4.5, 4 and 3.5 | +50 mV; also ±100 mV | working |
| Explicit reactions | both buffers, $s$ = 0, 1, 10, …, 10⁶ | ±100 mV | working |
| Longer membranes | acetate-like, 6, 13 and 30 nm | +25, +50, +100, +150 mV | working |
| Cost of the buffer | Tris-like | +50 mV | working, level 4 |
| Cost of the consistent model | 0.1 M; ClyA at 0.5 M | +50 mV | working, level 4; ClyA, 44,316 triangles |

A tracer has a diffusivity of 0.8 × 10⁻⁹ m²/s, multiplied by the wall factor of Eq. (G.7), and no
size. A further ion has the fits and the size of Na⁺ or Cl⁻. The unknowns of the buffer model are
the total divided by its nominal value and the pH itself. In the model with explicit reactions
each concentration is divided by its value in the reservoir.

**Table C.5c2.** Constants of the buffers at 25 °C, and how far they could be verified. No
constant was fitted. Only the first was found in the abstract of its primary paper, and none was
read in the text of one.

| Constant | Value | Origin |
|---|---|---|
| Dissociation of acetic acid | 7.8 × 10⁵ s⁻¹ | Jackopin and Yeager (1972), abstract |
| Recombination of water | 1.09 × 10¹¹ M⁻¹ s⁻¹ | Natzle and Moore (1985), as quoted in a university text |
| Dissociation of TrisH⁺ | 340 s⁻¹ | assumed: $K_a$ times a recombination limited by diffusion, 4 × 10¹⁰ M⁻¹ s⁻¹ |
| $D$ of H⁺; OH⁻ | 9.311; 5.273 × 10⁻⁹ m² s⁻¹ | handbook values, consistent with tabulated conductivities |
| $D$ of acetate; acetic acid | 1.089; 1.21 × 10⁻⁹ m² s⁻¹ | handbook value; secondary table |
| $D$ of TrisH⁺ | 0.791 × 10⁻⁹ m² s⁻¹ | derived from a published limiting conductivity |
| $D$ of Tris | 0.791 × 10⁻⁹ m² s⁻¹ | assumed equal to that of TrisH⁺ |
| $\mathrm pK_a$ of TrisH⁺; acetic acid; $\mathrm pK_w$ | 8.07; 4.76; 14.0 | secondary quotations, which agree to 0.01 |

The two reactions of Eq. (5c.1) leave out the direct transfer of a proton from HB to OH⁻. It
would matter for the Tris-like buffer at its real rate, and it cannot affect a criterion.

## Appendix D: the independent checks

### Spike 1

The checker followed the route of the gradient through the code and confirmed that it uses one
transposed solve and one transposed pass through the distance chain. All stored Taylor tests were
scored again with independent arithmetic. For three shapes (radius, constriction, thickness) and
three charge parameters (wall charge, height and width of the ring) the perturbed pores were
solved again at two states, with orders of 1.99 to 2.00. The 17 fresh meshes and their currents
were reproduced. The adjoint that the reviewer of the brief had built beforehand agrees to
$1.4\times10^{-12}$ for eleven parameters and three quantities at two states. A gradient without
the distance chain, one with the package's own sampling points and one with the inverse in place
of its transpose failed our test along every shape. One that ignored the change of the weight $r$
failed along the four radial shapes and passed for the thickness, where no radius changes. The
verdict stands, with the following findings.

1. *Feasible* covers a finite set of parameters on a straight cylinder without stabilisation. The
   discussion lists what it does not cover.
2. The comparison with fresh meshes covers two shapes at one state. For the thickness other fits
   give larger differences: 0.57% (current) and 0.96% (flow) for a cubic, 0.41% and 0.62% for a
   quadratic without the outermost pair. For the radius every fit is within 0.036%, and five
   further fresh meshes at each of the other two states agree to 0.043%.
3. The cost is 0.67 of a solve that starts with full Newton steps and takes three iterations,
   compared with 0.40 of the damped solve with five. An earlier timing of ours had given 0.59.
   The finer mesh was not timed in this way.
4. The largest error of the charge criterion, $1.0\times10^{-7}$, rests on the minimum size of
   the gradient. Relative to the derivative it is $2.2\times10^{-7}$.
5. The report had said that no line of the adjoint changed after the criteria were measured. This
   was true of two files. A function that they share was edited for one of the controls. The 99
   gradients that were stored after the edit are identical to the earlier ones in every bit, and
   the checker's repetition agrees to $2\times10^{-12}$.
6. For the sensitivity to atomic charges, the agreement of adjoint and tangent was run for the
   wall charge and the radius only. The ring was tested with finite differences. No atom's charge
   was differentiated.

*Changed nothing.* For 27 of the 132 stored tests the estimated rounding error was exactly zero,
which disables the rule that a remainder must exceed it a hundredfold. With a common floor of
$4\times10^{-15}\lvert J\rvert$ no outcome changes. The control with other sampling points is
weak for the flow and the radius at 1 M, where the wrong gradient errs by only 1.6 to
$2\times10^{-6}$. The control for the held charge fell short of its limit at 1 M. Our own first
run of the control on the sampling points contained a fault and returned no number. It was
repaired and repeated. The identity of the smoothed chain, divided by the norms of the two
vectors, held to $2.6\times10^{-14}$ over 200 random draws.

*Not checked:* the state at −100 mV with the checker's own solves; the cone, the bump, the slope
of the wall charge and the charge and radius of the ring by themselves; the tests of the matrix
and of the partial derivatives and the control with the grid, which were read but not repeated;
and everything reported outside the criteria, which includes the possible deformation, the
sensitivity along the wall, the active limits, the memory and the second extension.

### Spike 2

The checker solved Eq. (2.1) with a different method and agrees on the conductance of all 450
pores to $7\times10^{-5}$ or better. All criteria were computed again with an independent
program. Nine pores were solved again in two dimensions and matched to the printed digits, and
none of the 52 geometries has the fault in the labels of the electrodes that Spike 1 met. Random
errors of 0.65 to 2% on the reference never made the original mouth term pass. The failure
stands, with four findings.

1. The failure belongs to the separate mouths with bulk conductivity, and our report had misnamed
   its cause. The phrase "the access term of an uncharged pore" is withdrawn. The checker called
   the term a fault of the brief. We regard it as a term that lacks the conduction of the double
   layer near the mouths, and the session that led the spikes adopted this wording.
2. A single series would have met every criterion (0.975, 0.907 and 0.629 for the conductance,
   1.00 for the conditional objective, an advantage of 0.201). It was tried afterwards and gives
   too high a conductance for 98% of the pores, with a median error of 12%. The failure therefore
   concerns the three versions that the brief had defined and not one-dimensional filters as
   such.
3. The test on twelve pores understates the error of the reservoir. At 0.01 M, 2 nm, 12 nm and
   −0.1 C/m² the doubling changes the conductance by −1.40%. By our estimate two pores exceed 1%
   on doubling and 35 against an unbounded reservoir, the worst by −2.75%.
4. The two ranges fail with different strength. Over all pores only the lowest group and the
   conditional objective fail. For 1 nm and above all three parts of the criterion on the
   conductance fail as well.

*Not checked:* no two-dimensional solve was made in the failing groups at 0.03 and 0.3 M. The
stored meshes and records of the runs are not in the repository. That the criteria were evaluated
only once could not be confirmed. The single series was not tried on other pores, nor was any
published correction of the access resistance, and one paper was read in its abstract only.

### Spike 2b

The checker wrote a scoring program and the one-dimensional models anew, with a spectral method,
and agrees with all printed digits of the criteria and to $7\times10^{-5}$ in the conductance.
Ten pores were solved again, nine from the beginning, and agree to $10^{-14}$. All outcomes
stand, with these findings.

1. With the measured error of the conductance, the single series fails the criterion through the
   group at 0.6 M and 5 nm, with 0.454. On a mesh 1.5 times finer the correlation stays the same.
   In the first study its correlations at 1 M are 0.454 and 0.111 for 3.5 and 5 nm, in groups
   that did not count there either.
2. The corrected ion-specific term passes over all pores only through the tolerance on the
   transport number. It keeps 17 of the 20 best pores and one substitute. The single series also
   loses one of the best and is covered by the same substitute, and it would pass without it with
   0.95.
3. If the condition is read on $G/G_\mathrm{bulk}$, the corrected term keeps all of the best. The
   brief says $G$, so our reading is the literal one.
4. The 0.16% for the mesh comes from two pores of the additional block, and in neither sequence
   of meshes had the error reached its regular order.
5. The report gave the share of pores whose flow is too high as 47% (all) and 40% (1 nm and
   above), because it compared signed values. By magnitude it is 45% and 24%.
6. The scoring program was changed once after four of the 72 series of solves had run. The change
   concerned the layout of a table.
7. The additional block extends only the thickness and the charge.

In 150 trials with random errors of the measured size, used in the rules as well, the checker
found that the single series passes 47 times and the corrected term never. With the nominal
errors in the rules and the measured ones added, all outcomes held in every trial. One pore
(0.6 M, 0.6 nm, 12 nm, −0.06 C/m²) could not be solved from the beginning but only from a
neighbouring charge.

In our answer we corrected the check in one point: the margin of 0.8 was fixed before the runs
and not found afterwards. We added two results of our own that were not checked. In the first
study the corrected ion-specific term has a correlation of 0.314 at 1 M and 5 nm and of 0.636 at
3.5 nm, and the original term 0.407 at 5 nm. And every margin from 0.30 to 0.90 keeps all of the
best pores, while 0.95 keeps 19 of 20 and 9 of 12.

*Not checked:* the physics of the reference, since the solves used the same program; the stored
solutions, meshes and records, which are not in the repository; that the criteria were evaluated
once; the sequences of meshes and the tests of the reservoir, which were not solved again; the
resistances of the mouths except at 0.02 M; and the figures.

### Spike 3

The checker repeated ten of the 360 explicit solves on other meshes and with a separate
calculation of the force. The largest differences are 0.0008 pN and 0.008% of the open current.
An integral of the stress on a circle 0.3 nm outside the sphere, written by hand, agrees within
0.006 pN, and within 0.016 pN for the smallest sphere. All 360 values of the drift estimate were
rebuilt from their parts, the surface potentials were confirmed within 0.6% by a radial
calculation, and all outcomes were scored again. The result stands, with four caveats that the
discussion includes.

1. The ratio of 0.3 is undecided because its limit is lower and not because the error jumps.
2. The ratio was varied together with the surface potential and $\kappa a$, and the error depends
   on the length of the pore.
3. The errors of 6 to 40% for the charge are those of the step. At single positions they lie
   between +7.5 and +9.7% at a ratio of 0.1, +2 and +13% at 0.2, 0 and +16% at 0.3, −3 and +45%
   at 0.5, and −6 and +190% at 0.7.
4. The change of the current with the charge has a symmetric part.

*Changed nothing.* Our solves had bypassed three safety checks, on the distance to the wall, the
size of the triangles at the wall and the sign of the radius, and our report had not said so. The
checker and we ran them on the open mesh and the 75 meshes with a sphere, and all pass. The finer
meshes and larger reservoirs of the preliminary tests were not examined in this way. With a cubic
spline instead of straight lines the undecided error at 0.3 is 0.502 $kT$ by the checker and
0.499 $kT$ by us. The outcome is undecided with either. We corrected our table of the
antisymmetric part of the blockade, which had contained that of the uncharged sphere (0.08 and
0.34% at 0.5 and 0.7). ePNP-NS screens over 0.599 nm and not over the classical Debye length of
0.542 nm, because it reduces the mobility more than the diffusivity. In Henry's function this
makes a difference of 0.3 to 1.2%.

*Not checked:* the other 350 explicit solves on another mesh; the integral in our second
calculation of the charge's effect; the drag in a tube, the test of the reciprocal theorem, the
refinement of the mesh and the doubling of the reservoir, which were read but not repeated; and
the forces against any experiment.

### Spike 4

The checker wrote an estimator of its own from the text of the brief and applied it to the stored
series. All properties of Table 4.2, their standard errors, the lengths, the costs, the shares
and the distortion agree to every printed digit. The scripts of the spike, run again, reproduced
every file of its analysis byte for byte, except the output of a self-test, which was not
repeated. The verdict stands, with ten findings.

1. The failure of the scaled model's transport number at 1 mol/kg depends on the length of the
   blocks. With blocks of 4, 5, 8, 10, 20 and 40 ns it exceeds the target, after two standard
   errors, by 0.036, 0.033, 0.037, 0.033, 0.029 and 0.038, where 0.040 is allowed. With the
   scatter of the replicas the value is 0.052.
2. The outcome for the wall depends on the counting distance (Table C.4j).
3. Our advice on walls had mixed the comparison with the second wall and that with the third.
4. The sentence that the simulations of pores "must not put scaled ions against an unscaled wall"
   claimed too much and was withdrawn.
5. The times at which the two runtimes were lost are known only within limits: 18.7 to 63.6
   minutes after the last call for the first and 18.8 to 36.6 minutes for the second. We had
   written 19 to 37 minutes for both.
6. The calls every 12 minutes are not documented in the repository. The recorded ones are about
   100 minutes apart and up to 132. The statement "usable unattended" needed the second session
   and its five scheduled tasks as well.
7. The larger scatter between the replicas at 0.1 mol/kg is real. The worst case is the
   diffusivity of Na⁺ in the scaled model, with 2.97 times the expected variance and a
   probability of 0.013. Neighbouring blocks are practically uncorrelated.
8. Our conclusions on the friction were too firm. "Between 0.1 and 0.3" holds for the short
   window only. There the friction at 0.1 mol/kg is 3.0 and 5.9 standard errors above zero.
9. The reason that we had given for the small deviation of the dilute box was weak, and we
   replaced it by the size of the correction.
10. The costs are right, with three notes. The speeds come from tests of 60 s on a T4, on which
    no production ran. On the L4 the production at 0.1 mol/kg was about 5% slower than its own
    test. The range of the state point at 0.1 mol/kg begins at 55 hours, close to the limit
    of 50.

*Changed nothing.* Three densities and one percentage in our table were misprinted and have been
corrected. The unsmoothed density of Na⁺ at the second wall has an additional small maximum at
0.215 nm, a twelfth as high as the main one, and a minimum at 0.245 nm, which the smoothing fixed
beforehand removes. The main minimum is flat between 0.55 and 0.60 nm, where $d$ runs from about
0.34 to 0.31. The number of Na⁺ within 0.22 nm of the first wall rises from 10.9 to 11.3 per face
during the 10 ns, so a longer simulation would rather increase the difference. The compensated
share forgets its value within about 1 ns, and the replicas give an error of 0.0105 for $d$ where
the blocks give 0.0123. A slow drift common to all five replicas cannot be excluded.

*Departures from the brief.* A trial of the scripts took the scaled model at 1 mol/kg through
1.2 ns before the tests on water had been evaluated. Its data were discarded, and no window or
tolerance was changed afterwards. A third test run was allowed, each visit executes a line of
code, production ran on the L4, and the budget was raised, all by the rulings of Appendix A. The
calls came from a second session. The G4 was not timed. The tests of speed with two jobs lasted
60 s instead of two minutes. Six tests of speed were disturbed by the trial, and five of them
were repeated. The test of the restart passed at its second attempt, after a mistake in the test
had stopped the first.

*The model that was not run.* For Madrid-2019 the published values at 1 mol/kg are 1.11 and 1.45
× 10⁻⁹ m²/s for the two diffusivities, 10% and 18% below the measured ones, and 1.05 mPa s for
the viscosity, 7% above.

*Not checked:* the simulations themselves; the terms of the force fields and the published values
against their papers; the cause of the missing 19% of the viscosity and of the two losses; the
log of the second session, the author's readings of the account's balance and Google's last list
of runtimes; and whether each analysis was run only once.

### Spike 5a

The checker recomputed 77 comparisons from the stored results without the spike's own scoring
program, wrote the equations of the consistent model out by hand and inserted the stored
solutions, and solved a sample again: the base pore at 0.1 M on levels 2 to 4, and the smoothed
wall on level 3. Every value agreed with the stored one to every digit compared. The verdict
stands, with four findings.

1. The limit of three on the residual flow depends on the mesh. The ratio at 0.1 M is 1.24, 1.23,
   1.45 and 1.79 on levels 1 to 4 and 2.63 on the fifth level that the checker added. At 1 M it
   is 1.34 on the fifth. The residual flow itself falls at every level.
2. The cause is the dielectric term at the sharp rims. The share of the squared unbalanced force
   within 0.05 nm of a rim is 88%, 98.5% and 99.7% with 0.05, 0.025 and 0.0125 nm at the wall.
   The report of the spike had stated that the flow is not concentrated at the rims, which is
   true of the velocity and not of the force that drives it.
3. The lost salt flux is a loss against ePNP-NS and not against a measurement, and the statement
   that the consistent model leaves the current alone does not hold between unequal reservoirs.
4. The criterion on the electrochemical potential tests the Einstein relation more sharply than
   the dielectric term.

In its answer the spike reproduced the fifth level and the shares at the rims, and added the
estimate for the reduced pressure. It also found that the largest cell Péclet number of the
consistent model on the base pore at 0.1 M, which measures how well the mesh resolves the drift
of the ions, rises with refinement from 0.61 to 0.82 and 1.19 on levels 3 to 5, and that it sits
at the *trans* rim.

*Not checked:* the unequal reservoirs, ClyA, the logarithmic variables, the path of Newton
iterations and every bias other than zero were recomputed from stored records and not solved
again. The order of the commits cannot show that no result was looked at before its criterion was
fixed.

### Spike 5b

The checker verified the coefficients at 200 random states with concentrations that differed by
up to three decades, wrote the weak form anew from the correction file without importing nanopnp,
and recomputed the stabilisation from its own formulas. The stored solution of the base pore at
0.1 M and +50 mV satisfied the independent form to $2\times10^{-11}$ of the migration term. With
the consistent model's law instead of the coupled one the misfit was $9\times10^{-4}$ and
$7\times10^{-3}$ for the two ions, and with that of ePNP-NS 0.30 and 0.35. All criteria were
recomputed, and most cases solved again, with the same outcome. The verdict stands, with five
findings.

1. The rescue rests on one configuration, and the crosswind term is erratic near its limit (see
   the discussion).
2. The ratios of the step times are less certain than two digits suggest. The first run of the
   spike had given 1.66 and 1.92 times the consistent model's step on the base pore. Repeated,
   they came out between 1.2 and 1.4, apart from single outliers up to 1.73, and the first
   numbers were withdrawn. The first estimate of the consistent model's share of the extra time,
   39 to 88%, was withdrawn as well. The repetition gives 66 to 70%.
3. The times of the individual steps had not been stored, so the criterion on cost could not be
   recomputed. They have been added since.
4. The stored record of a run on the long pore does not say that the wall distance was supplied.
5. The identifiers under which results are stored change from run to run, because they cover the
   run's duration and, for the extensions, addresses in memory. No number depends on them.

The checker also solved the base pore at 1 M on a fifth mesh. The residual flow of the coupled
model relative to the consistent one is 1.27 there, against 1.25 on the fourth, so the ratio
levels off below the limit of 1.5. The spike's first report had left this open. The supplied wall
distance is exact in the lumen and approximate in the reservoirs, where it is off by up to
0.06 nm close to the wall and 0.19 nm further out. All models share this error. Finally, the
uncertainties of the stabilisation's error were added to the scoring after the coupled model had
run on the base pore, but before it had run on the long pore that they concern.

One observation was made neither by the spike nor by the checker, but while this report was
written. In the stored results at zero bias, stabilisation raises the variation of the potential
of Cl⁻ at 0.1 M on the working mesh from 0.0019 to 0.020 $RT$ in the consistent model and from
0.0014 to 0.021 $RT$ in the coupled one. The criterion of 0.01 $RT$ was set for solutions without
stabilisation, so the verdict stands.

*Not checked:* the path beyond +50 mV, the base pore at 1 M away from zero bias, the error of the
stabilisation at 0.2 nm and with both terms at 0.4 nm, and the third mesh level at zero bias were
recomputed from stored records and not solved again. The load of the machine during the first
timings was not recorded.

### Spike 5c

The checker solved the failing step again, wrote the fluxes and the reaction terms anew from the
data file, repeated the solves for the equilibrium, the path in bias and the limit of fast
reactions, and timed the models once more. The verdicts stand, with seven findings.

1. The margin of the consistent model's cost is thin: a median of 2.83 against the limit of 3,
   and 3.04 for the ratio of the fastest steps. The spike had suggested three times ePNP-NS as an
   acceptance test for the later implementation and withdrew it.
2. The statement that the buffer is not in equilibrium holds for the case run.
3. The scan over the thickness of the membrane does not show that equilibrium is approached (see
   the discussion). The spike had written that "a longer membrane helps slowly", and withdrew it.
4. Some sets of timings had been stored as medians and quartiles only, so their ratios cannot be
   recomputed from the individual repeats. This concerns the further species and the consistent
   model on the working mesh, among others.
5. The number of repeats was raised three times and not once, each time after a set had been
   discarded because of its control. Every criterion was also met by the discarded sets.
6. Two departures from the brief had not been listed. A first run of the buffer model took place
   before its checks, and the reaction terms had not been tested separately. The models did not
   change after that first run. The list of the values of $s$ was written after it, although the
   report had said that it was fixed before any solve.
7. The difference in pH between the two buffer models levels off near 4 × 10⁻⁴, and its cause is
   open.

On the failing step, the checker found the same total of −2.498 × 10⁻⁹ and the same five
iterations without the stop. A step from 10 mM directly to zero passes through −3.3 × 10⁻⁵ and
converges in seven. With reservoirs of a slightly negative total, down to −1 mM, the model still
converges smoothly. The condition number of the matrix is 3.2 × 10⁴ at 10 mM and 3.8 × 10⁴ at 0.1
mM and at zero. A charged acetate tracer in the equations of ePNP-NS overshoots to −1.58 × 10⁻⁹
and a cation to −5.0 × 10⁻¹⁰.

*Not checked:* the regulated wall, the iterative solver, ClyA, the literature behind the
constants, and the acetate-like buffer at positive bias on the path of Q2.

## Appendix E: how the spikes were run

**The procedure.** The spikes were planned, carried out and checked by AI agents under the
direction of the author, who approved every brief but that of Spike 1 and took most of the
decisions quoted in Appendix A. The others were taken by the session that led the spikes, under
the author's delegation, and the author confirmed them afterwards. Every spike started from a
brief with its question, its cases and its criteria. A reviewer who had not written it read the
draft twice before the approval, and the brief was not edited afterwards. A departure from it is
recorded in the spike's report or in a dated ruling. The spike was then carried out by another
agent in a session and on a branch of its own. The checks of the scripts and the preliminary runs
had to be stored before a criterion was measured, each criterion was to be measured once, and
every solve ran on a single processor thread. In Spike 5c some series of timings were invalid
because the machine was busy, and were taken again after their outcome had been seen. No
repetition changed a verdict.

No spike changed the program's tests, data, specification or knowledge base. The only change to
its source code was the repair of the electrode labels in Spike 1, which stayed on the branch of
the spike.

Each result was then given to a further agent, which had taken no part in the work and was told
to try to refute it. Its findings are in Appendix D. The spike's report was amended in a dated
section, which changed no criterion and no stored result.

**Table E.1.** Computing time. A core-hour is one hour of one processor core.

| Spike | Budget | Used by the spike | Used by the check |
|---|---|---|---|
| 1 | 8 core-hours | 1.56 | about 0.8 |
| 2 | 16 core-hours | 22.1 | about 2 |
| 2b | 12 core-hours | 7.00 | about 0.8 |
| 3 | 30 core-hours | about 11.4 | about 1 |
| 4 | 110 hours of a T4 GPU, later 240 compute units | 139.1 compute units, or 78.2 hours of a T4 | no molecular dynamics |
| 5a | 24 core-hours | about 3.6 | about 1.1 |
| 5b | 24 core-hours | about 3.5, and about 0.4 after the check | about 1 |
| 5c | 24 core-hours | 10.0 | under 2 |

Spike 2 exceeded its budget. According to its report the author approved about 20 core-hours and
then 23, which the check could not confirm from the repository. The budget of Spike 4 was first
counted as 132 compute units at the rate of the T4 and raised to 240 by the author. The brief
counts an hour of the faster L4 as 1.5 hours of a T4.

**Table E.2.** The machines of Spike 4.

| Purpose | GPU | Hours | Hours of a T4 | Compute units |
|---|---|---|---|---|
| Tests of the procedure, seven runtimes | T4 | 4.95 | 4.95 | 5.9 |
| Tests of speed | L4 | 0.19 | 0.28 | 0.5 |
| Tests of speed | A100 | 0.07 | 0.32 | 0.5 |
| Production: water, 1 mol/kg, stress, part of 0.1 mol/kg, preparation of the slits | L4 | 22.36 | 33.54 | 61.0 |
| Production: the remainder of 0.1 mol/kg, first and second wall | L4 | 19.62 | 29.43 | 53.6 |
| Production: third wall, large box | L4 | 6.46 | 9.69 | 17.6 |
| Total | | 53.6 | 78.2 | 139.1 |

**Where everything is.** The files of a spike are in
`docs/plans/sessions/future-directions/spikes/<folder>/`. Table E.3 gives the commit of its
report and results. The briefs, the rulings and most of the independent checks (`check.md`) are
on the branch `claude/festive-allen-gqh2w1` at `7c190b1`, the check of Spike 2b at `3c4d132` and
that of Spike 4 at `5c3efe9`.

**Table E.3.** Reports and results. Each branch is named `claude/` followed by the folder.

| Spike | Folder | Commit | Open first |
|---|---|---|---|
| 1 | `spike-1-adjoint` | `3dbeea8` | `report.md`; `results/marks.json`; `results/tables.md` |
| 2 | `spike-2-1d-rom` | `9e12d25` | `report.md`; `results/reference.csv`; `results/rom.csv`; `results/after-check.txt` |
| 2b | `spike-2b-mouth-terms` | `271764f` | `report.md`; `results/scores.md`; `results/recheck.txt` |
| 3 | `spike-3-open-pore-route` | `87110b6` | `report.md`; `results/verdict.json`; `results/marks-landscape.csv` |
| 4 | `spike-4-md-calibration` | `9d404b2` | `report.md`; `results/analysis/` |
| 5a | `spike-5a-consistent-pair` | `b7869d9` | `report.md`; `results/marks.csv`; `results/after-check.csv` |
| 5b | `spike-5b-coupled-flux` | `08427d0` | `report.md`; `results/marks.csv`; `results/after-check-rescue.csv` |
| 5c | `spike-5c-species-buffer-cost` | `542fe70` | `report.md`; the three files `results/marks-*.csv`; `results/buffer/dilute-diagnosis.json` |

The questions of the spikes come from the overview [00-overview.md](../../00-overview.md) and the
replan from [01-project-replan-input.md](../../01-project-replan-input.md). The corrected
statement on the buffer is in
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md). The three
faults of the program are described in `docs/code_reviews/pr1031.md`, `pr1032.md` and `pr1033.md`
on `main`.

## References

- J. L. F. Abascal and C. Vega, "A general purpose model for the condensed phases of water:
  TIP4P/2005", *J. Chem. Phys.* **123**, 234505 (2005), <https://doi.org/10.1063/1.2121687>.
- S. Blazquez, M. M. Conde and C. Vega, "Scaled charges for ions: An improvement but not the
  final word for modeling electrolytes in water", *J. Chem. Phys.* **158**, 054505 (2023),
  <https://doi.org/10.1063/5.0136498>.
- I. Borukhov, D. Andelman and H. Orland, "Steric effects in electrolytes: a modified
  Poisson–Boltzmann equation", *Phys. Rev. Lett.* **79**, 435–438 (1997),
  <https://doi.org/10.1103/PhysRevLett.79.435>.
- E. G. Dutra do Carmo and A. C. Galeão, "Feedback Petrov–Galerkin methods for
  convection-dominated problems", *Comput. Methods Appl. Mech. Eng.* **88**, 1–16 (1991),
  <https://doi.org/10.1016/0045-7825(91)90231-T>.
- K. D. Fong, H. K. Bergstrom, B. D. McCloskey and K. K. Mandadapu, "Transport phenomena in
  electrolyte solutions: Nonequilibrium thermodynamics and statistical mechanics", *AIChE J.*
  **66**, e17091 (2020), <https://doi.org/10.1002/aic.17091>.
- A. C. Galeão and E. G. Dutra do Carmo, "A consistent approximate upwind Petrov–Galerkin method
  for convection-dominated problems", *Comput. Methods Appl. Mech. Eng.* **68**, 83–95 (1988),
  <https://doi.org/10.1016/0045-7825(88)90108-9>.
- P. Gangl, K. Sturm, M. Neunteufel and J. Schöberl, "Fully and semi-automated shape
  differentiation in NGSolve", *Struct. Multidiscip. Optim.* **63**, 1579–1607 (2021),
  <https://doi.org/10.1007/s00158-020-02742-w>.
- M. B. Giles and N. A. Pierce, "An introduction to the adjoint approach to design", *Flow
  Turbul. Combust.* **65**, 393–415 (2000), <https://doi.org/10.1023/A:1011430410075>.
- W. L. Haberman and R. M. Sayre, *Motion of rigid and fluid spheres in stationary and moving
  liquids inside cylindrical tubes*, David Taylor Model Basin Report 1143 (1958),
  <https://dome.mit.edu/handle/1721.3/48988>.
- J. E. Hall, "Access resistance of a small circular pore", *J. Gen. Physiol.* **66**, 531–532
  (1975), <https://doi.org/10.1085/jgp.66.4.531>.
- D. C. Henry, "The cataphoresis of suspended particles. Part I. The equation of cataphoresis",
  *Proc. R. Soc. Lond. A* **133**, 106–129 (1931), <https://doi.org/10.1098/rspa.1931.0133>.
- S. Izadi, R. Anandakrishnan and A. V. Onufriev, "Building water models: A different approach",
  *J. Phys. Chem. Lett.* **5**, 3863–3871 (2014), <https://doi.org/10.1021/jz501780a>.
- L. G. Jackopin and E. Yeager, "Ultrasonic relaxation in aqueous acetic acid solution", *J.
  Acoust. Soc. Am.* **52**, 831–836 (1972), <https://doi.org/10.1121/1.1913185>.
- V. John, A. Linke, C. Merdon, M. Neilan and L. G. Rebholz, "On the divergence constraint in
  mixed finite element methods for incompressible flows", *SIAM Rev.* **59**, 492–544 (2017),
  <https://doi.org/10.1137/15M1047696>.
- R. Kubo, "Statistical-mechanical theory of irreversible processes. I. General theory and simple
  applications to magnetic and conduction problems", *J. Phys. Soc. Jpn.* **12**, 570–586 (1957),
  <https://doi.org/10.1143/JPSJ.12.570>.
- L. D. Landau, E. M. Lifshitz and L. P. Pitaevskii, *Electrodynamics of Continuous Media*, 2nd
  ed. (Pergamon, 1984).
- C. Lee, L. Joly, A. Siria, A.-L. Biance, R. Fulcrand and L. Bocquet, "Large apparent electric
  size of solid-state nanopores due to spatially extended surface conduction", *Nano Lett.*
  **12**, 4037–4044 (2012), <https://doi.org/10.1021/nl301412b>.
- I. Leontyev and A. Stuchebrukhov, "Accounting for electronic polarization in non-polarizable
  force fields", *Phys. Chem. Chem. Phys.* **13**, 2613–2626 (2011),
  <https://doi.org/10.1039/c0cp01971b>.
- W. C. Natzle and C. B. Moore, "Recombination of hydrogen ion (H⁺) and hydroxide in pure liquid
  water", *J. Phys. Chem.* **89**, 2605–2612 (1985), <https://doi.org/10.1021/j100258a035>.
- J. Newman and K. E. Thomas-Alyea, *Electrochemical Systems*, 3rd ed. (Wiley-Interscience,
  2004).
- B. W. Ninham and V. A. Parsegian, "Electrostatic potential between surfaces bearing ionizable
  groups in ionic equilibrium with physiologic saline solution", *J. Theor. Biol.* **31**,
  405–428 (1971), <https://doi.org/10.1016/0022-5193(71)90019-1>.
- H. Ohshima, "A simple expression for Henry's function for the retardation effect in
  electrophoresis of spherical colloidal particles", *J. Colloid Interface Sci.* **168**, 269–271
  (1994), <https://doi.org/10.1006/jcis.1994.1419>.
- L. Onsager, "Reciprocal relations in irreversible processes. I.", *Phys. Rev.* **37**, 405–426
  (1931), <https://doi.org/10.1103/PhysRev.37.405>.
- A. Persat, R. D. Chambers and J. G. Santiago, "Basic principles of electrolyte chemistry for
  microfluidic electrokinetics. Part I: Acid–base equilibria and pH buffers", *Lab Chip* **9**,
  2437–2453 (2009), <https://doi.org/10.1039/b906465f>.
- A. Sengupta, Z. Li, L. F. Song, P. Li and K. M. Merz, "Parameterization of monovalent ions for
  the OPC3, OPC, TIP3P-FB, and TIP4P-FB water models", *J. Chem. Inf. Model.* **61**, 869–880
  (2021), <https://doi.org/10.1021/acs.jcim.0c01390>.
- C. Taylor and P. Hood, "A numerical solution of the Navier–Stokes equations using the finite
  element technique", *Comput. Fluids* **1**, 73–100 (1973),
  <https://doi.org/10.1016/0045-7930(73)90027-3>.
- S. R. S. Varadhan, "On the behavior of the fundamental solution of the heat equation with
  variable coefficients", *Commun. Pure Appl. Math.* **20**, 431–455 (1967),
  <https://doi.org/10.1002/cpa.3160200210>.
- H. L. Weissberg, "End correction for slow viscous flow through long tubes", *Phys. Fluids*
  **5**, 1033–1036 (1962), <https://doi.org/10.1063/1.1724469>.
- K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia and P. Van
  Dorpe, "Accurate modeling of a biological nanopore with an extended continuum framework",
  *Nanoscale* **12**, 16775–16795 (2020), <https://doi.org/10.1039/D0NR03114C>.
- I.-C. Yeh and G. Hummer, "System-size dependence of diffusion coefficients and viscosities from
  molecular dynamics simulations with periodic boundary conditions", *J. Phys. Chem. B* **108**,
  15873–15879 (2004), <https://doi.org/10.1021/jp0477147>.
