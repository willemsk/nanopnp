# WP7.13 hand-off

**Step.** Implement, done: items 1 to 8 are ticked, PR #730 is open (`feat: WP7.13 — the mesh-error estimate`),
and the package is ready for `/np-ship wp 7.13`.

**Done.** `a400e35` (item 1), `33951d3` (item 2), `185ef05` (item 3), `a64eb4c` (item 4), `3539c0d` (item 5),
`382866f` the checkpoint's hand-off; `55fc923` test: the mesh-error estimate on VER-17's pore and the command
(WP7.13 item 7); `76eaf84` docs: the mesh-error estimate's concept, guides and notes; REV-286 fixed (WP7.13 item 8);
this note's commit.

**Measured.** On `linux-x86_64`, one thread:

- (d) VER-17's pore, `size_scale` 1.5⁻ᵏ: 1,041, 1,988, 3,987 and 8,584 elements; orders 2.135 and 1.749,
  `asymptotic`; the estimate 0.975 of the true error, the true error 0.821 of the bar; the reference at a wall of
  0.0148 nm and `maxh_nm` 1.233 is 2.450357 × 10⁻¹⁰ A.
- `tests/tier2/test_mesh_error.py`: 5 tests, 44 s. `uv run just ledger`: 81 measurements, 48 s.
- `nanopnp mesh-error` on the pore: 8 s, against 0.8 s for one run.
- REV-286's trial, `wall_h_nm: auto`: at 1 M 6,250 to 26,725 elements, 28 s, estimate `not-asymptotic`, orders
  1.22 and 3.27, bar 3.5 × 10⁻⁴ of the current; at 5 M 11,308 to 44,437, 54 s, 0.89 and 2.76, 1.8 × 10⁻⁴.
- `uv run just docs`: green.

**Decided.**

- Mark (d) imports VER-17's constants and `CLASSICAL_PNP` from `tests/tier2/test_reversal_potential.py`; the pore
  is at 1 M and 25 mV with `outputs: [current]`. The command's smoke test runs into the same store as
  `Session.mesh_error`, so its four members come from the cache.
- The smoke test, `test_fr46_the_mesh_error_command_prints_the_table`, names FR-46: the command is the
  requirement's entry point.
- The `sweeps.md` section *The mesh error* holds the command's real output on the pore and a table of the four
  verdicts.
- PR #730's **Measured** carries the first implement window's usage line; the second window's (this helper's) is
  for the ship to add.

**Open.** None.

**Next.** `/np-ship wp 7.13` on PR #730: `.claude/skills/np-ship/wp.md`, from its §0.
