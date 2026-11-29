# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretches A and B, items 1 to 7, are built, ticked and committed; stretches C to F and
item 20 remain.

## Done

- `5e8c307` chore: the one-off script that moves the review register into one file per item (item 4)
- `2c64821` docs: the review register, one file per item (item 4)
- `b699f27` chore: the review register's readers read the item files (item 5)
- `ef15afb` chore: the records' pages are built with the site, not committed (item 6)
- `6d283bc` docs: no GitHub Pages workflow, the site being Read the Docs (item 7)

## Measured

- Item files written: 306, each with its section's word count; links rewritten to them outside the register: 532.
- Relative links after item 6: 1,738, none broken (`links.py`); `duplicates.py` passes.
- `mirror_items.py --dry-run`: 306 item issues, each a body update only, none opened or closed; 307 writes planned.
- `uv run just docs` passes with `git status` clean after it.

## Decided

- **Item 4's result carries the readers the commit gate runs** (`findings.read_items`, VER-61's annotated-edge test,
  `decisions.py`'s REV rows): without them the gate fails between items 4 and 5. Item 5 carries the rest.
- Item files are `docs/project/review/<id>.md` with the id as written (`REV-01` keeps its zero). The body opens
  `# <the section's heading>`, its separator as written (` — `, `: ` or ` - `). `duplicates.py` compares the numbers
  without leading zeros.
- The generated pages, in `docs/_generated/project/`: `decisions.md`, `decisions-closed.md`, `review-register.md`
  (each item headed `### … {#REV-nn}`), `plans.md`, `code-reviews.md`, `design-reviews.md`. `generate.py` loads
  both scripts by path and calls `render()`; their links are written from the output folder and rewritten to
  GitHub where the target is not served. `docs/project/review/`, `decisions.md` and `decisions-closed.md` are in
  `mkdocs.yml`'s `exclude_docs`.
- `mirror_items.py` declares `pyyaml` in its inline metadata. Its `Row.number` is a tuple of ints, ready for D2's
  ids; `MARKER_RE` and the other `REV-\d+` patterns are item 8's.
- BQ5 and BQ6 now name their clauses in `holds-now.yaml`; AZ12 reads `§8.4.5; decisions.py; its archive superseded
  by BQ5`.
- Left for later items, named here so none is lost: `CLAUDE.md` (*Open items*) and `np-chore` step 6 still say a
  `REV-nn` row in `review-findings.md` (item 8). The chore's *Done when* grep
  `review-items.md#\|review-archive.md#` still names files that quote it in code or in truncated attachment text
  (`docs/plans/phase-5/wp5.11-…`, `wp5.12-…`, `phase-6/wp6.02-…`, this plan, `CODE_REVIEW_039/raw/probes.md`); none
  is a link. Item 20's review settles whether the grep or those files change.

## Open

None.

## Next

Stretch C: read `docs/plans/sessions/concurrent-development.md`, *Work items*, item 8, then the identifier patterns
in `.claude/scripts/decisions.py`, `.claude/scripts/duplicates.py`, `.github/scripts/mirror_items.py` and
`.claude/scripts/clause.py` (`grep -n "REV-" <file>`).
