# WP7.07 hand-off

## Step

Plan, the version tags ruled, before item 10 is built. Items 1 to 9 are ticked and landed; the package's PR is
[#707](https://github.com/willemsk/nanopnp/pull/707), branch `ccr-e5177109-xnba3l`. Item 10 is unbuilt. No question
is out.

## Done

- This step's commit, `docs: WP7.07 hand-off, the version tags ruled`: RUL-7.07-4 added to
  `specification/history/wp7.07-the-librarys-shape.md` and its `.holds.yaml`, RUL-7.07-3's consequence pointing to
  it; §2.7's Versioning NOTE's last sentence replaced and §5.5's stage-of-one's-own schema set to
  `nanopnp/stage/<name>/v0.8`; the plan's status, In brief, pointers, D9, a D9 grounding bullet, item 10's details
  and done-criterion, a `test_store.py` *Verification* row, *Out of scope* and *Open questions*;
  `docs/plans/phase-7/current.md`'s WP7.07 line.

## Measured

- The plan: 4,325 words outside its Outcome; 1,046 in `### Grounding`, about 1,100 in `### Implementation details`,
  about 2,160 outside both. Before this step: 4,227, 1,005, 1,101 and 2,121. The In brief: 280 words.
- `decisions.py --check`: passes.

## Decided

- `v0.8` is the open series' release identifier (Phase 7's, `docs/plans/phase-7/current.md`; the case schema is
  `nanopnp/case/v0.8`), so a stage of one's own takes it by §8.2.7 G6.
- No REV item: the renumbering is pulled into item 10, and the four internal tags are ruled kept.

## Open

None.

## Next

An `np-builder` builds item 10 of `docs/plans/phase-7/wp7.07-the-librarys-shape.md` by `/np-implement wp 7.07`, its
details under *Item 10, the record's numbers*; its done-criterion runs `uv run pytest tests/tier1/test_names.py
tests/tier1/test_qoi_stage.py tests/tier1/test_extensions.py tests/tier1/test_model_interface.py
tests/tier1/test_store.py`, and the land runs the rest. Then `/np-ship wp 7.07`.
