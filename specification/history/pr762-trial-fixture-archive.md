---
type: Ruling Record
title: "8.2 p762: The GUI trial's solved fixture, archived, agreed 6 December 2026"
description: "Records the author's rulings at the chore of pull request 762: the GUI trial's solved fixture is kept as an archive in a draft GitHub release, which a trial's fixture script fetches and checks instead of solving; and a workflow dispatched by hand solves and publishes the archive, as a cloud session cannot write a release."
---

#### 8.2 p762: The GUI trial's solved fixture, archived, agreed 6 December 2026

The author's rulings on 6 December 2026, given at `/np-chore` on branch `ccr-8833dcd8-ympyf1`, in the
session that had carried WP8.02. Each GUI trial of Phase 8 needs the solved 2WCD fixture, and its solve took 36
minutes in a cloud session; the solve lived only in that session's container. A walk on a copy of the solved
store read every stage from it in 1 second and wrote the same fields files, byte for byte, in under a minute, so
the archive holds the store and the prepared structure, and the walk decides what is read and what is solved
again. Asked where the archive is kept, the repository being public and a session tagging nothing (§8.4.1), the
author chose a draft release. The first upload was then refused: a cloud session may read a release but not
create one or add an asset to it. Asked who publishes the archive, the author chose a workflow started by hand.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p762-1 | **The GUI trial's solved fixture is kept as an archive, `trial-fixture-<key>.tar.gz`, in the draft release "trial fixtures"**, its key a hash of the two case files, the PDB file and `prepare.py`. `.claude/scripts/gui/fixture.sh` fetches it where the fixture holds no store, checks it against the SHA-256 digest GitHub records, and solves where none is found or the digest differs | A draft release makes no tag and is not public; fetching needs a GitHub login with push access, since GitHub lists a draft release to no other login; the author's sessions have one, and any other solves. A stage whose key the program has moved is solved again by the walk; the archive's `fixture.json` names the version that made it. Editing the trial's case moves the key, so the next trial solves | None: the script, at this chore |
| RUL-p762-2 | **A workflow dispatched by hand, `.github/workflows/trial-fixture.yml`, solves the fixture on a runner and publishes its archive**, with `contents: write` on its one job | The author starts it from the Actions tab once after this chore merges, then where the case changes or the program moves a stage's key; a session that finds no archive solves for itself meanwhile | None: the workflow, at this chore |
