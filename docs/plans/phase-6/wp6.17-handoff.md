# WP6.17 hand-off

## Step

Plan, first of its two helpers (§8.2.56 BF2): the draft is committed with its *Decisions* and *Grounding*, and
two decisions are with the author. The author chose the planning model: Fable 5.2 at high effort (BF9).

## Done

- `93eca09` `docs: WP6.17 plan draft`: [the draft](wp6.17-the-installed-packages.md), on the code at `b274836`.

## Measured

- `tests/tier2/test_access_conductance.py`: 8.14 s for VER-17's two solves, `R` 50 and 100 nm, one thread.
- A folder on `PYTHONPATH` with a module and a `.dist-info` holding `METADATA` and `entry_points.txt`: found in
  a fresh process by `importlib.metadata.entry_points(group="nanopnp.extensions")`, with the distribution's name
  and version `1.2.3`; `direct_url.json` absent.

## Decided

- The draft's D1, D2, D3, D5 and D7 are the plan's; D4 and D6 wait for the author.
- Open decision 23, the flow in 3D, is not asked here: nothing in this package reads it.
- The fixture distribution is written into a temporary folder by the test, never committed as a `.dist-info`,
  so that no other test's process can find it.
- The fixture's term scales the migration drift, because an uncharged pore's conductance is then 1.5 times
  VER-17's closed form: the test reuses VER-17's helpers and its 2 %.

## Open

The two questions handed back, as the hand-back's JSON holds them:

1. "May a script add a physics model or a solver to the program without being installed as a Python package?"
   Options: "Installed packages only (Recommended)"; "Scripts too, by one call".
2. "Which terms of the equations carry the 'unverified' mark?" Options: "Added terms only (Recommended)";
   "Every term".

## Next

Read [the draft](wp6.17-the-installed-packages.md), then `.claude/skills/np-plan/wp.md` from *What to write* and
`.claude/skills/np-plan/rulings.md`. With the author's two answers:

1. Record the rulings in `specification/history/wp6.17-the-installed-packages.md`, with its lines in
   `specification/history/index.md` and `holds-now.yaml`, and set open decision 24 in
   `phase-6-library-foundations.md`.
2. Rewrite D4 and D6 as ruled. If scripts are ruled in, ground `nanopnp.extend`: the origin of a registration
   with no distribution, and `pipeline/extension.py:code_digest`. If every term is ruled, read Appendix A's rows
   for PHY-03, PHY-04, PHY-05, PHY-07, PHY-08, PHY-10, PHY-23, NUM-04 and NUM-11 and write the table of the 18
   shipped terms and their cases into *Implementation details*.
3. Ground what the draft leaves: the exact case text of VER-85 (`tests/tier1/test_model_interface.py:case_text`
   and the `corrections: none` block of `examples/02-charged-pore/classical.case.yaml`, 1 M, 25 mV,
   `solid_permittivities: {membrane: 2.0}`, `numerics.continuation: none`); where the QoI's current is read
   from a run directory; `gui/web/physics_tools.py:draw_equations` for the mark; `docs/scripts/generate.py:main`
   and `mkdocs.yml` for the reference page; the layout of `inputs.extensions` and of `nanopnp env`'s lines; the
   functions each door digests.
4. Write VER-85's row in `specification/07-verification/03-tier-2.md` and Appendix A's rows, the rest of the
   plan (*In brief*, *Implementation details*, *Work items* with executors and a checkpoint, *Verification*), and
   the open item `docs/project/review/REV-6.17-1.md` for the doors left out (D1).
5. Replace the In brief and the Position of `docs/plans/phase-6/current.md`.
6. Run *The self-check* of `.claude/skills/np-plan/review.md`, commit `docs: WP6.17 implementation plan`, open
   the PR `docs: plan WP6.17: the installed packages` if `origin/<head>` exists, and hand back `DONE` with the
   manager's summary.

Commands: `uv run .claude/scripts/clause.py QR-14 FR-25 --no-history`;
`uv run .claude/scripts/decisions.py --check`.
