# WP8.10 hand-off

**Step**: implement, items 7 and 8 done; the digest's round 1 built and committed, handed back as `PUBLISH` for the
main session to publish. Item 9, the verdicts, waits for the author's marks.

**Done**

- `393cc42` docs: WP8.10's K4 met (WP8.10 item 7)
- `94fab0b` docs: WP8.10 item 7 done, its Outcome
- `bf6aa05` docs: the records of WP8.10: guide, QR-16's row, changelog, knowledge, review items (WP8.10 item 8)
- `8317cb4` docs: the digest of WP8.10, round 1 (WP8.10 item 8)
- `9918b49` docs: WP8.10 item 8 ticked

**Measured**

- K1 over the 13 states at `bf6aa05`, after every fix of the walk: 0 of 26 runs failing, no page error
  (`render_workbench.py --kit … --only k1 --shots`, about 2 min).
- `uv run just docs` passes, built in 10 s.

**Decided**

- The digest's topic is `study`. Its *before* is today's Study shot by a scratch script over `render_shell.py`'s own
  `launch` and `entry`, the classic server on `--state solved` at 1440 × 900, light: the four tools, the whole case,
  *New study*, the solver chosen and a run picked; kept with the kit's shots in `/home/user/nanopnp/.git/wp8.10/`
  (`classic/`, `kit/`). `picks.json`'s `earlier` reads `classic/index.json` there.
- The describe and crop-check steps (`publish.md` steps 2 and 6) were done by eye: a helper starts no sub-agent.
- REV-262 is `status: fixed`; REV-261, REV-263 and REV-275 stay `accepted`, fixed in part.

**Open**

None for the author until the marks. Three faults seen and put to the author on cards, not fixed: *Case*'s paths
cut by an ellipsis while the view has room (`case`); *Runs*' Threads and Recorded past the right edge at 1440
(`runs-table`); the log's run line naming the study's absolute path (`log`). Left for item 9 or WP8.16, not on a
card: *Rungs*' polite readout says its count at each rung of a followed run; the shared views log "there is no open
view" when a tool's views close during a read; an unset value's hint reads "the continuum model gives unset"; the
whole case writes `{}` for an empty mapping and `0 m` for the membrane's centre.

**Next**

The main session lands, then publishes
`/tmp/claude-0/s/995683941482/scratchpad/gallery/study/` as `.claude/skills/np-gui/publish.md` steps 7 and 8 say,
recording the URL in `/tmp/claude-0/s/995683941482/scratchpad/gallery/study/url`. Once the author has marked the
cards, the next helper reads `.claude/skills/np-gui/collect.md`, hands back `MARKS` for its step 1, and with the
rows goes on at item 9 of `docs/plans/phase-8/wp8.10-study-and-the-runs.md`, as WP8.09's item 12 did.
