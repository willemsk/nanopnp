WP7.09: the model's open terms (PHY-07; PHY-20; PHY-23; NUM-04; NUM-28; VER-18; VER-22; VER-62; VER-80;
RUL-7.09-1 to RUL-7.09-3; REV-223; REV-224; REV-230; REV-255; REV-257). The
[plan](../docs/plans/phase-7/wp7.09-the-models-open-terms.md) records the work.

- **Added** (schema): `physics.density_continuity`, off by default, adds PHY-07's `u·∇ϱ` to the flow's continuity
  row, so that it reads `∇·(ϱu) = 0`. It requires `physics.flow` and `physics.variable_density`, is a deviation in
  the manifest when on, and while off moves no case hash and no model option. Measured on the five frozen ClyA
  cases and example 02's charged pore, it moves no compared quantity by 10⁻³: the largest change is the flow
  rate's, 2.25 × 10⁻⁴ (NUM-04's NOTE). VER-18 gains a manufactured solution with a varying density and the term
  on, and VER-80 the walk `guard-density-continuity`.
- **Fixed** (NUM-28): the force on an analyte subtracts the work of the pore's fixed charge in the electrolyte,
  `−ρ_pore ∇φ`, beside the body force's and the dielectric force's. VER-22 gains a case with a charge in the fluid.
- **Fixed** (PHY-20, PHY-23): the solid permittivity of the dielectric blend is continuous in the electrolyte, each
  vertex holding the nearest solid's value, and `∇ε_r` carries `χ ∇ε_p`. The solve's algorithm revision moves to
  2; VER-62's `2wcd-shell` is re-pinned, its largest move 1.25 × 10⁻⁴.
- **Fixed** (workbench): Equations writes a property whose correction is none as `X⁰`, leaves out a term it
  empties and lists it as adding nothing, writes PHY-21's record where no corrected property is read, so
  `epnp-ns` with all five none reads as `pnp-ns`, and writes the ionic strength `I` under that driver.
  `physics.terms.Written` gains `declared`.
- **Fixed** (data): the comments of `willems2020_nacl.yaml` count six transcription traps, cite the thesis's
  eq. 5.23, place the `0.62e1` notation in the COMSOL report and give the wall offset's rationale as the
  knowledge base does. The file's bytes key stage 8, so every stored solve's key moves.
