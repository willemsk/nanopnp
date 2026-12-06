# WP8.03 hand-off

**Step.** Plan, first helper: the draft, `docs/plans/phase-8/wp8.03-the-ground.md`, is committed and two
questions are with the author. No pull request is open.

**Done.**

- `4beb0d5` docs: WP8.03 plan draft

**Measured.**

- The draft's words (`wc -w`, `LC_ALL=C.UTF-8`): 3,320 whole; 1,623 outside *Grounding* and *Implementation
  details* (cap 1,650); *Implementation details* 958 (cap 1,100); the In brief 266 (cap 275).
- `npm ci` of the two Lumino packages with Vite and TypeScript: 7 s cold, 1 s warm, 107 MB.
- Highest identifier on `main`: VER-100.

**Decided.**

- The author chose Fable 5.2 at high to plan, and "Lanes where they pay"; the plan's D10 judged the split:
  serial.
- The plugin interface's version is 0, not the phase entry's 1: §2.7's Versioning NOTE (RUL-7.07-3) governs.
  Not asked; the report names it as a close call.
- No ruling is recorded yet: RUL-8.03-1 and RUL-8.03-2 are the next helper's, from the answers.

**Open.** Asked in one call:

1. "The guide will teach others to write a workbench plugin from a working example that our checks build and
   load (RUL-P8.3-6). No example exists today: the trial's plugins were thrown away, and each needed Node, a
   programmer's build tool. You ruled that a plugin may be written with any tools; what the one example asks
   of its reader is open. What should the example plugin be written in?" Options: "Plain JavaScript, no build
   tool (Recommended)", "TypeScript, built as ours are", "Both".
2. "Accessibility is a gate for our own screens (RUL-P8.2-9). The trial found that the interface asks nothing
   of a plugin's view: one drawn on a canvas could load with no keyboard path and no name for a screen
   reader. Our own plugins are audited at each step; an outside plugin is not. What should the workbench
   require of an outside plugin's views when it loads them?" Options: "Named by the workbench, duty in the
   guide (Recommended)", "Refuse a view that declares no keys".

**Next.** Read `.claude/skills/np-plan/wp.md` from *Putting the decisions to the author*, `rulings.md` and
`review.md` beside it, then the draft. Then, in order:

1. Record the answers as `specification/history/wp8.03-the-ground.md`, RUL-8.03-1 (D8) and RUL-8.03-2 (D9),
   with their `holds-now.yaml` entries, and rewrite D8, D9, the status line, the In brief's *Your call* and
   *Open questions*. An answer other than the recommended one moves: for D8, item 6, *The example and the
   fixtures*, `just web` and D8's grounding (TypeScript needs the example's own `package.json`, lock and
   `npm ci`); for D9, `ViewKind` in the interface block (`keys` required with a `pointer` flag, and the
   loader's refusal) and VER-101's oracle, one assertion more.
2. Write the amendments into the same commit, and name them in the plan: VER-101 in
   `specification/07-verification/02-tier-1.md` and Appendix A, from the plan's *Verification* row; ADR-004's *Plugins* bullet (version 0 until v1.0;
   the duty as ruled; the server's five routes by name) and its packaging NOTE (`uv run just web`); §2.7's
   Versioning NOTE (the plugin interface among the versions at 0); §5.5's NOTE on an installed package (the
   door `workbench_plugin`, in no run's manifest); §7.6 (Node builds the front end in the gate and CI).
3. Replace `docs/plans/phase-8/current.md`'s In brief and Position: WP8.03 planned, next `/np-plan wp 8.03
   review`, then the plan's merge and the build.
4. Run *The self-check* of `review.md`, keeping the counts above within their caps.
5. Commit `docs: WP8.03 implementation plan`, open the plan's pull request `docs: plan WP8.03: The ground`
   by `.claude/workflow/finish.md`, and hand back `DONE` with the manager's summary. Close calls for the
   report: the version 0; D4, a broken plugin package stops every command; D2, React not shipped yet; D10.
