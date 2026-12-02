# WP7.18 hand-off

## Step

Plan, first helper (Fable 5.2 at high): the draft is grounded on `2b8f851`; D1 and D6 are with the author.

## Done

- `docs: WP7.18 plan draft`: the draft, `wp7.18-a-fields-name-in-the-physics-model.md` beside this note.

## Measured

By a spike in a scratch worktree, since removed: `names` added to `io/case.py:Physics`, and
`examples/01-quickstart` keyed with and without a table by `keyed_walk`.

- 3 of 7: the stage keys that differ, `case`, `qoi` and `report`, with the table in the case document's hash.
- 0 of 7: with the table deleted from `io/artefact.py:CaseArtefact`'s parameters; the case's hash is then the
  unedited tree's.
- 137 tracked files name `nanopnp/case/v0.6`: 89 live, 48 records and mockups.
- 2,339 words in the draft: 864 in Grounding, 378 in Implementation details, 1,101 outside both.

## Decided

- The author picked Fable 5.2 at high effort as the planning model.
- Seven of the nine decisions are the plan's or settled. Close calls for the report: a key of the table is the
  library's name, so the ruling's example reads `names: {phi: V}` (D2); a key that is no field of the case is
  unused, never refused (D3); the case document's own key leaves the table out, where `name:` moves it (D4); a
  `v0.6` file reads as its upgrade, by F4 as G6 refined it, and is not asked (D5); the Analysis suite's labels
  stay, Phase 8's (D7).
- The finishing commit owes: the In brief; the work items, the sweep of the 89 live files one for a Sonnet
  sub-agent; `### Verification`, VER-93's parts with VER-47's and VER-71's amended rows; `### Out of scope` (a
  map's and a plot's labels by the model's names, Phase 8, as REV-7.18-1; two stored keys of one library name,
  still refused; the XDMF export's attribute names); the ruling record
  `specification/history/wp7.18-a-fields-name-in-the-physics-model.md` with its `.holds.yaml`; a NOTE on
  `physics.names` in §5.3.1, §3.1's NOTE on a definition, VER-93's row, Appendix A's rows of IF-03 and FR-39;
  the Phase 7 plan's WP7.18 entry, its open decision 15 and `phase-7-record.md`; the stream's `current.md`.
- The outside words will pass their cap of 1,650: trim the decisions' prose, never a fact.

## Open

1. "Where may a physics model's own names for its fields be written?" Options: "In the physics block, any case
   (Recommended)"; "Only in a model's own file".
2. "How are two runs compared when their physics models name the fields differently?" Options: "First run's
   names (Recommended)"; "Refuse until they agree"; "The library's names".

## Next

Read the draft, then `.claude/skills/np-plan/rulings.md`. Record the answers as RUL-7.18-1 and RUL-7.18-2. By
answer:

1. "In the physics block": as drafted. "Only in a model's own file": rewrite D1, D3, D4, D5 and D7. The table
   is a header key, `names`, of `io/models.py:HEADER_KEYS`, read in `_read_model_file` for a physics model alone
   and kept on `ModelFile`. The case schema, `CaseArtefact` and `nanopnp/case/v0.6` stay; only
   `nanopnp/physics-model/v0.8` moves. The run records the table in its manifest's `inputs`, beside `variables`
   (`io/manifest.py:build`, `pipeline/run.py:_manifest`), where `RunData.names()` reads it. `check_names` reads
   `document.models_record`. The tool writes through a new `Project.set_names`, built as `set_exposed`. Ground
   those seams first. Drop the sweep, `LEAVES`' row and D8's `v0.6` part.
2. "First run's names": as drafted. "Refuse until they agree": no `names` argument; a function refuses a pair,
   naming each field whose names differ, and `Project`'s comparison lists it as a problem at `runs`; ground
   `api/project.py`'s comparison first. "The library's names": the argument stays, and §3.1's NOTE has a pair
   read with an empty table.

Write what *Decided* lists as owed, run the self-check of `.claude/skills/np-plan/review.md`, count the plan's
words with `wc -w`, and commit `docs: WP7.18 implementation plan`.
