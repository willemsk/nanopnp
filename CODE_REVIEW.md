# Code review: nanopnp

2026-12-21 · commit `6ea06be` (`main`) · scope: 166 files and 60,509 lines of `src/nanopnp` and `data/corrections` (about half of the source; see [Method and coverage](#method-and-coverage)) · focus: all five categories, equal weight

## Summary

The code is in good shape: validation is strict, stages are keyed carefully, and most failures are loud and well worded. I found no critical defect and no error in the model's equations. The 7 high findings fall into three groups: records that do not match what a run used (CR-1, CR-2, CR-5), parallel or simultaneous use that hangs or loses changes (CR-3, CR-4), and the workbench's safety with received projects or on shared computers (CR-6, CR-7).

One pattern stands behind many of them: a rule is enforced on one route and missing on its sibling. Relative paths and correction files are the most common case.

| Severity | Count |
|---|---:|
| Critical | 0 |
| High | 7 |
| Medium | 18 |
| Low | 8 |

31 of the 33 findings come with a tested patch. CR-4 and CR-7 need a design decision, so they describe a fix in words.

## Findings at a glance

| ID | Sev | Category | Location | Finding |
|---|---|---|---|---|
| [CR-1](#cr-1) | High | correctness | `pipeline/run.py:1484` | A run hashes its input files after the solve, so an edit during the run is recorded as what the run read |
| [CR-2](#cr-2) | High | correctness | `solve/continuation.py:208-213` | An installed correction model without a `use_wall` attribute is evaluated as if it were far from every wall |
| [CR-3](#cr-3) | High | concurrency | `api/sweep.py:598-605` | A parallel sweep hangs for ever when one of its workers is killed |
| [CR-4](#cr-4) | High | concurrency | `api/project/folder.py:73-75` | Saving a project writes back a stale copy and undoes what another program changed |
| [CR-5](#cr-5) | High | correctness | `pipeline/run.py:630-632` | A sweep's points can be reproduced, exported or reopened only from the base case's folder |
| [CR-6](#cr-6) | High | security | `gui/web/background.py:312` | `nanopnp gui --detach` and *Open in Marimo* import Python modules from the project's own folder |
| [CR-7](#cr-7) | High | security | `gui/web/server.py:255-260` | The workbench's launch token is on the browser's command line, which every local user can read |
| [CR-8](#cr-8) | Medium | correctness | `materials/stage.py:57-69` | Two different correction files with the same name can share one cached solution |
| [CR-9](#cr-9) | Medium | correctness | `charge/pqr.py:286-297` | Joined PQR files are read as one frame, so the protein's charge doubles |
| [CR-10](#cr-10) | Medium | correctness | `api/sweep.py:516-519` | A project's parallel sweep puts its runs in the wrong folder, so exports and clean-ups lose them |
| [CR-11](#cr-11) | Medium | correctness | `api/project/transfer.py:366-369` | Exporting a project that has been moved silently leaves out its result files |
| [CR-12](#cr-12) | Medium | correctness | `solve/state.py:395` | A cached solution cannot be used from a copied study folder |
| [CR-13](#cr-13) | Medium | error handling | `solve/stage.py:289-295` | A sweep point fails although it would converge without its warm start |
| [CR-14](#cr-14) | Medium | correctness | `materials/models.py:227-231` | An installed permittivity model is refused because no file has its name |
| [CR-15](#cr-15) | Medium | correctness | `pipeline/case.py:376-379` | A permittivity model given as a relative path is looked for in the current folder, not beside the case |
| [CR-16](#cr-16) | Medium | correctness | `sweep/plan.py:479-490` | Planning a salt or temperature sweep looks for the correction file in the current folder |
| [CR-17](#cr-17) | Medium | error handling | `pipeline/checks.py:1182-1185` | Outputs that need the flow are accepted when the flow is off |
| [CR-18](#cr-18) | Medium | security | `io/store.py:141-152` | The `name:` in a case or sweep file can place a run's folder outside the store |
| [CR-19](#cr-19) | Medium | security | `api/project/folder.py:57-59` | Item names in a received project file can reach files outside the project |
| [CR-20](#cr-20) | Medium | security | `io/variables.py:279-285` | A short unit such as `nm**99999999` hangs every command that reads the case |
| [CR-21](#cr-21) | Medium | error handling | `gui/web/server.py:138-141` | Another local program's cookie can lock you out of the workbench |
| [CR-22](#cr-22) | Medium | error handling | `io/models.py:677` | A YAML mistake in a case file is reported as an internal error, without the file's name |
| [CR-23](#cr-23) | Medium | error handling | `api/project/inputs.py:45-47` | A failed copy leaves half an input file, which then blocks the retry |
| [CR-24](#cr-24) | Medium | resources | `pipeline/run.py:147-150` | A killed run's scratch folder is never removed or counted |
| [CR-25](#cr-25) | Medium | efficiency | `sweep/plan.py:79-115` | The points of a pH sweep run one at a time, although their meshes differ |
| [CR-26](#cr-26) | Low | correctness | `post/datasets.py:191` | Rounding drops the end points from a comparison with data |
| [CR-27](#cr-27) | Low | error handling | `post/datasets.py:96-99` | A line break inside a quoted CSV cell gives an obscure error |
| [CR-28](#cr-28) | Low | error handling | `structure/read.py:119-122` | The models of a PDB ensemble are not checked against the first one |
| [CR-29](#cr-29) | Low | error handling | `io/variables.py:501` | Very large values in case expressions raise a raw Python error |
| [CR-30](#cr-30) | Low | error handling | `io/case_paths.py:669-671` | A sweep over a list entry the case does not have raises a raw `IndexError` |
| [CR-31](#cr-31) | Low | error handling | `pipeline/checks.py:282` | A steric diameter of `.nan` passes the check that it equals the correction file's |
| [CR-32](#cr-32) | Low | error handling | `gui/workbench/frame.py:906-908` | A failed import on *New project* leaves an empty project that blocks a second try |
| [CR-33](#cr-33) | Low | efficiency | `solve/continuation.py:448-450` | The ladder's memory release has no effect |

## Findings

Paths in the table leave out `src/nanopnp/`.

<a id="cr-1"></a>

### CR-1 · A run hashes its input files after the solve, so an edit during the run is recorded as what the run read

**Severity:** high · **Category:** correctness (provenance) · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/run.py:1484`, `:1025`, `:1513-1517`; `src/nanopnp/io/manifest.py:236`

The manifest is built once the walk is over, and only then are the case file, the correction files and the other inputs hashed. If you edit one while a long solve runs, the manifest records the edited file's hash beside results computed from the old file.

- **Case file edited:** the finished run can no longer be reproduced; it raises `InputMovedError`.
- **Correction file edited:** the wrong hash also becomes the run's key. The next run, which really uses the edited file, gets the same folder and overwrites the first result. In my reproduction 4.52e-10 A was replaced by 6.31e-10 A with nothing said.

Reproduced by running, and fixed by the patch.

`pipeline/run.py:1484`

```python
    manifest = _manifest(walk, case_text=case_text, case_path=case_path)
```

`pipeline/run.py:1020-1025`

```python
    return build(
        walk.document,
        case_text=case_text,
        case_hash=case.hash if case is not None else CaseArtefact(walk.document).hash,
        records=records,
        input_files=input_files(walk.resolved, case_path),
```

`pipeline/run.py:1513-1517`

```python
    digests: dict[str, Canonicalisable] = {}
    if isinstance(files, Mapping):
        digests = {role: record["sha256"] for role, record in sorted(files.items())}
    keyed: dict[str, Canonicalisable] = {"case": manifest.case_hash, "files": digests}
    used = manifest.inputs.get("extensions")
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/manifest.py b/src/nanopnp/io/manifest.py
--- a/src/nanopnp/io/manifest.py
+++ b/src/nanopnp/io/manifest.py
@@ -207,6 +207,11 @@ def environment() -> dict[str, Canonicalisable]:
     }
 
 
+def _digest(path: Path, digests: Mapping[Path, str] | None) -> str:
+    held = (digests or {}).get(path.resolve())
+    return held if held is not None else file_hash(path)
+
+
 def input_group(
     *,
     case_hash: str,
@@ -215,6 +220,7 @@ def input_group(
     overrides: Mapping[str, tuple[Canonicalisable, Canonicalisable]] | None = None,
     variables: Mapping[str, Canonicalisable] | None = None,
     extensions: Sequence[Mapping[str, str]] = (),
+    digests: Mapping[Path, str] | None = None,
 ) -> dict[str, Canonicalisable]:
     """Return the Inputs group: the content hash of every input, and each file's path.
 
@@ -229,11 +235,14 @@ def input_group(
     extensions
         Each installed extension's registration the case selects; the group holds them only
         where there is one.
+    digests
+        Each file's sha256 by its resolved path, taken before the run read it; a file it does
+        not hold is hashed here.
     """
     group: dict[str, Canonicalisable] = {
         "case": case_hash,
         "files": {
-            role: {"path": str(path), "sha256": file_hash(path)}
+            role: {"path": str(path), "sha256": _digest(path, digests)}
             for role, path in sorted((files or {}).items())
         },
         "artefacts": {
@@ -261,6 +270,7 @@ def materials_group(
     electrolyte: Electrolyte,
     *,
     clamp_activations: int | None = None,
+    digests: Mapping[Path, str] | None = None,
 ) -> dict[str, Canonicalisable]:
     """Return the Materials group: correction models, file hashes and clamp counts.
 
@@ -287,7 +297,7 @@ def materials_group(
                 "and its record read one file.",
                 rule=("FR-25",),
             ) from None
-        files[each] = file_hash(path)
+        files[each] = _digest(path, digests)
     provenance["parameter_file_hashes"] = files
     provenance["clamp_activations"] = (
         clamp_activations
@@ -527,6 +537,7 @@ def build(  # noqa: PLR0913
     variables: Mapping[str, Canonicalisable] | None = None,
     extensions: Sequence[Mapping[str, str]] = (),
     terms: Sequence[tuple[str, str, str]] | None = None,
+    digests: Mapping[Path, str] | None = None,
 ) -> Manifest:
     """Assemble a manifest from the run's outputs; absent stage outputs are recorded as not run.
 
@@ -560,7 +571,7 @@ def build(  # noqa: PLR0913
             record.charge, record.protonation, protonation_reason, charge_reason
         ),
         "materials": (
-            materials_group(electrolyte, clamp_activations=clamps)
+            materials_group(electrolyte, clamp_activations=clamps, digests=digests)
             if electrolyte is not None
             else not_run("no electrolyte was resolved")
         ),
@@ -597,6 +608,7 @@ def build(  # noqa: PLR0913
             overrides=overrides,
             variables=variables,
             extensions=extensions,
+            digests=digests,
         ),
         environment=environment(),
         geometry_and_mesh=groups["geometry_and_mesh"],
diff --git a/src/nanopnp/pipeline/run.py b/src/nanopnp/pipeline/run.py
--- a/src/nanopnp/pipeline/run.py
+++ b/src/nanopnp/pipeline/run.py
@@ -2,6 +2,7 @@
 
 from __future__ import annotations
 
+import hashlib
 import json
 import logging
 import shutil
@@ -24,7 +25,14 @@ from nanopnp.core.errors import (
     NanopnpError,
     UnknownNameError,
 )
-from nanopnp.core.hashing import Canonicalisable, JSONValue, canonical, content_hash, decode_floats
+from nanopnp.core.hashing import (
+    Canonicalisable,
+    JSONValue,
+    canonical,
+    content_hash,
+    decode_floats,
+    file_hash,
+)
 from nanopnp.core.registry import Registry
 from nanopnp.core.stages import (
     ArtefactHook,
@@ -698,6 +706,7 @@ class _Walk:
     overwrite_workspace: bool = False
     own: Mapping[str, FunctionStage] = field(default_factory=dict)
     mark: bool = True
+    digests: dict[Path, str] = field(default_factory=dict)
 
     def describe(self, name: str) -> StageDescription:
         found = self.own.get(name)
@@ -1031,6 +1040,7 @@ def _manifest(walk: _Walk, *, case_text: str, case_path: Path | None) -> Manifes
         electrolyte=walk.resolved.electrolyte,
         contributed_deviations=tuple(walk.contributed),
         extensions=_extension_records(walk),
+        digests=walk.digests,
         terms=[
             (term.name, term.clause, term.verified_by)
             for term in terms_in_force(case_model(walk.resolved))
@@ -1161,6 +1171,16 @@ def run_document(  # noqa: PLR0913
         overwrite_workspace=overwrite_workspace,
         own=with_installed(stages),
     )
+    # Taken before the stages read them: a file edited while the solve runs is not the one it read.
+    walk.digests = {
+        path.resolve(): file_hash(path)
+        for path in input_files(walk.resolved, case_path).values()
+        if path.is_file()
+    }
+    if case_path is not None and document.models_record is None:
+        # The run folder's case.yaml is this text, and a reproduction hashes that file.
+        text = case_text.encode("utf-8")
+        walk.digests[case_path.resolve()] = hashlib.sha256(text).hexdigest()
     try:
         with target.using():
             return _walk(
```

**Test that would catch it:** rewrite the correction file from an `on_artefact` hook, then assert that the manifest holds the hash taken before the run and that a second run gets a different folder.

<a id="cr-2"></a>

### CR-2 · An installed correction model without a `use_wall` attribute is evaluated as if it were far from every wall

**Severity:** high · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/solve/continuation.py:208-213`; `src/nanopnp/physics/coefficients.py:187-191`

`use_wall` and `wall_form` are attributes of the built-in models. They are not part of the `CorrectionModel` protocol an extension follows. For a model that lacks them, both functions answer "does not read the wall distance". The solver then hands the model a constant distance of 3 nm everywhere, without a warning.

A test model with a viscosity wall term gave 3.425e-11 A. The same model with `use_wall = True` added gave 1.872e-11 A, so the silent answer is 83 % too high. The run's record shows `wall_distance: None`. Only cases with an installed correction model are affected. Reproduced by running, and fixed by the patch.

`solve/continuation.py:208-213`

```python
def reads_wall(electrolyte: Electrolyte) -> bool:
    """Return whether any resolved correction of ``electrolyte`` reads the distance field."""
    return any(
        bool(getattr(correction, "use_wall", False))
        for correction in electrolyte.corrections.values()
    )
```

`physics/coefficients.py:187-191`

```python
    def _reads_wall(self, kind: PropertyKind) -> bool:
        correction = self.electrolyte.correction(kind)
        return bool(getattr(correction, "use_wall", False)) and (
            getattr(correction, "wall_form", None) is not None
        )
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/physics/coefficients.py b/src/nanopnp/physics/coefficients.py
--- a/src/nanopnp/physics/coefficients.py
+++ b/src/nanopnp/physics/coefficients.py
@@ -186,8 +186,10 @@ class NondimensionalCoefficients:
 
     def _reads_wall(self, kind: PropertyKind) -> bool:
         correction = self.electrolyte.correction(kind)
-        return bool(getattr(correction, "use_wall", False)) and (
-            getattr(correction, "wall_form", None) is not None
+        return (
+            correction.name != "none"
+            and bool(getattr(correction, "use_wall", True))
+            and getattr(correction, "wall_form", "") is not None
         )
 
     def permittivity_sensitivity(self, species: str) -> Expression:
diff --git a/src/nanopnp/solve/continuation.py b/src/nanopnp/solve/continuation.py
--- a/src/nanopnp/solve/continuation.py
+++ b/src/nanopnp/solve/continuation.py
@@ -208,7 +208,8 @@ class LadderResult:
 def reads_wall(electrolyte: Electrolyte) -> bool:
     """Return whether any resolved correction of ``electrolyte`` reads the distance field."""
     return any(
-        bool(getattr(correction, "use_wall", False))
+        # A model that does not say, as an installed package's need not, is taken to read it.
+        correction.name != "none" and bool(getattr(correction, "use_wall", True))
         for correction in electrolyte.corrections.values()
     )
 
```

**Test that would catch it:** register a minimal model holding only the protocol's members and compare its current with the flagged version's.

<a id="cr-3"></a>

### CR-3 · A parallel sweep hangs for ever when one of its workers is killed

**Severity:** high · **Category:** concurrency · **Confidence:** high<br>
**Location:** `src/nanopnp/api/sweep.py:598-605`

`multiprocessing.Pool.map` never returns if a worker dies without answering. The realistic cause is Linux's out-of-memory killer, since several large solves run at once. The sweep then waits indefinitely, with no error and no failed point recorded.

I killed one worker of a two-point sweep: the call had not returned 40 s later. With the patch the same kill raises `BrokenProcessPool` and leaves no worker behind.

`api/sweep.py:598-605`

```python
    context = multiprocessing.get_context("spawn")
    with context.Pool(processes=workers, initializer=pin_threads) as pool:

        def parallel(batch: Sequence[int], session: Session) -> list[MemberResult]:
            arguments = [
                (str(plan_path), index, str(session.store.root), str(directory)) for index in batch
            ]
            return [member_from_row(row) for row in pool.map(_worker, arguments)]
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/api/sweep.py b/src/nanopnp/api/sweep.py
--- a/src/nanopnp/api/sweep.py
+++ b/src/nanopnp/api/sweep.py
@@ -6,6 +6,7 @@ import logging
 import multiprocessing
 import time
 from collections.abc import Callable, Iterator, Mapping, Sequence
+from concurrent.futures import ProcessPoolExecutor
 from contextlib import contextmanager
 from dataclasses import dataclass, replace
 from pathlib import Path
@@ -596,7 +597,8 @@ def _pool(
             "Write the plan into the sweep directory before dispatching it."
         )
     context = multiprocessing.get_context("spawn")
-    with context.Pool(processes=workers, initializer=pin_threads) as pool:
+    # Not multiprocessing.Pool, whose map waits for ever on a point whose worker was killed.
+    with ProcessPoolExecutor(workers, mp_context=context, initializer=pin_threads) as pool:
 
         def parallel(batch: Sequence[int], session: Session) -> list[MemberResult]:
             arguments = [
diff --git a/tests/tier1/numerics/test_ngsolve_traps.py b/tests/tier1/numerics/test_ngsolve_traps.py
--- a/tests/tier1/numerics/test_ngsolve_traps.py
+++ b/tests/tier1/numerics/test_ngsolve_traps.py
@@ -368,4 +368,4 @@ def test_ngsolve_trap_structured_mesh_cpu_features_sampler_and_gate_constants()
     src_run = inspect.getsource(sweep_run.run_plan)
     src_pool = inspect.getsource(sweep_run._pool)
     assert "with _pool(plan, directory, workers=workers) as run_wave:" in src_run
-    assert "with context.Pool(processes=workers, initializer=pin_threads) as pool:" in src_pool
+    assert "with ProcessPoolExecutor(workers, mp_context=context, initializer=" in src_pool
```

The patch also updates the test that asserts the old source line. The error now reaches the user as a bare `BrokenProcessPool`. A project error that names memory as the likely cause and suggests fewer `--workers` would be a useful addition.

<a id="cr-4"></a>

### CR-4 · Saving a project writes back a stale copy and undoes what another program changed

**Severity:** high · **Category:** concurrency (lost changes) · **Confidence:** high<br>
**Location:** `src/nanopnp/api/project/folder.py:73-75`; `src/nanopnp/gui/workbench/follow.py:194-199`

`ProjectFolder.write` saves the whole project file from the copy read when the project was opened. It does not check whether the file has changed since. The guide supports a notebook or script beside an open workbench, and warns only about two writes "at the same moment". The loss here has no time limit: a notebook that opened the project an hour ago undoes an hour of workbench edits on its next save.

I reproduced three forms:

- A model added in the workbench disappeared from the project's list, a changed setting went back to its old value, and making the model again was refused because its file still exists.
- `built_with` was emptied. The project then no longer knows that a model was built with the *mutant* structure, and resolves it with another one.
- A hand edit with a YAML slip was only logged. The workbench's next save then overwrote it.

`api/project/folder.py:73-75`

```python
    def write(self) -> None:
        """Write the project file."""
        write_project(self.root, self.file)
```

`gui/workbench/follow.py:194-199`

```python
        if any(kind == _PROJECT for _, kind in kinds):
            try:
                project.reload()
            except ProjectError as error:
                logger.warning("The project file changed and does not read: %s", error)
            opened.reload_settings()
```

**Suggested fix:** In `ProjectFolder`, keep the file's stamp (modification time, size and hash) from the last read or write. Before each change, compare it and read the file again if it moved, so the change is made to the current content. Hold a lock file across that read, change and write. If the file on disk does not read, refuse to save and say so, instead of replacing it. This touches every caller that changes `self.file` in place, so it needs a design decision rather than a patch here. `follow.py` should then also show the unreadable file as a problem in the workbench, not only in the log.

**Test that would catch it:** open one project twice, change it through each copy in turn, and assert that both changes survive.

<a id="cr-5"></a>

### CR-5 · A sweep's points can be reproduced, exported or reopened only from the base case's folder

**Severity:** high · **Category:** correctness (provenance) · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/run.py:630-632`, used at `:659`

A sweep point is a case held in memory, so its manifest names no case file. `recorded_base` therefore returns None, and the point's relative input paths are read against whatever folder you happen to be in. From any other folder, reopening fails because the files are not found. If that folder holds a file of the same name, that one is read instead.

`docs/guide/case-files.md:173` and the NOTE in §5.3.1 promise the same files from any folder. Reproduced by running, and fixed by the patch, which records the folder as `inputs.base`.

`pipeline/run.py:630-632`

```python
    files = inputs.get("files")
    record = files.get("case") if isinstance(files, Mapping) else None
    return Path(str(record["path"])).parent if isinstance(record, Mapping) else None
```

`pipeline/run.py:655-660`

```python
        manifest=recorded.manifest,
        artefacts=artefacts,
        stages=recorded.stages,
        store=holding,
        resolved=resolve(recorded.document, base=recorded_base(recorded.manifest.inputs)),
    )
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/manifest.py b/src/nanopnp/io/manifest.py
--- a/src/nanopnp/io/manifest.py
+++ b/src/nanopnp/io/manifest.py
@@ -211,6 +211,7 @@ def input_group(
     *,
     case_hash: str,
     files: Mapping[str, Path] | None = None,
+    base: Path | None = None,
     upstream: Mapping[str, Artefact] | None = None,
     overrides: Mapping[str, tuple[Canonicalisable, Canonicalisable]] | None = None,
     variables: Mapping[str, Canonicalisable] | None = None,
@@ -252,6 +253,9 @@ def input_group(
         }
     if variables is not None:
         group["variables"] = dict(variables)
+    if base is not None and "case" not in (files or {}):
+        # A case held in memory: its relative paths are read against this directory.
+        group["base"] = str(base.resolve())
     if extensions:
         group["extensions"] = [dict(each) for each in extensions]
     return group
@@ -518,6 +522,7 @@ def build(  # noqa: PLR0913
     case_hash: str,
     records: ManifestRecord | None = None,
     input_files: Mapping[str, Path] | None = None,
+    base: Path | None = None,
     upstream: Mapping[str, Artefact] | None = None,
     protonation_reason: str | None = None,
     charge_reason: str | None = None,
@@ -593,6 +598,7 @@ def build(  # noqa: PLR0913
         inputs=input_group(
             case_hash=case_hash,
             files=input_files,
+            base=base,
             upstream=upstream,
             overrides=overrides,
             variables=variables,
diff --git a/src/nanopnp/pipeline/run.py b/src/nanopnp/pipeline/run.py
--- a/src/nanopnp/pipeline/run.py
+++ b/src/nanopnp/pipeline/run.py
@@ -620,7 +620,7 @@ def _moved_case(text: str, recorded: Path, source: Path, name: str) -> CaseDocum
 
 
 def recorded_base(inputs: Mapping[str, Canonicalisable]) -> Path | None:
-    """Return the directory of the case file a run read, or None for a case held in memory.
+    """Return the directory a run read its case's relative paths against, or None if unrecorded.
 
     Parameters
     ----------
@@ -629,7 +629,11 @@ def recorded_base(inputs: Mapping[str, Canonicalisable]) -> Path | None:
     """
     files = inputs.get("files")
     record = files.get("case") if isinstance(files, Mapping) else None
-    return Path(str(record["path"])).parent if isinstance(record, Mapping) else None
+    if isinstance(record, Mapping):
+        return Path(str(record["path"])).parent
+    # A sweep's member is a case held in memory, read beside the sweep's base case.
+    base = inputs.get("base")
+    return Path(str(base)) if base is not None else None
 
 
 def open_run(directory: str | Path, *, store: Store | None = None) -> RunResult:
@@ -694,6 +698,7 @@ class _Walk:
     contributed: list[ContributedDeviation] = field(default_factory=list)
     manifest_records: list[tuple[str, ManifestRecord]] = field(default_factory=list)
     records_manifest: bool = True
+    base: Path | None = None
     scratch: Path | None = None
     overwrite_workspace: bool = False
     own: Mapping[str, FunctionStage] = field(default_factory=dict)
@@ -1023,6 +1028,7 @@ def _manifest(walk: _Walk, *, case_text: str, case_path: Path | None) -> Manifes
         case_hash=case.hash if case is not None else CaseArtefact(walk.document).hash,
         records=records,
         input_files=input_files(walk.resolved, case_path),
+        base=walk.base,
         overrides=None if record is None else record.overrides,
         variables=None if written is None else written.manifest(walk.document),
         upstream=dict(walk.artefacts),
@@ -1154,6 +1160,7 @@ def run_document(  # noqa: PLR0913
     walk = _Walk(
         document=document,
         resolved=_given(document, resolved, base),
+        base=base,
         store=target,
         arguments=dict(arguments or {}),
         workspace=Path(workspace) if workspace is not None else None,
```

§5.3.3 of the specification needs a line for the new `inputs.base` record. Runs made before the patch still lack it.

<a id="cr-6"></a>

### CR-6 · `nanopnp gui --detach` and *Open in Marimo* import Python modules from the project's own folder

**Severity:** high · **Category:** security · **Confidence:** high<br>
**Location:** `src/nanopnp/gui/web/background.py:312`; `src/nanopnp/gui/workbench/notebooks.py:125-128`

`python -c` puts the current folder first on the import path, and so does `python -m`. A project received from someone else can hold a `numpy.py`, or a `notebooks/click.py`, and that file then runs before any notebook or case is opened. `SECURITY.md` names input that executes code as a main concern. It also happens by accident, when your own folder holds a `types.py` or `random.py`.

Both reproduced: a planted `numpy.py` ran under `--detach`, and a planted `click.py` ran under *Open in Marimo*. With `-P` neither runs. A notebook that imports a module beside it still works with `-P`.

`gui/web/background.py:312`

```python
    command = [sys.executable, "-c", _ENTRY, "gui", "--no-browser", *arguments]
```

`gui/workbench/notebooks.py:125-128`

```python
    command = [
        sys.executable,
        "-m",
        "marimo",
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/gui/web/background.py b/src/nanopnp/gui/web/background.py
--- a/src/nanopnp/gui/web/background.py
+++ b/src/nanopnp/gui/web/background.py
@@ -309,7 +309,8 @@ def start(arguments: Sequence[str], ready: Callable[[str], re.Match[str] | None]
     """
     log = log_path()
     log.parent.mkdir(parents=True, exist_ok=True)
-    command = [sys.executable, "-c", _ENTRY, "gui", "--no-browser", *arguments]
+    # -P: `-c` alone imports from the current folder first, which may be a project received.
+    command = [sys.executable, "-P", "-c", _ENTRY, "gui", "--no-browser", *arguments]
     environment = {**os.environ, DETACHED_VARIABLE: "1"}
     # The ready line names the token, so the log is the user's alone, as the record is.
     descriptor = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
diff --git a/src/nanopnp/gui/workbench/notebooks.py b/src/nanopnp/gui/workbench/notebooks.py
--- a/src/nanopnp/gui/workbench/notebooks.py
+++ b/src/nanopnp/gui/workbench/notebooks.py
@@ -124,6 +124,8 @@ def _start(folder: Path) -> _Served:
     token = secrets.token_urlsafe(16)
     command = [
         sys.executable,
+        # `-m` alone imports from the project's notebooks/ first.
+        "-P",
         "-m",
         "marimo",
         "-q",
```

A detached workbench's console will no longer import modules from the folder it was started in. The workbench started without `--detach` never did.

<a id="cr-7"></a>

### CR-7 · The workbench's launch token is on the browser's command line, which every local user can read

**Severity:** high · **Category:** security · **Confidence:** high<br>
**Location:** `src/nanopnp/gui/web/server.py:255-260`, `:497-499`; `src/nanopnp/cli/workbench.py:269-270`

`webbrowser.open` starts the browser with the whole address, token included, as an argument. Any user of the same computer can read that argument from the process list, and for as long as the browser runs if this call started it. The token is the only barrier between local users, and the workbench has a Python console. Another user on a shared workstation could therefore run code as you. On a computer with one user this does not matter.

I confirmed the leak: a stand-in browser recorded the full address from a world-readable `/proc/<pid>/cmdline`. I did not try the attack from a second account. `notebooks.py:137-138` already guards Marimo's token against exactly this. `--no-browser` avoids it.

`gui/web/server.py:255-260`

```python
        url = f"http://{HOST}:{port}/?token={self._token}"
        if self._detached:
            background.remember(url, port, self._token)
        print(_ready_line(url, as_json=self._json), flush=True)
        if self._browser:
            webbrowser.open(url)
```

**Suggested fix:** Open the browser with a one-use code instead of the token. The server makes a second random code, accepts it once, sets the cookie and forgets it. Where `nanopnp gui` finds or starts a background server, it asks that server for a fresh code, using the token in the user-only record. Another user would then have to be faster than the browser, and the owner would see their own page refused.

A redirect page readable only by its owner, which the reviewer proposed, is simpler, but I left it out. The `--detach` command exits at once and would delete the page before the browser reads it, and browsers packaged as snaps, such as Ubuntu's Firefox, normally cannot read `/tmp` or hidden folders.

<a id="cr-8"></a>

### CR-8 · Two different correction files with the same name can share one cached solution

**Severity:** medium · **Category:** correctness (cache key) · **Confidence:** high<br>
**Location:** `src/nanopnp/materials/stage.py:57-69`

Correction files are keyed by name. The stage refuses two different files of one name, as the specification requires, but it never compares them with the parameter file itself. Two cases that use `a/fits.yaml` and `b/fits.yaml` in opposite roles therefore get the same key. A natural way to reach this is to try an edited copy of the parameter file on the viscosity only, then on the density only.

With `--upto solve`, the second case is served the first one's solution as if it were its own. A full run stops later with a `StateMismatchError` that names the wrong cause. The reviewer rated this high; I lowered it because a full run does not return a wrong number. Reproduced by running.

`materials/stage.py:56-62`

```python
        named = {model.name for model in electrolyte.corrections.values()}
        read = {name for name in named if reads_a_file(name)} - {parameter_file}
        others: dict[str, str] = {}
        for name in sorted(read):
            # By identity, so the same two files beside two copies of one case key one artefact.
            identity = correction_identity(name)
            if identity in others:
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/materials/stage.py b/src/nanopnp/materials/stage.py
--- a/src/nanopnp/materials/stage.py
+++ b/src/nanopnp/materials/stage.py
@@ -55,11 +55,12 @@ class MaterialsStage:
         # a model may name a file other than the reference one; it is an input too
         named = {model.name for model in electrolyte.corrections.values()}
         read = {name for name in named if reads_a_file(name)} - {parameter_file}
+        reference = correction_identity(parameter_file)
         others: dict[str, str] = {}
         for name in sorted(read):
             # By identity, so the same two files beside two copies of one case key one artefact.
             identity = correction_identity(name)
-            if identity in others:
+            if identity in others or identity == reference:
                 raise InvalidValueError(
                     f"This case names two correction files called {identity!r} by different "
                     "paths. The materials key cannot tell them apart. Give them "
```

<a id="cr-9"></a>

### CR-9 · Joined PQR files are read as one frame, so the protein's charge doubles

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/charge/pqr.py:286-297`; `src/nanopnp/charge/edits.py:181`

Several PQR files joined into one, without `MODEL` records, are read as a single frame holding every atom several times. Two copies of a −4 e structure gave −8 e, with no warning. In an oligomer whose chains have no identifiers, a charge edit has the same problem: one residue's change is shared between the copies, giving −7 e where −6 e was meant.

Both reproduced. The patch is narrower than the reviewer's, which would also have refused files without chain identifiers that are valid today.

`charge/pqr.py:286-297`

```python
        elif record in _RECORDS:
            atom = _read_line(line, number, source)
            if current is not None:
                current.append(atom)
            elif modelled:
                raise PQRError(
                    f"{source} line {number}: an atom outside any MODEL in a file with MODEL "
                    "records."
                )
            else:
                loose.append(atom)
    if current is not None:
```

`charge/edits.py:181`

```python
                charge[atoms][group] += float(edit.value) / int(group.sum())
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/charge/edits.py b/src/nanopnp/charge/edits.py
--- a/src/nanopnp/charge/edits.py
+++ b/src/nanopnp/charge/edits.py
@@ -178,6 +178,13 @@ def apply_edits(
                         f"({', '.join(groups.groups[edit.parent])}) on chain {chain!r}.",
                         rule=("FR-38",),
                     )
+                if len(set(names[group])) != int(group.sum()):
+                    raise EditError(
+                        f"In frame {frame}, chain {chain!r} holds more than one {edit.parent} "
+                        f"{edit.resid}{edit.icode}. A charge edit names one residue. Give each "
+                        "copy its own chain identifier.",
+                        rule=("FR-38",),
+                    )
                 charge[atoms][group] += float(edit.value) / int(group.sum())
     residue_charge = np.stack(
         [
diff --git a/src/nanopnp/charge/pqr.py b/src/nanopnp/charge/pqr.py
--- a/src/nanopnp/charge/pqr.py
+++ b/src/nanopnp/charge/pqr.py
@@ -249,6 +249,16 @@ def _frame(atoms: Sequence[_Atom], index: int, source: str) -> PQRFrame:
     )
 
 
+def _refuse_stray(where: str, *, modelled: bool, ended: bool) -> None:
+    if modelled:
+        raise PQRError(f"{where}: an atom outside any MODEL in a file with MODEL records.")
+    if ended:
+        raise PQRError(
+            f"{where}: an atom after END in a file without MODEL records. Put each frame of a "
+            "joined file inside a MODEL and an ENDMDL. Read as one frame, its charges add up."
+        )
+
+
 def parse_pqr(text: str, *, source: str = "<string>") -> tuple[PQRFrame, ...]:
     """Read the frames of a PQR document; refuse malformed or inconsistent frames.
 
@@ -260,10 +270,10 @@ def parse_pqr(text: str, *, source: str = "<string>") -> tuple[PQRFrame, ...]:
     frames: list[list[_Atom]] = []
     current: list[_Atom] | None = None
     loose: list[_Atom] = []
-    modelled = False
+    modelled = ended = False
     for number, line in enumerate(text.splitlines(), start=1):
         record = line[:6].strip()
-        if record not in (*_RECORDS, "MODEL", "ENDMDL"):
+        if record not in (*_RECORDS, "MODEL", "ENDMDL", "END"):
             # A whitespace-separated file need not pad its record name to six.
             record = (line.split() or [""])[0]
         if record == "MODEL":
@@ -283,16 +293,14 @@ def parse_pqr(text: str, *, source: str = "<string>") -> tuple[PQRFrame, ...]:
                 raise PQRError(f"{source} line {number}: MODEL {len(frames)} holds no atom.")
             frames.append(current)
             current = None
+        elif record == "END":
+            ended = True
         elif record in _RECORDS:
             atom = _read_line(line, number, source)
             if current is not None:
                 current.append(atom)
-            elif modelled:
-                raise PQRError(
-                    f"{source} line {number}: an atom outside any MODEL in a file with MODEL "
-                    "records."
-                )
             else:
+                _refuse_stray(f"{source} line {number}", modelled=modelled, ended=ended)
                 loose.append(atom)
     if current is not None:
         raise PQRError(f"{source}: MODEL {len(frames)} is not closed by ENDMDL.")
```

Joined files that also lack `END` records are still read as one frame.

<a id="cr-10"></a>

### CR-10 · A project's parallel sweep puts its runs in the wrong folder, so exports and clean-ups lose them

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/api/sweep.py:516-519`, `:602-604`

A project keeps its runs in `runs/`. Each worker rebuilds the store from its root path alone, so with two or more workers the runs land in `store/runs/` instead. The project does not know them there.

With one worker, an export held both runs, and a clean-up removed nothing. With two workers, the export held no run, and a clean-up deleted the runs' stored results. Reproduced by running, and fixed by the patch.

`api/sweep.py:516-519`

```python
def _worker(arguments: tuple[str, int, str | None, str]) -> dict[str, Canonicalisable]:
    plan_path, index, root, directory = arguments
    plan = read_plan(Path(plan_path))
    return run_point(plan, index, session=Session(Store(root)), directory=Path(directory)).row()
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/api/sweep.py b/src/nanopnp/api/sweep.py
--- a/src/nanopnp/api/sweep.py
+++ b/src/nanopnp/api/sweep.py
@@ -514,8 +514,8 @@ def _failed(
 
 
-def _worker(arguments: tuple[str, int, str | None, str]) -> dict[str, Canonicalisable]:
-    plan_path, index, root, directory = arguments
+def _worker(arguments: tuple[str, int, Store, str]) -> dict[str, Canonicalisable]:
+    plan_path, index, store, directory = arguments
     plan = read_plan(Path(plan_path))
-    return run_point(plan, index, session=Session(Store(root)), directory=Path(directory)).row()
+    return run_point(plan, index, session=Session(store), directory=Path(directory)).row()
 
 
@@ -600,7 +600,6 @@ def _pool(
 
         def parallel(batch: Sequence[int], session: Session) -> list[MemberResult]:
-            arguments = [
-                (str(plan_path), index, str(session.store.root), str(directory)) for index in batch
-            ]
+            # The store itself: its root alone loses a project's runs and sweeps folders.
+            arguments = [(str(plan_path), index, session.store, str(directory)) for index in batch]
             return [member_from_row(row) for row in pool.map(_worker, arguments)]
 
```

Runs already in `store/runs/` stay there; the patch does not move them.

<a id="cr-11"></a>

### CR-11 · Exporting a project that has been moved silently leaves out its result files

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/api/project/transfer.py:366-369`

A run's record holds absolute paths to its result files. Once the project folder has been moved or renamed, those paths no longer exist, and the export skips each file without a word. The export looks complete but holds no field files. Reproduced: four result files before the move, none after it. With the patch all four are exported.

`api/project/transfer.py:366-373`

```python
            for entry in record.files:
                result = Path(entry)
                if not result.is_file():
                    continue
                inside = Path("results", _report_path(record, result, run))
                (place / inside).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(result, place / inside)
                files.append(str(target / relative / inside))
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/api/project/transfer.py b/src/nanopnp/api/project/transfer.py
--- a/src/nanopnp/api/project/transfer.py
+++ b/src/nanopnp/api/project/transfer.py
@@ -364,10 +364,10 @@ def _export_runs(
             _moved_case(root, run, place, partial, target)
             files: list[str] = []
             for entry in record.files:
-                result = Path(entry)
+                result = _result_here(root, run, record, Path(entry))
                 if not result.is_file():
                     continue
-                inside = Path("results", _report_path(record, result, run))
+                inside = Path("results", _report_path(record, Path(entry), run))
                 (place / inside).parent.mkdir(parents=True, exist_ok=True)
                 shutil.copyfile(result, place / inside)
                 files.append(str(target / relative / inside))
@@ -383,6 +383,16 @@ def _export_runs(
             os.utime(write_record(place, copied), ns=(written.st_atime_ns, written.st_mtime_ns))
 
 
+def _result_here(root: Path, run: Path, record: RunRecord, result: Path) -> Path:
+    # A project moved since the run holds the result in its own store or run folder.
+    if result.is_file():
+        return result
+    for was, now in ((record.store, root / STORE_FOLDER), (record.directory, run)):
+        if was is not None and result.is_relative_to(was):
+            return now / result.relative_to(was)
+    return result
+
+
 def _moved_case(root: Path, run: Path, place: Path, partial: Path, target: Path) -> None:
     # The copy's case names each input copied into it at its place in the copy, in case.yaml and
     # in the case its manifest embeds alike, which the run reader requires to match; the manifest's
```

<a id="cr-12"></a>

### CR-12 · A cached solution cannot be used from a copied study folder

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/solve/state.py:395`

The solve's key names a correction file by its name and content, but the stored state records its absolute path. In a copy of the folder the key matches, the state is loaded, and the path check then refuses it with `StateMismatchError`. The case fails where a fresh store would have solved it. Reproduced by running, and fixed by the patch.

`solve/state.py:390-398`

```python
            "wall_distance": {
                "sources": resolved.wall_distance_sources,
                "max_distance_nm": resolved.wall_distance_max_nm,
                "ndof": wall_distance_ndof,
            },
            "model": dict(model.provenance),
            "fields": _field_record(model, space),
            "ndof": int(space.ndof),
        }
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/solve/state.py b/src/nanopnp/solve/state.py
--- a/src/nanopnp/solve/state.py
+++ b/src/nanopnp/solve/state.py
@@ -20,7 +20,7 @@ from nanopnp.numerics.measures import AXISYMMETRIC, Measures
 from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM
 from nanopnp.physics.distance import wall_distance
 from nanopnp.physics.interface import ModelSolution, PhysicsModel
-from nanopnp.physics.registry import case_model, declaration
+from nanopnp.physics.registry import case_model, declaration, solves_transport, transport_model
 from nanopnp.solve.continuation import (
     Rung,
     default_ladder,
@@ -367,6 +367,14 @@ def _canonical(value: Canonicalisable) -> Canonicalisable:
     return json.loads(json.dumps(value, sort_keys=True))
 
 
+def _model_record(model: PhysicsModel) -> dict[str, Any]:
+    record = dict(model.provenance)
+    if solves_transport(model):
+        # By identity, as the solve key has it, so a state restores beside a copy of its files.
+        record["materials"] = dict(transport_model(model).electrolyte.identity)
+    return record
+
+
 def _descriptor(
     *,
     resolved: ResolvedCase,
@@ -392,7 +400,7 @@ def _descriptor(
                 "max_distance_nm": resolved.wall_distance_max_nm,
                 "ndof": wall_distance_ndof,
             },
-            "model": dict(model.provenance),
+            "model": _model_record(model),
             "fields": _field_record(model, space),
             "ndof": int(space.ndof),
         }
```

Apply this only together with CR-8. Until CR-8 is fixed, the path check is what stops a full run from using the wrong solution. Stored states of cases that name a correction file by path will need a new solve.

<a id="cr-13"></a>

### CR-13 · A sweep point fails although it would converge without its warm start

**Severity:** medium · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/solve/stage.py:289-295`

A sweep starts each point from its neighbour's solution. If that start breaks a gate or makes Newton diverge, the point is recorded as failed. The full ladder is never tried. Stepping from 0.05 M to 3 M failed with a packing fraction of 4.2. The 3 M case alone converges to 1.205e-9 A.

With the patch, the point climbs the ladder from the start, reaches the same 1.205e-9 A, and records why. Reproduced by running.

`solve/stage.py:286-295`

```python
        prepared, on_rung, on_solved = self._instrumented(
            resolved, rungs, history, progress=progress, cancel=cancel
        )
        with _task_manager():
            result = run_ladder(
                prepared,
                initial=None if warm is None else warm.solution,
                on_rung=on_rung,
                on_solved=on_solved,
            )
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/solve/stage.py b/src/nanopnp/solve/stage.py
--- a/src/nanopnp/solve/stage.py
+++ b/src/nanopnp/solve/stage.py
@@ -36,7 +36,9 @@ from nanopnp.io.manifest import ManifestRecord, mapping_in
 from nanopnp.io.workspace import require_workspace, scratch_directory
 from nanopnp.mesh.ingest import IngestedMesh, deployed_mesh
 from nanopnp.mesh.primitives import CoupledBoundaries
+from nanopnp.numerics.gates import GateViolationError
 from nanopnp.numerics.measures import AXISYMMETRIC
+from nanopnp.numerics.newton import NewtonDivergenceError
 from nanopnp.physics.registry import declaration
 from nanopnp.solve.continuation import Rung, RungResult, run_ladder
 from nanopnp.solve.state import (
@@ -287,12 +289,28 @@ class SolveStage:
             resolved, rungs, history, progress=progress, cancel=cancel
         )
         with _task_manager():
-            result = run_ladder(
-                prepared,
-                initial=None if warm is None else warm.solution,
-                on_rung=on_rung,
-                on_solved=on_solved,
-            )
+            try:
+                result = run_ladder(
+                    prepared,
+                    initial=None if warm is None else warm.solution,
+                    on_rung=on_rung,
+                    on_solved=on_solved,
+                )
+            except (GateViolationError, NewtonDivergenceError) as error:
+                if warm is None:
+                    raise
+                cold_reason = f"the solve from the neighbour's state failed: {error}"
+                logger.warning("The warm start failed, and the ladder climbs cold: %s", error)
+                warm = None
+                history.clear()
+                prepared, on_rung, on_solved = self._instrumented(
+                    resolved,
+                    ladder(resolved, mesh, measures, distance, fields),
+                    history,
+                    progress=progress,
+                    cancel=cancel,
+                )
+                result = run_ladder(prepared, on_rung=on_rung, on_solved=on_solved)
         report(progress, 1.0, f"converged in {result.iterations} Newton iterations")
 
         payload = self._write(
```

The NOTE on NUM-18 (`specification/06-numerics.md:417`) needs a line saying that a failed warm start falls back to the full ladder.

<a id="cr-14"></a>

### CR-14 · An installed permittivity model is refused because no file has its name

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/materials/models.py:227-231`

`applied_parts` loads a correction file for every model name. A model registered by an extension has no file, so a case that uses one for the permittivity stops with `MissingFileError`, although extensions may provide this model. Reproduced by running, and fixed by the patch.

`materials/models.py:227-231`

```python
def applied_parts(model_name: str, property_kind: PropertyKind) -> frozenset[str]:
    """Return the parts ('concentration', 'wall') that a model applies to a property."""
    if model_name == "none":
        return frozenset()
    document = _document(model_name)
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/materials/models.py b/src/nanopnp/materials/models.py
--- a/src/nanopnp/materials/models.py
+++ b/src/nanopnp/materials/models.py
@@ -8,7 +8,7 @@ from dataclasses import dataclass, field
 from typing import Literal, Protocol, TypeAlias
 
 from nanopnp.core.errors import InvalidValueError, UnknownNameError
-from nanopnp.core.paths import available_corrections, names_a_path
+from nanopnp.core.paths import available_corrections, names_a_path, reads_a_file
 from nanopnp.core.registry import Registry
 from nanopnp.io.case import CORRECTION_PROPERTIES
 from nanopnp.materials.corrections import (
@@ -228,6 +228,9 @@ def applied_parts(model_name: str, property_kind: PropertyKind) -> frozenset[str
     """Return the parts ('concentration', 'wall') that a model applies to a property."""
     if model_name == "none":
         return frozenset()
+    if not reads_a_file(model_name):
+        # An installed package's model declares no parts, so it may apply either.
+        return frozenset({"concentration", "wall"})
     document = _document(model_name)
     parts: set[str] = set()
     if property_kind in SPECIES_PROPERTIES:
```

<a id="cr-15"></a>

### CR-15 · A permittivity model given as a relative path is looked for in the current folder, not beside the case

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/case.py:376-379`; reached through `pipeline/checks.py:1163-1170`

`resolve` finds the correction files beside the case, but then runs the checks on the original document. One check opens the permittivity model's file by its path as written. The case works from its own folder and fails with `No such file or directory: 'fits.yaml'` from any other. A viscosity model with `wall: false` fails in the same way. Reproduced by running, and fixed by the patch.

`pipeline/case.py:376-379`

```python
    check_document(document)
    where = (base if base is not None else Path.cwd()).resolve()
    files = _correction_files(document.electrolyte, where)
    mesh = _rebased(require_runnable(document), where)
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/pipeline/case.py b/src/nanopnp/pipeline/case.py
--- a/src/nanopnp/pipeline/case.py
+++ b/src/nanopnp/pipeline/case.py
@@ -170,6 +170,18 @@ def _correction_files(electrolyte: schema.Electrolyte, base: Path) -> dict[str,
     return found
 
 
+def _with_correction_files(document: CaseDocument, files: Mapping[str, Path]) -> CaseDocument:
+    # The run checks read a correction file's parts, so they are handed the files found.
+    corrections = document.electrolyte.corrections
+    for name in CORRECTION_PROPERTIES:
+        path = files.get(f"electrolyte.corrections.{name}.model")
+        if path is not None:
+            choice = getattr(corrections, name).model_copy(update={"model": str(path)})
+            corrections = corrections.model_copy(update={name: choice})
+    electrolyte = document.electrolyte.model_copy(update={"corrections": corrections})
+    return document.model_copy(update={"electrolyte": electrolyte})
+
+
 def _resolve_structure(document: CaseDocument, base: Path) -> ResolvedStructure | None:
     spec = document.structure
     if spec is None:
@@ -376,7 +388,7 @@ def resolve(document: CaseDocument, *, base: Path | None = None) -> ResolvedCase
     check_document(document)
     where = (base if base is not None else Path.cwd()).resolve()
     files = _correction_files(document.electrolyte, where)
-    mesh = _rebased(require_runnable(document), where)
+    mesh = _rebased(require_runnable(_with_correction_files(document, files)), where)
     structure = _resolve_structure(document, where)
     density = _resolve_density(document)
     contour = _resolve_contour(document, density)
```

<a id="cr-16"></a>

### CR-16 · Planning a salt or temperature sweep looks for the correction file in the current folder

**Severity:** medium · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/sweep/plan.py:479-490`

With `wall_h_nm: auto`, planning reads the parameter file to find each point's wall size, and reads a relative path against the current folder. `nanopnp sweep plan path/to/conc.sweep.yaml` is then refused from any other folder, although `nanopnp run` works there with the same case. If the current folder holds another file of that name, its permittivity silently decides which points can share a warm start. The refusal was reproduced by running, and the patch fixes it.

`sweep/plan.py:479-483`

```python
            continue
        try:
            parameters = load_corrections(member.electrolyte.parameters)
            sizes[coordinates] = resolve_wall_size(
                member, permittivity_0=parameters.solvent.permittivity.eps_r0
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/sweep/plan.py b/src/nanopnp/sweep/plan.py
--- a/src/nanopnp/sweep/plan.py
+++ b/src/nanopnp/sweep/plan.py
@@ -20,6 +20,7 @@ from nanopnp.core.hashing import (
     file_hash,
     short,
 )
+from nanopnp.core.paths import correction_source
 from nanopnp.io.artefact import SWEEP_SCHEMA, CaseArtefact
 from nanopnp.io.case import (
     CaseDocument,
@@ -450,6 +451,7 @@ def _wall_size_barriers(
     base: CaseDocument,
     grid: Sequence[tuple[int, ...]],
     barriers: Sequence[bool],
+    beside: Path,
 ) -> tuple[bool, ...]:
     candidates = [
         index
@@ -478,7 +480,9 @@ def _wall_size_barriers(
             sizes[coordinates] = None
             continue
         try:
-            parameters = load_corrections(member.electrolyte.parameters)
+            parameters = load_corrections(
+                correction_source(member.electrolyte.parameters, base=beside)
+            )
             sizes[coordinates] = resolve_wall_size(
                 member, permittivity_0=parameters.solvent.permittivity.eps_r0
             ).wall_h_nm
@@ -758,7 +762,7 @@ def build_plan(
     shape = document.shape()
     origins = document.origins()
     grid = list(product(*(range(length) for length in shape))) if shape else [()]
-    barriers = _wall_size_barriers(document, base, grid, _barriers(document, base))
+    barriers = _wall_size_barriers(document, base, grid, _barriers(document, base), beside)
 
     seen: dict[str, Mapping[str, FieldValue]] = {}
     enumerated: list[tuple[int, tuple[int, ...], str, Mapping[str, FieldValue]]] = []
```

<a id="cr-17"></a>

### CR-17 · Outputs that need the flow are accepted when the flow is off

**Severity:** medium · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/checks.py:1182-1185`; `src/nanopnp/post/outputs.py:158-159`

The check asks whether the model *can* solve the flow, not whether this case does. With `physics.flow: false`, `eof_rate` is accepted and comes back empty, and `analyte_force` is accepted and stops the run after the solve has been paid for. Reproduced by running. The patch refuses both before the run.

`pipeline/checks.py:1182`

```python
    offered = provided(declared)
```

`post/outputs.py:158-159`

```python
    if True in declaration.switches["flow"]:
        offered.add("flow")
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/pipeline/checks.py b/src/nanopnp/pipeline/checks.py
--- a/src/nanopnp/pipeline/checks.py
+++ b/src/nanopnp/pipeline/checks.py
@@ -1179,12 +1179,20 @@ def _check_outputs(document: CaseDocument) -> None:
             case_paths=("outputs", "numerics.log_variables", *fitted),
             rule=("NUM-02",),
         )
-    offered = provided(declared)
+    offered = provided(declared, flow=document.physics.flow)
     unoffered = [
         word for word in document.outputs if word in OUTPUTS.names() and word not in offered
     ]
     if not unoffered:
         return
+    if not set(unoffered) - set(provided(declared)):
+        raise CaseValidationError(
+            f"The list outputs: asks for {', '.join(unoffered)} beside physics.flow: false. "
+            f"Without the flow there is no velocity to take them from. Remove "
+            f"{', '.join(unoffered)} from outputs, or set physics.flow: true.",
+            case_paths=("outputs", "physics.flow"),
+            rule=("§6.7",),
+        )
     raise CaseValidationError(
         f"The list outputs: asks for {', '.join(unoffered)}. physics.model {model!r} does not "
         f"provide these outputs. It provides {', '.join(offered)}. Remove "
diff --git a/src/nanopnp/post/outputs.py b/src/nanopnp/post/outputs.py
--- a/src/nanopnp/post/outputs.py
+++ b/src/nanopnp/post/outputs.py
@@ -150,12 +150,15 @@ def record_keys(words: Iterable[str]) -> frozenset[str]:
     return frozenset(keys)
 
 
-def provided(declaration: ModelDeclaration) -> tuple[str, ...]:
-    """Return the outputs a model declaration offers: those whose needs it meets."""
+def provided(declaration: ModelDeclaration, *, flow: bool = True) -> tuple[str, ...]:
+    """Return the outputs a model declaration offers: those whose needs it meets.
+
+    ``flow`` is the case's ``physics.flow``; where it is False, none that needs the flow is offered.
+    """
     offered: set[str] = set()
     if declaration.transport:
         offered.add("transport")
-    if True in declaration.switches["flow"]:
+    if flow and True in declaration.switches["flow"]:
         offered.add("flow")
     return tuple(sorted(name for name, found in OUTPUTS.items() if found.needs <= offered))
 
diff --git a/tests/tier1/post/test_names.py b/tests/tier1/post/test_names.py
--- a/tests/tier1/post/test_names.py
+++ b/tests/tier1/post/test_names.py
@@ -250,6 +250,7 @@ def test_ver93_d_the_fields_a_model_lists_are_those_its_fields_file_stores(
     if not flow:
         text = text.replace("  model: epnp-ns\n", "  model: epnp-ns\n  flow: false\n", 1)
         text = text.replace("continuation: default_ladder", "continuation: none", 1)
+        text = text.replace("transport_numbers, eof_rate]", "transport_numbers]", 1)
     case = tmp_path / "case.yaml"
     case.write_text(text, encoding="utf-8")
     loaded = Case.load(case)
```

One existing test asks for `eof_rate` with the flow off. The patch changes it.

<a id="cr-18"></a>

### CR-18 · The `name:` in a case or sweep file can place a run's folder outside the store

**Severity:** medium · **Category:** security · **Confidence:** high<br>
**Location:** `src/nanopnp/io/store.py:141-152`

The name is joined into the folder's path unchecked. A received case with `name: ../../../escaped` wrote its `case.yaml`, `manifest.json` and `run.json` two levels above the store I gave it. `SECURITY.md` names this as a problem it cares about. By accident, `name: KCl 0.1/1 M` splits a run into nested folders.

The reviewer rated this high; I lowered it because the folder's name always ends in a hash and the file names are fixed, so nothing is overwritten and no code runs. Reproduced by running, and fixed by the patch.

`io/store.py:141-152`

```python
        if self._runs is not None:
            leaf = f"upto-{upto}-{short(digest)}" if upto is not None else short(digest)
            return self._runs / name / leaf
        label = f"{name}-upto-{upto}" if upto is not None else name
        return self._root / "runs" / f"{label}-{short(digest)}"

    def sweep_directory(self, name: str, digest: str) -> Path:
        """Return the directory one sweep's plan, member records and dataset live in."""
        from nanopnp.core.hashing import short

        base = self._sweeps if self._sweeps is not None else self._root / "sweeps"
        return base / f"{name}-{short(digest)}"
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/store.py b/src/nanopnp/io/store.py
--- a/src/nanopnp/io/store.py
+++ b/src/nanopnp/io/store.py
@@ -140,8 +140,8 @@ class Store:
 
         if self._runs is not None:
             leaf = f"upto-{upto}-{short(digest)}" if upto is not None else short(digest)
-            return self._runs / name / leaf
-        label = f"{name}-upto-{upto}" if upto is not None else name
+            return self._runs / _folder_name(name) / leaf
+        label = _folder_name(name if upto is None else f"{name}-upto-{upto}")
         return self._root / "runs" / f"{label}-{short(digest)}"
 
     def sweep_directory(self, name: str, digest: str) -> Path:
@@ -149,7 +149,7 @@ class Store:
         from nanopnp.core.hashing import short
 
         base = self._sweeps if self._sweeps is not None else self._root / "sweeps"
-        return base / f"{name}-{short(digest)}"
+        return base / f"{_folder_name(name)}-{short(digest)}"
 
     def contains(self, artefact: Artefact, *, mark: bool = True) -> bool:
         """Whether an artefact with this key is already stored; ``mark`` records the read."""
@@ -470,6 +470,11 @@ class Store:
         return folder
 
 
+def _folder_name(name: str) -> str:
+    # A name is free text of a file someone else may have written: one folder, never a path.
+    return re.sub(r'[\x00-\x1f/\\:*?"<>|]', "_", name).lstrip(".") or "_"
+
+
 def _current_schemas() -> tuple[str, ...]:
     return tuple(d.artefact_schema for d in descriptions()) + AUXILIARY_SCHEMAS
 
```

<a id="cr-19"></a>

### CR-19 · Item names in a received project file can reach files outside the project

**Severity:** medium · **Category:** security · **Confidence:** high<br>
**Location:** `src/nanopnp/api/project/folder.py:57-59`

Names are checked when you create an item, but not when a project file is read. A received project that lists `../../../outside/planted` makes an export copy a YAML file into a place outside the export's folder. Deleting that item deletes the file outside the project. Only files ending in `.yaml` are reachable. Both reproduced; with the patch the name is refused.

`api/project/folder.py:57-59`

```python
    def path(self, kind: str, name: str) -> Path:
        """Return where an item's file is, whether or not it exists."""
        return self.root / item_folder(kind) / f"{name}.yaml"
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/api/project/folder.py b/src/nanopnp/api/project/folder.py
--- a/src/nanopnp/api/project/folder.py
+++ b/src/nanopnp/api/project/folder.py
@@ -56,6 +56,8 @@ class ProjectFolder:
 
     def path(self, kind: str, name: str) -> Path:
         """Return where an item's file is, whether or not it exists."""
+        if not valid_name(name):
+            raise ProjectError(f"{name!r} is not an item name, so no {kind} is read or written.")
         return self.root / item_folder(kind) / f"{name}.yaml"
 
     def names(self, kind: str) -> list[str]:
```

Checking the names where the project file is read (`io/project.py`, `Library`) as well would refuse such a file on opening.

<a id="cr-20"></a>

### CR-20 · A short unit such as `nm**99999999` hangs every command that reads the case

**Severity:** medium · **Category:** security (denial of service) · **Confidence:** high<br>
**Location:** `src/nanopnp/io/variables.py:279-285`

Units are computed with exact fractions, so a huge power builds an integer of hundreds of millions of digits. Reading such a case was still running when I stopped it after 25 s, against 0.7 s for `nm`. Every command reads the case first, so each would hang with nothing printed. The code already guards numbers and expressions against this, but not units. The patch refuses such a unit in 0.3 s.

`io/variables.py:279-285`

```python
def known_unit(unit: str) -> bool:
    """Return whether the units library knows ``unit``, as a variable's unit is checked."""
    try:
        quantity(Fraction(1), unit).to_root_units()
    except Exception:  # pint raises several types, and AssertionError among them
        return False
    return True
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/variables.py b/src/nanopnp/io/variables.py
--- a/src/nanopnp/io/variables.py
+++ b/src/nanopnp/io/variables.py
@@ -276,9 +276,21 @@ class _Cycles:
         )
 
 
+# In exact fractions a power of many digits, a tower of powers or an exponent such as 1e999999999
+# builds an integer of that many digits. A unit's power is one or two digits on one name.
+_UNBOUNDED_UNIT = re.compile(
+    r"(?<![.\d])\d{3,}|\d\.?[eE][+-]?\d|[\d)]\s*\*\*"
+    r"|\*\*(?!\s*[+-]?\d|\s*\(\s*[+-]?\d+(?:\s*/\s*\d+)?\s*\))"
+)
+
+
 def known_unit(unit: str) -> bool:
     """Return whether the units library knows ``unit``, as a variable's unit is checked."""
+    from pint.util import string_preprocessor
+
     try:
+        if _UNBOUNDED_UNIT.search(string_preprocessor(unit)):
+            return False
         quantity(Fraction(1), unit).to_root_units()
     except Exception:  # pint raises several types, and AssertionError among them
         return False
```

A power on brackets is now refused too: `(m/s)**2` must be written `m**2/s**2`.

<a id="cr-21"></a>

### CR-21 · Another local program's cookie can lock you out of the workbench

**Severity:** medium · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/gui/web/server.py:138-141`

Browsers share cookies between all ports of `127.0.0.1`, so the workbench also receives those of Jupyter or any other local tool. Python's `SimpleCookie` stops at the first cookie it cannot read, or raises. The workbench's own cookie is then not found, and each page after the first is refused. Seven of the ten cookie shapes I tried broke it in at least one position. With the patch none does.

`gui/web/server.py:138-141`

```python
        jar: cookies.SimpleCookie = cookies.SimpleCookie()
        jar.load(headers.get(b"cookie", b"").decode("latin-1"))
        morsel = jar.get(self.cookie)
        return morsel is not None and self._is_token(morsel.value), False
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/gui/web/server.py b/src/nanopnp/gui/web/server.py
--- a/src/nanopnp/gui/web/server.py
+++ b/src/nanopnp/gui/web/server.py
@@ -24,7 +24,6 @@ import time
 import webbrowser
 from collections.abc import AsyncIterator, Callable, Sequence
 from contextlib import asynccontextmanager, suppress
-from http import cookies
 from pathlib import Path
 from typing import IO, TYPE_CHECKING
 from urllib.parse import parse_qs
@@ -135,10 +134,13 @@ class Guard:
         query = parse_qs(scope["query_string"].decode("latin-1")).get("token", [""])[0]
         if self._is_token(query):
             return True, True
-        jar: cookies.SimpleCookie = cookies.SimpleCookie()
-        jar.load(headers.get(b"cookie", b"").decode("latin-1"))
-        morsel = jar.get(self.cookie)
-        return morsel is not None and self._is_token(morsel.value), False
+        # Split by hand: every port of 127.0.0.1 shares its cookies, and SimpleCookie stops at the
+        # first one of another program that it cannot read, or raises.
+        for sent in headers.get(b"cookie", b"").decode("latin-1").split(";"):
+            name, _, value = sent.strip().partition("=")
+            if name == self.cookie and self._is_token(value):
+                return True, False
+        return False, False
 
     async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
         """Pass an allowed request on; answer any other with 403."""
```

<a id="cr-22"></a>

### CR-22 · A YAML mistake in a case file is reported as an internal error, without the file's name

**Severity:** medium · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/io/models.py:677`

The other readers turn a YAML error into a refusal; the case reader does not. An unclosed bracket gives "The error ParserError is unexpected" and exit code 1, which the guide defines as a likely bug, instead of 3 for a rejected input. Job arrays branch on that code. Reproduced by running, and fixed by the patch.

`io/models.py:677`

```python
    return read_mapping(yaml.safe_load(text), base=base, source=source, model=model)
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/models.py b/src/nanopnp/io/models.py
--- a/src/nanopnp/io/models.py
+++ b/src/nanopnp/io/models.py
@@ -674,7 +674,11 @@ def read_case_text[D: CaseDocument](
     CaseValidationError
         If the text, a model file it names or the resolved case is refused.
     """
-    return read_mapping(yaml.safe_load(text), base=base, source=source, model=model)
+    try:
+        raw = yaml.safe_load(text)
+    except yaml.YAMLError as error:
+        raise CaseValidationError(f"The case is not valid YAML: {error}", file=source) from None
+    return read_mapping(raw, base=base, source=source, model=model)
 
 
 def read_mapping[D: CaseDocument](
```

A case file that is not UTF-8 fails in the same way (`io/models.py:657-661`, `UnicodeDecodeError`). The patch does not cover it.

<a id="cr-23"></a>

### CR-23 · A failed copy leaves half an input file, which then blocks the retry

**Severity:** medium · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/api/project/inputs.py:45-47`

If the disk fills while an input is copied into the project, the truncated file stays in `inputs/`. The next attempt finds it, sees that it differs from the source, and tells you to rename one of them. Reproduced with a simulated full disk; with the patch the retry works.

`api/project/inputs.py:38-47`

```python
        target = self._folder.root / INPUTS_FOLDER / source.name
        if target.is_file():
            if target.resolve() == source or file_hash(target) == file_hash(source):
                return target
            raise ProjectError(
                f"inputs/{source.name} is a different file from {source}. Rename one of them."
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        return target
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/api/project/inputs.py b/src/nanopnp/api/project/inputs.py
--- a/src/nanopnp/api/project/inputs.py
+++ b/src/nanopnp/api/project/inputs.py
@@ -43,7 +43,11 @@ class ProjectInputs:
                 f"inputs/{source.name} is a different file from {source}. Rename one of them."
             )
         target.parent.mkdir(parents=True, exist_ok=True)
-        shutil.copyfile(source, target)
+        try:
+            shutil.copyfile(source, target)
+        except BaseException:
+            target.unlink(missing_ok=True)
+            raise
         return target
 
     def fetch(self, pdb_id: str, *, form: Literal["cif", "pdb"] = "cif") -> Path:
```

<a id="cr-24"></a>

### CR-24 · A killed run's scratch folder is never removed or counted

**Severity:** medium · **Category:** resources · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/run.py:147-150`, `:1178-1184`

Each run works in `store/tmp/run-*` and removes the folder when it ends. After a kill or a power cut the folder stays, with a copy of the mesh, fields and solution. No clean-up removes it, and the store's reported size leaves it out, so a full disk is hard to explain. Reproduced by running. The patch removes such folders during a clean-up, when no run holds the store.

`pipeline/run.py:147-150`

```python
def _scratch(store: Store) -> Path:
    root = store.root / WORKSPACE_DIRNAME
    root.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="run-", dir=root))
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/store.py b/src/nanopnp/io/store.py
--- a/src/nanopnp/io/store.py
+++ b/src/nanopnp/io/store.py
@@ -48,6 +48,9 @@ BUSY_MESSAGE = (
 
 FANOUT = 2
 
+WORKSPACE_DIRNAME = "tmp"
+"""The folder of the store's root that each walk's scratch folder is made in."""
+
 STALE_STAGING_SECONDS = 24 * 3600
 """Age after which a hidden staging directory is a killed put's, not a slow copy."""
 
@@ -362,6 +365,9 @@ class Store:
         holds the store.
         """
         with self.cleaning():
+            # No walk holds the store, so each scratch folder left here is a killed walk's.
+            for left in (self._root / WORKSPACE_DIRNAME).glob("run-*"):
+                shutil.rmtree(left, ignore_errors=True)
             held = self._entries()
             total = sum(item.entry.size_bytes for item in held)
             chosen: list[StaleEntry] = []
diff --git a/src/nanopnp/pipeline/run.py b/src/nanopnp/pipeline/run.py
--- a/src/nanopnp/pipeline/run.py
+++ b/src/nanopnp/pipeline/run.py
@@ -78,7 +78,7 @@ from nanopnp.io.runs import (
     read_record,
     write_record,
 )
-from nanopnp.io.store import Store, StoreError
+from nanopnp.io.store import WORKSPACE_DIRNAME, Store, StoreError
 from nanopnp.mesh.ingest import deployed_mesh
 from nanopnp.numerics.measures import AXISYMMETRIC
 from nanopnp.physics.registry import case_model, declaration, terms_in_force
@@ -138,8 +138,6 @@ _KEPT_SECTIONS = 8
 
 FORECAST_SCHEMA = "nanopnp/forecast/v0.6"
 
-WORKSPACE_DIRNAME = "tmp"
-
 EXPORT_DIRNAME = "export"
 """The folder of a run's directory its export goes to by default."""
 
```

`Store.usage()` should count `tmp/` as well.

<a id="cr-25"></a>

### CR-25 · The points of a pH sweep run one at a time, although their meshes differ

**Severity:** medium · **Category:** efficiency · **Confidence:** medium<br>
**Location:** `src/nanopnp/sweep/plan.py:79-115`, used at `:428-437`

For a case that builds its mesh from a protein structure, the pH decides which hydrogens are present, and these move the density, the contour and the mesh. The planner does not know this and makes each pH start from the one before. Where the mesh changes, that start is refused and the point climbs the full ladder anyway. Ten pH values with `--workers 10` therefore run one after another.

Planning pH 5, 6, 7 and 8 for the 2WCD example gave four waves of one point. With the patch it gives one wave of four. I read from the code, but did not run, that the meshes differ between pH values. No result is wrong.

`sweep/plan.py:428-436`

```python
def _barriers(document: SweepDocument, base: CaseDocument) -> tuple[bool, ...]:
    return tuple(
        any(
            path == barrier or path.startswith(f"{barrier}.")
            for path in _moved_paths(axis, base)
            for barrier in WARM_START_BARRIERS
        )
        for axis in document.axes
    )
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/sweep/plan.py b/src/nanopnp/sweep/plan.py
--- a/src/nanopnp/sweep/plan.py
+++ b/src/nanopnp/sweep/plan.py
@@ -114,6 +114,18 @@ WARM_START_BARRIERS: tuple[str, ...] = (
     "boundary_conditions.ground",
 )
 
+PROTONATION_BARRIERS: tuple[str, ...] = ("charge.ph", "charge.titration", "charge.forcefield")
+"""Barriers too where stage 2 smears the protonated atoms, since they then move the mesh."""
+
+
+def _barrier_paths(base: CaseDocument) -> tuple[str, ...]:
+    generated = base.inputs.mesh is None and base.inputs.profile is None
+    if base.structure is None or not generated:
+        return WARM_START_BARRIERS
+    if base.geometry is not None and base.geometry.density.atoms != "protonated":
+        return WARM_START_BARRIERS
+    return (*WARM_START_BARRIERS, *PROTONATION_BARRIERS)
+
 
 class SweepPlanError(NanopnpError):
     """A sweep cannot be planned as written; the message names what was wrong and where."""
@@ -430,7 +442,7 @@ def _barriers(document: SweepDocument, base: CaseDocument) -> tuple[bool, ...]:
         any(
             path == barrier or path.startswith(f"{barrier}.")
             for path in _moved_paths(axis, base)
-            for barrier in WARM_START_BARRIERS
+            for barrier in _barrier_paths(base)
         )
         for axis in document.axes
     )
@@ -577,7 +589,7 @@ def _warnings(
         crossed = sorted(
             path
             for path in _moved_paths(axis, base)
-            for entry in (*WARM_START_BARRIERS, *WALL_SIZE_PATHS)
+            for entry in (*_barrier_paths(base), *WALL_SIZE_PATHS)
             if path == entry or path.startswith(f"{entry}.")
         )
         found.append(
```

Two neighbouring pH values with identical protonation would lose a useful warm start under this patch.

<a id="cr-26"></a>

### CR-26 · Rounding drops the end points from a comparison with data

**Severity:** low · **Category:** correctness · **Confidence:** high<br>
**Location:** `src/nanopnp/post/datasets.py:191`

Data in millivolts is converted by multiplying by 0.001, and 350 × 0.001 is slightly more than 0.35. The last point then counts as outside the simulated range and is left out of the residuals. Reproduced by running, and fixed by the patch.

`post/datasets.py:190-191`

```python
    if len(x_line):
        inside = (dataset.x >= x_line[0]) & (dataset.x <= x_line[-1])
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/post/datasets.py b/src/nanopnp/post/datasets.py
--- a/src/nanopnp/post/datasets.py
+++ b/src/nanopnp/post/datasets.py
@@ -188,7 +188,9 @@ def residuals(dataset: Dataset, x_sim: np.ndarray, y_sim: np.ndarray) -> Residua
     order = np.argsort(x_line[finite], kind="stable")
     x_line, y_line = x_line[finite][order], y_line[finite][order]
     if len(x_line):
-        inside = (dataset.x >= x_line[0]) & (dataset.x <= x_line[-1])
+        # 350 mV in volts rounds to just past 0.35, which is the line's end, not beyond it.
+        slack = 1e-9 * max(abs(x_line[0]), abs(x_line[-1]))
+        inside = (dataset.x >= x_line[0] - slack) & (dataset.x <= x_line[-1] + slack)
     else:
         inside = np.zeros(len(dataset.x), dtype=bool)
     x = dataset.x[inside]
```

<a id="cr-27"></a>

### CR-27 · A line break inside a quoted CSV cell gives an obscure error

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/post/datasets.py:96-99`

The reader pairs file lines with CSV rows one to one. A quoted cell with a line break, which spreadsheets write, breaks the pairing, and `zip()` raises a bare `ValueError` that names neither file nor row. Reproduced by running, and fixed by the patch.

`post/datasets.py:96-99`

```python
    read = csv.reader((line for _, line in lines), delimiter=delimiter)
    cells = [[cell.strip() for cell in row] for row in read]
    names = cells[0]
    rows = [(number, row) for (number, _), row in zip(lines[1:], cells[1:], strict=True)]
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/post/datasets.py b/src/nanopnp/post/datasets.py
--- a/src/nanopnp/post/datasets.py
+++ b/src/nanopnp/post/datasets.py
@@ -93,10 +93,14 @@ def _rows(path: Path) -> tuple[list[str], list[tuple[int, list[str]]]]:
     header = lines[0][1]
     delimiter = max(_DELIMITERS, key=header.count)
     # The csv module drops the quotes a spreadsheet or R's write.csv puts round a cell.
-    read = csv.reader((line for _, line in lines), delimiter=delimiter)
-    cells = [[cell.strip() for cell in row] for row in read]
-    names = cells[0]
-    rows = [(number, row) for (number, _), row in zip(lines[1:], cells[1:], strict=True)]
+    read = csv.reader((f"{line}\n" for _, line in lines), delimiter=delimiter)
+    cells: list[tuple[int, list[str]]] = []
+    first = 0
+    for row in read:
+        # A quoted cell can hold a line break, so a row starts where the one before it ended.
+        cells.append((lines[first][0], [cell.strip() for cell in row]))
+        first = read.line_num
+    names, rows = cells[0][1], cells[1:]
     if not rows:
         raise _refused(path, "the file holds no rows under its header. Add the measured points.")
     return names, rows
```

<a id="cr-28"></a>

### CR-28 · The models of a PDB ensemble are not checked against the first one

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/structure/read.py:119-122`

For mmCIF files the code checks that every model holds the same atoms in the same order. For PDB files it does not. MDAnalysis takes atom names from model 1 and coordinates by position, so a reordered model assigns coordinates to the wrong atoms. All four malformed files I tried are refused by name with the patch.

`structure/read.py:119-122`

```python
        if kind == "mmcif":
            universe = _universe_from_mmcif(source)
        else:
            universe = mda.Universe(str(source), topology_format="PDB", format="PDB")
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/structure/read.py b/src/nanopnp/structure/read.py
--- a/src/nanopnp/structure/read.py
+++ b/src/nanopnp/structure/read.py
@@ -119,6 +119,7 @@ def load_universe(source: Path, trajectory: Path | None = None) -> mda.Universe:
         if kind == "mmcif":
             universe = _universe_from_mmcif(source)
         else:
+            _check_pdb_models(source)
             universe = mda.Universe(str(source), topology_format="PDB", format="PDB")
         if trajectory is not None:
             try:
@@ -141,6 +142,32 @@ def load_universe(source: Path, trajectory: Path | None = None) -> mda.Universe:
     return universe
 
 
+def _check_pdb_models(path: Path) -> None:
+    # MDAnalysis takes the names from model 1 and each later model's coordinates by position.
+    first: list[str] = []
+    model, atom = 1, 0
+    with mda.lib.util.openany(str(path), mode="rt") as handle:
+        for line in handle:
+            if line.startswith(("ATOM", "HETATM")):
+                identity = line[12:27]
+                if model == 1:
+                    first.append(identity)
+                elif first[atom : atom + 1] != [identity]:
+                    raise StructureInputError(
+                        f"In {path.name!r}, the atom {atom + 1} of model {model} is not the atom "
+                        f"{atom + 1} of model 1. The models of an ensemble must hold the same "
+                        "atoms in the same order."
+                    )
+                atom += 1
+            elif line.startswith("ENDMDL"):
+                if atom != len(first):
+                    raise StructureInputError(
+                        f"In {path.name!r}, the model {model} holds {atom} atoms and the model 1 "
+                        f"holds {len(first)}. The models of an ensemble must hold the same atoms."
+                    )
+                model, atom = model + 1, 0
+
+
 def _universe_from_mmcif(path: Path) -> mda.Universe:
     import numpy as np
 
```

The NOTE in §5.2 describes this check for mmCIF only and needs the PDB case.

<a id="cr-29"></a>

### CR-29 · Very large values in case expressions raise a raw Python error

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/io/variables.py:501`; `src/nanopnp/io/expressions.py:462-463`

Expressions are exact up to a size no float holds. `1e200*1e200` as a variable raises `OverflowError`, and some quotients raise `ZeroDivisionError`. The command reports an internal error where the specification asks for a refusal that names the expression. Reproduced by running, and fixed by the patch.

`io/variables.py:501`

```python
    values = {name: float(in_unit(env[name], definitions[name].unit)) for name in definitions}
```

`io/expressions.py:462-463`

```python
        if isinstance(node, ast.BinOp):
            return self._binary(node)
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/expressions.py b/src/nanopnp/io/expressions.py
--- a/src/nanopnp/io/expressions.py
+++ b/src/nanopnp/io/expressions.py
@@ -460,7 +460,13 @@ class _Walk:
                 return Value(self.ops.negative(operand.magnitude), operand.unit)
             return operand
         if isinstance(node, ast.BinOp):
-            return self._binary(node)
+            try:
+                return self._binary(node)
+            except ZeroDivisionError:
+                # A divisor that is not zero as a fraction can round to zero as a float.
+                raise self.fault.problem("The expression divides by zero.") from None
+            except OverflowError:
+                raise self.fault.problem("The result is too large for a float.") from None
         if isinstance(node, ast.Call):
             return self._call(node)
         raise self.fault.problem(
diff --git a/src/nanopnp/io/variables.py b/src/nanopnp/io/variables.py
--- a/src/nanopnp/io/variables.py
+++ b/src/nanopnp/io/variables.py
@@ -498,7 +498,16 @@ def resolve(raw: FieldValue, source: str) -> tuple[FieldValue, Resolution | None
     units = {name: variable.unit for name, variable in definitions.items()}
     for name in order(uses, _Cycles(source)):
         env[name] = _variable_value(name, definitions[name], trees[name], env, units, source)
-    values = {name: float(in_unit(env[name], definitions[name].unit)) for name in definitions}
+    values = {
+        name: _as_field(
+            in_unit(env[name], variable.unit),
+            "float",
+            _Where(source, f"variables.{name}"),
+            variable.expression or repr(variable.value),
+            variable.unit,
+        )
+        for name, variable in definitions.items()
+    }
 
     resolved = _copy(raw)
     resolved.pop("variables", None)
```

<a id="cr-30"></a>

### CR-30 · A sweep over a list entry the case does not have raises a raw `IndexError`

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/io/case_paths.py:669-671`

An axis on `electrolyte.species.2` of a case with two species stops with "list assignment index out of range" and names neither the axis nor the path. Deeper paths such as `electrolyte.species.9.z` are refused properly. Reproduced by running, and fixed by the patch.

`io/case_paths.py:668-672`

```python
        cursor = cursor[component]
    last = components[-1]
    if isinstance(cursor, list):
        cursor[int(last)] = value
    else:
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/io/case_paths.py b/src/nanopnp/io/case_paths.py
--- a/src/nanopnp/io/case_paths.py
+++ b/src/nanopnp/io/case_paths.py
@@ -668,6 +668,7 @@ def _set_at(payload: dict[str, FieldValue], path: str, value: FieldValue) -> Non
         cursor = cursor[component]
     last = components[-1]
     if isinstance(cursor, list):
+        _sequence_entry(cursor, last, path, components)
         cursor[int(last)] = value
     else:
         cursor[last] = value
```

<a id="cr-31"></a>

### CR-31 · A steric diameter of `.nan` passes the check that it equals the correction file's

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/pipeline/checks.py:282`, `:294`

Comparisons with NaN are always false, so `a_ion_nm: .nan` is accepted and recorded, although any other value that differs from the correction file is refused. The solver uses the file's value, so the result is right and only the record is wrong. Of all numeric entries tried with NaN and infinity on one case, only these two pass. Reproduced by running, and fixed by the patch.

`pipeline/checks.py:282`

```python
            if abs(ion.steric_diameter - given_m) > 1e-15:
```

`pipeline/checks.py:294`

```python
        if abs(electrolyte.water_steric_diameter - given_m) > 1e-15:
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/pipeline/checks.py b/src/nanopnp/pipeline/checks.py
--- a/src/nanopnp/pipeline/checks.py
+++ b/src/nanopnp/pipeline/checks.py
@@ -279,7 +279,7 @@ def check_species(document: CaseDocument, electrolyte: Electrolyte) -> None:
     if steric.a_ion_nm is not None:
         for index, ion in enumerate(electrolyte.species):
             given_m = steric.a_ion_nm * 1e-9
-            if abs(ion.steric_diameter - given_m) > 1e-15:
+            if not abs(ion.steric_diameter - given_m) <= 1e-15:
                 paths.append("electrolyte.corrections.steric.a_ion_nm")
                 problems.append(
                     # FR-16
@@ -291,7 +291,7 @@ def check_species(document: CaseDocument, electrolyte: Electrolyte) -> None:
                 )
     if steric.a_water_nm is not None:
         given_m = steric.a_water_nm * 1e-9
-        if abs(electrolyte.water_steric_diameter - given_m) > 1e-15:
+        if not abs(electrolyte.water_steric_diameter - given_m) <= 1e-15:
             paths.append("electrolyte.corrections.steric.a_water_nm")
             problems.append(
                 f"electrolyte.corrections.steric.a_water_nm is {steric.a_water_nm} nm, but "
```

The project already has a test against this kind of comparison (`test_ver70_no_gate_comparison_in_the_package_passes_a_nan`). It sees only an `if` that raises an error or appends one, and these two append a message as text. I scanned for others of that form: one more exists, in `charge/fields.py:371`, and its field already refuses NaN.

<a id="cr-32"></a>

### CR-32 · A failed import on *New project* leaves an empty project that blocks a second try

**Severity:** low · **Category:** error handling · **Confidence:** high<br>
**Location:** `src/nanopnp/gui/workbench/frame.py:906-908`

The project is created before the case is imported. If the import fails, the folder already holds a project, so trying again with a corrected case is refused with "is not empty". Reproduced by running, and fixed by the patch.

`gui/workbench/frame.py:906-908`

```python
        loaded = Case.load(Path(case)) if case else None
        project = Project.create(path, name or None)
        study = None if loaded is None else project.import_case(loaded, link=link)
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/gui/workbench/frame.py b/src/nanopnp/gui/workbench/frame.py
--- a/src/nanopnp/gui/workbench/frame.py
+++ b/src/nanopnp/gui/workbench/frame.py
@@ -2,6 +2,7 @@
 
 from __future__ import annotations
 
+import shutil
 import threading
 import time
 from collections.abc import Callable, Hashable
@@ -905,7 +906,14 @@ class FrameSide:
         """
         loaded = Case.load(Path(case)) if case else None
         project = Project.create(path, name or None)
-        study = None if loaded is None else project.import_case(loaded, link=link)
+        try:
+            study = None if loaded is None else project.import_case(loaded, link=link)
+        except BaseException:
+            # The folder was missing or empty, so what it holds is this project's: a second try
+            # with the case put right finds it empty again.
+            shutil.rmtree(project.root)
+            project.root.mkdir()
+            raise
         root = self.switched(context, project)
         if study is not None:
             # Said in the new project's own log, which its queue keeps.
```

The patch deletes the folder's contents after a failed import. That is safe because `Project.create` accepts only an empty or missing folder, but it deserves a second look in review.

<a id="cr-33"></a>

### CR-33 · The ladder's memory release has no effect

**Severity:** low · **Category:** efficiency · **Confidence:** high<br>
**Location:** `src/nanopnp/solve/continuation.py:448-450`, `:500`

The code clears `previous` so that the last solution's matrices are freed before the next solve, but the loop variable `solution` still refers to the same object. Peak memory was 856 MB as written and 792 MB with the patch, at 85,570 unknowns. The comment puts one factorisation at 6.2 GB on the reference mesh, so the saving may matter there; I did not measure it.

`solve/continuation.py:448-450`

```python
            # Released before the next solve: the residual form keeps a system matrix alive, and one
            # factorisation of the five-field system is 6.2 GB at the reference mesh (section 6.6).
            previous = None
```

`solve/continuation.py:500`

```python
        previous = solution
```

**Suggested fix:**

```diff
diff --git a/src/nanopnp/solve/continuation.py b/src/nanopnp/solve/continuation.py
--- a/src/nanopnp/solve/continuation.py
+++ b/src/nanopnp/solve/continuation.py
@@ -498,6 +498,8 @@ def run_ladder(
             record.minimum_damping_used,
         )
         previous = solution
+        # The loop's own name would keep the released solution alive through the next solve.
+        del solution
 
     if previous is None:  # pragma: no cover - the empty ladder was refused above
         raise InvalidValueError("A continuation ladder needs at least one rung.")
```

## Systemic observations

1. **A correction file is identified in three ways: by name, by absolute path and by content.** Each part of the code picks its own, which gave CR-8, CR-12, CR-14, CR-15 and CR-16. One small type that holds the name, the resolved path and the hash, made once when the case is resolved, would remove the whole group.
2. **A relative path loses its folder on the way.** CR-5, CR-15 and CR-16 work from the case's own folder and fail elsewhere. One test that runs each command (`run`, `sweep plan`, `sweep run`, `reproduce`, `export`) from an unrelated folder, on a case whose correction files are all relative, would guard them together.
3. **Absolute paths are kept in records that outlive the folder.** CR-11 and CR-12 break once a project is moved or copied. A test that renames a finished project, then exports and reruns it, would catch new ones.
4. **State from the start of a run is collected at its end, or rebuilt later.** This is behind CR-1 and CR-5. The run's inputs, hashes and folder could be fixed in one record before the first stage.
5. **Names from files are trusted as folder names.** CR-18 and CR-19 have the same cause at two places. `SECURITY.md` puts both in scope.
6. **Readers that turn most errors into a clear refusal miss one kind.** This covers CR-22, CR-27, CR-29 and CR-30. A test that feeds each reader broken YAML, a wrong encoding and a missing key would show the rest.

## Method and coverage

**Who did what.** One session ran the review and verified every finding. Five reviewers read one part each, on the model the project's rules set for reviews (§8.4.5), because a mistake in these parts gives a plausible wrong answer. They used about 1.38 million tokens.

| Unit | Scope | Files | Lines |
|---|---|---:|---:|
| U1 | `physics`, `numerics`, `solve`, `materials`, `data/corrections` | 39 | 10,988 |
| U2 | `post`, `pipeline` | 23 | 10,540 |
| U3 | `charge`, `density`, `symmetry`, `structure` | 29 | 11,998 |
| U4 | `io`, `core`, `sweep` | 38 | 13,055 |
| U5 | `api`; the server, background, queue, console, notebook, history and project parts of `gui` | 37 | 13,928 |

**Verification**

- The reviewers reported 31 findings. All 31 are here, plus two I followed up from their leads (CR-15 and CR-31). None had to be rejected, which is unusual; the reviewers had already dropped the claims they could disprove (see below).
- I changed five: the severity of CR-8 and CR-18 (both lowered from high), the fix of CR-9 (narrowed) and CR-7 (replaced), and the patch of CR-3 (extended to a test).
- Every finding was reproduced by running code on the unmodified commit. Two have a part I did not run: that a pH change moves the mesh (CR-25), and the attack from a second account (CR-7).

**Patches**

- 31 patches. Each passes `git apply --check` on its own against `6ea06be`, and all 31 apply together in the order CR-1 to CR-33.
- With all of them applied, `ruff check`, `ruff format --check` and `mypy src/` are clean.
- The full Tier 1 suite passes with all of them applied (2,621 passed, 32 skipped), and so does the Tier 2 selection of the push gate (221 passed). A first run found that my patches for CR-9 and CR-28 broke two of the project's own code rules; both are corrected here.
- I reran the reproductions with the patches applied, and each now gives the intended result.
- Two patches belong together: CR-12 is safe only with CR-8.
- I added no new tests. CR-5, CR-13 and CR-28 change specified behaviour and need a line in the specification. CR-20 may need one too, for the units it now refuses.

**Not run:** the browser suite and a real background workbench (both need the web front end, which I did not build), the Tier 2 tests marked `ci`, Tier 3, and the `nightly` and `slow` tests.

**Not reviewed**

- `geometry` and `mesh` (8,200 lines). These come first if you want a sixth unit, since a mistake there changes results.
- `validation` (12,000 lines), `plot`, `cli`, and most workbench screens in `gui`.
- `web/` (TypeScript, about 27,000 lines), `.claude/scripts`, `docs/scripts`, `.github`, hooks, examples and notebooks. Tests were read for context only.
- Defects already open in `docs/project/review/` were left out.

**Leads not followed to the end.** I read the code behind each one. "Seen" means a reviewer ran it.

| Location | Lead |
|---|---|
| `io/variables.py:557-575` | A case file of under 1 KB with nested YAML aliases hangs the read (seen). Same source as CR-20. |
| `gui/web/background.py:164-170`, `gui/workbench/notebooks.py:180-189` | Another program answering on the port with something other than HTTP raises `BadStatusLine` instead of "not running" (seen). |
| `api/project/results.py:179-226` | The results file is read, changed and written without the workbench's lock, as in CR-4. |
| `structure/fetch.py:74-97` | A broken HTTP answer is not turned into a refusal, and the download has no size limit. |
| `charge/fields.py:435`, `gui/workbench/history.py:182`, `:464` | A file that is not UTF-8 raises a raw `UnicodeDecodeError`. |
| `io/store.py:187-203` | Records are renamed into place without `fsync`, so a power cut could leave an empty one that every later run refuses. |
| `post/export.py:857-867` | Exporting again into the same folder may leave the earlier `fields_omega_w` files beside the new ones. |
| `sweep/plan.py:397` | The values `1` and `1.0` on one axis plan the same point twice (seen). |

## Considered and rejected

| Claim | Why it does not hold |
|---|---|
| A computed stage is logged as "from the store" | The stages read with `store.get` and write with `put`, and neither counts as a stage served from the store. |
| NaN reaches the checked definitions in `post` | `RunData._numbers` filters it out first. |
| A field data file that is missing gives an unclear error | It exits with 3 and names the path. |
| Two workbench requests can overwrite each other's staged file | Those writes run under `follow.lock` (`gui/workbench/app.py:430`). |
| Collecting a large sweep blocks the workbench | Measured at about 50 ms for 300 points. |
| Flooding the console exhausts memory | Memory stayed at 60 MB under endless printing. |
| A session's own stage is missing from the run's key | §5.3.3 lists only installed extensions there, so this is documented. |
| `rectification` in `post/qoi.py` accepts two unequal biases | Only tests call it that way. |
