# WP7.11 hand-off

## Step

Implement, finished: items 1 to 10 ticked, both plans and the stream's page say delivered, the package's pull request
is open. The ship is next.

## Done

- `ab27a6c` docs: the polar hydrogens' aliasing measured on 2WCD (WP7.11 item 9).
- `a2986d4` docs: close REV-182 and the package's review items (WP7.11 item 10).
- `7835a19` docs: WP7.11 delivered in its plans.
- This note's commit, `docs: WP7.11 hand-off, implement done`.
- PR #724, `feat: WP7.11 — the tolerances argued and the exports`, opened against `main`.

## Measured

- D9's `RUN`: 1 passed in 952 s; profile moved 0.0408 nm protonated, 0.0297 nm as loaded, excess 0.0110 nm against
  0.020 nm.
- Plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches. Implement: 1 session, 4 sub-agents, 0.8 agent hours,
  0 touches.

## Decided

- REV-182's **Fixed** paragraph says the protonated default stands at 0.05 nm.
- The PR's Verification leaves the strict documentation build unticked: no session ran it by hand; the land runs it.
- The merge takes `v0.8.0-alpha.12` if it is the first after `v0.8.0-alpha.11`.

## Open

None.

## Next

Run `/np-ship wp 7.11` on PR #724 (`.claude/skills/np-ship/SKILL.md`), on Sonnet 5.5 at medium effort; the author
opens item 7's three exported files in ParaView before the merge (RUL-7.11-3; REV-285).
