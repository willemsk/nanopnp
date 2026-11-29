# Concurrent development: hand-off

## Step

Implement, the `/np-chore` of `docs/plans/sessions/concurrent-development.md` on branch
`ccr-49323598-zcbsm8`. Stretches A to C, items 1 to 11, are built, ticked and committed; stretches D to F and
item 20 remain.

## Done

- `a59524f` chore: review items and reports are named after their unit (item 8)
- `c45b00b` chore: a new ruling record is named after its unit and holds its own lines (item 9)
- `5d26eed` chore: changelog and knowledge-log entries are notes a phase's close folds (item 10)
- `f96bb0e` chore: a folder's list is assembled, and the navigation is generated, not committed (item 11)

## Measured

- `uv run just docs`: 23 s, passes with a scratch knowledge note no index lists; the note shows in its folder's
  built page and `mkdocs.generated.yml`, `mkdocs.yml` unchanged, tree clean.
- Relative links: 1,744, none broken. Unlisted files with a front matter title on today's tree: 0; today's
  `site_navigation(mkdocs.yml)` equals `mkdocs.yml`.

## Decided

- **Unit forms.** A record's heading is `#### 8.2 7.03: …`, `8.2 P7.2: …` or `8.2 p641: …`; its rulings
  `RUL-7.03-1`, `RUL-P7.2-1`, `RUL-p641-1`. `decisions.py --check` refuses a unit's ruling not named after its
  record's file (`wp7.03-`, `phase-7.2-`, `pr641-`) or without a line in its own `<record>.holds.yaml`, and an item
  file named in neither REV form. `duplicates.py` compares unit headings and `RUL` rows too; it checks only the serial
  `CODE_REVIEW_` reports.
- Review items order serial first, then a package's, then a PR's (`findings.item_order`, copied into the scripts).
- `clause.py` prints a review item's file as its definition and a ruling's holds line after it.
- **Notes.** `fold_notes.py` puts a changelog note under the first version tag holding the commit that added it,
  else under the version argument; the site's preview puts an untagged note under `[Unreleased]`. It imports
  `nanopnp`, so it carries no inline script metadata.
- **Read the Docs, unverified.** `.readthedocs.yaml` keeps `mkdocs.configuration: mkdocs.yml`, which must exist at
  checkout, and overrides `build.jobs.build.html` to build `mkdocs.generated.yml` into `$READTHEDOCS_OUTPUT/html`.
  The PR's Read the Docs build is the first test; item 20 checks it, and a refusal moves to `build.commands`.
- Left for later items: `tag.yml` and `release.yml` still read a `CHANGELOG.md` section (item 12); `CONTRIBUTING.md`'s
  versions text is half rewritten (item 13); §8.4.4's lanes bullet still names `REV-nn` rows (items 14, 16);
  `np-chore` step 4 now says to open the PR as a draft before its first `REV-p<pr>` item, which step 8 must match
  (item 17); `np-plan/rulings.md` files a package's plan rulings in its own record, its build and ship rulings are
  item 15's; BQ9's `holds-now.yaml` entry stays `open` until item 16. The *Done when* grep and its quoting files
  stay item 20's, as the last note said.

## Open

None.

## Next

Stretch D: read `docs/plans/sessions/concurrent-development.md`, *Work items*, item 12 and D6, then
`.github/workflows/tag.yml` and `.github/workflows/release.yml`.
