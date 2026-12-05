# WP7.15 hand-off

**Step.** Implement, at item 3: the first `RUN` wrote all 32 records, but the four `2wcd` `target` records hold a
harness fault, not a climb. The fault is fixed and the protein pore's four corners are handed back as a second `RUN`.
Item 3 stays unticked until it has written them.

**Done.** `c66297e` feat: the trial's path through the continuation ladder (WP7.15 item 1); `dfd85ce` feat: a bound on
a number-stability update (WP7.15 item 2); `5c1f0d7` test: the continuation trial at the envelope's corners (WP7.15
item 3); `68771a5` docs: WP7.15 hand-off, implement item 3 run; this note's commit, test: the protein pore's legs each
in their own workspace (WP7.15 item 3), with docs: WP7.15 hand-off, implement item 3 rerun.

**Measured.** First `RUN` (`$G/trial.log`, `G=/home/user/nanopnp/.git/trial`): 3 failed, 9 passed in 859.80 s on
`-n 4`. The 24 tube records are valid. All 8 tube `build` legs converged, 25 rungs each. Tube −0.02 C/m², every
corner, both `target` legs converged. The quantities agree with `build` within 10⁻¹³ relative (`target`) and
10⁻⁶ (`target-log`). Tube −0.05 C/m² at 5 M, ±200 mV: `target` and `target-log` were refused on `7-salt-5M`
by the packing fraction gate, Φ = 1.0006 at r = 2 nm, z = ±5.725 nm. `build` converged there in 146 iterations,
125 s and 130 s, smallest damping 0.08. `2wcd` `build`: −200 mV at 0.005 M converged (25 rungs, 149
iterations, 89 s, 6,059 elements). +200 mV at 0.005 M was refused by the route agreement, 2.175 × 10⁻³ >
10⁻³ (indicator 1.068080 × 10⁻¹² A, reaction flux 1.070408 × 10⁻¹² A). 5 M at ±200 mV was refused on
`9-salt-5M` by the packing fraction gate (Φ = 1.2042 at +200 mV, 1.2772 at −200 mV, r = 2.366 nm, z = −1.734 nm).

**Decided.**

- Mark 1 has missed: the tube's `target` legs at −0.05 C/m², 5 M, ±200 mV. D6's miss branch therefore follows
  (item 6 is skipped). The rerun only completes the corner table.
- The fault: both protein-pore legs shared `workspace=tmp_path`, and the `target` leg's structure stage refused it
  (`WorkspaceInUseError`). Each leg now has `tmp_path/<leg>/store` and `tmp_path/<leg>/work`. Each leg also runs
  `upto="solve"` first, so that a climb that returns records its rungs even where the quantities are refused.
  `converged` means the ladder returned, and a refusal of the quantities goes in `error` beside it.
- Review items for item 4, where NUM-18's ladder fails: `2wcd` at 5 M, ±200 mV (the packing gate on `9-salt-5M`),
  and `2wcd` at 0.005 M, +200 mV (the route agreement) if the rerun repeats it.
- The branch restarted from `origin/main` at `c5ad054`. The first land took
  `--lease fc195486a3829483ee6f35653674c515eeb229cd`.

**Open.** None.

**Next.** The `RUN` handed back overwrites `$G/records/2wcd-*.json` and writes `$G/trial-2wcd.log`. Read the 8
`2wcd` records and the 24 tube records. Then do item 4 in `docs/plans/phase-7/wp7.15-the-continuation-trial.md`:

- Tick item 3.
- Write the corner table as the plan's `> **Outcome — mark 1 missed**` under *Work items*: per pore, corner and
  leg, the rungs, iterations, smallest damping, seconds, the five quantities and the route agreement.
- Write a `docs/project/review/REV-7.15-<k>.md` for each corner where the `build` leg failed.

Commit item 4. Then do item 5's checkpoint (`.claude/skills/np-implement/finish.md`), skip item 6, and do item 7's
miss branch.
