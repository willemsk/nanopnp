---
id: REV-12.01-1
title: "The number-stability walks fail on macOS and Windows until their records are folded in"
area: verification
severity: medium
status: fixed
ruling: 'none; a consequence of the re-pin of WP12.01 (RUL-12.01-9), recorded at its build, 30 December 2026. Owned by WP12.02'
---

# REV-12.01-1: seven stored walks hold one platform's numbers

Owner: WP12.02, the pore's averages and the reference files, which builds next in Phase 12.

VER-62 keys each walk's numbers by the mesh that deployed them, and macOS and Windows deploy other meshes than Linux.
WP12.01 moved every number, so its fold kept the mesh recorded in the reference environment, `linux-x86_64/X86_V3`, and
removed the others from `tests/tier2/data/number_stability.json`, whose numbers were the old solver's. A walk with one
recorded mesh has no tolerance for an unseen one, so VER-62's seven walks (examples 01, 02, 03 and 07, and both 2WCD
walks) fail on macOS and Windows: after each merge those that are not marked `nightly`, and every night the rest. No
pull request is stopped, because its checks run on Linux. VER-80's guard walks skip outside the reference environment.

The failure says nothing about the solver there. Until it is mended it hides a real fault of a walk on those platforms.

*Recommendation.* Read the records that the first failed run on each platform prints, and fold them in with
`uv run python tests/tier2/data/merge_number_stability.py --entry <record>`, as `docs/project/contributing.md` says.
Each mesh-moved tolerance is then derived again, and stays below 10⁻³ or the fold refuses it. The removed meshes of each
walk agreed with one another within 10⁻⁹, so a larger spread of the new ones would be a finding.

**Fixed** at WP12.02's item 14 (31 December 2026): the macOS and Windows records of `2wcd-charged`, `2wcd-shell` and
`example-07` are folded in, from run 52972013396. The other four walks deploy the reference mesh on every platform and
did not fail (the plan's Grounding, D1), so three walks were concerned, not seven. The new meshes agree with the pins
within 3.1 × 10⁻¹⁴, and each walk's tolerance for an unseen mesh is 10⁻⁸.
