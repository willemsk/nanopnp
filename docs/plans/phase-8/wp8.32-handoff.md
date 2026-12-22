# WP8.32 hand-off, the digest and the pull request

- **Step:** Implement, its last: items 1 to 11 are ticked, and item 12's digest is built and waits for its marks.
- **Done:** The branch is rebased on `main` at `a274b7d`; `fda56f1` makes the Library's *Use* refuse a study file that
  is not UTF-8, as `main` now does. Before it, `04d88be` item 10; `34a7a57` and `58f7750` item 11, the guides, then the
  kit's states and the faults it found; the digest's second round in `docs/design/library/round-2/`; the audit in
  `docs/design/audit/wp8.32.json` and `wp8.32-criteria.md`; the plans' and `current.md`'s status, *built*.
- **Measured:** Before the rebase, the whole browser suite passed, 362 tests in 14 min 39 s. The tier 1 workbench
  tests and `test_project_library.py`: 568 passed; the `records` tests: 14 passed; `just docs` built. The kit's K1, K2
  and `cut` found nothing in every state run, K3 passed on seven files in both themes, and K11 is met. Not run here:
  the push gate.
- **Decided:** The author's ruling on the digest and the order after it stands in the plan, before *Work items*. Beside
  it:
  - The six cards are the project tree, the map, the Library's table, the *Change…* window, the ladder's note and a
    run out of date. Every other light shot stands under a card or is listed with its reason, the dark ones together.
  - The WCAG walk (K4) was added to the item, which the plan did not name, because criterion 4 asks it of each package.
- **Open:**
  - **Before the merge:** K1, K2 and `cut` over Molecular's other 17 states, whose run was stopped to hand back
    sooner. Only `new-model` was read. Run `render_workbench.py --kit <r> --states <copy> --json --only k1,k2,cut
    --shots <r>/shots`, the copy without `measures` and without the servers that name a `fixture`, then correct
    `wp8.32.json` and the line on it in `wp8.32-criteria.md`.
  - `Project.studies.clone` sets the copied sweep's base to the copy, also where the source's sweep varies another case.
    `main` now refuses such a turn in `write_sweep` ("not the study"). Neither side says what a clone does there.
  - No URL of the library's round 1 page was found in the records, so the round publishes as a page of its own.
  - *Back* returns to the suite, study, item and tool, not to the project map: after a cell opened from the map it
    lands on the study's *Overview*.
  - The shared note's "3 finished runs" counts a sweep's points, where the tree and the map count the study's own runs.
  - Analysis' narrow tree squeezes the names of runs. The word *out of date* in the *Runs* table has no colour. Meso's
    forms carry no fork note. The Library's *Updates* has no shot; VER-120 (e) reads it.
  - Two `test_ver56_…` tests in `tests/tier1/physics/test_model_interface.py` differ in the last digits on this host,
    on `main` too, unless `OMP_NUM_THREADS=1` is set, with which they pass.
  - Browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`; the kit also needs
    `NODE_PATH=/opt/node22/lib/node_modules` and `npm ci` in `.claude/scripts/gui`.
- **Next:** Two parts, the first now and the second when the author has marked the cards.
  1. `/np-ship wp 8.32`: the review and CI go ahead on the pull request the main session opens from `np-pr-title` and
     `np-pr.md`. Do not merge.
  2. Hand back `MARKS` for the topic `library`, round 2, with `docs/design/library/round-2/digest.json` and the
     published URL. Apply the marks (`.claude/skills/np-gui/collect.md`), tick item 12, set both **Status** lines and
     the phase plan's WP8.32 entry to *Delivered*, move WP8.32 in the phase plan's and `current.md`'s lists, and bring
     the pull request's body up to date, before the merge.
