# WP7.03 hand-off

**Step.** Implement: done. Items 1 to 8 ticked, the delivered records committed, PR #689 opened. Ship next.

**Done.**

- `44fe985` `refactor: the five unit tables read the quantity catalogue (WP7.03 item 7)`, the worker's; its checks
  rerun here: `tests/tier1/test_quantities.py`, `test_variables.py`, `test_figures.py`, `test_comsol_golden.py`,
  43 passed. Diff read.
- `78ea998` `docs: tick WP7.03 item 7`.
- `0e1077d` `docs: the run record's changelog note, the guide and AZ5 (WP7.03 item 8)`.
- `6c43764` `docs: tick WP7.03 item 8`.
- `99fcc46` `docs: WP7.03 delivered: the plans, the position page and the knowledge`.
- `docs: WP7.03 hand-off, implement done`: this note.
- PR #689, `feat: WP7.03 — the run record and the quantity catalogue`, opened against `main` through `gh api`
  (the GitHub MCP tool was refused, 403).

**Measured.**

- `uv run just docs`: passes, 20 s.
- Implement, before the delivered records (the worker's line): 1 session, 4 sub-agents, 1.0 agent hours, 0
  touches; claude-opus-5-5 0.07 M out, 13 M cached; claude-sonnet-5-5 0.01 M out, 2 M cached.

**Decided.**

- Item 7's one behaviour difference is accepted, within D7: `qoi_rows` and `field_unit` now recognise every
  catalogue suffix (`_K`, `_M`, `_ns`, `_Pa`, `_m_s`, `_e` among them), so such a key gets its unit and a stripped
  label. No shipped quantity key ends in one: `post/qoi.py` and `pipeline/run.py` write `_V`, `_A`, `_S`, `_N`,
  `_m3_s` and `_nm`, and `q_net_e` is a protonation record's key, never a run's quantities. `shown` of `_M` is
  `("M", 1.0)`, of `_nm` `("nm", 1.0)`, as before. The review may read it.
- The streams' page, `docs/plans/current.md`, left as WP7.02's delivery left it (its Phase 7 line still says
  `/np-ship wp 7.01`); only the stream's own page was updated.
- The changelog note names the tag `v0.8.0-alpha.3`.

**Open.** None.

**Next.** `/np-ship wp 7.03` on Sonnet 5.5 at medium effort: `.claude/skills/np-ship/SKILL.md`, then its `wp.md`
§0 from PR #689, whose head the land has brought to this branch's `HEAD`.
