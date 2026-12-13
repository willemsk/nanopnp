# Code review wp7.14: the refusals reworded

2026-12-05 · PR #735, head `011d7549` on base `b2494322` · scope: the package's diff, `git diff b2494322...011d7549`
(175 files), against the plan
[`docs/plans/phase-7/wp7.14-the-refusals-reworded.md`](../plans/phase-7/wp7.14-the-refusals-reworded.md), FR-35
and its NOTE, QR-12 and its NOTEs, VER-88 (e), RUL-7.14-1 to RUL-7.14-3, REV-254, REV-269 and §8.2.13 N1 ·
reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (6 findings) as input ·
status: completed.

Tests run after the fixes: 32 Tier 1 files that read the changed texts or the checker, `test_error_base.py`,
`test_switches.py`, `test_charge_*.py`, `test_region*.py`, `test_pore_shapes.py`, `test_probe_grid.py`,
`test_extensions.py`, `test_sweep_*.py` and `test_stability_golden.py` among them: 471 passed. `text_findings` on
`src/nanopnp`: no violation, no stale row. Probed outside the suite with scratch scripts that are not kept:
each changed function's formatted values and imperative remedy verbs, old against new; the counted rules over the
keyword texts of every error raise; each text that ends on a formatted value; the Tier 2 to 4 and
`test_gui_screens.py` patterns against the source. The commit hook ran Tier 1. No `gate.sh run`, `--nightly`,
`--slow`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 6 are the hunt's findings, in its order; 7 to 9 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/validation/errors.py:718`; `geometry/profile.py:233` | Axis 2 (RUL-7.14-1). `text_findings` skips each `BUILTIN_RAISES` raise, and some of those texts reach a user. `check_loop`'s helpers reach `PoreProfile`'s validator and `RegionGateError`'s `measured` (`region.py:1050`). The repeated-vertex text held a semicolon. `validation/probe.py:_check_disjoint`, also listed, held a semicolon, *would* and *may*. Confirmed | Fixed (`e7f795d`): the profile fragment drops its semicolon. It stays a lower-case fragment because the gate template reads it mid-sentence. The probe refusal is three sentences with no modal verb. The proposed checker change is refuted: D1 rules a `BUILTIN_RAISES` raise out of the rewording and D4 out of the check, so reading some rows would move a decision of the plan. `io/case.py:_names_are_names` already reads as sentences. `pipeline/registrar.py:_open` is a programmer's wrong call, and `test_extensions.py` reads its words. |
| 2 | Nit | `src/nanopnp/geometry/region.py:751`, `geometry/shapes.py:336` | Axis 2 (RUL-7.14-2). The gate errors now take keyword arguments, so `_raise_text` never reads those texts. Two of them used "section 5.3.1" as a word. Confirmed | Fixed (`e7f795d`): the texts read "an edge that no boundary name of the case fits" and "an edge that a boundary name of the case fits". A scan of every error raise's keyword texts for the semicolon, modal, code and length rules found these two and finding 7, and nothing else. **Left to the author**: have `text_findings` read the gate classes' keyword fields (`criterion`, `measured`, `threshold`, `where`, `gate`, `quantity`, `detail`, `location`) for the semicolon, modal and code rules only, because they are fragments by design. That needs a rule subset per reading site and its synthetic cases, which is more than a small edit and extends D4's reading sites. |
| 3 | Nit | `src/nanopnp/charge/fields.py:178` | Axis 2 (RUL-7.14-2). `Charge gate: {gate}{where}. {quantity}` put the location after a gate text that ends in a bracket (`(PHY-19)`, `(… QR-03)`, `(PHY-16 …)`). The bracket then did not end its sentence. Confirmed | Fixed (`e7f795d`): `Charge gate{where}: {gate}. {quantity}`. The `gate` and `location` fields are unchanged, and no test reads the joined text. The changelog line follows. |
| 4 | Nit | `src/nanopnp/validation/errors.py:805` | Axis 2 (RUL-7.14-1; the changelog's "each with a capital and a full stop"). The `stop` rule passes any text whose last word holds a formatted value, so 120 texts end with no full stop. Confirmed for the texts | Fixed (`e7f795d`): the 49 texts that end on a plain value (a version, a list, a number, a schema) now end with a full stop. Texts that end on an embedded error, a remedy, a hint or a multi-line layout keep their own ending. The proposed checker change is refuted: VER-88 (e) passes a full stop "where no formatted value or name stands there", so narrowing it to `{error}` moves the clause. |
| 5 | Nit | `changelog.d/wp7.14.md:21` | Axis 2. The changelog gave `WallSizeGateError` and `MeshQualityError` the template `The <gate> gate fails: …`. Confirmed | Fixed (`e7f795d`): the changelog quotes each of the three templates as it reads. |
| 6 | Nit | `src/nanopnp/validation/errors.py:717` | Axis 1. `text_findings` always reads the module's `BUILTIN_RAISES`, so a synthetic source could be skipped by a real row. Confirmed | Fixed (`e7f795d`): `listed`, as `raise_findings` has. The synthetic VER-88 (e) test passes `LISTED`. |
| 7 | Nit | `src/nanopnp/charge/stage.py:487` | Axis 2 (FR-35's NOTE, 25 words). The water-facing gate's `quantity` was one 27-word sentence. The checker does not read keyword texts (finding 2). Confirmed | Fixed (`e7f795d`): two sentences, the rule's reference in the closing bracket. |
| 8 | Nit | `src/nanopnp/io/switches.py:97`, `:114`, `:126` | Axis 2 (RUL-7.14-2; the modal rule). The three `why` reasons, which `_conflict_message` and `Conflict.__str__` print, used `PHY-07`, `PHY-23` and `NUM-02` as words and held *would*. Item 2 left them. Confirmed | Fixed (`e7f795d`): each states the rule in words, with its codes in a bracket that closes the sentence. `Relation.why` is in no hash or stored text. |
| 9 | Important | `geometry/contour.py:129`, `geometry/gate.py:37`, `mesh/generate.py:68` | Axis 2 (FR-35's NOTE, a description of at most 25 words). The stage 4, 5 and 6 templates join `{criterion}: {measured}, against {threshold}, {where} (…)` in one sentence. VER-88 (e) counts each value as one word, so the template passes. Rendered, a sentence is about 30 to 50 words: the stage-5 offset gate's `measured` (`region.py:517`) is 30 words alone, and the contour radius-profile gate renders at about 45. Doubt (a judged rule) | **Left to the author**. Recommendation: split each template into two sentences, the measured value with its place and then the limit (`… {measured}, {where}. The gate asks for {threshold} (…).`), and reword the about 40 raise sites' fragments to fit. No test reads `against`. The change rewords every geometric gate's diagnostic, which is more than a small edit. |

The fix commit is `e7f795d` (`fix: close the review gaps in the reworded refusals`). This report is its own commit.
No test was dropped: the package adds two tests, both VER-88 (e) checks of a core mechanism, and changes only
`match=` patterns and assertions otherwise. Open: findings 2 (the checker's reading) and 9, for the author.

## Checked and found true

- **The values, places and remedies (QR-12; D2, D5).** Old against new, in every changed function: five functions
  lost a formatted expression, and each kept the value (`rendered` sliced to capitalise it, `'; '.join` became
  `' and '.join` or `', '.join`, `error` became `str(error).rstrip('.')`). No imperative remedy was lost: `re-run`
  became *Run … again*, and `use symmetry.axis: auto` became `Set structure.symmetry.axis: auto.`, the full case
  path. The four gate classes keep their fields (`criterion`, `measured`, `threshold`, `where`, `gate`,
  `quantity`, `value`, `location`, `detail`), and each template still names the gate, the quantity, the limit and
  the place.
- **The changed tests (D5).** Each `match=` and assertion is as narrow as before or narrower:
  `"unknown correction driver"` became `"correction driver 'ionic-strength' is unknown"`, and `f"({leg} leg)"`
  became `f"Geometry comparison, {leg} leg:"`. Exact `==` texts follow the new words in full. The Tier 2 to 4 files
  and `test_gui_screens.py`, which no commit runs, hold no pattern the source lost.
- **The texts the checker does not read.** `wall_of`'s `refused()` reasons are sentences. `wall_distance_remedy`
  names `numerics.mesh.wall_h_nm` or the supplied file and `nanopnp mesh … --wall-h-nm` (QR-12's remedy NOTE).
  `_REJECTED`'s three reasons end in `(NUM-21).` `post/qoi.py`'s route refusal keeps both currents, the
  difference, the tolerance, the opposite-sign hint and its remedy (take the reaction flux on cis).
- **The exemptions (D4).** `STYLE_EXEMPT`'s two rows are `io/expressions.py:_admit`'s fragments, which `refuse()`
  opens with the expression and closes with its full stop. `STYLE_LEFT_OUT` is `("gui/",)`, as REV-269's
  *Joined* line says.
- **`VectorFieldError` (D6).** It subclasses `UnknownNameError`, so it exits 3 and needs no code of its own.
  `_held` raises it and `_carried` catches it by class. No library reader of a message's words is left but
  `validation/probe.py`'s read of NGSolve's `not in mesh`, which is a foreign text.
- **No stored text moved (D5).** `structure/cavity.py:straightness_warning` and `joggle_warning`,
  `sweep/plan.py:_warnings`, and the stabilisation and model notes are not in the diff.
- **Records.** FR-35's NOTE carries RUL-7.14-1 to RUL-7.14-3 and the polish pass. VER-88's row has its part (e).
  REV-254 is `fixed`, and REV-269 holds the suites' words with its *Joined* line. Each identifier in a test name is
  VER-88, a core mechanism.
