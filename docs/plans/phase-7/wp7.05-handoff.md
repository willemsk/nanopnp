# WP7.05 hand-off

## Step

Plan, fourth helper (Fable 5.2 at high): the third round's answers are recorded, the Phase 7 plan is amended by
one package, and the plan is finished, self-checked and committed; its pull request is open. The plan step ends
here.

## Done

- `61eefbd` `docs: amend the Phase 7 plan — a field's name set in the physics model, WP7.18`: RUL-7.05-4,
  RUL-P7.2-1 with its record and holds file, WP7.18's entry, §8.1's Phase 7 row, §8.3 and §2.7's v0.8 row.
- `794636d` `docs: WP7.05 implementation plan`: the plan, RUL-7.05-5, §3.1's NOTE on a definition over a solved
  run, §5.3.5's sentence, §5.1's two rows, VER-92 with its rows of Appendix A, REV-7.05-1 and the stream's page.
- `docs: WP7.05 hand-off, plan done`: this note.

## Measured

- 5,106 words in the plan (cap 3,850): 1,330 in Grounding, 1,536 in Implementation details (cap 1,100), 2,240
  outside both (cap 1,650); 275 in the In brief. RUL-7.05-2 exceeds the caps.
- 3,120 words in the Phase 7 plan without its report; 2,938 before the amendment, against a target of 2,750.
- 13 s: the strict documentation build on `794636d`, exit 0.

## Decided

- Round three, verbatim. Field names: "In the physics model". Ion currents: "As solved, limits stated
  (Recommended)".
- The new package is WP7.18, built after WP7.05 and before WP7.06. It keeps the last number, since records and
  open items name WP7.06 to WP7.17. Its entry holds what the option stated: a table in the physics model's file,
  a new version of the case file's format, a table in the Physics suite, and no stored result moved.
- The estimate rose by the option's cost, with 4 touches taken for "a touch more": 21 sessions, 37 to 72 agent
  hours and 104 touches.
- "The variable's description" of the delivery's option is `Definitions.description(name)`, the library's
  sentence for an entry and for the two components of a current density; its wording is in the plan's details.
- Part (f) of VER-92 is in `tests/tier1/test_results.py`, on the walked pore's fields.
- The holds lines of RUL-7.05-1, -2, -3 and -5 keep `open: WP7.05`; the plan's item 6 drops it.
- `CLAUDE.md`'s lines of `post/` and `api/` are not edited: the last note listed them, and a note of a helper
  does not authorise that file's change. The author may ask for it.
- The option's own words and previews were read from the session's transcript, as the last note held the labels
  alone.
- The pull request's boxes for the push gate are unticked until the land of this hand-back passes.

## Open

None.

## Next

The author merges the plan's pull request, `docs: plan WP7.05: The definitions`. Then `/np-carry wp 7.05` builds
from `main`: the first helper of the build reads `docs/plans/phase-7/wp7.05-the-definitions.md` and starts its
item 1 in `src/nanopnp/io/expressions.py`, new, and `src/nanopnp/io/variables.py`, checking it with

```bash
uv run pytest tests/tier1/test_variables.py tests/tier1/test_models.py tests/tier1/test_error_base.py
```

After WP7.05's merge, `/np-plan wp 7.18` plans the names in the physics model.
