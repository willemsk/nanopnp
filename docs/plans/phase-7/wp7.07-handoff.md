# WP7.07 hand-off

## Step

Plan, the author's pull-in before the ship: REV-7.18-2 is item 10 of [the plan](wp7.07-the-librarys-shape.md),
with D9, its grounding on `494d7d52`, its *Implementation details* and two *Verification* rows. Items 1 to 9 are
ticked and landed; the package's PR is [#707](https://github.com/willemsk/nanopnp/pull/707), branch
`ccr-e5177109-xnba3l`. Item 10 is unbuilt.

## Done

- `a6f2c8de` docs: WP7.07 item 10, REV-7.18-2 pulled in. It amends §5.3.1's NOTE on `physics.names`, §5.5 and
  VER-93 (c), and adds RUL-7.07-2 to `specification/history/wp7.07-the-librarys-shape.md` and its `.holds.yaml`.

## Measured

- The plan: 4,075 words outside its Outcome; 961 in `### Grounding`, 1,093 in `### Implementation details`, 2,021
  outside both. Before this step: 3,495, 772, 967 and 1,756. The In brief: 274 words.
- `decisions.py --check`: passes.

## Decided

- `register_output` went with item 3, so the keys go on `post.outputs.Output.keys` and `Registrar.output`'s `keys`.
- An output that extracts must state its keys, and stage 11 refuses a key outside them, so an installed output
  cannot reopen the gap. An extension written for interface 1 that registers an extracting output would no longer
  register, so `Registrar.API_VERSION` rises to 2 (§5.5, RUL-6.17-3). This is recorded in RUL-7.07-2's consequence.
  It was not asked of the author separately: the author's merge of #707 approves it.
- The reservation covers every key stage 11 can write: its always-written keys, `bias_V` among them, and the keys
  of each output the case selects. It does not cover only the numeric ones.

## Open

None.

## Next

An `np-builder` builds item 10 of `docs/plans/phase-7/wp7.07-the-librarys-shape.md` by `/np-implement wp 7.07`
(`.claude/skills/np-implement/wp.md`), on PR #707's head. The item's details are under *Item 10, the record's
numbers*. Its done-criterion runs `uv run pytest tests/tier1/test_names.py tests/tier1/test_qoi_stage.py
tests/tier1/test_extensions.py tests/tier1/test_model_interface.py`, and the land runs the rest. Then
`/np-ship wp 7.07`.
