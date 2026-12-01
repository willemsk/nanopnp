# WP7.01 hand-off, ship: fold the unseen meshes

## Step

Ship, §5 (drive to green), PR #684, head 88abf1f3. The review is recorded.

## Done

- 88abf1f3 docs: WP7.01 review recorded (landed). No commit this step but this note.

## Measured

Full run 46636630533 on 88abf1f3: ubuntu 3.12/3.13/3.14 passed; lint, docs and COMSOL comparison passed;
windows 3.12/3.13/3.14 and macos 3.12/3.13 failed on the unseen mesh of `2wcd-charged`; macos 3.14
(142604814410) was still running at 12:54Z, its log not yet readable.

## Decided

Windows py3.13 and py3.14 print identical values; windows py3.12 differs from them in the last bits (same
environment, same mesh). macos py3.12 and py3.13 print identical values. The fold takes each distinct
(environment, mesh, values) record, so windows gets two `--entry` records.

## Open

None.

## Next

`np-builder` folds the records below with
`uv run tests/tier2/data/merge_number_stability.py --entry '<json>'` (one call per record), commits, and
hands back with `land: yes`. Then a fresh np-shipper reads macos 3.14's (142604814410) record from the
rerun, re-dispatches `ci.yml` with `full: true` once on the new head, and on a pass with the PR's checks:
ticks item 10, sets RUL-7.01-3's `holds` to `spent`, drops the "draft until the three platforms pass"
wording from `docs/plans/phase-7/current.md` and the PR's In brief, lifts the draft
(`gh api -X POST repos/willemsk/nanopnp/pulls/684/ccr/ready_for_review`), commits with `land: yes`, and
reports (§6; tag v0.8.0-alpha.1).

Records (walk `2wcd-charged`, schema `nanopnp/golden/stability/v0.5`; the mesh hash is that of the
unseen mesh):

- win32-AMD64/X86_V3, mesh 8a3b8c5f2e0ac9842b660f37e4eeda3de77cb8883373b90c1dcbf7b502b866d7, py3.12:
  conductance_S 0x1.5b39932b3be0fp-30, current_A 0x1.15c7a8ef631a6p-34, currents_A[Cl-]
  0x1.128811e22625ap-35, currents_A[Na+] 0x1.19073ffca00f1p-35, q_mesh_e -0x1.dffffffffff88p+5.
- win32-AMD64/X86_V3, same mesh, py3.13 and py3.14: conductance_S 0x1.5b39932b3bdc4p-30, current_A
  0x1.15c7a8ef6316ap-34, currents_A[Cl-] 0x1.128811e22625cp-35, currents_A[Na+] 0x1.19073ffca0078p-35,
  q_mesh_e -0x1.dffffffffff78p+5.
- darwin-arm64/ASIMDDP, mesh 6dd72da1143047bada313330ee97438e4788d1c8cd3be52e7f1f0eabca805cec, py3.12 and
  py3.13: conductance_S 0x1.5b39932b3bde0p-30, current_A 0x1.15c7a8ef63180p-34, currents_A[Cl-]
  0x1.128811e22623dp-35, currents_A[Na+] 0x1.19073ffca00c3p-35, q_mesh_e -0x1.dffffffffffaap+5.

The CI logs are the source: jobs 142604814470, 142604814328, 142604814329, 142604814495, 142604814541 of
run 46636630533. Macos py3.14's record, if it differs, is folded by the next failing run's message.
