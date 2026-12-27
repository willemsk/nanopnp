# WP8.19 hand-off, ship: the review's two open findings; the last marks are to be run

- **Step:** Ship of Phase 8 (`np-ship/phase.md`). Part 4 (#1108, `claude/loving-ride-9az0rw-part4`) after its review,
  [`wp8.19-5.md`](../../code_reviews/wp8.19-5.md). Parts 1 to 3 (#1104, #1105, #1107) are reviewed. All four are drafts.
- **Done:** `7fad3e1d1` fix: a refused trajectory is closed, as its structure is (WP8.19), which is finding 5. For finding
  10, `speed.sh` and `rest.sh` are written and tried, not run in full.
- **Measured:** `tests/tier1/structure` and `tests/tier1/architecture`: 284 passed. Seven of the eleven cases of
  `test_ver48_a_structure_read_or_refused_is_not_held_open` fail on the code before the fix. DCD, XTC, TRR and NetCDF files
  cut or altered at some 400 to 900 places each: none that was refused stayed open, and no TRR message changed but one, for an
  altered text length (`header` is now `string`).
- **Decided:** the main session pulled finding 5 into this package on the author's delegation, open to the author's change.
  What the session decided at the screen fixes stands in this note at `4a6635d32`.
- **Found, not fixed** (older than this package, for the main session to place):
  - A NetCDF trajectory cut short in its header, or with no frame, ends stage 1 in a bare `IndexError`, and an altered TRR
    header in `EOFError`; `load_universe` turns neither into a refusal.
  - An XTC file with an altered first frame can crash the process inside MDAnalysis (signals 6, 8 and 11).
- **Scripts:** in the session's scratchpad, `/tmp/claude-0/s/113256381731/scratchpad/final/`, because a helper in a worktree
  may not write to the shared git folder. The main session runs them there. Each writes
  `record.json` to `speed-<sha>/` or `rest-<sha>/` there, its `marks` in the form of `docs/design/audit/wp8.19.json`. `rest.sh`
  takes K11 too. Neither takes `cold` or `bytes`, so C1's first page meets a colder server than in the audit.
- **Digest:** topic `close`, round 1; its six marks are the author's, collected before the merge. The page's URL goes to
  `<git common dir>/wp8.19/gallery/close/url`.
- **Platforms:** run 52098745916 on `f2501e23f` was all `success`. The screen fixes, the review's and this one came after it,
  so the platforms run again on the grouped head.
- **Open:** nothing for the builder.
- **Next:**
  1. Put both runs' results into the audit's record, `docs/design/audit/wp8.19.json` (`about`, `after_the_ship`, `marks`), and
     into the end-of-phase report, `docs/plans/phase-8/phase-8-the-workbench-rebuilt.md`, with the commit each was taken at. The four
     other files' K1 to K3, `cut` and `words` are the review's. Then close finding 10 in `docs/code_reviews/wp8.19-5.md`. By
     the plan's D6 a miss is a fault: hand it back.
  2. `np-ship/SKILL.md` §4 steps 3 to 5, with the review's reply as `docs/code_reviews/wp8.19-5.md` holds it. The report's cost
     row for WP8.19 ends at item 56, and its sizes are of `26e127d`.
  3. #1108's text: it counts nine other items beside REV-8.19-6, where the re-plan list now has fifteen in all. Its last
     body is `<git common dir>/wp8.19/pr1108.md`.
