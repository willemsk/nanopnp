# WP6.16 hand-off

## Step

Plan, first helper done: the draft is written and grounded, and D5 is put to the author. The second helper
records the ruling, finishes the plan and opens the pull request.

## Done

- `e1cb05f` `docs: WP6.16 plan draft`: [the draft](wp6.16-ver-17-on-a-3d-mesh.md), complete in every section, with
  `docs/plans/index.md` and `docs/project/decisions.md` as the two scripts wrote them.
- `docs: WP6.16 hand-off, plan`: this note.

## Measured

Every number is in the draft's *Grounding*. The ones the question rests on, VER-17's pore in 3D, one thread:

- `R/12`, 212,466 unknowns: the whole test 60.4 s, a peak of 1.14 GiB, 0.194 % from the closed form.
- `R/6`, 85,317 unknowns: 19.4 s, 0.49 GiB, 0.194 %.
- The gates' sampler: 15.4 s of the 52.8 s solve at `R/12`.

The draft's word counts: 3,670 in all, 1,610 outside *Grounding* and *Implementation details*, 1,066 in
*Implementation details*, 275 in the In brief.

## Decided

- The author chose the planning model at the stage's start: Fable 5.2 at high effort.
- D1 to D4 and D6 are the plan's, each with its reason in the draft. Only D5 is the author's: the phase plan
  registered the planned mesh on every push expecting under a minute, and the test takes 60 s.
- The planning scripts are uncommitted and are not needed again: the draft holds their numbers and the trial's
  exact children.
- No spec text is amended by the plan's commit. VER-84's row and NOTE, CON-01's NOTE, Appendix A's row and
  NUM-27's NOTE go with items 2 and 3, their text in *Implementation details*.

## Open

One question, handed back as `ASK`:

> How large should the 3D pore test be that runs on every push?

Its options: (a) the planned mesh on every push, recommended; (b) the coarse mesh on every push and the
planned one nightly; (c) the coarse mesh alone.

## Next

1. Read this note, then the draft, then `.claude/skills/np-plan/wp.md` from *Finishing* and
   `.claude/skills/np-plan/rulings.md`, *Where the rulings are written*.
2. Record the author's answer as a ruling: a new record `specification/history/66-<slug>.md`, §8.2.66, its row
   BP1 in the author's words, with its line in `holds-now.yaml` and the history's index, as `rulings.md` says.
3. In the draft: D5's row becomes the choice, ending "ruled by the author (§8.2.66 BP1)"; the status line
   becomes **Status: planned, not started**; *Open questions* becomes "None."; the In brief's **Your call**
   becomes the approval, with the flow's ruling after the package.
   - (a): nothing else moves.
   - (b): item 3's test is parametrised over `R/6` and `R/12`, the second marked `slow`; VER-84's row names
     both meshes, and its NOTE's last sentence says which runs when; the In brief's cost becomes 20 seconds a
     push; *Verification* row 7 and the command gain `--slow` for the marked case.
   - (c): `50.0 / 6.0` in item 3; VER-84's row reads `R/6`; its NOTE's last sentence becomes that the
     planned mesh's solve is WP6.15's measure; the In brief's cost becomes 20 seconds.
4. Amend the Phase 6 plan: the WP6.16 entry links the plan, the status line names this amendment, open
   decision 22 gains the 60 s and the ruling, and *What the author supplies* gains the ruling's row. Update
   `docs/plans/current.md` within its 700 words.
5. Run *The self-check* of `.claude/skills/np-plan/review.md`, then
   `uv run .claude/scripts/decisions.py` and `uv run .claude/scripts/index_records.py`.
6. Commit `docs: WP6.16 implementation plan`, open the pull request by `.claude/workflow/finish.md`'s *PR
   contract* once `origin/ccr-c673cc9f-c36jx2` holds the draft, and hand back `DONE` with the manager's
   summary.
