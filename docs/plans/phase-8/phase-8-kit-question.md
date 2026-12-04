# Phase 8: the kit question, and the author's answers of 4 December 2026

**Status: the author's answers to sixteen questions, kept here until they are recorded as rulings.** After
the plan's review, the author asked which front end is the most viable for the long term, and answered
four rounds of questions on what that means. Nothing here is a ruling yet and no clause has moved: the
round that rules the kit records these as `RUL-P8.2-<k>`, amends the Phase 8 plan and its marks, and deletes
this file in that commit. Until then the plan's pull request stays unmerged, since the ruling changes the
trial's subject, its marks and its estimate.

## How it came up

- The plan as reviewed tries NiceGUI on thirteen marks and builds an alternative only on a miss (RUL-P8.1-7).
- The author then said, "Mixed language is fine now, so the single language ruling can be ignored", which
  removes the reason a tie fell to NiceGUI (ADR-004's NOTE; §8.2.30 AF4).
- An informal spike, asked for by the author, built one results-workspace screen three ways: React with
  React Aria and Dockview, Vue with Quasar and Dockview, and Lumino with hand-written controls. All three
  passed every check; they differed in workarounds. It is on the branch `claude/kit-spike-1796411154`, in
  `spikes/kit-spike/`, with its plan and results; its two findings for the trial are in
  [the round's survey](phase-8-survey.md).

## The question

Which front-end kit the workbench commits to for about five years, judged on advanced functionality (speed,
graphics, connections to other tools), modularity (layers, extensible modules, plugins), maintainability (a
solid upstream, clear documentation, clean practice) and fit with this repository's demands.

## The answers

Each line is the option the author chose, in the words it was offered; *recommended* marks the session's
recommendation, and the others are named where the author chose against it or beyond it.

| # | Question | The author's answer |
|---|---|---|
| 1 | What the answer leads to | "A ruling before the trial" (*recommended*): the session researches and recommends, the author rules the kit, and the plan is amended before its pull request merges |
| 2 | Who extends the interface, in what language | "Front-end plugins by third parties": others ship their own TypeScript panels and renderers, loaded by an installed workbench without rebuilding it. *Recommended* was Python packages shown through generic screens |
| 3 | What it must connect to | "A remote compute server" (*recommended*), "Jupyter notebooks" and "A packaged desktop application" |
| 4 | How far the graphics go | "Plus 3D and animation": 3D meshes of millions of cells with cut planes, isosurfaces and streamlines, and playback over a sweep or a trajectory. *Recommended* was today's kinds at larger sizes |
| 5 | Whether Jupyter's platform is acceptable | "Open to it: evaluate and recommend" (*recommended*) |
| 6 | When the ambitions must exist | "Plugin structure in Phase 8, the rest later": the rebuilt workbench is itself made of plugins; the others are not precluded and are built when asked. *Recommended* was all of them later |
| 7 | Who maintains the front end's own code | "Sessions under your direction" (*recommended*) |
| 8 | How long before a rewrite of the shell is acceptable | "About 5 years" (*recommended*) |
| 9 | How far the design may bend to a platform | "Keep the design; the kit must carry it" (*recommended*): the layout and look stay the design document's (§8.2.53 BC16), which rules out living inside stock JupyterLab |
| 10 | How accessibility weighs | "A gate, with repairs upstream allowed": a gap may be closed by a contribution upstream or a small patch the project carries. *Recommended* was a hard gate with no modified file. It relaxes the plan's mark K8 and ADR-004's NOTE on unmodified files |
| 11 | Where a 3D picture is computed | "In the browser" (*recommended*), with a seam for another renderer |
| 12 | How real plugin loading is in Phase 8 | "Loaded at run time from the start": the installed workbench discovers plugin packages and loads them in the browser, and its own suites ship that way. *Recommended* was modules at build time |
| 13 | How the recommendation is produced | "Desk research, then a second spike" (*recommended*) |
| 14 | What matters most among candidates that pass the gates | "Solid upstream" (*recommended*) |
| 15 | What a plugin's author must use | "Any tools; we hand over a panel" (*recommended*): a panel and an interface for data, commands, selection and theme; the project's controls offered as a library |
| 16 | Other connections not to preclude | "Driven by an assistant or scripts" (every action a named command), "File exchange with other tools" and "Shared or hosted use" (several people on one server, a link to a result). *Recommended* was none beyond question 3's |

## What follows from them

**Built in Phase 8:** the workbench as plugins loaded at run time (6, 12).

**Not precluded, built when the author asks:** third-party plugins under a neutral contract (2, 15); a remote
server and shared or hosted use (3, 16); views in notebooks (3); a desktop application (3); 3D with animation
in the browser (4, 11); every action a command (16); file exchange (16).

**Gates, each of which a candidate passes or leaves:** CON-09's licences; CON-07, with plugins shipped
prebuilt; the design document kept (9); QR-16, with repairs upstream allowed (10).

**Ranking after the gates:** a solid upstream first (14), for sessions that maintain the code (7), over
about five years (8).

**Assumed by the session and put to the author, who confirmed the whole:** "speed" is how the workbench
responds, not how fast it is built; a plugin is one installable Python package carrying its Python side,
through the registrar of §5.5, and its prebuilt front-end files; the plan's pull request waits for the ruling.

**Two consequences the author was shown:** Phase 8 grows, since run-time loading joins its foundations and
opening plugins to others means publishing an interface and keeping it stable; and a dependency's file may
now be patched, which the plan's K8 forbids as written.

## What happens next

1. Desk research with sources on four candidates: the project's own application on React with a docking
   library and its own plugin loader; its own shell on JupyterLab's framework (Lumino); NiceGUI, the
   incumbent; and Kitware's trame, which 3D with animation brings back.
2. A second spike on the two finalists, proving what reading cannot: a plugin built apart and loaded into an
   installed workbench, a 3D panel, the designed shell, the docking's accessibility repairs, an action
   called as a command.
3. The session's recommendation, the author's ruling, and the amended plan.
