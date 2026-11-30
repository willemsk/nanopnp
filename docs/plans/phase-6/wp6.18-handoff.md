# WP6.18 hand-off

## Step

Implement, done: items 1 to 5 of [the plan](wp6.18-the-flow-in-3d.md) are ticked and the package's PR is open,
[#658](https://github.com/willemsk/nanopnp/pull/658), `feat: WP6.18 — the flow in 3D`. Next is the ship.

## Done

- `94c2f2f` `docs: the records of the flow in 3D (WP6.18 item 5)`; `274d801` `docs: tick WP6.18 item 5`.
- Items 1 to 4: `96f7bb0`, `6fee488`, `73faa68`, `0d87e21` and their ticks, landed at `1ab70a5`.

## Measured

- The PR's **Measured** holds every number: the plan's and the implement's `usage.py` lines, both reading lines,
  VER-86's and VER-87's results. `[fine]`'s log: `/home/user/nanopnp/.git/wp6.18/slow.log`, `1 passed in 223.88s`.
- `uv run just docs`: passed at item 5.

## Decided

- VER-86's NOTE now says "Measured:" (not "at the plan"), adds the thin pressure's 4.1 × 10⁻⁴ as the least headroom
  and the times, 1 s and 16 s. VER-87's NOTE gains each quantity's build difference, the Newton count, the routes
  within 3 × 10⁻¹⁵, and the times 55 s, 213 s and the twin's 11 s.
- The knowledge page marks the flow's footprint in the ions' currents, the transverse floor and the tube's length
  as "measured at the plan, not tested"; only the two benchmarks are `[tested: ...]`.
- The Phase 6 plan's WP6.18 section is folded into the delivered table, as WP6.17's was; its In brief and *Your
  call* now point to the review and the two prototype branches. D7's row gains the build's 55 s and 213 s.
- The PR body was opened at `1ab70a5`; the land of `274d801` and this note brings it to the branch's head.

## Open

None.

## Next

Run `/np-ship wp 6.18` on Sonnet 5.5 at medium effort (`.claude/skills/np-ship/SKILL.md`), on PR #658, head
`ccr-a7925bce-g2k26q`: the `/code-review` hunt and `np-reviewer`'s review of the package.
