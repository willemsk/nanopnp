# Amend a phase

`/np-plan amend <n>` keeps an active phase plan accurate. Use it exclusively for these changes:

- Planning provisional packages after an opening study reports: read its report and findings log, put
  the resulting decisions to the author as `round.md` describes, and then replace the provisional
  entries.
- Adding or dropping a package mid-phase: record the author's reason, the package's position in the
  sequence, and its identifiers.

Use `/np-plan project` to re-plan later phases.

This workflow uses the same two turns as `phase.md`: first the ruling round, then the write-up. Do
not commit anything during the ruling round.

1. Read the items listed under *What a phase inherits* in `round.md` to the extent affected by the
   amendment.
2. Record new rulings in a new ruling record as described in `rulings.md`. Add only a pointer to any
   superseded ruling.
3. Rewrite each amended package entry to reflect its current scope, and move its old text to the
   phase's record as `rulings.md` describes.
4. In a single commit titled `docs: amend the Phase <n> plan — <what changed>`, update the plan's
   **Status**, `## Open decisions`, `## What the author supplies`, and `## Verification`, update the
   Execution brief of every planned package affected by the change, and update the stream's
   `docs/plans/phase-<n>/current.md`.
5. Run the gate, push the branch, and open its PR as described under *Finishing* in `round.md`. Report
   the updated file paths, the PR, the rulings, the current package list, the open decisions and
   their owners, and the next step. Then pause as described under *The pause* in `SKILL.md`.
