# WP8.19 hand-off, ship: the platforms' red run; every mark of the audit is met

- **Step:** Ship of Phase 8 (`np-ship/phase.md`). Part 4 (#1108, `claude/loving-ride-9az0rw-part4`) after its review,
  [`wp8.19-5.md`](../../code_reviews/wp8.19-5.md). Parts 1 to 3 (#1104, #1105, #1107) are reviewed. All four are drafts.
- **Done:** `2c061c4bf` test: ask once whether a refused structure is held open; `68a3d09eb` fix: the keys' walk waits for a
  build to end; `b24525347` fix: a run that did not start names its error in the log.
- **Measured:** Beside eight busy processes and two other kits, Continuum's region took 4.3 to 6.8 s to build, where the script
  gave it 4 s. With the fix, K3 on Continuum meets all 17 actions in both themes.
- **Platforms:** run 52122822622 on `e503172a5` was red on macOS and Windows.
  - Both: the test of a structure held open, a fault of the test, fixed.
  - Windows: VER-126 (k), *The run failed. The log says why.* The route says this only where the server could not start the
    run's process, shown by forcing each kind of failure. Which call failed, and why, is **not known**, and nothing is claimed
    fixed. The next red run prints the end of the log with the error's class.
- **Found, not fixed.** The first two are older than this package and need a review item, which the ship writes:
  - A NetCDF trajectory cut short in its header, or without a frame, ends stage 1 in a bare `IndexError`, and an altered TRR
    header can end it in `EOFError`; `load_universe` turns neither into a refusal.
  - An XTC file with an altered first frame can crash the process inside MDAnalysis (signals 6, 8 and 11).
  - A lead, by reading alone: `atomic_write_bytes` replaces a file once, with no second try. On Windows that fails while another
    process reads the file. A study's first run replaces none, so it did not cause the red run.
- **Decided:** the main session pulled finding 5 into this package on the author's delegation, open to the author's change.
  What the session decided at the screen fixes stands in this note at `4a6635d32`.
- **Marks:** `speed.sh` and `rest.sh` ran in full on `e503172a5`, with every mark met. Their results are
  `/tmp/claude-0/s/113256381731/scratchpad/final/speed-e503172a5/record.json` and `rest-e503172a5/record.json` beside it, their
  `marks` in the form of `docs/design/audit/wp8.19.json`. K3 on Continuum met at its second take, alone; the first miss was the
  script's (`68a3d09eb`).
- **Digest:** topic `close`, round 1; its six marks are the author's, collected before the merge. The page's URL goes to
  `<git common dir>/wp8.19/gallery/close/url`.
- **Open:** nothing for the builder. The platforms run again on the grouped head.
- **Next:**
  1. Put both runs' results into the audit's record, `docs/design/audit/wp8.19.json` (`about`, `after_the_ship`, `marks`), and
     into the end-of-phase report, `docs/plans/phase-8/phase-8-the-workbench-rebuilt.md`, with the commit each was taken at. The four
     other files' K1 to K3, `cut` and `words` are the review's. Then close finding 10 in `docs/code_reviews/wp8.19-5.md`.
  2. `np-ship/SKILL.md` §4 steps 3 to 5, with the review's reply as `docs/code_reviews/wp8.19-5.md` holds it. The report's cost
     row for WP8.19 ends at item 56, and its sizes are of `26e127d`.
  3. #1108's text: it counts nine other items beside REV-8.19-6, where the re-plan list now has fifteen in all. Its last
     body is `<git common dir>/wp8.19/pr1108.md`.
