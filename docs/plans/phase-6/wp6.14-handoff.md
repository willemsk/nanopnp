# WP6.14 hand-off

## Step

Implement: items 1 and 2 done. The measure missed D5's marks at the registered mesh. The `ASK` of D6 went to
the author. Item 3 waits on the ruling.

## Done

- `51386fe` feat: the pore's 3D mesh, gated on its tetrahedra (item 1).
- `c75e11c` docs: WP6.14 item 2, the measure's outcome (the Outcome table under item 2).
- This commit: docs: WP6.14 hand-off, implement (the tick of item 2, the plan's status line, `docs/plans/current.md`).
- PR #234's body still says "to come with item 1" under *Identifiers discharged* and *Specification changes*.

## Measured

The plan's Outcome under item 2 holds the table. The run's log is `/home/user/nanopnp/.git/wp6.14/measure.log`.
It ended `exit 0`, with no child killed.

## Decided

- The author approved the plan as written.
- The inverted-tetrahedron diagnostic says "flat or wound against the mesher's vertex order". It makes no volume
  claim.
- The recommendation follows D6 to the letter: the first rung that met both marks, `R/6`. The question names its
  margin, 0.02 s on this machine, as what would change it.

## Open

The question handed back, verbatim:

> The plan set two limits before any run, so that the 3D pore's conductance check can run on every change: at most
> 4 GB of memory, and at most 10 seconds for each solver step. On the planned mesh one step took 6.0 GB and
> 51 seconds, so it misses both. Three coarser meshes were then measured. Only the coarsest met both, and its time
> was 9.98 s. The limits stand (Phase 6 criterion 14; D5, D6). How should the 3D check go?
>
> | Mesh | Unknowns | Memory | Step |
> |---|---|---|---|
> | planned, R/12 | 212,466 | 6.00 GB | 51.5 s |
> | R/10 | 147,927 | 3.74 GB | 27.3 s |
> | R/8 | 98,250 | 1.82 GB | 11.9 s |
> | R/6 | 85,317 | 1.71 GB | 9.98 s |

The options were: the coarser mesh `R/6` on every push (recommended); `slow` at `R/10`; another solver
(NUM-22); the benchmark stops at its mesh.

## Next

1. Record the answer as `.claude/skills/np-plan/rulings.md` says. It goes in item 3's commit, under item 2's
   Outcome in `docs/plans/phase-6/wp6.14-the-pores-3d-mesh.md` and in the Phase 6 plan's *What the author
   supplies* and open decision 22. A deferred answer is a `REV` row for WP6.15's plan.
2. Do item 3 as the plan's *Implementation details* says, and use the Outcome's table for knowledge §6.2.
3. Bring PR #234's body to the tree with `gh pr edit 234 --body-file <file>`, then hand back with `land: yes`.
