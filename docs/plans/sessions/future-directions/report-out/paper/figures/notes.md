# Notes on the figures, for their captions

**Status:** the builder's facts that a caption may need and that the drawing alone does not show.
The captions themselves are the writer's, in `report.md` and `figures.md`. How each figure is made
is in [the scripts' README](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/paper/scripts/README.md).

## Common ground

- **G1.** Both panels are to scale. The minus signs stand for the wall's uniform charge, and their
  number means nothing. The membrane's flat faces have none, because they carry no charge.
- **G2.** The whole domain has 2,890 triangles, 1,289 of them in the membrane. The square in (a) is
  the window of (b). The mesh is the same at both concentrations.
- **G3.** Both concentrations are relative to their bulk value: Na⁺ on a logarithmic scale from 1 to
  10, and Cl⁻ on a linear one from 0 to 1. One scale serves both salts in each column. The velocity is
  positive towards *cis*. The left halves mirror the right. The solves return 0.0771 nA and
  0.460 nm³/ns at 0.1 M, and 0.514 nA and 0.399 nm³/ns at 1 M.

## Spikes 1 to 3

- **1-a.** The displacements in (a) are drawn at 0.7 nm, and the constriction in (c) at 0.6 nm. The
  spike takes the gradient at zero. Its parameter for the constriction moves the wall outwards where
  it is positive, and both panels draw a negative one. The dashed line in (c) is the wall before.
- **2-a.** The first pore of (b) is the narrowest and thinnest of the first study. The second has the
  widest radius of both studies. The third has the thickest membrane, and comes from the 48 pores
  beyond the first study's ranges.
- **2-b.** All three panels show one pore: radius 1 nm, thickness 6 nm, −0.1 C/m² and 0.01 M, the last
  frame of A2-1. The zigzags are symbols, and only the bars below are in proportion. A bar shows the
  path of Na⁺, or of both ions for the single series. Cl⁻ is left out, because it meets 7,000 to
  9,200 GΩ in the lumen. The conductances are 0.090, 0.219 and 0.186 nS, and 0.221 nS in the 2D
  reference.
- **3-a.** Panel (a) shows the sphere of ratio 0.3. The mesh of (c) has 5,502 triangles. The Debye
  length, 0.54 nm at 0.3 M, is the one that the spike's report gives.
- **3-b.** The colour is the axial velocity in mm/s, for the ratio 0.3 at the centre of the pore and
  +50 mV. In (a) the electrical force is −1.71 pN and the viscous one +1.53 pN. The left halves mirror
  the right.

## Spike 4

All coordinates are the committed ends of the equilibrations, from which production started.

- **4-a.** The projection is parallel, so the scale bar holds for all three boxes. Of the water, only
  the molecules within 1.6 nm of a visible face are drawn. An ion shows through the water in front of
  it, more faintly the deeper it lies. The ions' drawn radii are 0.115 and 0.180 nm.
- **4-b.** A shell reaches to the first minimum of the ion–oxygen distribution over the 200 ns of
  production: 0.29 nm for Na⁺ and 0.355 nm for Cl⁻. The enlarged ions have 4 and 5 waters, the
  commonest numbers in this frame. The averages over production are 4.4 and 5.3. The line in (b) and
  in (c) is the distance to one oxygen of the shell, 0.21 and 0.31 nm. On the page this box can be
  turned.
- **4-c.** Panel (a) holds the wall with 18 sites of −1 e: 7,508 waters, 68 Na⁺ and 20 Cl⁻. It shows
  the water of the nearest 1.6 nm and all the ions. Both panels are shifted along the periodic plane,
  so that no charged site stands on an edge. The upper slab is the lower one, repeated by the box's
  period.
- **4-d.** Both rows are to scale, each with its own bar. The circles below touch where the
  Lennard-Jones energy of the ion and water's oxygen is zero. Madrid-Transport gives that distance
  pair by pair, and for OPC it is the mean of the two own diameters.
- **4-e.** The ion is Na⁺ at 1 mol/kg in the scaled model. The line is fitted to the average of 100
  blocks of 2 ns, and the pale lines are ten of them. The slope gives 1.12 and the correction for the
  finite box adds 0.20. The sum is 1.32 ± 0.01 × 10⁻⁹ m²/s, with two standard errors.

## Spike 5

- **5a-a.** The curves are taken at 0.1 M and zero bias, at the lumen's centre. The blended
  permittivity has a small step at 2 nm, which is the program's own: on the membrane's side it blends
  towards ion-free water, at 78.15, and on the electrolyte's side towards about 72.
- **5a-b.** The model is the consistent one, with 0.025 nm at the wall, 0.1 M and zero bias. The colour
  is the size of the force in the solve's own unit, on one logarithmic scale. The facets are the
  mesh's. The shares, 98.5 % and 15 %, count both rims of the pore, and the map shows one.
- **5b-a.** The coarse curve is the iterate that the positivity check refused, and not a solution. It
  is drawn 5.46 nm below the pore's centre, where Cl⁻ is lowest: −7.25 mol/m³, or −1.5 % of its bulk
  value. The fine curve is a converged solution at the same height, charge and bias, with 5.6 % at
  the wall.
- **5b-b.** The drawing is a schematic, apart from the 26 %. That is the friction's share of the bulk
  resistance at 1 M in the stand-in from the fits of ePNP-NS. At 0.1 M it is 13 %.
- **5c-a.** The drawing is a schematic. The charges of the acid and its base are left out, as in the
  text.

## The figures and animations kept from the present report

- No drawn value changed. The labels have the plain names. The colours of the models changed, so that
  purple and orange mean Na⁺ and Cl⁻ alone.
- **S5a-2** shows 0.1 M and 1 M side by side.
- **S1-2** gives the difference by a quadratic fit and, for the thickness, by a cubic one as well.
- **A1-1, A2-1, A5b-1 and A5c-1** play on the page. Their files here hold three frames each.
