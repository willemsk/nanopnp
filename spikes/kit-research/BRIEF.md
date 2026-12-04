# Desk research brief: a front-end kit for a scientific workbench, judged for five years

Read-only research on the public web, today 4 December 2026. You report facts with sources; you do
not recommend a winner. Another session weighs the candidates.

## The product

A browser workbench for a scientific simulation program (nanopore transport; Python library, FastAPI
server, a solver in a background process). One person or a small group uses it on a workstation. It
shows a tree of results, a workspace of dockable tabbed views (2D field maps and charts with Plotly, a
molecule viewer, Mol*), forms built from a case schema, and drag editors on a canvas. Its layout and
look are fixed by the project's own design document and style tokens, light and dark.

## What the kit must carry

Built now: the workbench is itself made of **plugins loaded at run time**: an installed Python package
(pip or uv, no compiler, no Node on the user's machine) carries prebuilt front-end files, and the
installed workbench discovers and loads them in the browser without being rebuilt.

Not to be precluded, over about five years:
- plugins by third parties under a **framework-neutral contract**: the workbench hands the plugin a panel
  (a DOM element) and an interface for data, commands, selection and theme;
- a remote compute server, with login, and shared or hosted use (several people, a session each);
- the same views usable inside Jupyter notebooks;
- a packaged desktop application;
- 3D fields of a few million cells with cut planes, isosurfaces, streamlines and animation, drawn in the
  browser (a renderer such as vtk.js or three.js in a panel);
- every action a named command that a script or an AI assistant can call;
- file exchange with other scientific tools.

## Gates (a candidate that fails one is out; say plainly if it does)

1. Licence: every front-end dependency permissive (MIT, BSD, Apache-2.0, ISC), or LGPL or MPL-2.0 used
   unmodified as a separate file. No commercial or source-available part may be needed for a required
   feature. Name any feature that sits behind a paid or non-open edition.
2. End users build nothing: everything ships prebuilt inside a Python wheel.
3. The project's own layout and look must be achievable: full restyling, own shell, no imposed chrome.
4. WCAG 2.2 AA with complete keyboard operation. A gap may be closed by a contribution upstream or a
   small carried patch, so report: known gaps, open accessibility issues, audits, the project's stated
   position, and how receptive it is to accessibility fixes.

## Ranking after the gates: a solid upstream comes first

For each project, find and cite:
- who owns it and who pays for it (foundation, company, individuals); governance;
- maintainers: how many people made most commits in the last 12 months (bus factor);
- releases in the last 36 months, with dates of major versions, and what broke at each;
- its stated policy on breaking changes, deprecation and long-term support;
- licence, and any licence change or open-core split in its history;
- documentation quality for someone building an application on it (not using the end product);
- who else builds applications of this kind on it, with names;
- open issue and pull-request counts and how fast accessibility or bug reports are answered;
- anything announced about its future (rewrites, sunsets, successor projects).

The code is written and maintained by AI coding agents, so note how mainstream and well documented
each part is.

## How to report

- Every factual claim carries a URL you opened yourself. Prefer the project's own repository, release
  pages, documentation and governance files over blogs. Mark a claim you could not confirm as
  **unconfirmed**; never fill a gap from memory without saying so. Give dates.
- Where documentation and reality may differ (a documented option that needs a paid package, an
  unmaintained example), say what you checked.
- Write your full findings to the file named in your task, in Markdown, under the headings you are
  given. Then reply with a summary of at most 500 words: the gate verdicts, the upstream facts that
  matter most, and the three biggest unknowns a small build would have to settle.
- Send no personal or project-identifying details to any site. Do not install or run anything.
