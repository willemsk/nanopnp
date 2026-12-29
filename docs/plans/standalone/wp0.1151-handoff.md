# WP0.1151 hand-off

- **Step:** Implement is done. Part 10 of 10, the top part, is built on `claude/serene-volta-6tp9jg-part10`, whose base is
  `claude/serene-volta-6tp9jg-part9` (#1162). Items 53 to 59 are ticked, and the plan is `delivered`.
- **Done:** One commit for each item since item 53: 54 (the tick), 59, 56, 55, 57 and 58, in that order.
- **Measured:**
  - Item 57: `tests/tier1/gui` 1,080 passed; `web/tests/` 552 passed and 2 failed as they are marked to; 50 tests in a browser
    passed (`tests/gui/suites`, `tests/gui/views` and four files of `tests/gui/frame`). Renders of Analysis, Study and Meso gave no
    page error, and no name or box is cut in 316 checks.
  - Item 56: 20 runs of the file, 13 tests each, all passed, five of them beside a load on every processor.
  - Item 55: the command's and the library's tests, 110 in five files, passed. Item 59: 117 component tests passed.
  - `uv run just docs` passed.
- **Decided:** By the session, none of it a ruling of the author's:
  - Item 57: an integer, a limit, a published parameter and a round tick are written without added zeros, and a value that a run
    recorded keeps them, even one the user once typed. Code that formats a number by itself with Python's `:g` is unchanged.
  - Item 57: the answers were recorded again, and a script then kept only the changes in zeros and the glossary's entry. Six
    strings whose last digits differed from run to run have the zero written after the old digits.
  - Item 56: REV-0.1151-6 explained the failure wrongly. Its **Fixed** paragraph and the plan's Outcome give the cause found.
  - Item 55: a source model that is refused itself, and a refused model of the project, are named too.
- **Open:** REV-0.1151-2 alone, which the package for the screen items takes. Nothing blocks.
- **Next:** The main session lands the branch, opens the pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`, and runs
  `/np-ship` on it. Read closely in the review: `src/nanopnp/density/grid.py:_read_ccp4`, and which callers of `Look.text` and
  `Look.words` pass `exact`.
