# The records of a ruling

`phase`, `amend` and `project` read this file after `round.md`, beside it. `wp` reads it, with
`round.md`'s *Put it to the author*, when the author rules while a package is planned. A ruling that
changes a clause amends that clause in the same commit. The ruling's row names the clause.

## Where the rulings are written (§8.2.16 R3, R4, R11, R12)

- **A ruling round is a new record named after its unit** (§8.2.67 BQ9):
  `specification/history/phase-<p>.<k>-<slug>.md` for the k-th plan or amendment of Phase p,
  `wp<n>-<slug>.md` for a package (`wp7.03-…`), `pr<number>-<slug>.md` for a project plan or a chore,
  whose pull request is opened as a draft first for its number. It starts with the front matter
  `type: Ruling Record`, `title` and `description`. Then come `#### 8.2 <unit>: <title>, agreed <date>`,
  the unit `P7.2`, `7.03` or `p641`, a paragraph on how the round was taken, and the table
  `| # | Decision | Consequence | Clause changed, and when |`. Its rulings are `RUL-<unit>-<k>`, k from
  1 (`RUL-P7.2-1`), and a citation is that name alone. The lettered records and their citations stay.
- `specification/history/index.md` takes no line: the site lists the record from its front matter,
  and a phase's close writes its line (`uv run just listing specification/history`). The record's
  own `<record>.holds.yaml`, beside it, gets one `<id>: <where it holds now>` line per ruling, in
  order: the ruling's clause, `open: <the package that lands it>`, `spent` or `superseded by <id>`.
  A value that holds `: ` is single-quoted, as YAML needs (`RUL-7.03-1: 'open: WP7.04''s spike'`).
  `holds-now.yaml` takes no new line; a lettered ruling's line is still edited there in place.
  `uv run .claude/scripts/decisions.py --check` then passes; the site builds the decisions register.
- Each ruling amends its clause in the same commit. If a ruling sets a standing rule of process with no
  clause of its own, restate it in §8.4, with a pointer to the ruling (R3).
- **A ruling taken at a package's plan is a row of the package's own record**, `wp<n>-<slug>.md`,
  which the first such ruling creates. Mark it *Added <date>, at WP<n>'s plan.* An earlier ruling transcribed into a later record opens *Ruled <date>
  (<source>); recorded at <where>.* Either row takes its own date on the decisions page. A superseded
  ruling gets only a pointer in its first cell, such as *Its command names are amended by R12.* Its text
  stays.
- **A phase plan states its current scope** (R4). Rewrite an amended package entry to what holds now,
  with no `Amended` blockquote. Append the amendment's text to `docs/plans/phase-<n>/phase-<n>-record.md` as
  `## Amended <date> (<ids>)`, with the entry quoted as it was. If the record is missing,
  create it with `phase-4/phase-4-record.md`'s header: a title, a paragraph saying that it is read on demand,
  and `---`.
