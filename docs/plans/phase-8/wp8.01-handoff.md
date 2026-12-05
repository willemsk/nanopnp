# WP8.01 hand-off

## Step

Implement, finished: items 1 to 11 ticked, the records written, PR 747 opened. Item 12 runs at the ship, after the
author's verdict (D11). Next is `/np-ship wp 8.01`.

## Done

- `4e1ca16 docs: tick WP8.01 item 11`: the published URL in item 11's Outcome, the report's note that the page is a
  transformed copy, REV-8.01-1, and the WP plan's **Status** line (delivered; item 12 at the ship).
- `e38368c docs: WP8.01 delivered, its records`: the phase plan's Status and WP8.01 line, `phase-8/current.md`,
  `changelog.d/wp8.01.md`.
- `docs: WP8.01 hand-off, implement finished`: this note.
- PR 747, <https://github.com/willemsk/nanopnp/pull/747>, opened by `gh api` (the MCP tool got a 403) at `b834026`;
  the land brings it to these commits.

## Measured

- `uv run just docs`: exit 0, 11 s.
- The package's cost: none taken; the ship takes `usage.py --label carry`.

## Decided

- **The page and the digest:** one private artifact, <https://claude.ai/artifact/Skdt2KF71C2oUAMCaAFiAG> (slug
  `d08c2d31-4573-436f-b18b-6575996217fd`, version `1796499829-ab2d`), the `db` capability for `verdicts`; the
  digest at its root, the page under `static/`. URL also in `<s>/gallery/wp8.01-trial/url`.
- **A transformed copy:** the repository's static build is unchanged; the copy built in
  `<s>/publish-wp8.01/` renames each frozen file and maps the fetch (item 11's Outcome). Whether `api.ts`'s and
  `server.py`'s frozen naming should change is REV-8.01-1, open, for the first package that freezes a page of the
  rebuilt workbench; the trial is not rebuilt for it.
- **The tag:** the merge takes `v0.8.0-alpha.17` if it merges before any other package's note (last tag
  `v0.8.0-alpha.16`).

## Open

None handed back.

## Next

The main session runs `/np-ship wp 8.01` on Sonnet 5.5 at medium effort (`.claude/skills/np-ship/wp.md` §0, from
PR 747). The review then the author's verdict on the digest (`/np-gui collect`), then item 12 of
`docs/plans/phase-8/wp8.01-the-kits-trial.md`.
