# WP6.17 hand-off

## Step

Plan, between its two helpers (§8.2.56 BF2): the author answered one question with a question, so the round is
asked again and no ruling is recorded yet. The planning model is Fable 5.2 at high effort (BF9).

## Done

- `93eca09` `docs: WP6.17 plan draft`: [the draft](wp6.17-the-installed-packages.md), on the code at `b274836`.
- `docs: WP6.17 hand-off, the round asked again`: the draft's D4 and D6 rows and their *Grounding*; a line in
  `.claude/workflow/author.md`.

## Measured

- `tests/tier2/test_access_conductance.py`: 8.14 s for VER-17's two solves, one thread.
- Appendix A: 88 rows, 9 `IF-`, 49 `FR-`, 16 `QR-`, 14 `CON-`; none for a `PHY-` or `NUM-` clause.
- `physics/coupled.py`: 15 `KernelTerm` records over 9 clauses; §7's tables name 4 of the 9 in a `VER-` row.

## Decided

- The author's answers, 30 November 2026. Question 1, a script: "What are the consequences (good and bad) of
  either options?", which rules nothing. Question 2, the mark: "Added terms only (Recommended)".
- Question 2's answer is not recorded yet. The draft's reason for it was wrong: Appendix A traces no shipped term
  to a test. It is put back once with that fact; the author's second answer is the ruling.
- Under "packages only", the plan adds a two-file package to copy to the guide, and, under "added terms only",
  an open item `REV-6.17-2`: no table maps a shipped term to the test that verifies it.
- `author.md`'s preview gains **You lose or risk**, the kind of context the author asked for.
- The draft's D1, D2, D3, D5 and D7 are the plan's. Open decision 23 is not asked here.

## Open

1. "May a script add a physics model or a solver to the program without being installed as a Python package?"
   Options: "Installed packages only (Recommended)"; "Scripts too, by one call".
2. "Which terms of the equations carry the 'unverified' mark? You chose 'Added terms only'; does it stand on the
   corrected fact?" Options: "Keep: added terms only (Recommended)"; "Change: every term".

## Next

Read [the draft](wp6.17-the-installed-packages.md), then `.claude/skills/np-plan/wp.md` from *What to write* and
`.claude/skills/np-plan/rulings.md`. If an answer is again a question, answer it and hand back `ASK`. With two
rulings:

1. Write `specification/history/wp6.17-the-installed-packages.md` with `RUL-6.17-1` (a script) and `RUL-6.17-2`
   (the mark), and `wp6.17-the-installed-packages.holds.yaml` beside it. `index.md` and `holds-now.yaml` take no
   line (§8.2.67 BQ9). The round's paragraph says that both were asked twice, and why. Amend §5.5's NOTE in the
   same commit, and set open decision 24 in `phase-6-library-foundations.md`.
2. Rewrite D4 and D6 as ruled, and trim *Grounding*'s D4 to the ruled option. If scripts are ruled in, ground
   `nanopnp.extend`: the origin of a registration with no distribution, and a second call under one name. If every
   term is ruled, work out each of the 15 records' case from `tests/tier2/` and §7.3; no table holds it.
3. Ground what the draft leaves: VER-85's case text (`tests/tier1/test_model_interface.py:case_text`;
   `examples/02-charged-pore/classical.case.yaml`, 1 M, 25 mV, `solid_permittivities: {membrane: 2.0}`,
   `numerics.continuation: none`); where the current is read from a run directory;
   `gui/web/physics_tools.py:draw_equations`; `docs/scripts/generate.py:main` and `mkdocs.yml`; the layout of
   `inputs.extensions` and of `nanopnp env`'s lines; the functions each door digests.
4. Write VER-85's row in `specification/07-verification/03-tier-2.md` and Appendix A's rows, the rest of the plan,
   and the open items `docs/project/review/REV-6.17-1.md`, the doors left out (D1), and `REV-6.17-2` if it holds.
5. Replace the In brief and the Position of `docs/plans/phase-6/current.md`.
6. Run *The self-check* of `.claude/skills/np-plan/review.md`, commit `docs: WP6.17 implementation plan`, open
   the PR `docs: plan WP6.17: the installed packages`, and hand back `DONE` with the manager's summary.

Commands: `uv run .claude/scripts/clause.py QR-14 FR-25 --no-history`;
`uv run .claude/scripts/decisions.py --check`.
