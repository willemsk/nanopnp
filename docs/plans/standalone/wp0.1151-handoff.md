# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 4 of 8 are built; part 4 is pull request #1157. In part 5, on
  `claude/serene-volta-6tp9jg-part5`, items 45 and 21 to 25 are built: both lanes are joined. Items 26 and 27 are left.
- **Done:** The lanes' four commits, `chore: split …` (WP0.1151 items 21, 22, 23 and 24), and
  `docs: join lanes A and B (WP0.1151 item 25)`, taken without a conflict. The lanes' worktrees are removed.
- **Measured:**
  - `same_tree.py --moved` against `1136660`, functions and statements the same: `charge/protonation` 75, `charge/fields` 83,
    `charge/stage` 73 with `logger` held twice, `validation/explainers` 81, `validation/explainer_export` 71,
    `geometry/region` 81, `geometry/contour` 54, `plot/data` 165. None is missing, new or different.
  - On the joined tree, the lanes' own test files with `tests/tier1/architecture/` and `test_public_api.py`: 802 passed in 102 s.
    The callers that neither lane ran against the other's split, `test_gui_answers.py` and the workbench's sides among them: 558
    passed in 105 s. `uv run just docs` passes.
  - The lanes: estimated at 240 minutes serial and 160 with lanes. The last lane commit came 14 minutes after the base's.
  - `errors.py` is 1,006 lines and `modularity.py` 1,749, both unchanged. The largest new part is
    `validation/explainer_export/index.py`, at 775.
- **Decided:** By the session, none of it a ruling of the author's: the review items under `docs/project/review/` and the dated
  surveys keep the paths they were written with, as in item 19.
- **Open:** Nothing blocks. The browser suite was not run on the joined tree; the part's early run does that.
- **Next:**
  1. Item 26 is with the main session as a `RUN`. Its log is `/home/user/nanopnp/.git/np-wp0.1151-item26.log`. Read its summary: it
     passes where pytest reports no failure and no skipped walk. A number outside its tolerance is this package's defect: find the
     moved line, and record no number again. Compare with the base `1136660` before looking for the line.
  2. Tick item 26 with the walks' count and time as its Outcome, then item 27, and set the plan's **Status** to parts 1 to 5 built.
  3. Write part 5's pull request as `.claude/workflow/stack.md` and `pr.md` say: the title to `np-pr-title`, the body to `np-pr.md`
     and the base `claude/serene-volta-6tp9jg-part4` to `np-pr-base`, all in the git common directory. Its **Measured** section
     takes the numbers above. The parts below are #1153, #1154, #1156 and #1157.
  4. Hand back `DONE` with `land: yes`. Part 6 starts at item 28, which is serial.
  5. For browser tests in this container, set `NANOPNP_CHROMIUM` to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
