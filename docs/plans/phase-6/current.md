# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 30 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The phase's last package is planned: somebody else's Python package will be able to add a
physics model, a term of the equations, a solver or a mesher to the program without editing it. A run that uses
one names the package and its version in its record. You ruled four things at the plan. A script alone adds
nothing; the guide will give two files to copy. Every term of the equations, the program's own too, says which
test against a known answer proves it, so a term with none is marked unverified. Three of the program's own
terms have none, and one is on by default: every standard run will carry one such mark. And a package says
which version of the program's interface it was written for; one written for another is refused by name. Last,
the program's limit to electrolytes is reworded when the next phase is planned: it will say what the project
tests and ships, not what an added package may express.

**Cost.** This package: about 1 session carried, 3 to 4 agent hours and 5 times you act. Then the close.

**What could go wrong.** A broken package, or one written for another version, blocks every command until
removed or updated; the message names it. The mark on a standard run may read as a fault; it stops nothing.

**Your call.** Approve the plan by merging its pull request. Whether the flow in 3D is built is still open.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.16 merged**, tagged
  to `v0.7.0-alpha.16`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
- **WP6.17, the installed packages, is planned**
  ([the plan](wp6.17-the-installed-packages.md)): the registrar, its eight doors and its interface's version,
  the group `nanopnp.extensions` found once a process and a failed extension refused, a term added as a variant of a coupled
  model, each registration in the manifest and the keys, each term's case with three of the shipped ones
  unverified, and VER-85. Ruled at its plan: RUL-6.17-1 to RUL-6.17-4 ([the
  record](../../../specification/history/wp6.17-the-installed-packages.md)), the last the exclusion N1's
  rewording at Phase 7's plan. It
  builds on WP6.12's lists of terms ([its plan](wp6.12-a-model-as-a-list-of-terms.md)) and waits on no other
  stream. Open from its plan: REV-6.17-1 to REV-6.17-4.
- **Open decision 23**, the flow in 3D on WP6.16's price ([its plan](wp6.16-ver-17-on-a-3d-mesh.md)), is the
  author's; its prototype `prototype/wp6.16-flow-3d` stays at `a63c036` until then.
- **Next:** `/np-plan wp 6.17 review`, which under `/np-carry` is the plan's self-check, run at the plan. Then the
  author merges the plan's pull request, `docs: plan WP6.17: the installed packages`, and `/np-implement wp 6.17`
  builds it on Opus 5.5 at high effort. **By scope after it:** the close.
