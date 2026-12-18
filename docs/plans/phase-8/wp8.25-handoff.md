# WP8.25 hand-off

**Step:** plan; the draft is committed, and three decisions are with the author.

**Done:**

- `3ac39ac` docs: WP8.25 plan draft ([the draft](wp8.25-python-beside-the-workbench.md), grounded at `64035d7`).

**Measured:**

- 1,864 words in the draft: 1,067 in `### Grounding`, 797 outside it, which leaves about 850 under the cap.
- WP8.23, the nearest measured package: 1 session, 4.8 agent hours, 9 touches, against 12 to 18 hours estimated.

**Decided:**

- The estimate put to the author: about 2 sessions, 8 to 14 agent hours, 6 touches (three answers, two merges,
  the digest's verdict).
- New modules: `api/project/scripts.py` (`script`, `notebook`; `data` and `figure` join `exports.py`);
  `gui/workbench/follow.py` (`Follow`: `catch_up(opened)` returning topics, `settle(root)`, `reading(root)`);
  `gui/workbench/notebooks.py` (the Marimo servers, by project folder); `gui/workbench/console.py` (`Console`,
  `Consoles`) and `console_worker.py` (the child's `main(root, connection)`); `gui/workbench/suites/console.py`
  (`ConsoleSide`: reads `lines`, `state`; writes `run`, `interrupt`, `restart`); `web/plugins/console/`.
- The console's process: `multiprocessing.get_context("spawn")`, a duplex `Pipe`, not daemonic; the child changes
  to the project folder, makes its own session on POSIX, redirects descriptors 1 and 2 into a pipe that a thread
  forwards, reads its connection in a thread (a source goes to a queue, `interrupt` calls
  `_thread.interrupt_main()`, a closed connection ends the process), and runs each source with `ast`: the body by
  `exec`, a last expression by `eval` and `repr`. Ending it: `os.killpg` on POSIX, `taskkill /T /F` on Windows.
- The notebook finds its project as `Path(__file__).resolve().parent.parent`; the script names the absolute folder.
  The page opens a blank tab at the click and sets its address when the write answers; where the browser
  blocks it, a notice carries the link.
- `Opened` holds the `Events`, `Follow`, the consoles and the notebook servers, set in `app.install`; `server.py`'s
  `lifespan` ends them.
- Amendments for the plan's commit: ADR-004's *Built in Phase 8* bullet and its desktop-wrapper NOTE (Marimo's tab);
  §5.3.5's project NOTE (`notebooks/`, exported); §2.6's extras NOTE; VER-115 with its Tier 1 row and Appendix A;
  the design document's WB rows for the rulings; the record
  `specification/history/wp8.25-python-beside-the-workbench.md` with RUL-8.25-1 to RUL-8.25-3 and its holds file.
- The items end with the measures (the states `console` and `copy-python`), the records (the ledger's 5-15, 6-6,
  6-7; the changelog; a guide page) and the digest.
- Close calls for the report: a new browser tab, not a docked notebook; stamps polled, not `watchfiles`; an
  export carries `notebooks/*.py`; the console needs no setting to enable it.

**Open** (the questions handed back):

1. "What should the script that Copy Python puts on your clipboard contain? Today a plot in Analysis can be saved
   as a figure or as a data file, but nothing gives you Python for it. The design says that a view offers a script
   that reproduces it, and not how much the script spells out (Copy Python, D1; WB-108)."
2. "Which views should offer Copy Python and Open in Marimo? Today none does. The design says that 'a view' offers
   them without saying which, and the audit listed the script under Analysis (D2; WB-108)."
3. "What should the Python console in the bottom panel be? There is none today, and the phase plan left its
   process and its limits to this plan. In every option it runs in a process of its own with your open project
   ready as `project`, so faulty code cannot stop the workbench, and the workbench shows what your code changes
   within about a second (D5; WB-108)."

**Next:** with the author's three answers, record RUL-8.25-1 to RUL-8.25-3 (`np-plan/rulings.md`), rewrite D1, D2
and D5 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md` as ruled, re-ground only what an answer
changes, then follow `.claude/skills/np-plan/write.md` from *Work items* to `docs: WP8.25 implementation plan`.
