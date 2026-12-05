# Code review wp7.14-2: the ship's fixes of REV-7.14-1 and REV-7.14-2

2026-12-05 · PR #735, head `58a38c2b` on base `0c8d0c84` · scope: the builder's ship diff, `git diff 0c8d0c84..58a38c2b`
(18 files), commits `c54237c4` (REV-7.14-1) and `21bd5ac5` (REV-7.14-2), against the plan
[`docs/plans/phase-7/wp7.14-the-refusals-reworded.md`](../plans/phase-7/wp7.14-the-refusals-reworded.md), FR-35 and its
NOTE, VER-88 (e) and RUL-7.14-3 · reviewer: `np-reviewer`, Opus 5.5 at medium effort, with no `/code-review` hunt ·
status: completed.

Tests run after the fixes: `test_region.py`, `test_mesh_generate.py`, `test_contour.py`, `test_error_base.py`,
`test_exclusion_shell.py` and `test_region_graph.py`: 93 passed. Probed outside the suite with a scratch script that is
not kept: each of the 45 calls of `ContourGateError`, `RegionGateError` and `WallSizeGateError` rendered through its
class's template, a formatted value as one word and `_at`/`at_point` as their seven words, and run through
`_style_breaks`. The commit hook ran Tier 1. No `gate.sh run`, `--nightly`, `--slow`, benchmark or sweep. Line numbers
are from the reviewed head.

## Findings

No hunt ran for this review; 1 and 2 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/geometry/region.py:329` | Axis 2 (FR-35's NOTE, 25 words; REV-7.14-2's fix). The bilayer-crossings refusal renders as one sentence of 27 words: `Stage 5 junction gate, bilayer plane crossings: N crossings of z = V nm, the profile over z = [V, V] nm at geometry.membrane.centre_z_nm = V nm.` Confirmed | Fixed (this review's commit): `where` ends its first sentence after the profile's z span and states the frame in a second, `It is in the model frame, at geometry.membrane.centre_z_nm = V nm.` (22 and 10 words). The span and the centre, which `test_region.py` and `test_contour.py` read, are unchanged. |
| 2 | Nit | `src/nanopnp/mesh/generate.py:141` | Axis 2 (as 1). The mean wall-length refusal renders at 26 words. Confirmed; the longest-segment one, one word shorter in its criterion, renders at 25 | Fixed (this review's commit): both `measured` texts read `V nm, V x target`, so each renders at 24 or 25. The numbers, `where` and `threshold` are unchanged. |

The fix commit is `fix: close the review gaps in the stage 5 and 6 gate texts`, which carries this report. Open:
none.

## Checked and found true

- **REV-7.14-1.** `_fragments` resolves the call against the package's error classes and reads only the eight keywords
  of `FRAGMENT_KEYWORDS`; `text_findings` drops every rule outside `FRAGMENT_RULES` for them, so length, capital and
  stop never fire on a fragment. The synthetic `FragmentGateError` finds one break each of `semicolon`, `modal` and
  `code` at its line, a `failures.append` call among them, and a 23-word lower-case fragment with a closing bracketed
  identifier passes (the test's expected list is exact). `STYLE_EXEMPT` is unchanged. VER-88 (e) and the plan's D4 list
  and test row say the same.
- **REV-7.14-2's templates.** The three templates read as the item says, stage 6 with its rule sentence. All 45 sites
  render through them. After the two fixes no rendered sentence passes 25 words, holds a semicolon or a modal verb, or
  cites outside a closing bracket. Three sites join a list (`contour.py:255`, `region.py:497`, `region.py:649`); each
  list is one formatted value under FR-35's count, it was so before, and the ship replaced its `; ` joins with `, ` and
  ` and `.
- **No number lost.** Each reworded fragment keeps its values and units. The contour radius-profile gate dropped the
  lumen radius from `measured`, and it stands as `r` in `where`, at the same `.4f`. The junction gate dropped the
  innermost radius at `.9f`; it equals `r2` plus the offset, both printed, and stands as `r` in `where`. The offset
  gate (`region.py:510`) keeps `a`, the z span, the reach `r`, `h_c`, the least radius and `a + h_c`; its `measured`
  holds no number now, and stage 5's `measured` is read by no caller (the GUI reads stage 4's alone).
- **The five assertions.** Each is as narrow as before: the same values (`z = 2.000 to 2.500 nm`, `2 h_c = 0.1 nm`,
  `least radius`, `a + h_c = 0.3000 nm`, `251`), and the region-graph one now names the radius with its unit. No
  tolerance moved.
- **No class, exit code or field name changed**, and no test or clause beyond VER-88 (e), `test_error_base.py` and the
  five assertions.
