# Contributing

The full contributor guide lives in
[`CONTRIBUTING.md`](https://github.com/willemsk/nanopnp/blob/main/CONTRIBUTING.md) in the
repository root. This page summarises the key principles and automated guards.

Because `nanopnp` is a scientific simulator, its highest priority is never returning a plausible
wrong number. **Verification findings are even more valuable than code fixes.** If you discover a
case where a benchmark disagrees with a known analytic result, or where the two current-extraction
routes diverge, please open a *Verification finding* issue on GitHub.

## Workflow summary

[`CONTRIBUTING.md`](https://github.com/willemsk/nanopnp/blob/main/CONTRIBUTING.md) covers local
setup with `uv`, the local push gate (`.claude/hooks/gate.sh run`), building the documentation, and
external pull request requirements. In brief: `SPECIFICATION.md` is the normative reference, code
changes cite the relevant requirement identifiers, and benchmark tolerances are never loosened to
make a failing test pass.

## Automated architecture and numerical guards

Two automated guards protect the codebase's structure and numerical reproducibility on every
change:

- **Import layering guard.** `docs/project/modularity-layering.yaml` records all allowed import
  edges between subpackages (documented in the
  [modularity report](../_generated/project/modularity.md)). Any commit that adds or removes a
  cross-subpackage import must update that file in the same commit, or
  `tests/tier1/architecture/test_layering.py` will fail naming the unexpected import.
- **Number-stability golden tests.** Seven representative simulation walks check ionic current,
  conductance, transport numbers, electro-osmotic flow, and deposited charge against pinned
  reference values in `tests/tier2/data/number_stability.json`, keyed by mesh content hash. On a
  previously recorded mesh, values must agree to within 10⁻⁸ relative tolerance; on a new
  platform mesh, they must stay within the recorded cross-mesh spread (capped at 10⁻³), except
  on the pinned reference environment (`linux-x86_64/X86_V3`), where an unexpected mesh change
  fails immediately.

  A stability mismatch is always investigated rather than blindly re-pinned. Only after confirming
  a deliberate numerical fix (and updating the corresponding specification clause) are new pins
  recorded, by running the walks with `NANOPNP_RECORD_STABILITY=<dir>` set and merging with
  `uv run tests/tier2/data/merge_number_stability.py <dir> --replace`. To register a new platform
  mesh, pass `--entry <file>` with the record that a CI leg printed, and have it reviewed in the
  pull request.
