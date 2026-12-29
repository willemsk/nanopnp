---
type: Library Behaviour
title: 8. Python 3.12 floor and the 3.14 development interpreter
description: Why the floor is 3.12, and what the 3.14 development interpreter changes.
tags:
- software
- library-behaviour
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
sources:
- id: wp17-plan
  resource: records/plans/phase-2/wp17-case-schema-v2.md
  title: WP17 case schema v2 plan (Python 3.11 floor and wheel resolution)
- id: wp701-plan
  resource: records/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md
  title: WP7.01 plan, D1 (the 3.12 floor) and its Grounding
- id: wp43-plan
  resource: records/plans/phase-4/wp43-development-loop.md
  title: WP43 development loop plan, D12 (CPython 3.14 VER-62 check)
tested_with:
  mdanalysis: 2.10.0
  griddataformats: 1.2.0
  pdb2pqr: 3.8.0
  ngsolve: 6.2.2606
  numpy: 2.5.2
  scipy: 1.18.0
  mypy: 2.3.1
verified:
- by: process:arithmetic
  at: '2026-10-16T00:00:00Z'
---

## 8. Python 3.12 floor and the 3.14 development interpreter {#8-python-version-floor-the-310-target-is-not-free}

**The floor is 3.12 [verified][^wp701-plan]** (§8.2.53 BC22, WP7.01; QR-09). SciPy 1.18 and Pint 0.26 require
Python ≥ 3.12, so at the old floor of 3.11 `uv.lock` resolved in two forks, `python_full_version >= '3.12'` and
`< '3.12'`, the second holding NumPy 2.4.6 and SciPy 1.17.1, and Pint stayed below 0.26. With
`requires-python = ">=3.12,<3.15"`, `uv lock` resolves one version of each package across the range, with no
fork, and changes no version that 3.12 to 3.14 installed (1 December 2026). A user on 3.11 stays on v0.7.

**The floor before it, 3.11, was set by WP17 [verified][^wp17-plan]** (§8.2.2 B4). MDAnalysis 2.10 and
GridDataFormats 1.1 and later require Python ≥ 3.11, so a set naming them with
`requires-python = ">=3.10"` cannot resolve.

`ngsolve` 6.2.2606 published twelve wheels, cp311 to cp314 on manylinux_2_28_x86_64,
macosx_10_15_universal2 and win_amd64. The lock holds 6.2.2608's nine, cp312 to cp314 on the same three
platforms, no gaps (`uv.lock`).

With all extras enabled (`structure`, `gui`, `gmsh`, dev group), the resolved lock contains **no
sdist-only package**: every dependency, `ngsolve`, `PySide6`, `gmsh`, `pdb2pqr`, `MDAnalysis`,
`scikit-image` and `h5py` included, installs from a binary wheel **[verified][^wp17-plan]**. Nothing
in the dependency set contradicts CON-07.

**The development interpreter is 3.14, and it computes VER-62's numbers as 3.12 does [verified][^wp43-plan].**
`uv.lock` resolves one version of each package, so 3.12 and 3.14 install the same version of every
package (NumPy 2.5.2, SciPy 1.18.0, NGSolve 6.2.2606), each from a wheel (cp314, abi3 or pure Python; none built from source). On CPython
3.14.6, `linux-x86_64` with NumPy's dispatch capped at `X86_V3` (`NPY_DISABLE_CPU_FEATURES`, as CI
and the gate set it), the six walk files of the number-stability golden passed under `--extended` (now `--nightly`):
all seven walks deploy their recorded reference mesh, and the largest relative drift against the
golden recorded on 3.12 is 6.9 × 10⁻¹⁴ (example 01's `eof_m3_s`; every other walk at or below
2.7 × 10⁻¹⁵), 12 October 2026 (WP43, D12). Every locked package has a cp314 wheel on Linux, macOS
and Windows except `watchdog` on macOS arm64, which only the `docs` group pulls and the
documentation builds on ubuntu. PROPKA needs the 3.14 shim of `03-charge-and-electrostatics.md` there as everywhere.

---

[^wp17-plan]: `records/plans/phase-2/wp17-case-schema-v2.md` and `SPECIFICATION.md` §8.2.2 B4 (Python 3.11 floor and pre-floor 3.10 observations).
[^wp701-plan]: `records/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md`, D1 and its Grounding, and `SPECIFICATION.md` §8.2.53 BC22.
[^wp43-plan]: `records/plans/phase-4/wp43-development-loop.md`, D12 (CPython 3.14.6 VER-62 golden drift check).

