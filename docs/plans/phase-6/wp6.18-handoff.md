# WP6.18 hand-off

## Step

Plan, second of its two helpers (§8.2.56 BF2): finished. [The plan](wp6.18-the-flow-in-3d.md) is committed with
its ruling and its clauses, and its pull request, #657 `docs: plan WP6.18: the flow in 3D`, is open. The author
approves the plan by merging it.

## Done

- `4c6f63c` `docs: WP6.18 implementation plan`: RUL-6.18-1 in
  `specification/history/wp6.18-the-flow-in-3d.md`; VER-86 and VER-87 in §7.3; CON-01's NOTE and Appendix A's
  CON-01 row; the plan's D7, In brief and status; the Phase 6 plan's open decision 27; `current.md`.

## Measured

- Counted as `len(text.split())`: the plan 3,587 words, 1,616 outside *Grounding* and *Implementation details*
  (cap 1,650), 532 in *Implementation details*, its In brief 274 (cap 275). `current.md` 486 words, its In brief
  247 (caps 500 and 250).
- `uv run just docs` and `uv run .claude/scripts/decisions.py --check` passed on the tree of `4c6f63c`.

## Decided

- The author's answer to the one question was "Coarse every push, fine nightly (Recommended)": RUL-6.18-1.
- The self-check read the symbols of *Grounding* again at this head, and each holds. It reran no number: the
  plan's measurements are the first helper's, from scripts that are not committed. One fix before the commit:
  item 3's done-criterion names its test file.
- The Phase 6 plan's verification row for WP6.18 now names VER-86, VER-87 and the file. Its row "A ruling, if
  WP6.18's tube misses" is left for item 5, with the build's own numbers.
- Pull request #657 was opened on the draft's head, `0afa2bf`; the land brings it to the plan's commits. Its body
  ticks the documentation build and the self-check, and leaves the push gate unticked for the land.
- Close calls no record names as such, for the build and the ship: the coarse twin passes with 2.8 to 3.0 times
  its headroom and the tube's pressure with 2.4, under the three that §7.3's runtime NOTE asks of a coarsened
  test; the thin tube's direct solve peaks at 2.2 GiB on every push and the fine twin at 2.6 GiB each night,
  beside the gate's other workers, on runners whose memory planning did not check.

## Open

None.

## Next

After the author merges #657: `/np-implement wp 6.18`. The plan is then on `main` and no package's pull request
is open, so restart this branch from `origin/main`, as the core's *The package's PR and branch* says:

```bash
git fetch origin main && git checkout -B ccr-a7925bce-g2k26q origin/main
```

and land its first commit with `--lease` on the sha last pushed. Read
[the plan](wp6.18-the-flow-in-3d.md) and start at item 1, in `tests/tier2/test_electroosmosis.py`; its check is
`uv run pytest tests/tier2/test_electroosmosis.py -q`. Item 3's `[fine]` case is a `RUN`, whose command is in the
plan's *Implementation details*.
