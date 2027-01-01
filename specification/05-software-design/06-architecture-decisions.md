---
type: Specification
title: "5.6 Architecture decisions"
description: "Records the architecture decisions, beginning with NGSolve as the single production backend against which the weak forms are stated once (§5.4.1)."
---

### 5.6 Architecture decisions

#### ADR-001 FEM backend

Decision: NGSolve 6.2.2608+ (LGPL-2.1) as the single production backend; the weak forms are stated
once against it (§5.4.1).

| Alternative | Assessment |
|---|---|
| DOLFINx 0.11 | Best numerics, best documentation, PETSc SNES, largest community. JIT-compiles, so the end user needs a C++ compiler; its README states PETSc and petsc4py are not available on Windows and that Visual Studio must be installed. Heavyweight conda environment. API break every 8.5 months on average: v0.8 (Apr 2024) retired the legacy `ufl.FiniteElement` constructor, v0.9 (Oct 2024) moved `Function.vector` to `Function.x.petsc_vec`, v0.10 (Oct 2025) renamed `dolfinx.io.gmshio` to `dolfinx.io.gmsh`, v0.11 (Jun 2026) |
| Firedrake 2026.4 | Excellent solver composition, and EchemFEM already runs on it. No Windows support, no binary wheels, PETSc built from source |
| scikit-fem 12 | BSD-3, 0.2 MB wheel, trivially bundleable, but Newton, block assembly, preconditioning and stabilisation are hand-rolled and MPI is token |
| SfePy 2026.2 | BSD-3 and covers coupled multi-field, but PyPI ships sdist only, parallel support is self-described work-in-progress, and it is effectively single-maintainer |
| PyMFEM, deal.II | No symbolic language, no automatic differentiation; Jacobian integrators for a five-field system must be hand-coded |

Grounds: self-contained wheels (15 MB Windows, 44 MB macOS universal2) for Python 3.12–3.14 on all
three operating systems, no compiler at runtime; Netgen built in, so the default path never links
GPL Gmsh; product spaces `X = V*Q` giving the five-field monolithic system and Taylor–Hood
directly; symbolic differentiation giving `Newton(a, gfu, dampfactor=...)`; axisymmetric assembly
as `... * x * dx`; embeddable webgui (three.js); a decade of API stability. DOLFINx and Firedrake would each need a second
backend for the desktop path, so the weak forms would be maintained twice indefinitely.

| Consequence | Detail and mitigation |
|---|---|
| MPI | Pip wheels are serial-only (verified on 6.2.2606: NGSolve's shared objects reference no MPI symbol and mpi4py is not installed; `netgen-mesher` ships two optional MPI plugins, `ng_openmpi.so` and `ng_mpich.so`, whose MPI symbols only a system MPI library resolves); parallel mesh generation, adaptive refinement and multigrid are unsupported. This costs v1 nothing: 2D axisymmetric solves are direct-solver territory and sweeps parallelise at the job level |
| No MUMPS in the wheel | The wheel reports `USE_MUMPS: False` (also `USE_HYPRE`, `USE_PARDISO`, `USE_MKL`), and `inverse="mumps"` raises `SparseMatrix::InverseMatrix: no inverse available for type mumps`. MUMPS needs a source build with MPI, reintroducing the compiler dependency this decision exists to avoid. The desktop path uses UMFPACK or scipy SuperLU (CON-08); the reference COMSOL model used PARDISO, which the wheel does not ship. The engine loads PARDISO from pip's `mkl` on Windows and Linux x86-64; on QR-07's whole solve, on four threads against UMFPACK's BLAS on one, it takes 0.54 times UMFPACK's time at 1.26 times its peak, the quantities equal to 2.9 × 10⁻¹³ (NUM-21's NOTE; REV-281; RUL-7.16-4). MKL is closed, so it is at most an option a user registers (§8.2.53 BC12) |
| Direct-solver performance | Whether UMFPACK factorises the coupled five-field system at production mesh size in acceptable time and memory is a Phase 0 exit criterion (§8.2, QR-07) |
| 3D phase | Mitigations in order: prototype 3D scaling before committing; route parallel solves through ngsPETSc to reach PETSc fieldsplit and AMG; if 3D scaling proves fatal, add a DOLFINx backend for HPC only, through the interface shape of §5.4.1, taking EchemFEM (LLNL, MIT, Firedrake) as the reference implementation of SUPG-stabilised Nernst–Planck |

#### ADR-002 Meshing backend and the Gmsh licence

Decision: mesher adapters, Netgen (LGPL-2.1) as default and Gmsh (GPLv2+) as optional backend.
Boundary layers, when FR-11 adds them after 1.0, take the geometric construction of §5.2.2, so that
the default path does not depend on Netgen's less-mature 2D boundary-layer generator.

| Alternative | Assessment |
|---|---|
| Gmsh as default | Best boundary-layer tooling for this problem, but the `gmsh` PyPI wheel is GPLv2+ and use through its Python API is linking, which would make the core library GPL |
| Netgen only, no adapter | Forgoes the Gmsh size-field algebra for users who accept GPL, at no gain |
| MeshPy, TetGen 1.5, pygmsh, pygalmesh | Excluded by CON-12: Triangle's distribution restriction, AGPLv3, and staleness respectively |

Consequences: the core library stays permissively licensable and functional without Gmsh (CON-10);
Gmsh is the `gmsh` extra, and an installation without it is complete.

**Delivered** (WP23, VER-54). `numerics.mesh.backend: gmsh` meshes the region
stage 5 assembled with `netgen.occ`, read from its named edges into Gmsh's built-in kernel, under the
size field of the §5.2.2 NOTE on the Gmsh backend, and joins netgen's route at the MSH 4.1 writer,
so every gate is shared. Gmsh assembles no region of its own. Boundary layers remain FR-11, after
v1.0.

#### ADR-003 Project licence

Decision: BSD-3-Clause core library with GPL-compatible optional extras. No institutional
constraint applies.

| Alternative | Assessment |
|---|---|
| GPL core, Gmsh in the default path | Deferred, not foreclosed: the package has no other GPL entanglement, so this stays a one-line relicense should GPL become acceptable |
| PyQt for a desktop shell | Rejected: GPL-3 or commercial only (CON-09) |
| An installation defaulting to scipy SuperLU | Rejected on measurement (§6.6): SuperLU was OOM-killed on the reference-sized factorisation, so a SuperLU-default installation cannot run the published case. The installed workbench defaults to UMFPACK through NGSolve's wheel and carries the GPL-2+ obligation that follows, which `nanopnp --env` states; the library itself stays BSD-3 and depends on neither (CON-11) |

Consequences: BSD-3 maximises adoption where both academic and industrial reuse matter and matches
the scientific Python stack. Dependencies are compatible: NGSolve and Netgen LGPL-2.1 (dynamic
linking), MDAnalysis LGPLv3, PDB2PQR BSD, APBS BSD-3, scikit-image BSD-3, Shapely BSD-3, meshio
MIT, FastAPI BSD-3; the rebuilt front end's are in ADR-004's NOTE. Gmsh is GPLv2+, hence optional. The repository carries a `CITATION.cff`
pointing at the Nanoscale paper and the software DOI (CON-14).

#### ADR-004 Graphical interface

Decision (§8.2.12 M3; §8.2.30 AF4; RUL-P8.2-10): a browser workbench on FastAPI, distributed as the
`gui` extra (§8.2.17 S17). Its front end is the project's own thin platform of the NOTE on the front end
rebuilt, which `nanopnp gui` opens; the NiceGUI shell of Phases 5 to 7 is removed (RUL-P8.3-1). A background solver
process communicates over a queue, so the interface stays responsive and shows live convergence.

| Alternative | Assessment |
|---|---|
| A PySide6 (Qt) desktop shell | Superseded: the shell of Phases 1 to 4, removed at WP5.27 for the browser workbench (§8.2.12 M3; §8.2.17 S12, S17) |
| PyQt6 shell | Rejected: GPL-3 only |
| Local web application: FastAPI plus browser frontend wrapped in `pywebview` | Chosen for Phase 5 as the decision above, without `pywebview` (§8.2.12 M3; the desktop-wrapper NOTE) |
| The rebuilt front end on JupyterLab's application framework, under a shell of the project's own | Rejected on 4 December 2026 (RUL-P8.2-3, RUL-P8.2-10): it passed every check of the second spike, and carried notebook, kernel and collaboration code that never ran, held the shell at React 18, shipped a dependency with a moderate advisory and asked a plugin's author for its builder and metadata. It stays the way out: the same plugin source ran on it with a 13-line wrapper ([the kit's report](../../records/design/spike/kit-report.md)) |
| The rebuilt front end on NiceGUI, or on Kitware's trame | Rejected on 4 December 2026 (RUL-P8.2-3, RUL-P8.2-10): NiceGUI has no docking and no plugins loaded at run time, one company behind it and a breaking major release a year; trame bundles its libraries one or two major versions behind |
| Dockview as the dock of the rebuilt front end, in Lumino's place | Rejected on 30 December 2026 (RUL-p1150-22, RUL-0.1202-4): its free package, tried under the whole workbench, failed three accessibility criteria that Lumino passes and needed 12 workarounds against Lumino's 10, though less of the project's own code. Lumino's command registry would have stayed beside it ([the trial's report](../../records/design/dock-trial/report.md)) |
| Defer the interface to a terminal phase | Rejected on two failure modes: an interface bolted on at the end exposes the API's accidental structure rather than the user's workflow, and a nine-month gap before any non-programmer touches the tool is a nine-month gap in shaping feedback |

NOTE (packaging). The workbench SHALL be distributed as the package with its `gui` extra, installed
by one documented `uv` command, with no bundle (§8.2.17 S12). Its front end SHALL ship prebuilt inside
the wheel, so no user builds it (CON-07). The front end's built files SHALL NOT be committed: the repository holds their
sources, CI builds them into the wheel that each release attaches, a release SHALL fail where its
wheel lacks them, and the documented install of the
workbench names a release's wheel. An install from the source tree holds the rebuilt workbench only
where Node has built it, and without its built files `nanopnp gui` SHALL say that the front end is not
built and name the command that builds it, `uv run just web` (RUL-P8.3-3; WP8.03). A change to one of the front end's
packages that its project has not released SHALL be a patch file against the pinned version in `web/patches/`. Every
install of the packages applies it, and a build over a package that it does not fit fails (RUL-P8.2-9; RUL-8.19-1). The server's self-test, `nanopnp gui --selftest`, SHALL exercise once each, failing
naming the payload: NGSolve and Netgen meshing a square, and a server child serving the built
workbench's files, compared by their bytes with the installed ones, a front end not built failing
naming `uv run just web`; MDAnalysis and gemmi reading a structure, scikit-image's contour
extraction and Shapely's polygon checks through GEOS, and Gmsh where its extra is installed; PDB2PQR
and PROPKA protonating a nine-residue peptide at two pH values, whose two net charges it requires, so
that PROPKA's parameter file out of reach fails naming PROPKA. An extension that imports and then
cannot load its library is RSK-13's failure, which an import alone does not detect: Gmsh's Python
module imports with its library missing and fails on its first call
(`knowledge/07-software-stack/05-gui-and-packaging.md`). The background solver process SHALL be started
with the `spawn` start method: it is the only one Windows has, and a forked child would inherit the
server's event loop and its already-imported numerical libraries.

Consequences: every pipeline stage must be independently invocable, cancellable, progress-reporting
and introspectable (FR-27), which §5.1 requires on scientific grounds in any case, so the interface
is a thin shell over the stage objects the CLI drives (IF-09). A capability is built and tested in
the library first and the workbench follows it (§8.2.53 BC11); the increments are in §8.1.

NOTE (the desktop wrapper, v0.6). The browser shell SHALL NOT preclude a desktop wrapper, such as
Electron, that spawns its server and loads its address; no wrapper is built before 1.0 (§8.2.17 S12;
§8.2.30 AF1). The front end SHALL reach its server only through relative URLs, SHALL fetch nothing
from a network at run time, beside which it MAY open in a browser tab of its own the loopback address
of a notebook server the workbench started, whose page is that program's and not the front end's
(WP8.25; WB-122), and SHALL offer each file or folder through the server, beside which it
MAY take a file chosen on the browser's computer as an upload of any size, whose bytes the page sends as
they are with the share sent and a *Cancel* that writes nothing, and that the server writes to disk as it
arrives and copies into the project (WB-40; RUL-P8.4-15; RUL-8.23-2). `nanopnp gui --no-browser --port 0` SHALL start the server on the loopback interface,
write one ready line naming its address to standard output, and stop its builds and their child
processes when its standard input closes or it receives an interrupt or termination signal. The server
SHALL refuse a request whose `Host` is not a loopback name, and one that carries neither the
per-launch token of the address it printed nor the cookie that token sets, which it finds among whatever cookies
the other programs of the loopback address have set. The address given to the browser carries the token, which another
user of the computer can read from the list of processes; the guide and `SECURITY.md` say so and name `--no-browser` as
the remedy (RUL-p957-4). A process the workbench or its command starts SHALL import no module from the current folder
or from a project's folder in place of an installed one, so Python is started there with `-P`.

NOTE (the background server, v0.9; RUL-8.04-4; WB-69). From WP8.04, `nanopnp gui --detach` SHALL start
the server apart from its terminal, on the loopback interface, and return once the server is ready,
printing its address; closing the terminal SHALL leave it running. While it runs, a file of the user's
own, readable by the user alone, SHALL name its address, its per-launch token, its process and that
process's start time, and `nanopnp gui` SHALL open that address rather than start a second server. Where
the record's own process, the same by its start time, runs but does not answer, `nanopnp gui` SHALL
refuse, naming its address and `nanopnp gui --stop`, rather than start a second server; a record whose
process has ended, or whose process id another process now holds, SHALL be dropped. `nanopnp gui --stop`
SHALL end it, stopping its builds and their child processes as an interrupt does, and *Quit* in its page
SHALL do the same; closing the page SHALL leave it running. A server that does not stop within the
stop's wait SHALL be ended by force, and no process whose start time is not the record's SHALL be
signalled. The loopback, `Host` and token rules of the
desktop-wrapper NOTE bind it; the stop on a closed standard input binds a server not detached. Another
computer SHALL reach it only through a channel of the user's own that forwards its loopback port, such as
`ssh -L <port>:localhost:<port>`, and the server SHALL accept the `Host` `localhost:<port>` that such a
channel presents. A login, a relay or a listening interface beyond the loopback of the workbench's own,
and several people on one server, stay not precluded and not built: they need a hosted service, logins
and encryption.

NOTE (the front end rebuilt, v0.9; RUL-P8.2-1 to RUL-P8.2-10, RUL-P8.2-13). From Phase 8's rebuild the workbench's
front end SHALL be the project's own thin platform, written in TypeScript beside the server and the
library in Python: a shell in React whose controls are React Aria Components (Apache-2.0); Lumino's dock
and command registry (`@lumino/widgets`, `@lumino/commands`, BSD-3) for the workspace and the commands;
and a plugin loader, a state for each browser tab and the workspace's glue, which the project writes and
keeps. The author chose it for about five years of upkeep by sessions, ranking a solid upstream first
among the candidates that met CON-09, CON-07, the design document and QR-16
([the kit's report](../../records/design/spike/kit-report.md)). The trial of §8.1's Phase 8 gate confirmed it on
5 December 2026: fifteen of its seventeen marks passed, and on the two misses, both of the chart library,
the author ruled the renderers below (RUL-P8.2-12; RUL-8.02-3).

- **Plugins.** The shell SHALL draw no view of its own. A view, a renderer or a suite is a plugin: one
  installable Python package that carries its Python side, registered through the one registrar of §5.5,
  and its front-end files, prebuilt (CON-07), which the server serves from its own origin. The installed
  workbench SHALL discover the plugins at start and load each in the browser as a plain ES module, and
  its own suites SHALL ship that way; installing a plugin SHALL change no file of the workbench. A plugin
  is handed a panel and one interface, for data, commands, the selection, the theme, its tools and notices,
  and MAY be written with any framework or none. What it keeps in the browser tab SHALL be kept by the open project's
  folder, so that another project with an item of the same name shows none of it, and it MAY keep a preference for
  every project apart (RUL-8.19-1). The workbench draws a plugin's values in its one form, each
  field with its unit, default, changed mark, reset and refusal, and the names `frame`, `app` and `workspace`
  are its own: a plugin installed under one is refused (WP8.04). A suite's tool MAY be served: it names a
  read and a write of its plugin's Python side, the read builds the tool's form for an item, the workbench
  draws it and sends each value, reset and action through the write, naming the project's folder. The form
  holds fields, which may be unset, held with a reason, hinted or set aside, tables of rows, notes with their
  actions, and sentences whose mathematics the workbench sets with KaTeX. A tool names its item paths and
  its views with their subjects; each tool of the shown suite is a row under each item of its kind in the
  tree, and selecting it brings its views forward (WB-75; RUL-8.06-1). The view kind `table` draws a scene's
  table, and a map's marks carry a context its writes send back (WP8.06). A served tool MAY name a read of its
  item's tools' states, each drawn on its row with a word and, while it builds, a bar, and a form's action MAY be
  primary or held with its reason; a map's marks MAY hold handles, each a segment moved along its axis by the
  pointer, the arrow keys or a click, whose position the opening plugin's write turns into a value (WP8.07). A field MAY take a file, chosen on the server's computer in the frame's browser or sent from the user's as a file part of a multipart write, of any size, which the write is handed as an upload closed once it returns (RUL-8.23-2); a read MAY answer with a text; a write MAY name the item the workbench then selects; a view MAY open beside another, in a second area; and the molecule's residues and a table's rows MAY be picked, each pick written through the opening plugin's write (WP8.08). A served tool MAY name a write the workbench sends when its row is selected; a form's action MAY name a question the workbench asks before it writes; each of a tool's views named beside MAY open in an area of its own; a molecule's scene MAY name switches, each written through the opening plugin's write, and keys to its colours; and an outline's vertex MAY be chosen, inserted and removed, each written so (WP8.09). A served write's answer MAY name, beside the item to select, the tool whose suite and row the workbench then shows; a queue's entry MAY name the tool its line opens, whose write for a row selected then receives the entry's number; and the workbench's commands show a named tool under an item and put a question to the user for a plugin's view (WP8.10). A served tool's read of its states, naming no item, answers for every item of its kind at once; a form's note MAY take the tone of a check passed and MAY be its tool's verdict, which the workbench draws with the form's primary action in a footer kept in view; a number field's value is sent as typed, the library reading it with its unit for a case path and as a plain number for a plugin's own field; a command MAY be kept out of the palette; and a write's answer names the topics it changed (WP8.20; RUL-8.20-3). Every write but the frame's export and Quit runs inside the history of the project open when it arrives, which keeps what the write changed of the project's files and the values its tools hold before saving as one step for Ctrl+Z; a plugin's write names no inverse, and a write that changes neither records none (WP8.22; WB-107); and a command MAY leave its chords to a box that takes typed text while text typed there is not yet committed, as the workbench's *Undo* and *Redo* leave Ctrl+Z and Ctrl+Shift+Z to the box's own text until a write takes it (WP8.22; RUL-8.19-1), and on macOS a box that takes typed text keeps Option with an arrow, which moves its caret, whatever command the chord runs elsewhere (WP8.19). A table's number cell MAY be edited, the text typed written through the opening plugin's write; a plugin MAY ask that a selected node's views be shown again, those its tool no longer names closed; a plot's pick write MAY answer a sentence its readout says; and a write MAY name the undo step it makes, which the history takes before the name of the files it changed (WP8.12; RUL-8.12-14). The suite bar, its chords, the *Go* menu, the project tree's branches and each kind of item's words are drawn from the listing alone, whose suites and kinds each plugin's Python side declares, the own plugins' as an installed one's: a suite's icon is a host icon's name or an `.svg` of its plugin's folder, drawn in the text's colour; the own six suites keep Ctrl+Alt+1 to 6 and the first three installed take 7 to 9; a kind's branch holds a + where the kind names the command that makes one, and a managed kind's item a row menu that clones, renames or deletes it; a suite whose plugin the page refuses stays in the bar, saying its plugin did not load; and a plugin reads the settings, its own among them, and hears them change (WP8.23). A plugin's read or write MAY queue a job in the open project's queue, which waits for a slot under *Parallel solves* and runs the plugin's work in a thread of its own; the queue and the log name it by the label the plugin wrote, which the frame never rewords as a build's; the job says lines, steps and topics, which the queue shows, and reads whether the user cancelled it; it is done once its work returns, blocked where the work raises a refusal, failed where it raises anything else and dropped once cancelled, never queued again by *Retry* and never undone, as a build is not. A plugin's Python side MAY send a message, JSON of at most 1 MB, on a channel of its own, `<plugin>:<name>`, from any thread, which the one stream of events carries as a `stream` event to every page and the page hands to the listeners of that channel; a page with 1,000 events unsent is sent no further stream message, and still every `changed` (WP8.23). A plugin MAY add a tab to the bottom panel, after the frame's four, whose panel shows a view of a registered kind while the tab's suite is shown, or in every suite where it names none; a command MAY join a title-bar menu, after its own commands and a separator, and MAY be listed in the row menu of each item of the kinds it names, run there with the row's item, the menu opened by its button, a right-click on the row and Shift+F10; the page's bus carries a plugin's values on its own topics, `<plugin>:<name>`, to any plugin's listeners within the page, keeping none and reaching no server; and a plugin MAY name an open view anew (WP8.23). A form's field MAY also be a slider, or a range of two thumbs, between two ends the field names, its value written beside it and sent once a thumb is let go; a multiple choice of boxes, its values sent at each tick; a plain box of fixed-width text of several lines, where Tab moves on, sent on leaving it (RUL-8.23-3); or a colour, `#rrggbb`, as the settings draw one; each with its default, changed mark, reset and refusal (WP8.23). A plugin MAY ask for a picture of the window, a PNG of the page as shown at the screen's pixels per CSS pixel, which the host copies with SnapDOM, a view MAY give the canvases a copy would read blank, each drawn afresh and read at once, and the picture SHALL hold each shown view's drawing at its canvas's box (RUL-p941-2). A plugin MAY show a view of a registered kind in the workbench's dialog, under a title it gives, by the command `app:dialog`, and close it by `app:dialog-close`; a tool's state MAY also be `stale`, a part built or a run solved of values changed since, drawn with a glyph and a word of its own; a setting MAY be held with its reason, as one the environment gives; and the frame's reads `tree` and `marks` answer the project by study, each study with its models, its runs and its sweep, and what the run records say of each model and study: the runs an edit would make stale, a study's runs out of date, and its newest finished run's current. `marks`, which compares each run with the files it was solved from, is a read of its own, so that the tree is drawn before it (WP8.32). The interface SHALL carry a version, which is 0 and stays 0 until
  v1.0 (§2.7's Versioning NOTE; RUL-7.07-3), and a plugin that fails to
  load, throws when it starts or was written for another version SHALL be refused and named while the
  others load; what a refused plugin registered before it failed SHALL be removed. The page reaches the
  server by five routes and no other: the plugins' listing, a plugin's files, a named read, a named
  write, and one stream of events that names what a write changed. A plugin's Python side is its named
  reads and writes, and it adds no route (WP8.03). The stream's first event, and the server's `/api/health`,
  name the server's boot, new at each start of its worker; a page whose stream opens again on another boot
  SHALL say, in a notice that stays until it is closed, that the server restarted, naming each entry its queue
  showed waiting or running when the stream was lost, as the queue lives in the server's memory alone, and
  SHALL read again what it shows (RUL-p936-1). Under `nanopnp gui --dev` from a checkout, a change to the front end's
  source SHALL build again the host or each plugin it reaches through its imports, and a `built` event on the stream,
  naming them, SHALL reload a page, as SHALL a stream opened again whose first event names another count of
  rebuilds than the page heard before; a restart's notice still open SHALL show again after that reload (RUL-p941-5).
  Comment Mode, a development plugin, SHALL be a distribution of its own (`tools/comment-mode/`), run beside the
  development environment (`uv run just comment-mode`) and never installed into it, since an installed extension makes
  every process load the extensions' registrar (VER-25, VER-32), and registered only where `NANOPNP_DEV_TOOLS=1`, so
  that neither a user's workbench nor the wheel carries it. It freezes the window with the interface's picture, anchors each comment in the workbench's own
  terms, and writes a bundle through its plugin's write alone into `$NANOPNP_FEEDBACK`, else `.nanopnp/feedback/`
  under the starting folder, which git ignores and `uv run just clean-feedback` empties (RUL-p941-1, RUL-p941-4).
  An exploratory QA agent, `np-qa`, MAY walk the workbench through the scenarios of `tools/qa-agent/` and file what it
  finds through Comment Mode. It SHALL run in Claude Code and in Antigravity from the one source in that folder, of
  which `.claude/` and `.agents/` hold a pointer, a front matter and a hook (RUL-p941-3), and SHALL change nothing of the
  repository: it is given no tool that writes, its hook SHALL refuse every tool but reading and its report, and every
  command but its driver's, and SHALL refuse where its decision fails, its driver SHALL do nothing for a command the
  hook did not pass, its browser SHALL refuse the workbench's console and *Open in Marimo*, which run code, and a run whose working
  tree differs at its end SHALL fail. Where Claude Code cannot start the hook at all, as on Windows without Git Bash, the
  call goes on under the session's own permissions, so that a broken hook holds up no other session
  (RUL-p952-1). It holds each quantity on the screen to the run's own record, which
  judges the workbench and never the physics (RUL-p941-1).
  A file keeps its address across a rebuild and a plugin's upgrade, so the server
  SHALL serve the page's and the plugins' files to be asked for again at each load (`Cache-Control: no-cache`). The workbench's own plugin `views` SHALL offer the map
  of the (r, z) plane, the plot, the molecule and the equations as view kinds that any plugin opens over a
  read of its own, named in the view's subject; the read returns a scene, whose layouts the guide states
  and the interface's version covers, and what a user moves in a view is written through the opening
  plugin's named writes (WP8.05). The workbench SHALL name each view's panel from the
  title its kind returns, or that its plugin gave it since, and describe it from the keys its kind states; the guide states a view's
  accessibility duty, a keyboard path for each action a pointer takes and a name and a role for each
  control, and no plugin is refused on it (RUL-8.03-2). From v0.9 the interface is documented for
  others, in the guide, with a working example plugin, written in TypeScript and built with the tools
  the workbench's own plugins are built with (RUL-8.03-1), that the gate builds apart and loads
  (VER-101); it MAY change until v1.0, each break listed with its
  migration in `CHANGELOG.md` (§8.2.6 F4; RUL-P8.3-6). Keeping a version of it stable is not built
  before the author asks.
- **Renderers.** Plotly draws every plot of y against x, vtk.js through WebGL every (r, z) view and every 3D
  view (WB-57; RUL-8.02-3) and Mol* the molecule, each inside a plugin, at a pinned release, and loaded
  when the first view that draws with it opens (WP8.05). KaTeX sets every formula, the equations' among
  them, and is the host's, loaded at the first formula a page shows (WP8.06). Mol* and KaTeX SHALL ship as
  their unmodified releases, served as separate files beside their licence texts (CON-09). The dock
  keeps a view's picture through a move, a split and a hidden tab, which the trial's probes test on Mol*
  and on a 3D view; a view whose picture it cannot keep takes a fixed pane (RUL-P8.2-12). A 3D picture
  is computed in the browser, behind a seam that another renderer can take. The shell and its plugins
  SHALL compute no physical number (QR-13): a view shows a number as the text the server wrote, colours by
  the table and the range the server sent, and computes alone the positions on the screen and the ticks of
  an axis (WP8.05).
- **Dependencies.** A dependency of the front end SHALL meet CON-09. A gap in one, an accessibility gap
  among them, is closed through its own options first, and else by a contribution upstream or a patch
  the project keeps as a file and sends upstream; a file under the LGPL or the MPL stays unmodified.
- **Not precluded, and not built before the author asks:** a server on another machine and several
  people on one server, so the front end SHALL reach its server through one interface;
  a script or an assistant that drives the workbench, so every action SHALL be a named command, which a script or an
  assistant can call (RUL-P8.2-6), and beside these commands stand the named actions of `agent/`, which the assistant
  that Phase 15 builds inside the page performs, in the workbench's server and as steps of its history, so that one
  layer of actions serves it and the server of FR-56 (FR-57; RUL-p1150-16; WP15.04); a view
  hosted in a Jupyter notebook; the desktop wrapper of its NOTE; the exchange of files with other tools;
  and 3D views with animation, which wait for a 3D case the library solves for a user (N4).
- **Built in Phase 8, on the author's ask (RUL-P8.4-1, RUL-P8.4-10):** a Python console beside the workbench and
  notebooks opened from it, each running in a process of its own and changing a project only through
  `nanopnp.api`, the workbench following each file they change; a script that reproduces a view; the export of a
  view's figure and data; and a structure fetched by its PDB ID from the RCSB databank or OPM (RUL-8.19-8), which the library, the
  command line or the server requests and the page never does, on the user's command and, in the workbench, only
  once the user has enabled it. The server follows the open project's files (WP8.25): it stamps the project file,
  the results file, each item's, plugin item's, sweep's and input's file and each assistant's request (§5.3.5;
  WP15.03) by time and size, each run folder by its `run.json` and each sweep's folder by its own time, before each served write, with each move of the queue and
  each second. It answers no other program: a request is a file that starts nothing, which the user answers in the
  page, and what the page wrote to say that it showed one is not followed (RUL-15.03-3). While another program holds
  the budget of an assistant's solves, a page's read of the requests has the server look every 2 s whether it was let
  go, and name the requests then. A change no served call made sets the server's project to the files, forgetting what it held of an
  item whose file went or changed as an undo does, and is named once by the topics of its kind; what a served write
  or read wrote itself is taken silently. The history records none of it, and its undo of a file changed so is
  refused. The assistant in the page (FR-57; WP15.04) is no other program: each of its turns runs in a thread of the
  server's own, outside the queue, and each edit that it makes holds the lock of a served write, names first what another
  program changed, and is one step of the history, *Assistant: …*, with the topics of what it changed. A step has an id
  that no later one takes, and an undo asked for one step is refused, with no file changed, where another is the last.
  An edit whose turn has ended, or whose project is no longer the one open, is not made. A deletion that the page's own
  would be refused for, since a run or a build of the item waits or runs or another item uses it, is refused before the
  user is asked, and the queue is looked at again after the yes. The writes that stop the assistant, switch it off or
  drop its key wait on no other write, as those of the console do. The page reaches the assistant
  through the named reads and writes of the workbench's own plugin `assistant`, and no route is added for it. From
  WP15.05 the frame itself draws the assistant's column beside the views, since the column takes part in the frame's
  folds, its narrow layouts and its focus, and the plugin registers its view *Sent data* alone. The frame's settings window draws the service, its
  key and its switch from the same reads and writes, as a section that holds no setting of the server's list
  (RUL-15.05-9). The plugin interface offers no such column and no such section to other plugins. Its reads
  give the service with the complete address that a request goes to, what runs and what waits, each conversation as it
  stands, and the exact text of each request sent; the list and the conversations are read also while the assistant is
  off. From WP15.05 they also give the words that the page shows and does not make: what each call did, with the two
  runs of a comparison, the plain name of each action, the quantity or the setting of each linked number, and the
  question before a deletion with the runs that stay. The state names the current conversation, how much it shows and
  its own requests to solve, by which the page tells of an answer not yet seen and of no other assistant's request.
  The two runs go to Analysis, whose write `compare-runs` adds their comparison to the results as one step of the
  history, or selects the one that the results hold with nothing written. No read or refusal holds the key, and the state says only where the key comes from. The write that switches the
  assistant on and the one that hands over a key each name the complete address that the page showed, and are refused
  where it is another by then. None of these writes is a step of the history. Two programs that change one project both keep their changes (RUL-p957-3; §5.3.5): each change holds the
  project's lock, which works between processes, and is made to the project as it then is. A served write or read that
  takes in what another program saved, or runs while another program saves, leaves it to the next catch-up, which names
  it, save where the write's own topics hold all those of the file's kind and so name it: what the server held of a
  model or a study changed or removed then is forgotten at the write's end (REV-8.32-6). A write of Analysis
  holds the lock from its read of the results to its write of them. A project file that does not read is a problem of
  the project, shown
  until it reads, and no save replaces it. Each plot
  group of Analysis, and no other view, offers *Copy Python*, which copies the group's script by
  `ProjectResults.script`, and *Open in Marimo*, which writes the group's notebook by `ProjectResults.notebook` as
  `notebooks/<group>.py` where no file is there, never over one, and opens it in a tab of its own (WP8.25;
  RUL-8.25-1, RUL-8.25-2). The workbench starts one `marimo edit` server per project folder, on the loopback, on a
  free port, with a token of its own given on its standard input and never on its command line, with no browser and
  no update check, and ends it and its children with the workbench. The server runs under a launcher of the package,
  `nanopnp.gui.workbench.notebook_launcher`, whose standard input the workbench holds open: the launcher reads the
  token there, hands it to Marimo by a pipe of their own, and ends Marimo's tree and itself once its input closes, so
  that no server outlives a workbench that was killed (REV-8.25-2; WP8.19). The write that opens a notebook does not
  wait for the server: a thread starts it, and the page reads its address once a topic says that the start has ended
  (REV-8.25-1; WP8.19). Without Marimo, *Open in Marimo* is refused,
  naming the `notebook` extra. The console is one process per project folder, spawned at the first source sent
  and not daemonic, in a process group of its own, with `project` bound to the project, its file read again before a
  source where it changed since, and `nanopnp` imported. It
  runs IPython's shell, its colours off and its history in memory, where the `console` extra is installed, and a
  plain prompt that prints a last expression's value otherwise (RUL-8.25-3). Its descriptors 1 and 2 go to one
  pipe, so what a library writes past `sys.stdout` arrives, free of escape sequences, and each source's output
  arrives before the source is said to be done. A source is at most 64 kB and is refused while another runs; the
  console keeps its last 5,000 lines and sends them on the stream `console:output` in messages of at most 64 kB of
  text; *Interrupt* raises `KeyboardInterrupt` at Python's next step; *Restart* and the server's stop end the
  process and every process in its group within 5 s. Its writes are not in the history: what its code changes the
  server follows as another program's.

The desktop-wrapper NOTE and the packaging NOTE bind the front end, and the **Dependencies** rule above
governs each of its files.

#### ADR-005 Three levels of pluggability

Decision: correction models as data files (level 1), registered terms (level 2) and physics models as
lists of terms (level 3), per §5.4.4 and §5.5, so that a user comfortable with a little coding can
modify or add implementations transparently, a variant of a model is a difference of lists, and
Poisson–Boltzmann is available alongside PNP-NS (FR-40; §8.2.53 BC1, BC2, BC5; §8.2.62 BL1).

| Alternative | Assessment |
|---|---|
| One extension point, data files only | Insufficient: `pb` and `pb-linear` have a different field set and solve strategy, which no coefficient file expresses |
| One extension point, code only | Makes a new electrolyte a patch to the source tree and loses per-result recording of the parameter version |
| Two levels, a physics model as one class | A switch is then code, each variant assembles again, and the stabilisation, the current and the forces write a term a second time (the ground-up review, GU-01) |
| A general symbolic PDE framework, shipped and validated by the project | Rejected as N1: the validation surface would be unbounded. The kernel is neutral to the physics, and a term of another physics comes from an installed package with its own tests (RUL-P7.1-4) |

Consequences: a new electrolyte or surface is a data file rather than a code change (FR-16); every
result records which correction version produced it (FR-25); a term is stated once and read by the weak
form, the stabilisation, the current and the forces (§5.4.4); a term may come from an installed package,
and the manifest names it (§5.5); PNP-NS is a configuration of ePNP-NS rather than separate code (FR-18,
PHY-21); Poisson–Boltzmann is a distinct model rather than the PNP solver at zero bias (PHY-24);
correction-by-correction differential testing is a sweep (§7.4).

NOTE (§8.2.62 BL1, BL3, BL9): the author ruled the kernel's design on 27 November 2026. A physics model
is a registered list of kernel terms with its builder (levels 2 and 3); WP6.17 builds the installed packages.

