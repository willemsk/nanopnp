# WP7.01 hand-off, ship: the unseen meshes do not fold

## Step

Ship, §5 (drive to green), PR #684, head 2a5b6deb. The review is recorded. Item 10 (D9) is blocked on
a question for the author.

## Done

- 2a5b6deb docs: WP7.01 hand-off, ship (landed). This step committed nothing but this note; the golden
  `tests/tier2/data/number_stability.json` is unchanged.

## Measured

Full run 46636630533 on 88abf1f3: ubuntu 3.12/3.13/3.14 passed; windows 3.12/3.13/3.14 and macos 3.12/3.13
failed on an unseen mesh of `2wcd-charged`; macos 3.14 (142604814410) returned no log (HTTP 404) at 12:56Z.

`merge_number_stability.py --entry` (it takes a file path) refused the first record, windows py3.12:
"mesh 8a3b8c5f2e0a… drifts 1.179e-04 from the reference mesh, which argues a mesh-moved tolerance of
1.179e-03, above the ceiling 0.001". Every record drifts the same from the Linux pin b1b8e5089f7f:

- currents_A[Na+] 1.179e-4, conductance_S and current_A 1.075e-4, currents_A[Cl-] 9.684e-5, q_mesh_e
  about 5e-14 (the charge is the same; the solution moved).
- windows against macos: at most 9.3e-15 on every quantity, on two different mesh hashes.
- windows and macos against the walk's pin before item 7 (b35612ff~1, mesh cf215dadd492,
  currents_A[Na+] 0x1.19073ffca3447p-35): agree to about 1e-11.
- The CI logs show `netgen-mesher==6.2.2608` and `ngsolve==6.2.2608` on windows and macos, the versions
  `uv.lock` pins on all three platforms.

So under Netgen 6.2.2608, Linux moved 1.18e-4, the shift item 7's `--update` took (b35612ff), while
windows and macos still compute the pre-update numbers. D5's plan text says "`fold` refuses two over
10⁻⁴ apart". The 1.18e-4 shift is over that bound, and 10 × 1.18e-4 is over the 10⁻³ ceiling.

## Decided

Nothing. No tolerance, ceiling or safety factor was touched, and `--replace` and `--update` were not used.

## Open

The question for the author: the Linux pin of `2wcd-charged` (Netgen 6.2.2608) sits 1.18e-4 from
windows and macos, which agree with each other and with the pre-update pin to round-off. Item 10 needs
one of these: (a) find out why Linux's 6.2.2608 meshes `2wcd-charged` differently, and fix it or hold
the update (D6); (b) a ruling that changes D5/VER-62's ceiling or fold bound for this walk; (c) another
way the author names.

## Next (updated: the author chose "Find the cause on Linux", option (a))

The author's answer to the Open question is (a), unchanged: "Find the cause on Linux (Recommended)". A
`WORKER` for `np-builder` was handed back to compare the Linux 6.2.2608 mesh of `2wcd-charged` with the
pre-update mesh cf215dadd492. The next helper reads the worker's report, then decides: fix the cause
(a code fix goes to `np-builder`), or hold item 7's update (D6) and put the fall-back to the author. macos
3.14 (142604814410) was still in progress; check it with `gh api repos/willemsk/nanopnp/actions/jobs/142604814410`.
The earlier line follows. The main session puts the Open question to the author (`.claude/workflow/author.md`). The record files
are in the CI logs of run 46636630533: jobs 142604814470 (windows 3.12), 142604814328 and 142604814329
(windows 3.13, 3.14), 142604814495 and 142604814541 (macos 3.12, 3.13). Fetch them with
`gh api repos/willemsk/nanopnp/actions/jobs/<id>/logs`. On (a), an `np-builder` compares the
`2wcd-charged` mesh on linux-x86_64 under 6.2.2608 with the pre-update mesh cf215dadd492. Begin with the
element counts and the mesh hash inputs.
