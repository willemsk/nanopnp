# WP8.08 hand-off

**Step.** Plan, first helper: the draft is committed and grounded; three decisions are handed back as `ASK`. The
branch is the session's, `claude/elegant-babbage-oofv8w`, on `main` at `4630be2`, which holds WP8.07's merge
(`v0.9.0-alpha.5`): the stream's page still says #810 waits.

**Done.**

- `56eefda` docs: WP8.08 plan draft ([the plan](wp8.08-molecular.md)).

**Measured.** All of it is in the plan's *Grounding*, D13 and D6 to D8. Not there: the structure's stage raises
`SymmetryGateError` at 11 places, 7 named gates; the protonation's module raises a gate or protonation error at
24.

**Decided.** What no record holds yet:

- The plan is written under the three recommended answers. Another answer moves this:
  - **D5, windows as today:** drop `ViewRef.beside`, the table's `keys`, `picked`, `filter` and `writes`,
    VER-103 (m) and VER-106 (f)'s table; the form needs a searchable choice and a table window instead, which the
    interface lacks: ground `Form.tsx` and `Dialogs.tsx` again before writing. **D5, in the form:** drop the same,
    and *Titratable groups* is a folded form table of three columns.
  - **D9, the settings at the side:** View keeps *Background* alone; `Settings.tsx`'s sheet becomes a side panel,
    WB-39 is amended, VER-102 gains an assertion, and item 2 grows. **D9, leave it:** View keeps *Background*
    alone; REV-241's point is recorded as accepted.
  - **D10, the seven gates:** each raise of `structure/axis.py` and `cavity.py` gains `criterion` and `numbers`,
    `checks.CHECKS` seven rows, and item 4 about 1.5 agent hours. **D10, none:** drop the orientation row and the
    raises' numbers; VER-106 (b) asserts the library's message under "The build of the ensemble stopped".
- The plan has 14 decisions against a guideline of six: a suite of six tools, four interface additions and three
  questions; the report says so.
- No side test file: WP8.07's review dropped nine of eleven as outside the test scope, and VER-106 holds what the
  browser shows.
- The section `### Drafted for the finish` of the plan holds the text of VER-106, VER-102 (m) and VER-103 (l),
  (m), to move into `specification/07-verification/02-tier-1.md` and Appendix A.

**Open.** The questions handed back, by their headers:

1. *Residue lists*: "Where should Molecular's lists of residues stand in the new workbench?"
2. *View settings*: "Should the View tool set the charge colours as well as the background?"
3. *Stopped build*: "When a check stops a build of the structure, which checks should the workbench say in its own
   plain words?"

**Next.** With the author's three answers:

1. Read this note, then `docs/plans/phase-8/wp8.08-molecular.md`, then `.claude/skills/np-plan/rulings.md`'s
   *Where the rulings are written*.
2. Write `specification/history/wp8.08-molecular.md` and its `.holds.yaml`, RUL-8.08-1 to RUL-8.08-3, as
   `wp8.07-continuum.md` beside it is laid out; a design row per ruling in `docs/design/workbench.md`, from WB-90.
3. In the plan: set D5, D9 and D10 to "ruled by the author" with the ruling; apply what an answer moves, above;
   the status line, naming this helper's model; the In brief's **Your call**, now the merge; *Open questions* to
   "None".
4. Move the drafted clauses into the specification: VER-106's row, VER-102 (m), VER-103 (l), (m), Appendix A's
   row, one sentence in ADR-004's *Plugins* for the `file` field, a read's text, a view beside, and the molecule's
   and the table's picks; delete the plan's drafted section.
5. Replace the In brief and the Position of `docs/plans/phase-8/current.md`: WP8.07 merged, WP8.08 planned.
6. Run `review.md`'s self-check; count the words against the caps; commit `docs: WP8.08 implementation plan`;
   open the pull request `docs: plan WP8.08: Molecular`; hand back `DONE` with the manager's summary.

```bash
uv run .claude/scripts/decisions.py --check
uv run .claude/scripts/clause.py VER-105
```
