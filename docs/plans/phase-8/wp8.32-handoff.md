# WP8.32 hand-off, plan draft

- **Step:** Plan, at *Putting the decisions to the author* (`np-plan/wp.md`). The draft holds `### Decisions` (D1 to
  D12) and `### Grounding`; every other section is unwritten.
- **Done:** `ba5e2a3` docs: WP8.32 plan draft.
- **Measured:** The draft, 2,492 words: 1,180 in `### Grounding`, about 1,100 in `### Decisions`. On the state
  `solved` (three finished runs): `boot` 28 s; `runs.stale` 43 ms; `models.impact` 50 ms; `library.models` 16 ms;
  `models.unused` 4 ms.
- **Decided:** Fable 5.2 at high planned, for the package's signals (the recommendation, taken). Lanes: lanes where
  they pay (RUL-p722-1). Told to the author in the round's brief, as decided by the plan: Overview is the study's own
  row; *Back* is Alt+Left; the map is one view of Study's plugin and draws no line; a cloned study shares its three
  models and copies its sweep, not its runs; the board's pictures of models are left out; *Matrix* is a tab beside
  *Models*; the library's folder setting is read by the command line too; *Run all not run* is left to WP8.28.
- **Open:** Three questions handed back, each with its options (the first is the recommendation):
  1. "What should the Library's table say about each model beside its name? Today no screen lists your models
     together, and a model has only its name and its values: no title and no description. The board you preferred
     (D) drew five columns, Model, What it is, Used by, State and Source, and what the column 'What it is' holds
     was left to this plan (open decision 15)." Options: "A line nanopnp writes (Recommended)"; "A note you write,
     else nanopnp's line"; "Both, in two columns".
  2. "How should the project map show a project with more studies than fit across the screen? Today there is no
     map. The board (B) drew three studies, each a column; at the workbench's usual width of 1440 px about four
     columns fit beside the tree and the properties, and at 1280 px about three. Larger projects were left to this
     plan (open decision 15)." Options: "Scroll sideways (Recommended)"; "Narrow columns, the open study wide";
     "Only the studies that share a model".
  3. "How should the window behind Change… be laid out? Today a study's models are picked from three plain lists
     of names in Study setup, which say nothing about each model and offer only this project's. You ruled a chooser
     over the whole library that shows how each candidate differs from the model in use (board E); its layout was
     left to this plan (open decision 15)." Options: "Three columns, as the board (Recommended)"; "Two columns,
     sources as headings".
- **Next:** Record the three answers as RUL-8.32-1 to RUL-8.32-3 in a new
  `specification/history/wp8.32-the-project-tree-the-map-and-the-library.md` (`np-plan/rulings.md`), and write each
  into D4, D6 and D7 of `docs/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md`, ending their
  *Why/source* with `ruled by the author`. An answer other than a recommendation changes the grounding: a note the
  user writes (question 1) adds a key to the model file (`io/models.py`, §5.3.1's NOTE) and needs its survey. Then
  follow `np-plan/write.md`: the remaining sections, VER-120's row in `specification/07-verification/02-tier-1.md`
  and the traceability matrix, the amendments' items (VER-78 (a), VER-108 (b) and (f), VER-111 (a), FR-31's matrix
  row, `PluginSuite.group`), D12 judged by `.claude/workflow/lanes.md`, `current.md`, the self-check, and the commit
  `docs: WP8.32 implementation plan`. The decisions take about 1,100 of the 1,650 words allowed outside the
  grounding and details: trim first, then, if the plan still exceeds its caps, ask as RUL-8.31-4 did. Not yet
  surveyed, for the work items: the design document's and the guide's pages, the digest's states file, and
  `tests/gui/conftest.py`'s `servers` for the state `shared`.
