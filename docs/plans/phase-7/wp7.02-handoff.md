# WP7.02 hand-off

**Step.** Implement, done: items 1 to 7 ticked, the records written, the package's PR opened, #687
(`feat: WP7.02 — the error base`, head `ccr-10ff6e4d-c3gaxl`). The ship comes next.

**Done.**

- `861a2a5` refactor: the built-in parents dropped (WP7.02 item 6).
- `7afc361` docs: tick WP7.02 item 6 (with its Outcome, the order turned round).
- `6be4c53` feat: NanopnpError joins the public names, and the guides and the changelog note (WP7.02 item 7).
- `564b5c2` docs: tick WP7.02 item 7.
- `1adae91` docs: WP7.02 delivered: the plans, the position page, the knowledge and the review items.

**Measured.**

- `class_findings()` after the drop: `[]`; the drop script removed 65 second parents, the patch 6 more.
- The 22 Tier 1 files the scratch drop had failed, `tests/tier1/test_error_base.py` and `tests/tier2/test_mms.py`: 423
  passed. The verification rows' files (`test_error_base`, `test_errors`, `test_nan_gates`, `test_cli`,
  `test_library_behaviour`, `test_layering`): 94 passed.
- Exit codes by class, `main` (2a478a0) against this branch, every class imported: only `SelectionError` and
  `EditError` moved, 1 → 3; the five new classes added.
- Raises: `InvalidValueError` 241, `UnknownNameError` 50, `MissingFileError` 29, `ComputedValueError` 39.
- `uv run just docs`: green, 17 s.

**Decided.**

- `cli/reference.py` `API_SECTIONS` gains `nanopnp.core.errors` as *Refusals*: the API page builds every `PUBLIC`
  name and failed without it.
- `docs/project/physics-models.md`: a builder may refuse with `InvalidValueError`, `ValueError` or `TypeError`
  (`pipeline/case.py` catches all three).
- REV-254 and REV-242 stay `accepted`, each with a *Fixed in part* paragraph: the words are WP7.14's, REV-242's
  first two points Phase 8's.
- The `ValueError`s of `validation/modularity.py` the tests group reported are `BUILTIN_RAISES` rows, not a miss.
- The push gate (`.claude/hooks/gate.sh run`) has not run on this tree: the land runs it. The PR's Verification
  leaves its box unticked.

**Open.** None.

**Next.** The ship: `/np-ship wp 7.02` on Sonnet 5.5 at medium effort, from PR #687 (`np-ship/wp.md` §0). It
reads the first night's macOS and Windows legs of WP7.01 (`docs/plans/phase-7/current.md`).
