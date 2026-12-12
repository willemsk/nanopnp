# WP8.10 hand-off

**Step**: implement, items 1 to 6 done. Item 7 is next.

**Done**

- `9a0a7a4` test: Study's browser test over the solved state (WP8.10 item 6)
- `2b46a17` docs: WP8.10 item 6 ticked

**Measured**

- `test_gui_study.py`, 17 tests, VER-108 (a) to (k): 17 passed in 52 s serial, 43 s on 4 workers (`--dist load`,
  browser required); the server's boot is 14 s of it.
- A run through the queue at 0.1 V on `solved`: 7 s, 19 rungs, the plot's table 100 rows for the 50 mV record.

**Decided**

- `tests/tier1/gui_study.py` holds `served` (from `gui_physics.py`), `show_study`, `row`, `select_tool`, `form`,
  `field`, `action`, `view_id`, `views`, `table_rows` and `write`; a tool's form is waited on by `SHOWN`'s
  field, Runs' by its note `picked`.
- (j) and (k) take a run of the queue through `_ran`: (i)'s where it ran on that server, else one run at 0.1 V
  by the write, so that each test stands alone under `--dist load`. The fixture `shown` restores the study's
  and the sweep's files and clears the held boxes, the whole case and the pick.
- Earlier, still in force: field ids with no case path are `whole`, `more`, `more-value`, `variable-name`,
  `variable-value`, `variable-unit`, `sweep-mode`, `sweep-add`, `axis:<i>`; views' subjects are
  `{source: study/<read>, item, study, title: "<Title>, <study>"}`; `study.states.json` holds the four tool
  states, a minimal `dock` and `keys`, and `kit.cjs` needs `npm ci` in `.claude/scripts/gui/` first.

**Open**

None for the author.

For item 7, faults to judge at the measures:

- A choice's popover over a long list (*More values*, 95 paths) can open over its own button where the field
  stands low in the pane: a mouse click's release then picks the option under the pointer, and *More values*
  holds a path nobody chose (seen at 1440 × 900 with Study setup scrolled to it). The test opens choices by
  Enter. The shared `np-Select` popover's placement is the likely fix (`web/src/frame/Form.tsx`, the `choice`
  case).
- In the narrow areas of Runs the shared `views:table` wraps cells: *Rungs*' names and *Last update* take three
  lines, and *Runs*' row is tall with *Threads* and *Recorded* off to the right (WB-84).

**Next**

The next helper reads `.claude/skills/np-implement/wp.md` and `docs/plans/phase-8/wp8.10-study-and-the-runs.md`,
then starts item 7: fill `.claude/scripts/gui/study.states.json` as the plan's *The measures and the digest*
lists, run `npm ci` in `.claude/scripts/gui/`, `uv run just web` (Node on `PATH=/opt/node22/bin:$PATH`), then
`uv run .claude/scripts/gui/render_workbench.py --kit <r> --states .claude/scripts/gui/study.states.json`, fix
each fault, the two above among them, and hand back `WORKER` for K4's walk by `np-reviewer`.
