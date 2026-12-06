# WP8.02 hand-off

**Step.** Plan, first helper done: [the draft](wp8.02-the-alternative-measured.md) holds its Decisions, its
Grounding and, drafted for the recommended answers, its details and work items. Planned by Fable 5.2 at high
effort. Lanes: "Lanes where they pay", by the author (RUL-p722-1); D10 finds serial.

**Done.**

- `docs: WP8.02 plan draft`: the draft and this note.

**Measured.**

- 10, 46 and 61 ms: a JavaScript rasteriser of 110,450 test triangles into 0.63, 3.78 and 5.67 Mpx, Node 22.23.5,
  4 cores, the median of eight.
- 3,278 words: the draft without an In brief; 960 in Grounding, 967 in Implementation details, 1,352 in the rest.
- 255 and 238 minutes: the build serial and in two lanes. By item, in agent minutes: 1, 10; 2, 40; 3, 35; 4, 35;
  6, 35; 7, 25; 8, 20; 9, 30; 10, 25.
- For the In brief's cost: 3.5 to 5.5 agent hours and 4 to 6 touches (WP8.01: 5.1 hours,
  8 touches); 65 minutes of machine time for the solve and about 40 for the two measured runs; 0.03 Colab compute
  units a T4 run.

**Decided.**

- WP8.02 is planned with no amendment first: the phase plan lists it "on a miss alone", apart from "the rest
  provisional", RUL-P8.2-12 fixes its content, and C2 and K4 missed. Its entry's heading still reads "provisional".
- The trial comes back as `spikes/wp8.02/`; the fixture stays `<git common dir>/wp8.01/fixture`.
- The plan adds no test, no requirement identifier and no amendment. The two answers are RUL-8.02-1 and
  RUL-8.02-2.
- What another answer changes in the draft:
  - D1, the canvas alone: D5, item 4, `vtk-route.ts`, vtk.js in `package.json`, the second `kit.sh` run and
    `NANOPNP_KIT_ROUTES`' empty form go; D10 has no lanes to weigh.
  - D1, vtk.js alone: D4, item 3, the worker and D4's grounding go; the one run is `NANOPNP_KIT_ROUTE=vtk`.
  - D8, numbers and pictures: the page, item 7's frozen names and REV-8.01-1's fix go; the static build stays,
    which the T4's run needs.
  - Either single route saves about 45 agent minutes; no page saves about 25.

**Open.**

1. D1: "WP8.02 redraws the field map another way, because its zoom missed the smoothness mark in the chart library
   (Plotly). Your ruling on a miss names two other ways, vtk.js or a canvas of the project's own, and leaves open
   whether one or both are tried. Which should be built and measured before you choose the map's renderer?
   Measuring both is the more general: it keeps both choices open until the numbers are in."
2. D8: "How do you want to judge the new map before you rule on its renderer? The mark that missed is smoothness,
   which a picture cannot show. WP8.01 gave you pictures and a private page to try; nothing says whether WP8.02
   does."

**Next.** A fresh `np-plan` helper, with the author's answers:

1. Read this note and the draft. Record the two rulings as `.claude/skills/np-plan/rulings.md` says, in
   `specification/history/wp8.02-the-alternative-measured.md` and its `.holds.yaml`, each *Added 6 December 2026,
   at WP8.02's plan*, held `open: WP8.02`.
2. Bring the draft to the answers (**Decided**): D1's and D8's rows end "ruled by the author" with their ruling;
   the status line reads planned, not started, and names both helpers' models; *Open questions* reads none. Write
   the In brief (`.claude/workflow/author.md`) from **Measured**.
3. Reword the heading of the phase plan's WP8.02 entry to what holds now, and replace the In brief and the
   Position of `docs/plans/phase-8/current.md`.
4. Run *The self-check* of `.claude/skills/np-plan/review.md` and `uv run .claude/scripts/decisions.py --check`.
   Commit `docs: WP8.02 implementation plan`, open the pull request `docs: plan WP8.02: The alternative,
   measured`, and hand back `DONE`.
