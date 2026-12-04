# WP7.10 hand-off, ship, the REV pull-in worker

## Step

Ship, after the report on PR #718 (green, mergeable, head 0e8f236d). The author said "Pull the REVs in" for
REV-7.10-1, -2 and -3. This helper has the author's answer on REV-7.10-3 and hands the three to `np-builder`.

## Done

Nothing new beyond 551bce8e (the previous hand-off).

## Measured

None.

## Decided

- REV-7.10-1: draw trans against its own bulk, `resolved.reservoir_ratio`; amend V16's wording (code at
  `src/nanopnp/post/export.py:537`, `post/fields.py:111`).
- REV-7.10-2: refuse `rectification` without `current` at plan time as `_check_lines` does for the crossing
  (`src/nanopnp/sweep/plan.py:737`); amend §5.3.1's sentence.
- REV-7.10-3: the author chose "Null below a threshold (Recommended)": `t₊` is `null` where the total
  `|I₊ + I₋|` is below a threshold relative to the species currents (`|I₊| + |I₋|`). Amend NUM-27's NOTE and
  RUL-7.10-3 in `specification/history/`; the threshold is a named constant or a setting, not a magic number.

## Open

None.

## Next

The `WORKER` for `np-builder` was handed back with all three rows. With its commits landed, hand back `REVIEW`
at `effort: medium` of that diff alone (BF8), then `WAIT` for CI on PR #718.
