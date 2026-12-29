# WP0.1151 hand-off

- **Step:** Implement, part 1 of 8. Items 1 to 3 are built and ticked. Item 4 is handed back as a `WORKER`.
- **Done:**
  - `ee4d2a8` test: a warning that no filter names fails its test (item 1)
  - `2c5fbf4` chore: 14 more ruff families and four mypy codes (item 2)
  - A later commit of item 1's, which closes one more server's output in `tests/tier1/cli/test_cli.py`
  - `92ffaca` chore: Knip fails the front end's build on unused code (item 3)
- **Measured:**
  - Item 1: the whole browser suite passes under the filters (109 tests, 158 s on three workers, run at `ee4d2a8`), as do
    Tier 2 and all of Tier 1, the `ci` tests included.
  - Item 2: example 02's walk repeats its recorded numbers to 3.8e-16 relative.
  - A leak is reported in whichever test runs when Python collects the file, so a failure that names an unclosed file may come
    from an earlier test of the same worker.
  - Item 3: the component tests pass (551, with two expected failures, 367 s), and so does `uv run just docs`.
- **Decided:** By the session. `tests/conftest.py`'s notice on deselected slow tests has a `filterwarnings` entry of its own, and
  one test, which starts a detached server, lets that server's warning through. The Outcomes in the plan say the rest.
- **Open:** Nothing.
- **Next:** The worker of item 4 has committed, or its reply says why not.
  1. Read its commit's list of files, not the files, and run the test files of item 4's done-criterion again, with
     `uv run just web` once before them. Then tick item 4 in a commit of your own. If they fail, revert the commit and hand back
     a second `WORKER`.
  2. Take item 5 (`tests/tier1/architecture/test_file_sizes.py`). Count the files then: items 1 to 4 moved the counts that the plan
     gives at `2bc7764`.
  3. Take item 6, then item 7. Write the pull request's title and body as `helper.md` says, with `(part 1 of 8)` and the chain
     of `stack.md`. `changelog.d/` waits for part 8.
  4. Browser and component tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` in this container,
     because Playwright's own build is absent. `PYTHONTRACEMALLOC=12` names where a leaked file was opened.
