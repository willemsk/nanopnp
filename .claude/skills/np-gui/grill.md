# Run a design round with the author

Command: `/np-gui grill <organisation | look-and-feel>`. The author must be present. Use the agendas and boards from WP5.01 (`records/plans/phase-5/wp5.01-workbench-design-study.md`, specifically design round D2 and *Implementation details*), unless a later round specifies its own.

## Prepare

Read all four inputs:

- The verdicts collected so far.
- The author's defined areas (§8.2.17 S24).
- Personas P1 to P3 (§2.4), the ruling that the GUI is a workbench for every user (§8.2.17 S2), and the ruling that its live views link bidirectionally (§8.2.17 S6).
- The design document so far (`docs/design/workbench.md`).

Record every open assumption left by these inputs; each open assumption becomes an agenda point or a question.

## Diverge

Draw the options before asking questions: prepare concept boards for `organisation` or a style tile for `look-and-feel`. Render, review, and publish them (`render mockups`, `review`, `publish`), and give the author the published URL before asking the first question.

## Grill

- Before asking the first question, read *Putting a choice to the author* in `.claude/workflow/author.md`, and present one agenda point at a time in agenda order following that format.
- Walk a concrete user job through each answer before moving to the next point (for example: "Where does the user click to change the salt, and what redraws?"), and ask again if any route breaks.
- If an answer contradicts an earlier ruling or a clause, challenge it and quote both statements.
- Stop only when every agenda point has either a ruling or a deferral with a named owner.

## Record

1. Record each ruling as a row in the design document's decision log in the author's own words, formatted as `| # | Question | Ruling (author's words) | Consequence |` and numbered sequentially as `WB-nn` after the highest existing number.
2. Read all new rulings back to the author in a single message and ask for confirmation; apply any corrections they request.
3. If a ruling changes an existing clause, amend that clause in the same commit (WP5.01 D5).
