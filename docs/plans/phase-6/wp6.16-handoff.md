# WP6.16 hand-off

## Step

Implement, item 5: the prototype is committed on its branch and the trial is handed back as a `RUN`. Items 1 to 4
are landed (`82f547d`); items 5 and 6 remain.

## Done

- `a63c036` `chore: prototype, the flow in 3D`, on the local branch `prototype/wp6.16-flow-3d`, forked from
  `82f547d`; not pushed. It adds `prototype/flow_3d.py` alone and touches no `src/`.
- `docs: WP6.16 hand-off, implement`: this note, on the package branch.

## Measured

In the foreground, one thread, *Grounding*'s machine, each child run alone (`flow_3d.py child ...`):

- `solve small 2.5 1.0`: 2,939 tetrahedra, 30,136 unknowns, 6 Newton, least damping 0.2, GMRES 34 to 41 a
  step, solve 15.5 s, peak 0.37 GiB, `I` 4.4861 × 10⁻¹⁰ A, `Q_EOF` 5.751 × 10⁻²⁰ m³/s, `t₊` 0.4245, routes
  9.2 × 10⁻¹⁶: *Grounding*'s row.
- `flat`: 55,398 unknowns, 6 Newton, solve 6.6 s, `I` 4.4484 × 10⁻¹⁰, `Q_EOF` 6.076 × 10⁻²⁰: *Grounding*'s row.
- The list, on the small pore at 2.5 and 1.0, a first run:
  - a cold step, no stabilisation: assembly 0.78 s, tables 0.42 s, GMRES 1.40 s and 34 iterations, the free
    residual 57.0 to 0.45;
  - with `stabilisation="reference"`: runs; assembly 5.7 s, 32 iterations, 57.0 to 0.72;
  - `wall_distance(mesh, "wall", order=2)`: runs, and is wrong where the wall's mesh is coarse. Against 2, 1, 0.5
    and 1 nm at (0, 0), (1, 0), (1.5, 0), (0, 1) on the mid-plane: wall 1.0 gives 4.86, 1.57, −0.20, 2.28;
    wall 0.5 gives 2.74, 1.03, 0.47, 1.05; wall 0.25 gives 1.60, 0.94, 0.47, 0.93; the 2D twin at 0.125 gives
    1.86, 1.00, 0.50. It converges with the wall's size: a resolution limit (the diffusion length is 0.2 nm),
    not a fault of the dimension;
  - `epnp-ns` with that distance, at wall 1.0: converges in 6 Newton, but its solve takes 175 s, eleven times
    `pnp-ns`'s; `I` 2.465 × 10⁻¹⁰, `Q_EOF` 3.551 × 10⁻²⁰, on the wrong distance above;
  - `pressure_constraint=True`: 30,137 unknowns, 6 Newton, 12.8 s, `I` 4.4941 × 10⁻¹⁰, `Q_EOF` 5.747 × 10⁻²⁰.

## Decided

- The list holds two probes beyond the plan's three: a cold step without stabilisation, the reference for the
  stabilised one, and the wall distance sampled on three 3D meshes and the 2D twin, so that the price can tell
  a resolution limit from a fault of the dimension.
- `epnp-ns`'s cost is its assembly of the corrections; the run's `epnp-ns` entry is on the coarse wall, so the
  Outcome prices it with the distance's wall size above.

## Open

None.

## Next

1. Read `.claude/workflow/helper.md`, this note, `.claude/skills/np-implement/SKILL.md` with `wp.md`, and
   [the plan](wp6.16-ver-17-on-a-3d-mesh.md), item 5. Work on `ccr-c673cc9f-c36jx2`, the head of PR #640.
2. First command, once, before any commit: `git push -u origin prototype/wp6.16-flow-3d`. Refused for want of a
   stamp: hand back the gate on the prototype as a `RUN`. Refused by `origin`: the plan's bundle and an `ASK`.
3. Write item 5's Outcome from `.git/wp6.16/flow.log`, one JSON line a child after the machine's: each child's
   row, the machine, `a63c036`, the list (with *Measured* above where the log lacks a number) and the price in
   §8.3's units; check `git ls-remote origin refs/heads/prototype/wp6.16-flow-3d` prints `a63c036…`; tick item 5
   and commit. Then item 6.
