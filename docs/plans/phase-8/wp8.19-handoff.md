# WP8.19 hand-off, implement, items 53, 55 and 56 out as workers, item 54 walked, item 48 running

- **Step:** Implement, part 4 of the stack (D2). No box is ticked by this step.
- **Done:** `b878791` docs: REV-p1058-1's verdict; `d397220` fix: the eight faults that the criteria's walk found, with
  `docs/design/audit/wp8.19-criteria.md` (item 54); this commit.
- **Measured:** 102 states at three sizes and under text spacing, one theme. No page wider than its window.
- **Decided,** for every helper until part 4 ends: the author is away since the evening of 26 December and wrote: "I will
  go to bed now. Work autonomously. Take decisions using your best judgement, and in the long-term usability and
  maintainability of the program." The main session answers an `ASK`, recorded as its choice on that delegation, never as
  the author's ruling. Merging remains the author's alone.
- **Out as workers** (their prompts in `<git common dir>/wp8.19/prompts/`): item 53's four write `<git common dir>/wp8.19/ledger/<k>.md`; items 55 and 56 commit. Then:
  - Item 53: read each verdict that is not `holds`, join the four into `docs/design/audit/wp8.19-ledger.md` in the form of
    `wp8.16-ledger.md`, and bring the status line of `docs/plans/phase-8/audit-ledger.md` up to date.
  - Item 55: ticked once REV-8.15-2 alone is `open`. It waits for the card's measure.
  - Item 56: what waits is WP8.19's delivered entry in the phase plan and the card's `open:` lines (RUL-8.19-2,
    RUL-8.15-5).
- **Item 54 waits** for item 48's numbers. Fifteen rows read "awaits item 48": 1.1.1, 1.3.1, 2.5.3, 3.3.2 and 4.1.2
  (K1), 1.4.3, 1.4.11 and 2.5.8 (K2), 2.1.1, 2.1.2, 2.4.3, 2.4.7 and 2.4.11 (K3), 2.5.7 (K11), 2.4.6 (`words`). Write
  each number, make the row `pass`, and correct the introduction's counts.
- **Scripts of the runs,** in `<git common dir>/wp8.19/`, untracked: `audit.sh` (item 48), `builds.sh`, `speed.sh` (item
  49). Each passes over what has its result. `<result>.head` holds the commit measured.
- **Item 49:** `RUN` (`alone: yes`) of `speed.sh`, once `builds.sh` has ended with `exit 0` and nothing else runs.
- **Item 50:** no `ASK`: the author's words on Colab of 27 December (462 credits, no runtime active) allow it. `RUN` of
  `.claude/scripts/gui/colab.sh --workbench <out>`, once, after `builds.sh`, its dry run (`NANOPNP_COLAB_DRY=1`) first. No
  poll is needed: one kernel call of at most 900 s holds the runtime.
- **Items 57 and 58:** the guide's pictures of Analysis, Continuum and Meso show the map's earlier column.
  `docs/project/speed-up.json` holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54): time `whole` again
  or say that they cannot be compared. The changelog note also names `state.get` by project, `state.shared`, a field's
  `lists`, a line's `label`, item 59's two fixes, and item 54's fixes on narrow pages.
- **Tools:** browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Run `uv run just web` after a change under
  `web/`.
- **Open:** nothing.
- **Next:** Read the end of `<git common dir>/wp8.19/audit-run.log`: a line for each states file, then `exit 0` twice, for
  the audit and for the builds.
  1. A failing mark is a fault (D6): fix it with its test. A K3 action that failed while the machine was shared is first
     run again alone.
  2. The results are of `3f070be`. `d397220` changes the frame, every form's choices, the plots and the settings, so it
     reaches every states file. After the last fix, move `wp8.19/audit/` aside and hand back the same `RUN` once more, on
     the new head.
  3. Where every mark holds there, tick item 48, close item 54, and hand back item 49's `RUN`.
