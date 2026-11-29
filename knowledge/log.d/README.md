# Knowledge-log notes

A change that edits the knowledge base writes its log lines here, never into
[`knowledge/log.md`](../log.md), so that two changes in flight never edit one line
(`SPECIFICATION.md` §8.2.67 BQ9):

- the note is `<date>-<name>.md`, the date the change's (`2026-11-30-wp6.17.md`), the name its
  package or a short name of its own;
- it holds the log's lines and nothing else, one `* **Update**: …` or `* **Record**: …` bullet per
  fact, each ending in the link to its concept, written from this folder
  (`([6. Linear solvers](../06-numerics-fem/06-linear-solvers.md))`).

A phase's close package runs `uv run .github/scripts/fold_notes.py <version>`, which puts each note's
lines at the top of its date's section of `knowledge/log.md` and deletes the note. Until then the
documentation site's log shows them in place.
