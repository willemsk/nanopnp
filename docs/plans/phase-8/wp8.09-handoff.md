# WP8.09 hand-off

**Step**: plan, done. The plan is whole, its self-check run, and its pull request's title and body are written.

**Done**

- `ae82854` docs: WP8.09 plan draft, the first helper's, as landed
- `c20535c` docs: WP8.09 implementation plan

**Measured**

- The plan's words: 3,838 of at most 3,850; outside `### Grounding` and `### Implementation details` 1,645 of at
  most 1,650; `### Grounding` 1,210; `### Implementation details` 983 of at most 1,100; the In brief 264 of at
  most 275. `docs/plans/phase-8/current.md`: 446 of at most 500.
- The lanes: 970 minutes serial against 810 with two lanes, 160 saved, 16 %.
- The fixture's outline (residues 100 to 130): an isolevel of 0.99 stops its build at *loop topology*, the map's
  largest value 0.8469; 0.02 stops it at *radius profile*, its place r = 2.8361 nm, z = −0.3750 nm.
- `uv run .claude/scripts/decisions.py --check`: exit 0. `uv run pytest -m records`: 3 passed in 16.9 s.
  `uv run just docs`: exit 0, built in 14.8 s.

**Decided**

- The author's answers: a table under the molecule (RUL-8.09-1), the subunit's own wedge (RUL-8.09-2), the
  outline's checks and the charge's (RUL-8.09-3).
- The wedge is two clip planes in the viewer, not a volume masked by the server. Which half a plane cuts is read
  from the vendored bundle's shader and not measured in a browser: item 4's browser check of the cut settles it,
  and `molview.py:_cut` is the one place that changes if the reading is wrong.
- A changed document makes the molecule's view fetch every file again, so no clause promises that *One subunit*
  reads no file.
- Six of the charge's twelve checks are the library's own arithmetic, which no value of a form moves: they share
  the title *The charge map could not be made*.
- The stream's page names no `/np-plan wp 8.09 review`: this helper ran the self-check and wrote the summary.

**Open**

None.

**Next**

The author merges the plan's pull request. Then `/np-implement wp 8.09`, on the branch restarted from
`origin/main`: read `docs/plans/phase-8/wp8.09-meso.md` and start at item 1.
