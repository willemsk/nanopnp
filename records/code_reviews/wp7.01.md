# Code review wp7.01: Python 3.12, the CI pipeline and the dependencies

2026-12-01 · PR #684, head `ce32753` on base `f361f51` · scope: the package's diff, `git diff f361f51...ce32753`
(52 files), against the plan
[`docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md`](../plans/phase-7/wp7.01-python-312-ci-and-dependencies.md),
QR-09, VER-62, VER-80, CON-06, CON-07, CON-09, CON-10, CON-12, §8.2.53 BC22, RUL-P7.1-9, RUL-7.01-1, RUL-7.01-2 and
RUL-7.01-4 (RUL-7.01-3, the three platforms' run, is the ship's item 10, after this review) · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (6 findings) as input · status:
completed.

Tests run: `tests/tier1/test_stability_golden.py`, `tests/tier1/test_number_stability_file.py` and
`tests/tier1/test_dielectric_field.py`, 41 passing after the fixes. No `gate.sh run`, `--nightly`, walk, benchmark
or sweep. Line numbers are the reviewed head's.

## Findings

This review found none of its own beyond the hunt's; 1 to 6 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/validation/stability.py:333` | Axis 2 (VER-62: each mesh lists the environments that deployed it). With `update=True`, a record on a known mesh whose values moved beyond 10⁻⁸ overwrites the values and keeps the old `seen_on`, so the file says environments produced numbers that only the reference environment produced. Confirmed. The hunt's second half, clearing or marking `seen_on` on the older meshes the update keeps, is refuted: `compare` never reads `seen_on`, VER-62's standing ruling keeps those meshes with their values, and an environment that deploys one under the new libraries is held to it at 10⁻⁸ and, if it moved, fails and prints its record, the loud direction; no wrong answer passes | Fixed (`7a70628`): an update that stores new values on a known mesh sets its `seen_on` to the reference environment alone; `test_ver62_an_update_on_a_held_mesh_keeps_round_off_and_stores_a_move` asserts it on a mesh first seen elsewhere |
| 2 | Nit | `src/nanopnp/validation/stability.py:306`; `tests/tier2/data/merge_number_stability.py:30` | Axis 3 (VER-62: no value recorded as zero). On the update path `pin_drift` ran before the zero and finite check, so a zero was refused as "drifts 1.000e+00 from its pin … the update is held", naming a physics drift; a NaN made `max` over `(drift, name)` tuples pick an arbitrary element. The zero still never reached the file, so no wrong number was stored. Confirmed | Fixed (`7a70628`): the check moves into `_record_floats`, which `pin_drift` reads and `fold` calls before the update block, so both the fold and the script's log refuse a zero or a non-finite value by name; the held-update test asserts the message |
| 3 | Nit | `CONTRIBUTING.md:145` | Axis 2 (RUL-7.01-2; §2.6). *Updating a dependency* copied `uv.lock` alone and committed it, yet ends saying the declared lower bound moves with the lock; step 2's command showed neither the redirect to `before.log` and `after.log` nor `NANOPNP_RECORD_STABILITY` that its prose relies on. Confirmed | Fixed (`7a70628`): the opening paragraph and step 4 raise the package's lower bound to the locked version and run `uv lock`, which moves no version; a held update restores `pyproject.toml` with the lock; step 5 commits it; step 2 spells out both runs with their logs and the recording variable |
| 4 | Nit | `src/nanopnp/materials/fields.py:106` | Axis 1 (§8.4.2: a comment says why the code is so). "Netgen zero-pads `nodes` past an element's vertices" is 6.2.2606's array; on 6.2.2608, the floor, `nodes` is as wide as the widest element, three columns on a triangle mesh. The guard is right on both: measured here on 6.2.2608, a triangle mesh gives `(24, 3)`, a quad-dominated square `(9, 4)` with no zero fourth vertex, and a quad-dominated disc `(48, 4)` with its 10 triangles zero-padded. Confirmed | Fixed (`7a70628`): the comment states both widths, the zero past a triangle's three vertices and a quad's fourth, numbered from one, never zero |
| 5 | Nit | `knowledge/07-software-stack/08-python-version-floor-the-310-target-is.md:56` | Axis 2 (the knowledge base's provenance). The paragraph cited `uv.lock` for NGSolve 6.2.2606's wheels, a version the lock no longer holds. Confirmed: the lock holds 6.2.2608, nine wheels, cp312 to cp314 on manylinux_2_28_x86_64, macosx_10_15_universal2 and win_amd64 | Fixed (`7a70628`): 6.2.2606's twelve are stated as what it published, and the lock's nine as 6.2.2608's |
| 6 | Nit | `.github/actions/tier12/action.yml:25`; `.github/workflows/ci.yml:239`, `:374`, `:450` | Axis 1 (D8; the repository's practice for this action). `cache-apt-pkgs-action` moved from the exact `v1.6.3` to the moving major tag `v2`, of a rewrite its maintainer calls early, so a later push to `v2` would run in every Linux job unreviewed. `git ls-remote` shows `v2.0.0` at the commit `v2` names, `009d702`. Confirmed | Fixed (`7a70628`): pinned at `v2.0.0`, the same code, in the action and the three jobs; the changelog note and the plan's tables follow. Pinning by commit stays out of scope, as the plan has it |

The fix commit is `7a70628` (`fix: close the review gaps in WP7.01's fold, guard comment and update procedure`);
this report is its own commit. No test is outside the test scope, so none is dropped: the five new fold tests are
VER-62's gate on the re-pin, and `test_library_behaviour.py`'s two rewrites are library facts the knowledge notes
cite.

## Checked and found true

- **The fold's update against VER-62's standing ruling.** The record must come from the reference environment and
  name a walk the golden holds, with the reference mesh's quantities; its largest drift from the reference mesh's
  values, the pin, is bounded by the ceiling, 10⁻³; it becomes the reference mesh; an older mesh leaves only where
  `safety_factor` times its largest drift from the new pin exceeds the ceiling, the same quantity `moved_tolerance`
  derives, so the tolerance after the prune cannot exceed the ceiling. A record within 10⁻⁸ of a known mesh keeps
  the stored values, as the non-update fold does.
- **The re-pinned golden.** Every walk's reference mesh carries `linux-x86_64/X86_V3`; `2wcd-charged`'s two older
  meshes are 1.18 × 10⁻⁴ from the new pin, 1.18 × 10⁻³ after the factor of ten, so they leave and the walk holds one
  mesh, as the plan's Outcome and D9 say; `2wcd-shell`'s tolerance, 5.196 × 10⁻⁴, is ten times its 5.2 × 10⁻⁵
  spread. `example-03-charged`'s new reference, `11ec2860…`, was recorded on Windows before, and the update's
  record held it to 10⁻⁸, so the stored values stay and the reference environment joins its `seen_on`. No element
  count is compared, as RUL-7.01-4 rules.
- **The guard's physics.** `nearest_solid_permittivity` still takes vertices `nodes[:, :3] - 1` and refuses any
  element with a non-zero column past the third; an empty slice on a 6.2.2608 triangle mesh passes, as it must.
- **The declared minimums (RUL-7.01-2).** Every lower bound of `pyproject.toml`, the extras and both groups, equals
  the version `uv.lock` holds, checked package by package; `mkdocs<2` and `apbs-binary`'s exact pin stay, and §2.6's
  table, CON-06, ADR-001 and stage 10's row name 6.2.2608.
- **Python 3.12 (BC22; QR-09).** `requires-python`, the classifiers, ruff's `py312`, `UP040` ignored with its reason,
  the thirteen generics in PEP 695's form, and the clauses, workflows and notes that named 3.11. The two NiceGUI
  `None` tests removed are unreachable under `run.io_bound`'s 4.x signature, which raises `CancelledError`, a
  `BaseException` the handlers' `except (ValueError, OSError)` does not take.
- **CI (D8).** `ci.yml`'s top-level `contents: read` narrows no job that needs more: `changes` and `nightly-issue`
  name their own, and no other job uses the token beyond a checkout. The nightly legs run the self-test after Tier 1.
- **Constraints.** No new import of `gmsh` on the default path, no Triangle, MeshPy or TetGen in the lock
  (CON-10, CON-12); every package of the lock installs from a wheel (CON-07).

## Not assessed

- The nine release legs on the three platforms (RUL-7.01-3), the ship's item 10 after this review; `cache-apt-pkgs-
  action` v2.0.0's first run is among them.
- The thirteen walks under the folded golden were not rerun here; the build's Outcome of item 7 records them.
