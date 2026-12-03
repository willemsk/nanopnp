# WP7.07 hand-off

## Step

Implement, done: items 1 to 9 of [the plan](wp7.07-the-librarys-shape.md) are ticked. The package's PR is
[#707](https://github.com/willemsk/nanopnp/pull/707), `feat: WP7.07 — the library's shape`, opened on the branch
`ccr-e5177109-xnba3l` before the land of this step's commits. The ship comes next.

## Done

- `b57ac791` refactor: delete the names nothing reads (WP7.07 item 8), by the worker.
- `e70d355b` refactor: delete tagged_releases, which the sweep left unread (WP7.07 item 8).
- `afa32ac9` docs: tick WP7.07 item 8.
- `423c5e47` docs: WP7.07's records, changelog note and Outcome (WP7.07 item 9).
- `0fe3af6d` docs: tick WP7.07 item 9.

## Measured

- Item 8's files, as the worker ran them on 4 workers with a browser: 281 passed.
- After `e70d355b`: `test_qoi`, `test_errors`, `test_error_base`, `test_layering`, `test_written_architecture`,
  `test_backend_guard`, `test_source_conventions` and `test_public_api`, 4 workers: 99 passed, 46 s.
- `uv run mypy src/`: 237 files, no issue. `uv run just docs`: builds, 13 s.

## Decided

- `validation.modularity.tagged_releases`, `MILESTONE` and its row in `validation/errors.py`'s raise-site map
  went with item 8: nothing read them after the sweep (D6's rule). The changelog note lists it.
- `docs/design/kernel.md`'s mention of `register_model` and `registered_models` stays: it records WP6.17's build.
- The GUI browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
  and `NANOPNP_REQUIRE_BROWSER=1` here; Playwright 1.65.2 looks for build 1255.

## Open

None.

## Next

Run `/np-ship wp 7.07` on PR #707 (`.claude/skills/np-ship/wp.md` §0), its head the land's sha. The PR body's
**Measured** gains the implement helpers' usage lines that the main session holds.
