# WP7.10 hand-off

## Step

Implement, second helper: items 1 to 7 and 9 done and ticked. Item 8, the guides, is handed back as `WORKER`
(general-purpose on Sonnet, high effort). Then *Finishing* (`.claude/skills/np-implement/finish.md`) and the
package's PR, which is not open.

## Done

- First helper: `37018cde`, `2575ff15`, `26b836b8`, `e989ccfb`, `7fdebff8` (items 1 to 5) and their ticks.
- `089661b2 test: VER-95, the reversal potential and the slope against Planck (WP7.10 item 7)`
- `6c128186 docs: Planck's limit and the reversal potential, measured (WP7.10 item 9)`
- The ticks, `a10da499` and `5a26a2a1`; this note.

## Measured

- For the PR's **Measured**: `Measured (plan): 1 session, 3 sub-agents, 0.9 agent hours, 6 touches; claude-opus-5-5
  0.26 M out, 41 M cached`; `Measured (implement): 1 session, 1 sub-agent, 0.6 agent hours, 0 touches;
  claude-opus-5-5 0.08 M out, 21 M cached` (the first helper); `Reading (agent-a699819f082fa20a9, np-implement wp
  7.10, first window): 9,024 words of project text before the first edit (instructions 3,494; records 3,611;
  CLAUDE.md 1,919); code 0; commands 1,424; 13,756 tokens at the start, 50,583 at the edit`. This helper: no
  sub-agents.
- `tests/tier2/test_reversal_potential.py`: 6 tests in 6.7 s; its numbers are item 7's Outcome.
- `E_rev`'s deviation at 1 and 3 M: −3.0107 × 10⁻⁴ of the junction's at membrane `ε` 2, −3.3309 × 10⁻⁴ at 3.2.

## Decided

- Item 7 found the Grounding's −3.011 × 10⁻⁴ measured with VER-17's membrane at `ε` 2; `Case.cylinder` takes the
  parameter file's 3.2. VER-95's NOTE (`specification/07-verification/03-tier-2.md`) and the Grounding now say so,
  in item 7's commit; no tolerance moved.
- Item 9 was done before item 8, which it does not depend on. Its concept is
  `knowledge/02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md`, with a pointer from
  concept 6 and `knowledge/log.d/2026-12-04-wp7.10.md`.

## Open

None.

## Next

The worker's reply names its commit. Run item 8's check, `uv run just docs`, in the foreground if it ends within
about 4 minutes; on a pass tick item 8 (`docs: tick WP7.10 item 8`) in
`docs/plans/phase-7/wp7.10-unequal-reservoirs.md`; on a failure revert the worker's commit and hand back
`WORKER` once more. Then read `.claude/skills/np-implement/finish.md` and run *Finishing*.
