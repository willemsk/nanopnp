# Changelog notes

A change writes its changelog entry here, never into [`CHANGELOG.md`](../CHANGELOG.md), so that two
changes in flight never edit one line (`SPECIFICATION.md` §8.2.67 BQ9):

- a work package writes `wp<n>.md` (`wp6.17.md`, or `wp0.1001.md` for a standalone one), a chore or an
  outside change any other short name (`a-fix.md`), one note per change;
- the note is the entry's text with no heading: for a package, its opening paragraph (the package, what
  it delivers, the identifiers, its plan's link) and then its `**Added**`, `**Changed**`, `**Fixed**`
  and `**Removed**` bullets, as the sections of `CHANGELOG.md` show them;
- its links are written from this folder (`../records/plans/phase-6/…`).

The repository tags a package's merge from its note (`.github/workflows/tag.yml`). A phase's close
package runs `uv run .github/scripts/fold_notes.py <version>`, which moves each note into the section
of the first tag that holds it, or of the release the close cuts, and deletes it. Until then the
documentation site's changelog shows the notes in place.
