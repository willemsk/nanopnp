---
type: Library Behaviour
title: 5. GUI and packaging
description: 'The GUI and packaging stack: the workbench over FastAPI with Mol* and KaTeX, and the self-test; the rebuilt front end''s kit as its trial measured it; what the removed NiceGUI shell, its webgui viewer, the Qt shell and its bundle measured.'
tags:
- software
- library-behaviour
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier1/gui/test_gui_selftest.py::test_rsk13_the_selftest_names_the_payloads_it_must_carry
  at: '2026-11-21T00:00:00Z'
- by: process:tests/gui/frame/test_gui_frame.py::test_ver102_f_a_rebound_chord_runs_after_a_reload_and_the_old_and_an_unbound_run_nothing
  at: '2026-12-16T00:00:00Z'
- by: process:arithmetic
  at: '2026-10-14T00:00:00Z'
sources:
- id: wp14-plan
  resource: records/plans/phase-1/wp14-gui-shell-packaging-probe.md
  title: WP14 GUI shell and packaging probe plan (PySide6 GL library and Playwright
    shim observations)
- id: wp15-plan
  resource: records/plans/phase-1/wp15-live-convergence-and-viewer.md
  title: WP15 GUI 3D view and packaging plan (`ngsolve_webgui_js` 0.2.39 and PyInstaller
    OCCT/OpenBLAS)
- id: wp24-plan
  resource: records/plans/phase-2/wp24-gui-geometry-pipeline.md
  title: WP24 GUI geometry pipeline plan, D16–D17 (geometry payload bundle and view-model
    costs)
- id: wp31-plan
  resource: git:0ff2d619:docs/plans/wp31-gui-charge-pipeline.md
  title: WP31 charge viewer plan, D8 (fixed colour range and viewer settings)
- id: wp501-plan
  resource: records/plans/phase-5/wp5.01-workbench-design-study.md
  title: WP5.01 workbench design study plan (offscreen Qt and headless Playwright
    render checks)
- id: wp522-round
  resource: records/design/reviews/2026-11-21-tree.md
  title: WP5.22 tree of results design round (Plotly and ECharts drawn on 2WCD's fields)
- id: wp801-report
  resource: records/design/trial/report.md
  title: WP8.01 the kit's trial report (the seventeen marks, the versions measured)
tested_with:
  nicegui: 3.18.0
  pyside6: 6.11.2
  pyinstaller: 6.22.3
  netgen-mesher: 6.2.2606
---

## 5. GUI and packaging

Versions are in `uv.lock`, and the role and licence of each dependency in `SPECIFICATION.md` §2.6
(CON-07, CON-09). Licences as the installed metadata gives them.

The workbench is the package with its `gui` extra, installed by `uv` with no bundle; `nanopnp gui
--selftest` checks an installation's compiled payloads and the built front end (ADR-004's packaging NOTE; RSK-13).
The PySide6 shell and its PyInstaller bundle were removed at WP5.27. The sections below on PySide6,
`QWebEngineView` and PyInstaller record what they measured, for an installer after 1.0 (§8.1). The NiceGUI shell,
its field viewer on NGSolve's `webgui` and its uPlot charts were removed at WP8.13 (RUL-P8.3-1); the sections on
NiceGUI, Quasar and `webgui` record what they measured, and the library facts in them still hold for those
versions.

| Tool | Licence | Note |
|---|---|---|
| **FastAPI** and **uvicorn** | MIT, BSD-3-Clause | The workbench's server (the `gui` extra) |
| **Mol*** | MIT | The molecule viewer, a standalone bundle loaded as separate files (`web/vendor/molstar/NOTICE.md`) |
| NiceGUI | MIT | The shell of Phases 5 to 7, removed at WP8.13; no longer a dependency |
| NGSolve's `webgui` renderer | LGPL-2.1-or-later | The removed shell's field viewer, loaded as a separate file; no longer shipped (WP8.13) |
| PySide6 | LGPL-3 OR GPL-2 OR GPL-3 | The removed Qt shell's toolkit (WP5.27); no longer a dependency |
| PyQt6 | **GPL-3 only** | Avoided (CON-09) |
| `PySide6.QtWebEngineWidgets.QWebEngineView` | — | Hosted NGSolve webgui in the removed shell **[verified][^wp14-plan]**, where the GL libraries are present (below) |
| PyInstaller | — | Built the removed bundle, one-dir (WP14 to WP5.27). `collect_all` over `ngsolve`, `netgen` and `ngsolve_openblas`, plus the `netgen-occt` libraries collected by hand (below); `upx=False`, which mangles Qt WebEngine's helper executable |
| Playwright | Apache-2.0 | The `dev` group: headless screens for the GUI tests |
| briefcase / conda-constructor | — | The other two candidates; not used |

### PySide6 imports are a system-library question, not a wheel question **[verified][^wp14-plan]** {#pyside6-imports-are-a-system-library-question-not-a-wheel-question}

Measured 20 September 2026, PySide6 6.11.2, in the Linux development container:

```
from PySide6 import QtWidgets            -> ImportError: libEGL.so.1: cannot open shared object file
from PySide6 import QtWebEngineWidgets   -> ImportError: libEGL.so.1: cannot open shared object file
```

`QtWidgets` itself, not only WebEngine. The wheel installs perfectly and `import PySide6` succeeds;
a GL-dependent payload then dlopens and fails. This is the same failure class the gmsh wheel has
(`OSError: libGLU.so.1`, handled by `import_gmsh` in `tests/conftest.py`), which is why the skip idiom
for either is `except (ImportError, OSError)` and never `pytest.importorskip`.

Consequence for testing a GUI: anything that must run on the push gate has to be Qt-free. Widget
construction belongs on the `windows-latest` and `macos-latest` matrix jobs, where Qt's platform
plugin works unaided and `QT_QPA_PLATFORM=offscreen` is all that is needed. Installing system
packages on a Linux gate job to work around this buys Linux coverage at the price of a portability
promise per runner image.

### Offscreen Qt runs with system libraries, and headless Playwright draws a host document **[verified][^wp501-plan]** {#offscreen-qt-runs-with-system-libraries-and-headless-playwright-draws-a-host-document}

Measured 24 October 2026 in the Linux development container. A symlinked Playwright `libEGL` and
`libGLESv2` shim worked until then and no longer links. Installing the system libraries makes the
Qt imports work without one:

```
apt-get install -y --no-install-recommends libegl1 libgl1 libxkbcommon0 libnss3 libxcomposite1 libxdamage1 libxrandr2 libxtst6 libxkbfile1 libasound2t64
```

With them, `from PySide6 import QtWidgets, QtWebEngineWidgets` imports, and the whole `MainWindow`
constructs and runs under `QT_QPA_PLATFORM=offscreen` with `QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu --no-sandbox"`.
A capture script, removed with the shell, drove it through example 07 (a charge build and a charged solve) to
22 window grabs in about eight minutes.

Offscreen, a `QWebEngineView` loads the host document but gets no WebGL context. The scene's
initialisation throws `TypeError: Cannot read properties of null (reading 'getExtension')`, and the shell
shows its own "did not draw" diagnostic in place of the view. A picture of a web view therefore comes
from the HTML document the render child wrote, not from the grab.

Node Playwright 1.63.0 is installed globally for Node 22, at `/opt/node22/lib/node_modules/playwright`,
and is found through `NODE_PATH=/usr/local/lib/node_modules_global`. `NODE_PATH` serves `require` only,
not `import`, so a script that uses it is CommonJS (`.cjs`). It is not in the `uv` environment. Launched
with `--enable-unsafe-swiftshader`, its Chromium renders a `host_document` page (WebGL2: colour bar, mesh)
headless with no GPU. `node .claude/scripts/gui/shoot.cjs --self-check <dir>` checks it.

This was for local design work on the Qt shell, never for the push gate (CON-07); the workbench's screens are drawn by `/np-gui render shell`.

### `QWebEngineView` loads a webgui document with no GPU at all **[verified][^wp14-plan]** {#qwebengineview-loads-a-webgui-document-with-no-gpu-at-all}

Measured 20 September 2026, PySide6 6.11.2, Linux, no display and no GPU, with
`QT_QPA_PLATFORM=offscreen` and `QTWEBENGINE_CHROMIUM_FLAGS=--disable-gpu --no-sandbox`. Qt logs

```
QRhiGles2: Failed to create temporary context
Failed to create RHI for backend: OpenGL
```

and then reaches `loadFinished(True)` anyway. So a headless packaging check *can* wait for the
document load rather than merely constructing the view.

What it does not establish is that the scene **rendered**. `WebGLScene.GenerateHTML()` emits a
document that fetches its renderer from `https://cdn.jsdelivr.net/npm/webgui@<version>/dist/webgui.js`,
so on a machine with no network the page loads and the console says `webgui is not defined`.
`loadFinished` is a statement about the document, not about the picture.

### `netgen.webgui.GenerateHTML` ignores its `template` argument **[verified][^wp15-plan]** {#netgenwebguigeneratehtml-ignores-its-template-argument}

Read from the installed source, 21 September 2026:

```text
def GenerateHTML(data, filename=None, template=None):
    if template is None:
        template = _html_template
    ...
    html = _html_template.replace('{render}', jscode)
```

`template` is assigned and never read; the substitution is always into the module global. So a
caller cannot redirect the renderer `<script src=…>` by passing a template, and anything that
needs a different renderer source has to build the host document itself. The document is four lines
plus the render data, so that is cheap — but it is not optional.

The renderer itself is npm `webgui`, `"license": "LGPL-2.1-or-later"` (npm registry metadata,
**[verified][^wp15-plan]**). Its tarball for 0.2.39 is 503,052 B, and its published `dist.integrity` is
`sha512-yDd6YR7E…Zubqw==`. The 1,206,946 B figure npm reports is the *unpacked* tarball. The file a
page loads, `package/dist/webgui.js`, is **779,484 B**: a minified IIFE that defines the global
`webgui`.

That build **bundles two further works**: three.js r152 (MIT, which keeps its `@license` banner)
and dat.gui 0.7 (Apache-2.0, which keeps no banner). The tarball also carries `src/*.ts`, the
shaders and the vite configuration, so it is the corresponding source of the LGPL part as it
stands. **[verified][^wp15-plan]**, 22 September 2026.

`cdn.jsdelivr.net` answers this development container's proxy with 403, but
**`registry.npmjs.org` does not**. The tarball downloads here, and its SHA-512 matches the
published integrity exactly. That is how it was vendored until WP8.13: `third_party/webgui-0.2.39.tgz`, with
`webgui.js` shipped from it under `nanopnp/gui/assets/webgui/`.

Loaded from there as a `file:` URL by a host document that is itself a `file:` URL in another
directory, it reaches the page in Qt WebEngine 6.11.2. `renderer_loaded` is true offline, both in
the frozen probe bundle and in a plain `QWebEngineView`. With no GPU, `new webgui.Scene()` then
throws `TypeError: Cannot read properties of null (reading 'getExtension')`: WebGL has no
context, which is a property of the machine and not of the renderer.

### A webgui scene draws on a material *region*, not only on a whole mesh **[verified][^wp15-plan]** {#a-webgui-scene-draws-on-a-material-region-not-only-on-a-whole-mesh}

Measured 21 September 2026 on a restored four-material ePNP-NS solution, 124 triangles.
`Draw(cf, mesh.Materials("electrolyte|cis|trans"), show=False, order=2).GetData()` succeeds and
returns a smaller scene than the whole-mesh draw of the same field (30.5 kB against 43.1 kB here),
because it carries only the retained elements.

That matters for honesty rather than for size. A field declared on the fluid alone evaluates to
zero inside the membrane, and a whole-mesh draw of a concentration therefore paints a zero *inside
a wall* that a reader cannot distinguish from a converged depletion — which is the same trap
`post/export.py` documents for the IF-07 export, and it is avoided the same way.

The same call draws a **two-component vector** field without special handling: all five fields of
the `epnp-ns` family (the potential, two concentrations, the velocity and the pressure) produce a
scene from one code path, the vector one costing about 1.5x the scalars.

### A fixed colour range needs the scene's keys and the viewer's own settings **[verified][^wp31-plan]** {#a-fixed-colour-range-needs-the-scenes-keys-and-the-viewers-own-settings}

webgui 0.2.39 has one colour map per scene, and by default it autoscales to the sampled
`funcmin`/`funcmax`, which `Draw(...).GetData()` returns. A diverging map centred on zero, or χ on
[0, 1], needs that range fixed, and the scene keys alone do not fix it. `funcmin`, `funcmax` and
`autoscale: false` in the scene set the defaults. The viewer then reads `gui_settings`, maps its
`autoscale`, `colormap_min` and `colormap_max` onto its `Colormap` settings, and autoscales again
unless `gui_settings.autoscale` is false too. So `gui/render.py` writes all five. Read from the
shipped `webgui.js` and from the scenes the render child writes, 2 October 2026 (WP31 D8). The
fixed range has not been watched drawing in a browser here, because this container has no GPU for
WebGL.

### SIGTERM stops a child busy inside netgen in milliseconds **[verified][^cr002]** {#sigterm-stops-a-child-busy-inside-netgen-in-milliseconds}

Neither netgen nor NGSolve installs a SIGTERM handler, so the signal's default action ends a
`spawn` child at once even while it is inside compiled meshing code; only a Python-level handler
would defer it until the interpreter is re-entered. Measured: a child in `GenerateMesh(maxh=0.002)`
joined **14 ms** after `terminate()`, exit code −15. `RenderProcess.terminate`'s synchronous join
therefore does not stall the Qt thread, and it is what keeps two render children of one run from
sweeping each other's files. (Codebase review of 2026-09-28.)

### A PyInstaller bundle carries neither OCCT nor OpenBLAS unless told to **[verified][^wp15-plan]** {#a-pyinstaller-bundle-carries-neither-occt-nor-openblas-unless-told-to}

Measured 22 September 2026: PyInstaller 6.22.3, contrib hooks 2026.7, NGSolve and Netgen
6.2.2606, `netgen-occt` 7.8.1, `ngsolve-openblas` 0.3.33. The Windows build log and a Linux
rebuild of the same recipe in this container agree.

**OCCT.** `import netgen` runs `netgen.load_occ_libs()`, which does three things in order:

1. calls `importlib.metadata.metadata("netgen-occt")`;
2. builds a stem-to-path map from `metadata.files("netgen-occt")`;
3. `ctypes.CDLL`s 28 `TK*` libraries in dependency order, starting with `lib_paths["tkernel"]`.

The `netgen-occt` wheel installs those libraries **outside site-packages**, through its `.data/data`
scheme: `bin/TK*.dll` at the environment root on Windows, and `lib/libTK*.so.7.8.1` on Linux. So
its RECORD names them `../../bin/TKernel.dll`, relative to the dist-info's parent. A one-dir
bundle then fails twice, independently:

- **PyInstaller does not find the libraries.** The build log carries `Library not found: could not
  resolve 'TKernel.dll', dependency of ...\netgen\nglib.dll` for every one of them. `collect_all`
  cannot help, because they belong to no importable package.
- **PyInstaller does collect the dist-info.** So `metadata()` succeeds, and the
  `PackageNotFoundError` no-op branch is not taken. But since Python 3.12, `Distribution.files`
  filters its result through `skip_missing_files`, and from `_internal/` every `../../` entry
  points outside the bundle. The map comes back **empty**, and the first lookup raises
  `KeyError: 'tkernel'`. That is the exact failure of the gated `bundle` job, before any Qt is
  touched.

**The fix makes netgen's own loader work unchanged** (`packaging/nanopnp-probe.spec`, removed with
the bundle at WP5.27 and kept in git history):

- collect the existing `netgen-occt` files that match its filter (`*libTK*` or `*.dll`) into the
  bundle root;
- replace the collected dist-info with one whose RECORD names them by bare file name.

**OpenBLAS.** `ngsolve/__init__.py` imports `ngsolve_openblas` and preloads the libraries it
ships as package data. Static analysis collects the module but not the libraries, so the frozen
`import ngsolve` fails with `libopenblas.so.0: cannot open shared object file`.
`collect_all("ngsolve_openblas")` carries them. There is no macOS wheel, and `ngsolve` does not
import it there.

With both fixes, the probe bundle built here runs `--selftest` to completion on Linux (21 September 2026). The unresolved-library warnings that remain in the build log are `libopenblas.so.0` and
the optional CUDA libraries of `_ngscuda.so`. The first is satisfied at run time by the preload;
the second is never loaded unless a CUDA solver is asked for.

### The geometry payloads bundle through `collect_all`; Gmsh's library does not **[verified][^wp24-plan]** {#the-geometry-payloads-bundle-through-collect_all-gmshs-library-does-not}

Measured 29 September 2026 on a Linux rebuild of the probe recipe in this container (WP24 D16, D17):
PyInstaller 6.22.3, MDAnalysis 2.10.0, gemmi 0.7.5, scikit-image 0.26.0, Shapely 2.1.2 with GEOS
3.13.1, and Gmsh 4.15.2. The Windows bundle is the gated `bundle` job's to confirm; nothing here
was measured on Windows.

**MDAnalysis, gemmi, scikit-image and Shapely need nothing but `collect_all`.** It carries
Shapely's GEOS pair from `shapely.libs/`, and the frozen `--selftest` exercises all four. Their
footprint in `_internal/` is:

| Payload | Size |
|---|---|
| MDAnalysis | 45 MB |
| scikit-image | 30 MB |
| gemmi | 6.8 MB |
| Shapely | 5.0 MB, plus 5.6 MB of GEOS |

**Gmsh repeats the OCCT problem, differently.** The wheel installs `gmsh.py` in site-packages and
`libgmsh.so.4.15` in `lib/` at the environment root; on Windows it is `Lib/gmsh-4.15.dll`.
`gmsh.py` does not use metadata to find it. Instead it tries a fixed list of paths relative to its
own `__file__`, and then `ctypes.util.find_library`. The first path is the module's own directory,
which for a PYZ module in a one-dir bundle is `_internal/`. So the library goes to the bundle root,
and Gmsh then loads unchanged. The library is 89 MB.

**`import gmsh` succeeds without its library.** With `libgmsh.so.4.15` removed from the built
bundle, the import prints a warning listing the paths it searched and returns. The first call then
raises `AttributeError: ...: undefined symbol: gmshInitialize`. A probe that only imported Gmsh
would pass on a bundle that cannot mesh. This is why the probe exercises each payload once
and the self-test that replaced it does the same
**[tested: tests/tier1/gui/test_gui_selftest.py::test_rsk13_the_selftest_names_the_payloads_it_must_carry]**; it
is RSK-13's failure in its plainest form.

The whole bundle is 1.3 GB, 501 MB of it PySide6, and builds in 74 s. The five exercises take
0.46 s together, unfrozen. One detail of the exercise: `skimage.measure.find_contours` needs an
ndarray and raises `AttributeError: 'list' object has no attribute 'shape'` on a nested list. The
probe therefore builds its 3 × 3 input with `skimage.morphology.disk(1)`, so that it imports no
undeclared NumPy.

### PDB2PQR and PROPKA bundle through `collect_all`, and fail inside PDB2PQR's run **[verified][^wp31-probe]** {#pdb2pqr-and-propka-bundle-through-collect_all-and-fail-inside-pdb2pqrs-run}

Measured 2 October 2026 on a Linux rebuild of the probe recipe in this container (WP31 D14, D15),
with PyInstaller 6.22.3, PDB2PQR 3.7.1 and PROPKA 3.5.1. As with the geometry payloads, Windows
is the `bundle` job's to confirm.

**Both are pure Python, and both find their data through `Path(__file__).parent`.** For PDB2PQR
that is `pdb2pqr/dat/`, the force-field and naming files. For PROPKA it is `propka.cfg` and
`protein_bonds.json`. `collect_all` puts both trees beside the modules in `_internal/`. The frozen
`--selftest` then protonates `GLU 18`–`LEU 26` of 2WCD chain A to +0 e at pH 2 and −3 e at pH 8,
the unfrozen values. The cost to the bundle is small:

| Payload | Size in `_internal/` |
|---|---|
| PDB2PQR | 1.1 MB, of which `dat/` is 0.50 MB |
| PROPKA | 0.34 MB, as 26 source files and its two data files |
| GridDataFormats | 0.12 MB, as source files |

The whole bundle is 1.23 GB and builds in 2 min 25 s from clean. The exercise takes 0.82 s unfrozen
in a fresh process, and 0.23 s once warm.

**A missing data file surfaces out of PDB2PQR's run.** With `propka.cfg` removed from the built
bundle, the run raises `FileNotFoundError` naming the file. With `pdb2pqr/dat/` removed, it raises
a bare `AssertionError` from `pdb2pqr.io.test_for_file` (`assert dirpath_dat.is_dir()`). Both come
out of `pdb2pqr.main.run_pdb2pqr`, so a probe that named the failing call would name PDB2PQR for
PROPKA's missing file. The probe names the library whose code is in the traceback instead. PDB2PQR
calls PROPKA and PROPKA never calls back, so a traceback that enters PROPKA's directory is PROPKA's
failure. Rebuilt and rerun, the bundle without `propka.cfg` fails naming `propka`.

**`module_collection_mode="py"` puts the modules on disk.** With it set for `propka`, `MDAnalysis`
and `gridData`, each package's modules are in `_internal/` as `.py` files. MDAnalysis keeps its
compiled extensions beside them, at the same 45.7 MB. A traceback through them then carries real
file paths, which is what lets the probe tell PROPKA's failure from PDB2PQR's.

**Without a titration method, the pH reaches nothing.** With `--with-ph` and
`--titration-state-method` removed, PDB2PQR runs cleanly and gives equal charges at pH 2 and pH 8
(section 3). So the probe compares the two charges, and fails naming PROPKA when they are equal.

The figures above come from a local build whose selftest left Gmsh out, because `libGLU.so.1` was
not installed in the container.

### The geometry tab's view-models stay under the schema's cost **[verified][^wp24-plan]** {#the-geometry-tabs-view-models-stay-under-the-schemas-cost}

Measured 29 September 2026, best of three fresh processes, warm cache:

| Module | Cost |
|---|---|
| `nanopnp.gui.geometry` | 157 ms |
| `nanopnp.gui.assess` | 52 ms |
| `nanopnp.gui.run_model` | 200 ms, the comparison |

Neither of the two new modules brings in NGSolve, Netgen, NumPy, MDAnalysis, scikit-image,
Shapely or Gmsh. `nanopnp.gui.assess` imports `geometry.contour`, and with it scikit-image, only
inside the spawned child.

The import costs of the case schema and the view-models are in `09-the-clis-import-budget-measured.md`.

### A NiceGUI screen is ready when Mol* has built and drawn once, and a click before then is lost **[verified][^wp502-report]** {#a-nicegui-screen-is-ready-when-mol-has-built-and-drawn-once-and-a-click-before-then-is-lost}

The first shell's pages were NiceGUI over the server's FastAPI app until WP8.13. The spike behind
that choice (`records/design/spike/report.md`, measured on 4 cores with software WebGL) taught four things
that its screens kept:

- `ui.run_javascript` waits one second by default. A call that starts Mol* passes `timeout=60`, or the
  page's deep-link state is never applied.
- `data-screen-ready` is set after Mol* is idle and has drawn once. A click that arrives earlier is dropped.
- A selection moves no camera. Software GL repaints a zoomed cartoon at about 2 frames a second.
- Mol* alone repaints a selection in about 800 ms there, so a link's drawn time is bounded by the
  renderer, and the front end's own share is 14 to 26 ms. The 200 ms line (WB-23) is measured on a machine
  with a GPU.

Mol* is served as its unmodified standalone bundle, `molstar.js` and `molstar.css`, from separate files
(`web/vendor/molstar/NOTICE.md`, copied into the built front end); the server's contract is ADR-004's NOTE (the desktop wrapper), kept by
`tests/tier1/gui/test_gui_server.py::test_ver78_the_server_keeps_its_contract`.

### A shortcut is matched in the page, because only the page can stop the browser's own **[tested: tests/gui/frame/test_gui_frame.py::test_ver102_f_a_rebound_chord_runs_after_a_reload_and_the_old_and_an_unbound_run_nothing]** {#a-shortcut-is-matched-in-the-page-because-only-the-page-can-stop-the-browsers-own}

A server that hears a key press has heard it after the browser acted on it. The workbench's
`web/src/platform/commands.ts:listen` therefore takes `keydown` in the capture phase, where Lumino's tab bar
cannot stop it first, and hands it to Lumino's command registry, which matches the chord and stops the
browser's own action. A chord rebound in Settings runs its command after a reload, and the old chord and an
unbound command's run nothing. A Ctrl+Alt chord typed in a text field is left to the field, being AltGr on many
European keyboards (WB-70).

### Quasar paints its tab panels, cards and menus white whatever the theme **[verified][^wp508-plan]** {#quasar-paints-its-tab-panels-cards-and-menus-white-whatever-the-theme}

NiceGUI's Quasar components set their own background and text colour, so a dark workbench rendered with the
design's tokens still showed white panels, cards and menus at WP5.08. Since WP5.15 the frame hands the tokens to
Quasar's own colour variables (`ui.colors(primary="var(--accent)", dark="var(--panel)", …)`) and sets
`ui.dark_mode` from the theme's base, so Quasar's components take the theme without a rule of the frame's
[^wp515-plan]. `/np-gui render shell` finds a miss as a text-contrast failure in the dark theme, not before. The 3D
view's background is the same kind of token (`--canvas-3d`): `bridge.js:nano.background` reads it and hands it to
Mol* as `renderer.backgroundColor`, when the viewer is built and again after each change to the settings, since the
frame builds one viewer per window and never rebuilds it.

### Quasar's `!important` colours yield only to a rule in an earlier cascade layer **[verified][^wp515-plan]** {#quasars-important-colours-yield-only-to-a-rule-in-an-earlier-cascade-layer}

NiceGUI 3 loads Quasar's style sheets into cascade layers, declared in its page template as `theme, base, quasar,
nicegui, components, utilities, overrides, quasar_importants`, and Quasar's `!important` rules, `.text-white`
among them, go into `quasar_importants`. An `!important` declaration in a layer beats every unlayered one, and the
earliest layer wins among layered ones, so the frame's unlayered `.bg-primary.text-white { color: … !important }`
lost: a chosen toggle, a filled button and a badge kept white text on the dark theme's light accent, at 2.2:1. The
rule that holds is `@layer theme { .bg-primary { color: var(--accent-ink) !important; } }`. A normal declaration
behaves the other way: an unlayered rule beats every layered one, so the frame's other rules need no layer.

---

### webgui 0.2.39 opens its camera and draws its background from what its page gives it **[verified][^wp521-plan]** {#webgui-0239-opens-its-camera-and-draws-its-background-from-what-its-page-gives-it}

Read in the shipped `webgui.js` 0.2.39 and seen in WP5.21's render. A scene's `gui_settings` is applied when the scene
initialises, and its `camera` entry goes to the orbit controls' `loadSettings`: `mat` (a matrix's 16 `elements`,
column-major, as three.js stores it) and `center` (`x`, `y`, `z`) replace the opening view, which is otherwise
`scale(1/mesh_radius) · translate(−mesh_center)`. Mesh coordinates are the mesh's own, nm for the pipeline's
meshes, so a host page that writes `mat` as `scale(k) · translate(−c)`, with `c` a region's centre and `k` twice the
inverse of its diagonal, opens on that region without modifying the renderer. The clear colour follows the CSS
`color` of the scene's container: where the text colour's red channel is over half, the renderer draws on a grey of
0.1 in linear light (about `#595959` on screen) and sets its parent's background to match, else on white; the
colour bar's labels are text nodes that inherit the same colour. A page on a dark theme therefore sets a light
`color` on its body before the scene initialises.

### NiceGUI 3.18 ships Plotly and ECharts, and only Plotly draws every layer of an (r, z) field **[verified][^wp522-round]** {#nicegui-318-ships-plotly-and-echarts-and-only-plotly-draws-every-layer-of-an-r-z-field}

NiceGUI 3.18.0 bundles plotly.js 3.1.1 (MIT) in `nicegui/elements/plotly/dist/index.js`, 4,581,324 B, and ECharts
6.1.0 (Apache-2.0) in `nicegui/elements/echart/dist/`, loading ECharts GL 2.1.0 (MIT, its `package-lock.json`) when
an option names a 3D series or `enable_3d` is set; neither adds a dependency to the `gui` extra. Drawn on 2WCD's
solved fields for WP5.22's round:

- Plotly draws a heatmap with labelled contour lines (`contours.coloring: "lines"`), equal aspect by
  `yaxis.scaleanchor`, arrows as line segments ending in `marker.symbol: "arrow"` with `angleref: "previous"`, and a
  3D `surface` coloured by a second array (`surfacecolor`): a field turned about the axis is two cut faces whose
  solid cells are null coordinates. It has no square-root axis, no quiver or streamline type, and no 2D map on
  triangles. A contour trace interpolates over null cells, so its lines cross a solid unless a mask is drawn over
  them.
- ECharts has no contour series and no arrow series; its heatmap's cartesian axes are categories with no aspect
  lock, and a log axis spans whole decades unless `min` and `max` are set. It draws on a canvas, so the render
  check measures none of its text.
- Plotly's own mode bar measures 24 × 22 px a button, and its focus ring 1.29:1 on the workbench's dark theme,
  under WCAG 2.2's 24 px and 3:1; `config.displayModeBar: false` hides it.

### On Windows the reloading server's supervisor must keep its input to itself, and end its worker **[verified][^wp601-runs]** {#on-windows-the-reloading-servers-supervisor-must-keep-its-input-to-itself-and-end-its-worker}

`nanopnp gui --dev` runs uvicorn 0.54's reloading supervisor, which spawns its worker through `multiprocessing`.
Two Windows behaviours held the screens test's server for three weeks:

- uvicorn hands its worker the supervisor's standard input descriptor, which the worker reopens at its start
  (`os.fdopen(stdin_fileno)` in `uvicorn._subprocess`). On Windows, with the supervisor's thread reading that pipe,
  the worker blocked there: it never served, and no ready line came. The supervisor reads a private duplicate of its
  input (`os.dup`, not inherited) and gives fd 0 the null device before uvicorn spawns the worker. The non-reloading
  server does the same from 22 December 2026, for every child it starts (*A served workbench's children*, below).
- On Windows uvicorn's supervisor shuts down by waiting for its worker, which a console's Ctrl+C ends alongside it;
  a supervisor stopped any other way waits for ever. `os.kill(pid, SIGINT)` there is `TerminateProcess` with exit
  code 2, which leaves the worker running, and a SIGINT during a reload is taken for the reload's own. On closed
  input the supervisor writes a stop file in the folder it shares with its workers, repeats
  `_thread.interrupt_main(SIGINT)`, which runs uvicorn's handler in the main thread on every platform, until it
  exits, and terminates a worker that outlives 5 s.
- `TerminateProcess` skips the worker's own shutdown, which cancels its solves and builds, so a worker stops itself:
  a thread calls `_thread.interrupt_main(SIGTERM)` when the stop file appears or `multiprocessing.parent_process()`
  is no longer alive, and uvicorn's handler runs the shutdown. On Linux a worker outlived its killed supervisor by
  more than 5 s before, and 0.3 s after.

### A served workbench's children must not hold its input **[inferred][^windows-stall]** {#a-served-workbenchs-children-must-not-hold-its-input}

A server that stops when its input closes keeps a read of that input pending. A child that `multiprocessing` or
`subprocess` starts takes the same input by default:

- On Linux the console's process held the server's pipe as its descriptor 0, measured by `os.fstat(0)`: a source that
  read its input could have taken the end that stops the server.
- On Windows Python opens descriptor 0 at its start, and its buffered reader asks for the position (`_lseeki64`),
  which waits for the read pending on the pipe ([CPython issue 78961](https://github.com/python/cpython/issues/78961),
  open; `Modules/_io/fileio.c` of 3.14.0 still makes the call). So the child would never run.
- Seven Windows jobs of 20 to 22 December 2026 lost a worker and hung. One of them names its test: cancelled at its
  limit, the Python 3.12 job of 20 December printed its summary, `worker 'gw0' crashed while running` VER-115 (j)'s
  test in `test_gui_console.py`, the first to start a child from a served workbench on Windows. In each of the five
  jobs read by their progress lines the worker died 600 s after the run was about there. That the child blocked on the
  server's pipe is inferred. With the pipe kept from the child, the same test's console started and ran its source on
  Windows (run 51079563375, 22 December 2026, Python 3.14), and the run lost no worker.

An earlier version of this note said that the non-reloading server starts its builds without blocking. No test that
runs on Windows today shows it: the tests that build in a served workbench drive a browser, which the Windows legs do
not install.

### uvicorn's reload on Windows sends Ctrl+C to the whole console **[inferred][^windows-stall]** {#uvicorns-reload-on-windows-sends-ctrlc-to-the-whole-console}

uvicorn restarts a reloading worker on Windows with `os.kill(pid, signal.CTRL_C_EVENT)` (`BaseReload.restart`), and
Windows cannot limit that event to one process group: the other processes of the console hear it. On 22 December 2026
the Tier 1 jobs on Python 3.12 and 3.13 ended with `KeyboardInterrupt` in pytest's own process about when they reached
the tests that reload a `--dev` server, with 343 and 319 of 2,818 tests not run. By the order of its files the Python
3.14 job of that night had run the same tests before it hung, and it shows no interrupt: why is not known, so the
reload is the likely cause and not a proven one.

With each test's server in a console of its own (`CREATE_NO_WINDOW`), a reload named no new boot within 30 s (run
51079563375). uvicorn then waits without limit for a worker that does not end. Why the worker did not end is not known:
a process can inherit a setting that ignores Ctrl+C, and `GenerateConsoleCtrlEvent` documents no delivery of Ctrl+C to
a named process group. So nanopnp's supervisor (`_Reloader` in `gui/workbench/server.py`) sends no such event: on every
platform it asks its worker to stop through a file, as its own stop does, kills it after 60 s, and starts the next. The
time is longer than a worker's own stop, which ends its notebook servers last: one killed before that leaves them
running, as they watch no parent. It is also longer than the 30 s the Tier 1 test waits for the new boot, so a worker
that does not answer fails that test. The test passed on Windows in run 51098380965 (22 December 2026, Python 3.14),
and no Ctrl+C reached pytest there, with the test servers in pytest's own console.

### A console that only exits leaves running what its source started **[tested: tests/tier1/gui/test_gui_console.py::test_ver115_j_a_console_whose_workbench_dies_ends_with_what_its_source_started]** {#a-console-that-only-exits-leaves-running-what-its-source-started}

A console's process exited by itself once its connection closed. Two races followed:

- On Windows, `taskkill /T` finds a process's children through that process, so it must run while the process does. The
  workbench closed the connection first, and in run 51079563375 VER-115 (j) found a process alive 5 s after the server
  had stopped. The workbench now ends the tree, then closes the connection. The test passed
  there in run 51098380965. That the order was the cause is inferred.
- With the workbench killed outright, the console could exit before its own watch of the workbench ended its group. On
  Linux what the source started was then left running in one run of three. The console now ends its whole tree itself
  (`end_own_tree`) wherever it exited.

### Three facts of Windows a test must allow for **[inferred][^windows-stall]** {#three-facts-of-windows-a-test-must-allow-for}

- `import marimo` sets `WindowsSelectorEventLoopPolicy`, whose event loop starts no process. A test module that imported
  it at its collection made Playwright raise `NotImplementedError` in all 349 browser tests of run 51079563375. Ask
  `importlib.util.find_spec` whether it is installed.
- A virtual environment's `python.exe` starts the Python it stands for as a child with the same arguments, so one server
  shows as two processes.
- From Python 3.12, `shutil.copy2` copies through the system's `CopyFile2` there and not through `shutil.copyfile`, so a
  test that replaces `copyfile` does not reach the files that `shutil.copytree` copies.

### A page reloaded onto a rebuilt plugin needs the plugin's file served to be asked for again **[tested: tests/gui/frame/test_gui_frame_robust.py::test_ver78_k_a_page_reloads_onto_its_front_end_built_again]** {#a-page-reloaded-onto-a-rebuilt-plugin-needs-the-plugins-file-served-to-be-asked-for-again}

Chromium's `location.reload()` asks again for the page itself but takes its other files from the cache while they
are fresh by the cache's own guess (RFC 9111 §4.2.2), which a file served with `Last-Modified` and no
`Cache-Control` is. A plugin's module keeps one address, `plugins/<name>/index.js`, across a rebuild, so a page
reloaded after `nanopnp gui --dev` rebuilt the plugin ran the old module; the host's script, whose name carries a
hash of its content, did not. Served with `Cache-Control: no-cache`, each file is asked for again at each load and
answered 304 where unchanged. Measured 21 December 2026 in the Linux development container, Playwright's Chromium,
at the chore that added `--dev`'s front-end watch. In the same container Node.js 22's recursive `fs.watch` saw a
change made as soon as the watch had started, in five runs of five, so `--dev` prints its ready line once the watch
says that it watches.

### From NiceGUI 4.0 a pool call raises `CancelledError` at shutdown, and never returns `None` **[verified][^wp701-nicegui]** {#from-nicegui-40-a-pool-call-raises-cancellederror-at-shutdown-and-never-returns-none}

NiceGUI 3.18's `run.io_bound` and `run.cpu_bound` returned `None` when the call was cancelled or the app was
shutting down, so a handler tested the result for `None` before it used it. From 4.0 each is typed `-> R` and raises
`asyncio.CancelledError` in those cases instead, a `BaseException` that no `except Exception` takes. Under mypy's
`warn_unreachable` a `None` test of the result fails as unreachable code, which is how the move to 4.1.0 showed it
(WP7.01): such a test is deleted, not kept as a guard.

### The rebuilt front end's kit, as its trial measured it **[verified][^wp801-report][^wp802-report]** {#the-rebuilt-front-ends-kit-as-its-trial-measured-it}

WP8.01 built the hardest view once on the thin platform of RUL-P8.2-10 and measured it on 5 December 2026, in
Chromium 158 by Playwright 1.63.0, in software in the sessions' container and on a Colab T4. Each package came from
its npm release, each tree passing `npm audit signatures`; the licences are each lock's metadata:

| Package | Version | Licence | In the trial |
|---|---|---|---|
| React and React DOM | 19.3.1 | MIT | The shell; the `fields` plugin bundles its own |
| React Aria Components | 1.23.0 | Apache-2.0 | The shell's controls |
| `@lumino/widgets`, `@lumino/commands` | 2.11.0, 2.3.4 | BSD-3-Clause | The dock and the command registry |
| `plotly.js-dist-min` | 4.3.1 | MIT | The map, the cut and the outline editor |
| Mol* | 5.13.1 | MIT | The molecule, the files today's workbench ships |
| `@kitware/vtk.js` | 38.2.2 | BSD-3-Clause | A 3D volume, kept through a move, a hide and a show |
| Vite, TypeScript | 8.4.1, 7.0.2 | MIT, Apache-2.0 | The build alone |
| axe-core | 4.14.1 | MPL-2.0 | The measures' audit, never shipped (RUL-P8.1-6) |

What each library does that no option of its own changes:

- **plotly.js 4.3.1** redraws a trace 50 ms after a wheel step (`REDRAWDELAY`), so a zoom step that comes later carries
  the redraw: on 109,694 triangles the raster's zoom missed 100 ms at the 95th percentile in software and 33 ms on the
  T4, while its pan held 30 ms on both. It takes a move under 8 px for a click (`MINDRAG`). It gives a plot its own
  emitter, so `plotly_relayout` reaches a handler registered by `gd.on` and never one added by `addEventListener`.
  On `mesh3d` its gl3d scene draws the tick numbers into the canvas, which fails WCAG 1.4.5.
- **vtk.js 38.2.2** (`@kitware/vtk.js`, BSD-3-Clause) draws the trial's field map through WebGL and adds 0.87 MB to the
  `fields` plugin (4.88 to 5.75 MB). WP8.02 measured it beside a 2D canvas of the project's own and Plotly's
  `heatmap`, `contour` and `mesh3d` routes on one tree (`c3103a8`). In the container, with no card, an unchanged zoom
  step took 30.3 ms on `canvas`, 63.9 ms on `vtk`, 29.7 ms on `heatmap` and 30.7 ms on `contour` (C2's line is 33 ms,
  so `heatmap` and `contour` missed on a step that changed nothing), and 266.5 ms on `mesh3d`. On a Colab T4 the drag
  took 29.6 ms on `canvas` and `vtk` and the zoom 47 ms on both, against 172 to 447 ms for Plotly's and 140 ms for
  `mesh3d`; no route met C2's zoom line there, and 47 ms may be a wheel step's floor. The walk of the criteria
  passes 29 and finds 1 not applicable on each new route, WCAG 1.4.5 among them, because the trial's furniture is HTML text
  and vtk.js, used with no axes or scalar-bar actor, draws no word into its canvas. The author ruled vtk.js for every (r, z) view and the 3D views, Plotly for every plot
  of y against x (RUL-8.02-3).
- **Lumino 2.11.0** makes a tab current on `pointerdown`, and its document order puts a later group's panel before its
  tab bar. Both were repaired through its own renderers and layout, with no file changed.
- **Mol* 5.13.1**'s viewport buttons show no focus indicator, and `Viewer.create` has no option to drop the empty
  viewport's unnamed link to molstar.org; the trial's own sheet closed both.

[^wp701-nicegui]: NiceGUI 4.1.0's `nicegui/run.py`, the docstrings of `io_bound` and `cpu_bound` ("*updated in version 4.0.0*"), read 1 December 2026; `src/nanopnp/gui/web/tools.py` (WP7.01 item 3).
[^windows-stall]: `ci.yml`'s runs 50602469744, 50769251925 and 51020909043 (20 to 22 December 2026), their Windows jobs' progress lines set against the order in which xdist hands out the files; run 51079563375 (22 December 2026, `windows-latest`, Python 3.14.11), its Windows job's failures; CPython's `shutil.py` of 3.14; Marimo as locked; `tests/tier1/gui/test_gui_console.py`; uvicorn's `supervisors/basereload.py` as locked; Microsoft's [GenerateConsoleCtrlEvent](https://learn.microsoft.com/en-us/windows/console/generateconsolectrlevent), read 22 December 2026.
[^wp601-runs]: `records/plans/phase-6/wp6.01-the-windows-leg.md`, items 1 and 2's Outcomes (runs 851, 852 and 854 on `windows-latest`, Python 3.14.10), and item 5's, the ship's review (the worker's stop, measured on Linux).
[^wp521-plan]: `records/plans/phase-5/wp5.21-the-analysis-suite.md` (`webgui.js` 0.2.39's `setGuiSettings`, `loadSettings` and `getBackgroundColor`; `gui/render.py`'s host page).
[^wp14-plan]: `records/plans/phase-1/wp14-gui-shell-packaging-probe.md` (PySide6 GL system-library requirement and Playwright Chromium GL shim).
[^wp15-plan]: `records/plans/phase-1/wp15-live-convergence-and-viewer.md` (`ngsolve_webgui_js` 0.2.39 npm metadata, `src/scene.ts`, and PyInstaller OCCT/OpenBLAS bundling).
[^cr002]: `records/code_reviews/CODE_REVIEW_002.md` (28 September 2026), F-1's refutation: SIGTERM timed on a child busy in `GenerateMesh`.
[^wp31-probe]: `records/plans/phase-3/wp31-gui-charge-pipeline.md`, D14 and D15 (the probe's PDB2PQR and PROPKA payloads, built 2 October 2026).
[^wp24-plan]: `records/plans/phase-2/wp24-gui-geometry-pipeline.md`, D16–D17 (the probe recipe's geometry payloads and the geometry tab view-model import timings).
[^wp31-plan]: `git show 0ff2d619:docs/plans/wp31-gui-charge-pipeline.md`, D8 (scene colour limits and `gui_settings.autoscale`).
[^wp501-plan]: `records/plans/phase-5/wp5.01-workbench-design-study.md`, Grounding D1 and D4 and item 1's Outcome (offscreen Qt and headless Playwright render checks).
[^wp502-report]: `records/design/spike/report.md` (the framework spike's six measures and what the build taught, WP5.02 items 1 to 5).
[^wp508-plan]: `records/plans/phase-5/wp5.08-the-frame-and-the-project-folder.md`, items 8 to 10 (the frame, its render findings and Outcome notes).
[^wp515-plan]: `records/plans/phase-5/wp5.15-the-frame-on-quasars-components.md`, items 4 and 14 (Quasar's colour variables, the render findings, and NiceGUI 3.18's `templates/index.html`).
[^wp522-round]: `records/design/reviews/2026-11-21-tree.md` and the boards `records/design/concepts/tree/draw.js` (21 November 2026); NiceGUI 3.18.0's `elements/plotly/dist/index.js` and `elements/echart/package-lock.json`; the render check of `tree-6186208` and `tree-r2`.
[^wp802-report]: `records/design/trial/map-report.md` and `records/design/trial/map-criteria.md` (6 December 2026, WP8.02); the trial's code in `spikes/wp8.02/`, last committed at `093fcad4`; RUL-8.02-3.
[^wp801-report]: `records/design/trial/report.md` and `records/design/trial/criteria.md` (5 December 2026, WP8.01); the review's finding 1 in `records/code_reviews/wp8.01.md` (Plotly's emitter); the trial's locks, `spikes/wp8.01/*/package-lock.json`, in the last commit that held them, which the report names.
