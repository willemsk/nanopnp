# WP8.01 hand-off

## Step

Plan, first helper: the draft is committed and two questions are with the author.

## Done

- `docs: WP8.01 plan draft`: `wp8.01-the-kits-trial.md`, whole but for the rulings.
- `docs: WP8.01 hand-off, plan draft`: this note.

## Measured

- 109,694 triangles: 2WCD's mesh at size scale 0.6.
- 22, 153, 143 and 160 s: rungs 3 to 6 of 19 of `trial`'s solve.
- 3,489 words in the plan; 1,628 outside Grounding and Implementation details, of 1,650; 1,042 in
  Implementation details, of 1,100.
- 435 min serial against 381 min in lanes: 54 min, 12%.

## Decided

- Fable 5.2 at high plans. The author answered "Lanes where they pay"; the estimate says serial (D12).
- The draft's solve of `trial` started at 09:04 UTC into `.git/wp8.01/fixture/`. Its `solve.log` opens with
  `start <epoch>` and ends with `exit <status> end <epoch>`; without that last line it died with this helper,
  and item 1's `RUN` solves it again.
- Close calls for the report: K7, C2 and P2 bind the median and the nearest-rank 95th percentile, where K7's
  text names no percentile; C1 and C2 are read on the best passing route, a raster among them; the Colab
  tool's release is of the plan's own day; 7 to 11 agent hours against the phase plan's 5 to 10; twelve
  decisions, since the plan fixes seventeen protocols.
- What an answer changes. Colab, "I run the command myself": the author runs `colab.sh` and pastes its JSON,
  and item 9 hands back `ASK` with the command. "No graphics-card run now": item 9 and both Colab scripts
  leave. "Pictures alone": D9 and item 11's page leave; the static build stays for Colab.
- `phase-8-survey.md` is taken into Grounding and deleted in the plan's commit; the Phase 8 plan's entry and
  the stream's page link the plan instead.
- No clause changes and no identifier is born. The rulings' record is
  `specification/history/wp8.01-the-kits-trial.md`, with its `.holds.yaml`.

## Open

1. "How should the graphics-card measurement sign in to your Google account? The trial rents a Colab graphics
   card for about 15 minutes to measure how smoothly the large map pans. You ruled on 4 December that a
   session does this with a login you store once (RUL-P8.1-5). Google's command-line tool turned out to take
   no simple token: it wants a login file made by Google's gcloud tool, or a person who signs in at a prompt.
   So how the login reaches a session is still open." Options: "A login file, stored once (Recommended)", "I
   run the command myself", "No graphics-card run now".
2. "Do you want a page where you can try the trial screen yourself, beside the pictures? The phase plan has you
   judge from rendered pictures whether the new foundation limits the design. The trial builds a
   self-contained copy of the screen anyway, for the graphics-card run; publishing it as a private page is not
   in the phase plan, so it is yours to add or leave." Options: "Pictures and a page to try (Recommended)",
   "Pictures alone, as planned".

## Next

Read `docs/plans/phase-8/wp8.01-the-kits-trial.md`, then `.claude/skills/np-plan/rulings.md`. Write the two
rulings as its record; set D8, D9, the *Your call*, the status line (both helpers' models) and the open
questions; put the solve's time into Grounding D1 and the *Cost*
(`grep -E '^(start|exit)' "$(git rev-parse --git-common-dir)/wp8.01/fixture/solve.log"`), or "not measured".
Delete the survey and move its links. Replace `docs/plans/phase-8/current.md`'s In brief and Position. Run
`review.md`'s self-check; mind the word counts. Commit `docs: WP8.01 implementation plan`, open
the pull request `docs: plan WP8.01: The kit's trial`, and hand back `DONE` with the manager's summary.
