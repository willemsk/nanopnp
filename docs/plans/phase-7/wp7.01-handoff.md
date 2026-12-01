# WP7.01 hand-off

**Step.** Plan, second helper of three: three rulings are recorded, and the first answer's question back is asked.

**Done.**

- `ada5aa7` docs: WP7.01 plan draft
- This commit, `docs: WP7.01 hand-off, plan`: [the record](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md),
  RUL-7.01-1 to RUL-7.01-3; in [the draft](wp7.01-python-312-ci-and-dependencies.md) D5, D7, D9 and items 7 and 9.

**Measured.** On `tests/tier2/data/number_stability.json`, by `validation/stability.py:moved_tolerance`:

- The mesh-moved tolerance is 10⁻⁸ for six of VER-62's seven walks and 5.2 × 10⁻⁴ for `2wcd-shell`, whose two
  recorded meshes differ by 5.2 × 10⁻⁵; VER-80's six walks hold one mesh and have none.
- The draft: 2,309 words.

**Decided.**

- Answer 1's first sentence is RUL-7.01-1. The rest is a question back and rules nothing
  (`.claude/workflow/author.md`), so one question is asked, with three options:
  "Re-record within 0.1 % (Recommended)", the bound 10⁻³; "Re-record within each run's own spread", the bound each
  walk's mesh-moved tolerance, a guard walk taking that of `example-02-epnpns`; "Take every update, report only".
- A bound has BL2's shape and no element-count condition. An update that moves a stored number is re-pinned in
  its own commit when the commit before it holds each pin to 10⁻⁸, each stored quantity is within the bound of
  its old pin, and VER-12 to VER-22, VER-31, VER-42 and VER-77 pass unchanged; the pull request lists each
  walk's old and new mesh, element counts and largest drift, and the author's merge accepts it. A miss holds the
  update (D6) and goes to the author, in this package too.
- The rule is a standing sentence of VER-62's row, which VER-80's row cites; `CONTRIBUTING.md` gets the
  procedure, in item 8. G10's and RUL-P7.1-9's holds lines say that the row amends them for an update.
- "Report only": D3's condition loses "the thirteen walks hold", D6 holds for a gate or licence failure alone,
  and VER-62's sentence has each update's re-pin listed in its pull request.
- The In brief's cost is 6 touches; its *Your call* asks for the merge alone.

**Open.** The question, verbatim:

1. "You ruled that this package takes every update and reports how the stored numbers moved, and you asked for a
   sustainable way, perhaps a relaxed tolerance. Today thirteen stored runs are compared with their recorded
   numbers to 8 digits; an update that moves one is kept out and brought to you, and the check fails any changed
   mesh on the reference machine by design, so each solver release would come to you. The specification already
   holds a wider mark for a number that moved because its mesh did: a tenth of a percent (the ceiling of VER-62).
   What rule should hold when an update moves a stored number, in this package and afterwards? The third option
   is the widest: it never holds an update."

**Next.** Read the answer in your prompt, then the record and the draft. Add RUL-7.01-4 to the record and its
`.holds.yaml` (`.claude/skills/np-plan/rulings.md`); bring RUL-7.01-1's last two cells and holds line to it. In
the same commit amend VER-62's and VER-80's rows (`specification/07-verification/03-tier-2.md`), §8.1's Phase 7
gate (`specification/08-implementation-plan/01-phases-and-gates.md`), and in the Phase 7 plan the WP7.01 entry,
the "A moved number" row, open decision 14, "What the author supplies", WP7.01's verification row and criterion
2, the old entry quoted in a new `phase-7-record.md`. In the draft write D3, D5 and D6 as ruled, then the In
brief, Implementation details, items 1 to 6 and 8, Verification and the status line; replace the stream's page,
whose In brief says "is not taken". Run `review.md`'s self-check and `decisions.py --check`. Commit `docs: WP7.01 implementation plan`, open the pull request
`docs: plan WP7.01: Python 3.12, the CI pipeline and the dependencies`, hand back `DONE`.
