# Review findings

The review register is a folder: [`review/`](review/), one file per item (§8.2.8 H12; §8.2.67 BQ5).
The serial items keep their names, `REV-01.md` to `REV-306.md`; a new one is named after its unit,
`REV-6.17-1.md` for a package's first, `REV-p641-1.md` for a pull request's (§8.2.67 BQ9; §8.4.6).
A file's front matter holds the item's `id`, `title`, `area`, `severity`, `status` and `ruling`, and
its body says where the item was found, what was measured and what resolves it. An item never moves:
the commit that resolves one sets its `status`.

The documentation site, https://nanopnp.readthedocs.io/, shows the register as one page, under
*Project*, *Review register*: the table of every item, then each item in full. It is not committed
(§8.2.67 BQ6); `uv run just records` writes it to `docs/_generated/project/review-register.md` for
a local read.

**Status** is `open` until the author rules; then `accepted` (owned by a named later package),
`fixed`, or `deferred`, `post-1.0`, `declined` or `wontfix` (the ruling names the §8.2 row;
`wontfix` for an item whose code or bundle leaves before it is fixed). **Severity** is `high` for a
SHALL the code does not meet, `medium` for a property held only by convention, and `low` for size
or tidiness. No test checks an item's text: each is read at review (§8.2.13 N3).

Each item also shows on GitHub as an issue labelled `rev`, which
`.github/workflows/mirror-items.yml` writes from the folder; the file is the record, and a comment
on an issue is not.
