# WP8.19 hand-off, ship: the close is confirmed and folded; QR-07's whole solve is next

- **Step:** Ship of Phase 8 (`np-ship/phase.md`). Part 4 (#1108, `claude/loving-ride-9az0rw-part4`) is at step 3, before
  its review. Parts 1 to 3 are reviewed.
- **Done:** `docs: fold the notes into the 0.9.0 release` (the fold, `CITATION.cff`, the three wheel lines, the README's
  roadmap, the streams' pages and the phase plan's status); this note.
- **Confirmed on this tree:** the other packages are merged; open decisions 1 to 16 are settled or carried; the findings
  log is `closed`; no review item of the phase is open; `changelog.d/` holds its README alone; `uv run just docs`
  passes. Part 4 is not behind `main`.
- **Measured:** nothing new.
- **Decided:** as before: the author is away, and the main session answers an `ASK` on their delegation; merging is theirs.
- **Open:** nothing.
- **Next:**
  1. Read `<git common dir>/speedup/whole.log` and `speed-up.json`. Copy that JSON to `docs/project/speed-up.json`
     (it holds the old record with `whole` replaced). In the phase plan's *End-of-phase report*, add QR-07's elapsed
     seconds and peak memory beside 2,000 s and 9.6 GiB (not gated; RUL-7.16-2), bring the `pardiso.against_umfpack`
     paragraph up to date, and take the fold and `CITATION.cff` out of "Four things are the ship's". Commit.
  2. The platforms: read the `ci.yml` dispatch on part 4's branch; each `platforms` leg and self-test must pass.
     Windows is the first run of REV-p1001-1's test.
  3. The screen review and digest of the whole stack's screens (`/np-gui`, diff against `origin/main`), by `WORKER` for
     `gui-reviewer`, then `PUBLISH`. Screens changed: the map's column (colour bar and key), Analysis's tree and its
     forms of a difference, a long list in a table's cell, *Prepare structure*'s fetch, the *Value* heading, and the
     narrow, 200 % and text-spacing layouts. A screen fix goes in before the hunt.
  4. Record under #1108's **Verification** the base `9ab777ed771331dc486af49d115ba9564fe61118` and the landed head,
     then hand back `REVIEW`. Look hardest at the redraw's order of reads (`gui/web/turn.py`, `molecule/view.ts`), the
     correction of how the card's control is timed in `frames.cjs` (it changed whether the zoom's line gates), the
     exactness script's correction, and `SearchControl` (REV-8.19-7).
  5. After the review, `SKILL.md` §4 steps 3 to 5: the report's cost row for WP8.19 ends at item 56; the sizes are of
     `26e127d`.
