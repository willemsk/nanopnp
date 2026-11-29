# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretch A, items 1 to 3, is built, ticked and committed; stretches B to F and item 20
remain.

## Done

- `fa3657c` docs: the concurrent-development rulings, §8.2.67 BQ1 to BQ11 (item 1)
- `bfaf8aa` chore: the guard of protected paths and the owner's word (item 2)
- `966190d` chore: an outside contributor's pull request template (item 3)

## Measured

- Relative links after item 1: 2,080, none broken (`links.py`).
- `guard.yml`'s shell, run by hand with a stub `gh`: exit 1 naming 3 protected paths of 5 for a non-owner;
  exit 0 for the owner; exit 0 for a non-owner changing `src/` and `docs/` alone.

## Decided

- **The live documentation site is Read the Docs** (the author, at the chore's start). It builds `main`, its
  latest build on `64ec1bb` succeeded, and each pull request. Item 7's GitHub Pages workflow is not built;
  stretch B ticks item 7 with that reason, and the pointer pages of items 4 and 6 name https://nanopnp.readthedocs.io/.
  `mkdocs.yml`'s `site_url` already names it. Recorded in BQ6 and its `holds-now.yaml` line.
- The rulings R1 to R11 are §8.2.67 BQ1 to BQ11, in
  `specification/history/67-concurrent-development-streams-unattended-sessions-and-an-outside-door.md`. Each
  `holds-now.yaml` line reads `open: the concurrent-development chore (<clauses>)`; the item that brings a
  clause to its ruling rewrites that line to the clause it now holds. BQ8 is spent at the chore's merge.
- Superseded outright (`holds-now.yaml`): S15 (BQ3, BQ4), S17, S20 (BQ3), S18 (BQ3, BQ9), S19 (BQ4). Amended
  in part, a pointer in the first cell and a clause in the line: S16, T5, D1, G11, AI5, AI8, AL3, AL4, AZ12,
  BG2. §8.4.1, §8.4.4 and §2.7's NOTE still cite them until items 13 and 14 rewrite those clauses.
- The new PR template for the author's sessions is `.claude/workflow/pr-template.md`; an outside PR's note is
  named `changelog.d/<short-name>.md` there, which item 10 creates.

## Open

None.

## Next

Stretch B: read `docs/plans/sessions/concurrent-development.md`, *Work items*, item 4, then write
`.claude/scripts/convert_records.py` from `docs/project/review-findings.md`, `review-items.md` and
`review-archive.md`.
