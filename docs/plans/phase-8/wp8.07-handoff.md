# WP8.07 hand-off

## Step

implement, item 9: the measures are taken and committed; K4's walk went to `np-reviewer` (`WORKER`). Item 9 is not
ticked.

## Done

- `b4d24d9` fix: Continuum's measures, and the faults they found (WP8.07 item 9)
- Items 1 to 8 landed at `2f80ed0`.

## Measured

On 10 December 2026, Chromium 158.0.8127.88 on SwiftShader, after the fixes (`docs/design/audit/wp8.07.json`):

- K1 0 of 22 runs failing; K2 0 of 44; K3 17 of 17 key actions in each theme, the six regions in 33 presses of Tab
  and 32 of Shift+Tab; K11 3 of 3 tabs wired, 1 of 1 separator, moved 50 to 58.
- C1 0.36 to 1.04 s over 109,694 triangles; C2 median 30.3 ms, p95 47.5 ms; P2 (the cis grip, 30 steps) median
  30.5 ms, p95 31.3 ms, 0 missed.
- The kit took 3 min; the frames 3 min; `fixture.sh` fetched the archive in 1 min.

## Decided

- `frames.cjs` gains `viewsGripP2`: where the states file's `measures` names a `grip` (view, handle, steps), P2
  drags it along z and times the bar's centre to 1 px of the pointer along z alone; across, the bar keeps to the
  middle of its segment's part in view (it sits 1.5 px off the pointer there).
- `shoot.cjs` takes `{focus: <selector>}`; `kit.cjs`'s `frameSnap` gives `states`, each tool row's state by row.
- The keys' `as-booted` resets only the thickness: the charged tube's file sets the reservoir (30 nm, default
  250 nm) and the size scale, and a reset of them unbuilt Mesh.
- In the states the band is 0.7 to 0.8 (6 elements), none in the pore's frame; for item 10's cards, 0.8 to 0.9
  (67 elements) may show an outline in view.
- Seen, not changed: the refused state's form repeats "The model's file does not load…" under each field, and its
  reservoir box shows the default 250 for the file's `wide`; a part picked outside the framed pore (the arc) is not
  brought in. Candidates for the digest's cards.

## Open

None.

## Next

Read the walk's reply in the prompt: its counts by level, its fixes' commits, and K1 to K3 and K11 measured again.
Then add `K4` to `docs/design/audit/wp8.07.json`'s `marks` in WP8.06's shape (`criteria` 55, `pass`, `fail`,
`not_applicable`, `level_A`, `level_AA`, `failing`, `faults_fixed`, `fixed_at`, `walk: "wp8.07-criteria.md"`),
add the walk's fixes to `faults_fixed` and its re-measure to `about`, write item 9's Outcome in
`docs/plans/phase-8/wp8.07-continuum.md` (as WP8.06's item 9), tick item 9 in its own commit, and go on to item 10.
A fail the walk left is fixed or put to the author (RUL-P7.1-8). First command: `git log --oneline -6`.
