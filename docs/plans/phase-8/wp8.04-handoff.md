# WP8.04 hand-off

**Step.** Plan, first helper: the draft, `docs/plans/phase-8/wp8.04-the-frame.md`, is committed with RUL-8.04-1,
and two questions are with the author. No pull request is open.

**Done.**

- `e221e0e` docs: WP8.04 plan draft

**Measured.**

- The draft's words (`wc -w`, `LC_ALL=C.UTF-8`): 3,136 whole; 1,683 outside *Grounding* and *Implementation
  details* (cap 1,650); *Implementation details* 548 (cap 1,100); the In brief 275 (cap 275).
- Lanes: serial 640 minutes; the best split 545, a saving of 15%.
- Highest identifier on `main`: VER-101.
- `release.yml`: its last twelve runs failed, 3 to 6 December.

**Decided.**

- The author chose Fable 5.2 at high to plan, and "lanes where they pay"; D12 judged the split: serial.
- RUL-8.04-1 is recorded with its amendments, in the draft's commit; no other ruling is.
- The design round opens the build, not the plan (RUL-P8.3-2).
- The trial's frame already is REV-273's point 3, tree, properties and views side by side: layout A.
- Twelve decisions, not six: every later package builds on the frame. The report says so.

**Open.** Asked in one call:

1. "The frame's step opens with your design round on drawn frames, where you rule the layout's five reopened
   points and the older notes on the frame (RUL-P8.3-2). You ruled that today's workbench is not the reference,
   that the trial's screens are the better start, and that the round stays free to explore new designs
   (RUL-8.04-1). How many designs are drawn for you to choose among is open. How wide should the frame's
   design round explore?" Options: "Three whole frames, live (Recommended)", "The trial's frame, two choices a
   point", "The trial's frame as proposed".
2. "From the frame's merge the install pages name a release's package that holds the built workbench
   (RUL-P8.3-3). No release has published since 3 December: the release's check times out on macOS (REV-p752-1),
   so 0.8.0 and 0.9.0-alpha.1 are tagged with no package, and the newest package, 0.8.0-alpha.8, holds today's
   workbench alone. No web address names the newest pre-release either. What should the install pages say from
   the frame's merge?" Options: "Both routes, the release's package first (Recommended)", "The release's
   package only; the merge waits", "From the source until v0.9.0".

**Next.** Read `.claude/skills/np-plan/wp.md` from *Putting the decisions to the author*, `rulings.md` and
`review.md` beside it, then the draft. Then, in order:

1. Record the answers in `specification/history/wp8.04-the-frame.md` as RUL-8.04-2 (D2) and RUL-8.04-3 (D9),
   with their lines in its `.holds.yaml`, and rewrite D2, D9, the status line, the In brief and *Open
   questions*. Another answer moves: for D2, *The boards*, items 5 to 8 and the cost (the second option saves
   about an agent hour, the third 1.5); for D9, item 12 and *Depends on* ("the merge waits" makes
   REV-p752-1's chore a dependency; "from the source" narrows the phase entry: amend it and its record).
2. Write the amendments in the same commit and name them in the plan: VER-102 in
   `specification/07-verification/02-tier-1.md` and Appendix A, from *Verification*'s row; `--classic` in
   VER-78's command and VER-101's; §5.3.5's NOTE (`nanopnp/project/v0.9`, `workspace`, the rebuilt commands'
   ids in `keys`); §7.6's NOTE (Biome inside `uv run just web`); ADR-004's *Plugins* (`Form`, `tools`, the
   reserved names).
3. Drop the three "a draft" lines; trim to the caps above.
4. Replace `docs/plans/phase-8/current.md`'s In brief and Position, untouched so far: WP8.04 planned.
5. Run *The self-check* of `review.md`; `uv run .claude/scripts/decisions.py --check`.
6. Commit `docs: WP8.04 implementation plan`, open the pull request `docs: plan WP8.04: The frame` by
   `.claude/workflow/finish.md`, and hand back `DONE`. Close calls for the report: D3, React shipped now; D5,
   the project file's move; D7's breaks; D9's release runs; D12.
