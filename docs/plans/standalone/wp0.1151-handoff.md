# WP0.1151 hand-off

- **Step:** Implement. Parts 1 to 5 of 8 are built. Part 5, on `claude/serene-volta-6tp9jg-part5`, holds items 45 and 21 to 27.
  Its pull request is written for the main session to open, on the base `claude/serene-volta-6tp9jg-part4`. The parts below are
  #1153, #1154, #1156 and #1157.
- **Done:** `docs: the stored walks agree, and part 5 closed (WP0.1151 items 26, 27)`, with this note.
- **Measured:** Before the tick, `tests/tier1/architecture/`, `test_error_base.py`, `test_public_api.py`, `test_stage_workspace.py`,
  `test_stage_conformance.py` and `test_gui_continuum_side.py`: 157 passed in 66 s. The plan's Outcome of item 26 holds the walks'
  numbers.
- **Decided:** By the session, none of it a ruling of the author's: the run of item 26 that counts is the one with CI's cap on the
  processor's features, because the plan's command alone skips the seven guard walks on this machine.
- **Open:** Nothing blocks. The review of part 4 left one nit to the author: `modularity.py:function_literals` has no caller, and
  the reviewer recommends deleting it with its row in `errors.py` and lowering both files' counts in the size test
  (`docs/code_reviews/wp0.1151-5.md`, finding 2). No review item holds it yet.
- **Next:** Part 6 starts at item 28, and is serial.
  1. Read D7 and *Grounding*'s list of the strings, `errors.py`'s entries and the scripts for item 28, then D8 with its table of
     parts for item 29.
  2. In item 29, and in every lane and join of parts 7 and 8, search `tests/` for reads of the split module's source
     (`__file__`, `getsource`, `glob`, `read_text`), as *Implementation details* now says. The targeted choice of tests missed two
     such tests in part 5, and its first push gate failed on them. Put this in each lane's prompt.
  3. For the guard numbers on this machine, set `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`.
  4. For browser tests in this container, set `NANOPNP_CHROMIUM` to
     `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`, and run
     `uv run just web` once in a new worktree.
