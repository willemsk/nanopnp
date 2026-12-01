# WP7.01 hand-off

**Step.** Implement, item 9's check: items 7 and 8 are ticked; item 9's records are committed, and its `RUN` of item
7's command on the checkout is handed back. Item 10 is the ship's.

**Done.**

- `5fe31ba` build: NGSolve and Netgen 6.2.2608, the thirteen walks re-pinned (WP7.01 item 7)
- `dc44c85` docs: tick WP7.01 item 7
- `4b44a68` build: the declared minimums are the locked versions (WP7.01 item 8)
- `4cc1d98` docs: tick WP7.01 item 8
- `e97fca1` docs: the records of the dependency updates (WP7.01 item 9)
- This commit, `docs: WP7.01 hand-off, implement`.

**Measured.**

- Item 7's runs, `-n auto`: before 43 passed in 266.65 s, every walk within 2.898e-12 of its pin; after 43 passed in
  268.91 s, recording. The fold's lines are in `/home/user/nanopnp/.git/wp7.01/fold.log`; the table is item 7's
  Outcome.
- Step 6's files with item 6's three walks and `test_dielectric_field.py`: 62 passed in 19.5 s, drift 0.
- `uv run just docs`: exit 0. `tests/tier1/test_gui_selftest.py` with `test_dielectric_field.py`: 32 passed.
- Sessions: plan 1 session, 3 sub-agents, 1.2 agent hours, 4 touches, claude-fable-5-2 0.24 M out, 21 M cached,
  claude-opus-5-5 0.01 M out, 2 M cached; implement items 1–4 0.6 agent hours, 0 touches, claude-opus-5-5 0.05 M
  out, 12 M cached; items 5–7 step 2 about 0.5 agent hours, 0 touches; reading of the first implement helper 7,578
  words before its first edit.

**Decided.**

- Item 7: 2wcd-charged's drift 1.179e-04 (`currents_A[Na+]`) is within D5's 10⁻³; its two older meshes left the file,
  so it holds one mesh with `moved_tolerance` none, and an unseen mesh of it elsewhere fails until D9 folds it.
- Item 8: CON-06, ADR-001's decision and stage 10's row state the NGSolve floor too, and moved to 6.2.2608 with §2.6.
- Item 9: the `webgui` NOTICE says 6.2.2608 pins 0.2.39 as well (read in `netgen/webgui.py`); the licences file
  already names the lock's versions. The recording worktree is removed; `/home/user/nanopnp/.git/wp7.01/` keeps the
  logs and records.

**Open.** None.

**Next.** Read `.claude/workflow/helper.md`, `.claude/skills/np-implement/SKILL.md`, then the `RUN`'s log,
`/home/user/nanopnp/.git/wp7.01/final.log`: it must end `exit 0` with each of the thirteen walks `same-mesh` under
`number stability on linux-x86_64/X86_V3`. Then tick item 9 (`docs: tick WP7.01 item 9`), and read
`.claude/skills/np-implement/finish.md` for *Finishing*: no PR is open for the branch, so it opens the package's PR,
`feat: WP7.01 — …`, a draft under D9, its **Measured** from this note, and item 7's table in its body.
