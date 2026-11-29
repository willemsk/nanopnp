# WP6.16 hand-off

## Step

Plan, done: the ruling is recorded, the plan is committed as the implementation plan and its pull request is open.
The implementation starts at item 1 once the author approves.

## Done

- `86aba39` `docs: WP6.16 implementation plan`: [the plan](wp6.16-ver-17-on-a-3d-mesh.md) with D5 ruled; the record
  `specification/history/66-wp616s-plan-the-coarse-3d-pore-on-every-push.md` with its lines in the index and
  `holds-now.yaml`; the Phase 6 plan's WP6.16 entry, open decision 22, criterion 14 and its record; the decisions
  page, the indexes, `mkdocs.yml` and `docs/plans/current.md`.
- `docs: WP6.16 hand-off, plan`: this note, and the pull request's number in `current.md`.
- [PR #640](https://github.com/willemsk/nanopnp/pull/640), `feat: WP6.16 — VER-17 on a 3D mesh, and the flow in 3D
  priced`, head `ccr-c673cc9f-c36jx2`, base `main`, opened on the draft's push.

## Measured

- The plan's words: 3,764 in all, 1,636 outside *Grounding* and *Implementation details*, 1,094 in
  *Implementation details*, 269 in the In brief. The caps with their 10 %: 3,850, 1,650, 1,100 and 275.
- `docs/plans/current.md`: 700 words, its limit.
- `uv run just docs` on `86aba39`: passed, 17 s.
- The planning numbers are in the plan's *Grounding*; none is new in this step.

## Decided

- The author's answer to "How large should the 3D pore test be that runs on every push?", relayed by the main
  session: "Coarse every push, planned nightly". It is §8.2.66 BP1 and the plan's D5.
- The planned mesh carries `slow`, not `nightly`: §7.6 runs `slow` each night on the three platforms and before a
  release, which is what the answer names, and `nightly` is for walks of the pipeline.
- One test, parametrised: `[coarse]` at `R/6` with no marker, `[planned]` at `R/12` with the marker on its
  parameter. `tests/conftest.py` reads a parameter's marker.
- The whole file under `--slow` takes about 95 s, so item 3 runs it in the foreground and hands back no `RUN`.
- The plan's commit amends no clause. VER-84's row and NOTE, NUM-27's NOTE, CON-01's NOTE and Appendix A's row go
  with items 2 and 3; item 6 sets BP1's line in `holds-now.yaml` to VER-84.
- NUM-21's NOTE and `knowledge/06-numerics-fem/06-linear-solvers.md` §6.2 say what a 3D benchmark on every push
  needs, 4 GiB and 10 s a step. They stand: they state the marks, not the mesh that runs.
- The pull request's title is the package's, with the em dash, so that the core's search finds it.
- The self-check found nothing that outlives this step. The plan's Verification row 3 held what a bullet of item 1
  repeated, and the bullet went, for the cap.

## Open

None. The plan waits for the author's approval. After the package the author rules whether the flow in 3D is built,
on the trial's price (the Phase 6 plan's open decision 23).

## Next

For the first helper of `/np-implement wp 6.16`, once the author approves:

1. Read `.claude/workflow/helper.md`, this note, `.claude/skills/np-implement/SKILL.md` with its level's file, and
   [the plan](wp6.16-ver-17-on-a-3d-mesh.md). Work on `ccr-c673cc9f-c36jx2`, the head of PR #640.
2. Start at item 1, the gates' sampler: read `src/nanopnp/numerics/gates.py` and
   `src/nanopnp/numerics/measures.py`, make the edits of *Implementation details*, item 1, write Verification's
   rows 1 to 3, and run
   `uv run pytest tests/tier1/test_gates.py tests/tier1/test_measures.py tests/tier1/test_wall_distance.py tests/tier1/test_qoi.py -q`.
3. Commit the item, tick it, and hand back with `land: yes`.
