# Code review wp6.17: the installed packages

2026-11-30 · PR #650, head `8217fb9` on base `097d6ac` · scope: the package's diff, `git diff 097d6ac...8217fb9`
(50 files), against the plan [`docs/plans/phase-6/wp6.17-the-installed-packages.md`](../plans/phase-6/wp6.17-the-installed-packages.md),
VER-85, QR-14, QR-12, FR-25, QR-08, FR-40, FR-45, REV-67, §5.5's NOTE on an installed package, §5.3.3 and Appendix A
· reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (10 findings) as input ·
status: completed.

Probes: the digest of one function holding `x in {"Na+", "K+", "Cl-", "Li+"}` under `PYTHONHASHSEED` 1, 2 and 3 (three
digests before the fix, one after); `nanopnp env` with a folder on `PYTHONPATH` holding two `.dist-info`, one of whose
`METADATA` names no `Name:` (exit 1, an unclassified `TypeError`, before the fix; exit 3 naming the other entry after);
the two new digest tests run against the head's `pipeline/extension.py`, failing there. Tests run:
`tests/tier1/test_extensions.py`, `test_case_bytes_round_trip.py`, `test_exclusion_shell.py`, `test_mesh_sizing.py`,
`test_stages.py`, `test_model_interface.py`, `test_manifest.py`, `test_kernel.py`, `test_cli.py`, `test_layering.py`,
`test_physics_model.py` and `tests/tier2/test_installed_package.py`, 217 passing after the fixes. No `gate.sh run`,
`--nightly`, benchmark or sweep. Line numbers are the reviewed head's.

## Findings

Finding 1 is this review's; 2 to 11 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Low | `tests/tier1/test_extensions.py:277` | Axis 1 (§8.2.13 N1: a refusal is tested only where it is a numerical or physical gate). `test_fr40_a_variant_of_a_model_with_no_transport_or_a_term_not_shown_is_refused` tests two refusals that guard no silent answer: without them a variant of `pb` fails at `coupled_builder(**None)` and a term with no display at `CoupledModel._in_force`, both loudly. The plan's Verification does not list it. Confirmed | Fixed: dropped, `test: drop tests outside the test scope` (`66e4229`) |
| 2 | Important | `src/nanopnp/pipeline/registrar.py:26`; `src/nanopnp/pipeline/extension.py:36` | Axis 3 (QR-08; §5.3.3: the digest is "the sha256 of the code it was handed"). A class was digested by the plain functions of its own `__dict__` alone: a `@property`'s body, a class constant and an inherited method were not keyed, nor a function's `__kwdefaults__`. A stabilisation's `parameters` property edited from 0.5 to 0.7, or `def build(*, alpha=0.3)` to 0.5, kept its key, and the store served the old solve under a manifest naming the new code. Confirmed | Fixed (`d11af24`): a class is digested by each method, each property's and `cached_property`'s accessors and each data attribute with a canonical form, in name order, through its bases of the same top-level package; a function's keyword-only defaults are keyed where it has some, so no stage digest of a function without them moves. The guide's *The record*, the knowledge page and `docs/design/kernel.md` say so; the QR-08 test covers the three edits |
| 3 | Important | `src/nanopnp/pipeline/registrar.py:37`; `src/nanopnp/pipeline/extension.py:23-28` | Axis 3 (QR-08; FR-25). `_code_bytes` hashed `repr()` of each constant, and CPython compiles `x in {...}` to a frozenset whose repr order follows the per-process string hash: one function had another digest, solve key and manifest record in each process. The Session's own stage digest (§5.5's NOTE on a stage of one's own) shares the code. Confirmed by the probe | Fixed (`d11af24`): a set constant, and a tuple holding one, is written with its members sorted; every other constant's text is `repr`'s, so no digest without a set constant moves. New test `test_qr08_a_digest_is_the_same_in_every_process`, three seeds in three processes; it fails at the head |
| 4 | Important | `src/nanopnp/mesh/generate.py:160-163` | Axis 2 (D5; the guide's remedy "raise the package's version"). The mesh recipe took the mesher's digest alone, so after an edit of a helper the digest does not cover, the raised version re-keyed the solve but stage 6 served the old mesh. Confirmed | Fixed (`d11af24`): the recipe takes the registration's record, `summary()`, its version among it; §5.3.3's Inputs row says "its mesher's record". No mesh key without an extension moves |
| 5 | Important | `src/nanopnp/gui/web/physics_tools.py:777, 790, 794` | Axis 2 (FR-45: the mark beside the displayed equations). `cases` was keyed by `KernelTerm.name` and read by the display `Term.name` that `written` returns; nothing requires the two to agree, so an extension's term named apart from its display raised `KeyError` and the pane failed to draw. Confirmed | Fixed (`d11af24`): `cases` is keyed by each kernel term's display name, the name `written` hands back |
| 6 | Important | `src/nanopnp/pipeline/run.py:1047` | Axis 2 (§5.3.3's Solver row: "a not-run record where no model was built") | Refuted: `pipeline/case.py:resolve` builds every case's model (line 358) and refuses one it cannot build, so every manifest `_manifest` writes is of a case whose model was built, and the terms in force follow from the case's switches alone, as the model's name in the same group does. The plan's Verification row asks for exactly this, Example 01 walked to `case` listing `epnp-ns`'s terms; the not-run record is `manifest.build`'s for a caller with no model. No change |
| 7 | Nit | `src/nanopnp/pipeline/run.py:1437` | Axis 2 (§5.3.3, the run directory: an input regenerated at the same path must not overwrite the earlier run). An extension upgraded or edited keyed another solve but the same run directory, so the second run replaced the first's record and manifest. Confirmed | Fixed (`d11af24`): the run key takes the Inputs group's `extensions` where there is one, so no run directory of a case without an extension moves; §5.3.3's sentence on the directory's hash says so |
| 8 | Nit | `src/nanopnp/core/extensions.py:111` | Axis 1 (QR-12; §5.5's NOTE: refused naming package and version, never skipped). The listing and the sort ran outside the conversion to `ExtensionLoadError`; a `.dist-info` whose `METADATA` names no `Name:` made the sort compare `None` with text, an unclassified `TypeError`, exit 1, not kept. Confirmed by the probe | Fixed (`d11af24`): a missing Name or Version reads `unknown` and the entry is refused, since no run could record it; any failure to list the group is a kept `ExtensionLoadError` naming the group, exit 3 |
| 9 | Nit | `src/nanopnp/physics/registry.py:264` | Axis 3. `coupled_variant` wrote `_COUPLED_ARGUMENTS[name]` before `register_model` checked the name, so a refused variant left a coupled entry under a name of another model. Confirmed | Fixed (`d11af24`): `coupled_variant` writes nothing; `registry.register_variant` registers the model and only then keeps its arguments, and the registrar digests before it registers |
| 10 | Nit | `src/nanopnp/pipeline/registrar.py:103` | Axis 2 (the class's docstring: a test passes its own entry points). `Registrar._record` wrote into the module's state, not the state loading it. Confirmed | Fixed (`d11af24`): `ExtensionState` hands its own `record` to the registrar, a keyword of the constructor with the process's as default. The registries stay process-wide, as §5.5 has them. The constructor is not a door, so `API_VERSION` stays |
| 11 | Nit | `src/nanopnp/io/case.py:729` | Axis 1 (FR-35, QR-12: a refusal names what is accepted). The refusal of an unknown correction model listed the files alone, though an extension's model is accepted. Confirmed | Fixed (`d11af24`): it also names the installed extensions' correction models where there are some, read from `core.extensions`, as `io` imports only `core` |

The commits are `66e4229` (`test: drop tests outside the test scope`) and `d11af24` (`fix: close the review gaps in
the installed packages`), with this report.

## Checked and found true

- **VER-85's physics.** The fixture's drift is `0.5 * migration_drift`, the same sign as the shipped one, so each ion's
  migration flux is scaled by 1.5 and, at uniform concentration in an uncharged pore, the conductance by 1.5; a term
  left out misses by 33 %, one assembled twice by 33 % the other way, both far outside VER-17's 2 %. The target is
  `1.5 × maxwell_hall_conductance_S`, read from a fresh process's `run.json`, and the tolerance is VER-17's own
  `TOLERANCE`, imported, not restated.
- **The terms' cases.** The eighteen records' `verified_by` equal the plan's table, `No corrections` VER-17 through
  `cases`, and the three of PHY-23 and the variable density blank; `CoupledModel._in_force` decides by the display's
  name, which a variant keeps.
- **No key moves without an extension.** `provenance`, the mesh recipe and now the run key add their entry only where
  there is one; VER-56's and VER-59's pins pass unchanged.
- **The refusals.** Each of D2's sixteen reads loads the group; the load is re-entrant under one `RLock`, kept on
  failure, and `ExtensionLoadError` is classified `EXIT_CASE`. `import nanopnp.cli` imports no module the exit table
  names; `_env` and `_gui` import `core.extensions` inside.
- **The layering and the backends.** `core` names `nanopnp.pipeline.registrar` in a string alone; `io` imports only
  `core`; nothing on the default path imports `gmsh`.
- **RUL-6.17-4's check.** The doors' parameters and `Registration`'s fields name no ion, species or electrolyte;
  REV-6.17-4 lists what a door hands on.

## Not assessed

- The plan's Implementation details still describe the digest as "a class by each function of its own `__dict__`";
  the guide, the knowledge page and `docs/design/kernel.md` now give the digest as built. A delivered plan is not
  amended for it.
- The workbench's mark was read in code, not rendered.
