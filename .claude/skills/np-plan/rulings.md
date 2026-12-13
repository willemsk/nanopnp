# The records of a ruling

`phase`, `amend`, and `project` read this file after `round.md` in the same directory. `wp` reads
this file—along with *Put it to the author* in `round.md`—whenever the author makes a ruling while
a work package is being planned. Any ruling that changes a clause must amend that clause in the
same commit, and the ruling's table row must name the clause.

## Where the rulings are written (§8.2.16 R3, R4, R11, R12)

- **Create a new record named after its unit for each ruling round** (§8.2.67 BQ9). Name the file
  `specification/history/phase-<p>.<k>-<slug>.md` for the `k`-th plan or amendment of Phase `p`,
  `wp<n>-<slug>.md` for a work package (such as `wp7.03-…`), or `pr<number>-<slug>.md` for a
  project plan or chore (opening the pull request as a draft first to obtain its number). Begin the
  file with front matter containing `type: Ruling Record`, `title`, and `description`. Follow this
  with the heading `#### 8.2 <unit>: <title>, agreed <date>` (where `<unit>` is formatted like
  `P7.2`, `7.03`, or `p641`), a paragraph describing how the round was conducted, and the table
  `| # | Decision | Consequence | Clause changed, and when |`. Number the rulings `RUL-<unit>-<k>`
  starting from `1` (for example, `RUL-P7.2-1`), and cite each ruling by that identifier alone.
  Existing lettered records and their citations remain unchanged.
- **Update the sidecar holds file, not the index.** Do not add a line to
  `specification/history/index.md`: the site lists new records automatically from their front
  matter, and the phase's close adds the index entry using `uv run just listing specification/history`.
  Instead, add one `<id>: <where it holds now>` line per ruling, in order, to the record's own
  `<record>.holds.yaml` sidecar file in the same directory. Set each value to the ruling's clause,
  `open: <the package that lands it>`, `spent`, or `superseded by <id>`. Single-quote any value
  containing `: ` as required by YAML (for example, `RUL-7.03-1: 'open: WP7.04''s spike'`). Do not
  add new lines to `holds-now.yaml`; only edit existing lettered rulings there in place. Verify that
  `uv run .claude/scripts/decisions.py --check` passes so the site can build the decisions
  register.
- **Amend clauses and process rules in the same commit.** Every ruling must amend its target clause
  in the same commit. If a ruling establishes a standing process rule that has no existing clause of
  its own, restate that rule in §8.4 with a pointer to the ruling (R3).
- **Record package-level and transcribed rulings cleanly.** Write any ruling taken while planning a
  work package as a row in the package's own record, `wp<n>-<slug>.md`, creating that file when the
  first such ruling is made. Prefix that row with *Added <date>, at WP<n>'s plan.* When
  transcribing an earlier ruling into a later record, open it with *Ruled <date> (<source>); recorded
  at <where>.* Each such row carries its own date on the decisions page. When a ruling is
  superseded, keep its original text and add only a pointer in its first cell, such as *Its command
  names are amended by R12.*
- **Keep the phase plan reflecting its current scope** (R4). Rewrite any amended package entry to
  state what holds now, without an `Amended` blockquote. Append the amendment history to
  `docs/plans/phase-<n>/phase-<n>-record.md` under `## Amended <date> (<ids>)`, quoting the
  previous entry verbatim. If `phase-<n>-record.md` does not yet exist, create it using the header
  format of `phase-4/phase-4-record.md`: a title, a paragraph stating that the record is read on
  demand, and `---`.
