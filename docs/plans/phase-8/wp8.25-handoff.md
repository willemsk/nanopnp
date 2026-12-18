# WP8.25 hand-off

**Step:** implement; items 1 to 9 built and ticked. Item 10 (the records) is next.

**Done:**

- `aba5ddc` test: measure the console's tab and Copy Python (WP8.25 item 8).
- `f90bd78` docs: tick WP8.25 items 8 and 9.

**Measured:**

- `render_workbench.py --kit --state-ids console,console-output` over `frame.states.json`: K1 4 of 4 runs, K2 and cut
  8 of 8, K3 28 of 28 actions in each theme, K11 met; no page error; about 1 minute.
- `--states analysis.states.json --only k1,k2,cut,k3,k11 --state-ids copy-python`: K1 2 of 2, K2 and cut 4 of 4, K3
  14 of 14 in each theme after the fix below (12 of 14 before); about 2 minutes.
- `--only k1,k2,cut` over `queue`, `log`, `notice`, `plugin-tab`, `frame-1280`, `focus-1280`, `drawer-900` and
  `stack-700`, the states that show the bottom panel's tab list: K1 16 of 16, K2 and cut 32 of 32; about 1 minute.
- Each state's view area: 962 px at 1440 x 900.

**Decided:**

- Each run took under 4 minutes, so this helper ran them itself rather than handing back `RUN`; the record is
  `docs/design/audit/wp8.25.json`.
- `console` and `console-output` share the new server `consoled` (charged-tube), `console` first, since
  `console-output` spawns the console's process and leaves its lines.
- `copy-python` focuses *Copy Python* and does not click it, because the kit's browser grants no clipboard.
- Item 7's *Console* tab, standing last, moved End: Analysis's K3 keys `bottom-probes` and `bottom-cuts` now count
  from Home (four right arrows to *Probes*, two more to *Cut values*). The frame's `bottom-tab` key still ends on
  *Samples* (met).
- Running Analysis's file without `--only` also runs P1, which fails at once on a file without `views`; WP8.24 used
  `--only` too.
- Looks for the digest (item 11), in the audit's `looks`: IPython's traceback layout (`Cell In[2], line 1`, the
  header spread to the rule's width).

**Open:** nothing is with the author.

**Next:** start item 10 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`: the records it lists (the
ledger's 5-15, 6-6 and 6-7 in `docs/plans/phase-8/audit-ledger.md`, `changelog.d/wp8.25.md`, `docs/guide/python.md`,
`docs/guide/notebooks.md`, `docs/guide/workbench.md`, `docs/guide/plugins.md`, the install pages' `console` extra and
`docs/plans/phase-8/current.md`). Read `.claude/rules/user-docs.md` first, then the guides, and finish with
`uv run just docs`.
