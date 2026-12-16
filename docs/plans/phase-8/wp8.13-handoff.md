# WP8.13 hand-off, item 13 done

- **Step:** Implement. Item 13 (the measures) is done and ticked; item 14 (records) is next. No package PR is open yet:
  `finish.md` opens it at the package's end.
- **Done:**
  - `a7215d1` fix: Analysis's probe keys measured once the map's marks are read (WP8.13 item 13).
  - `51363eb` fix: Settings' new parts walked against WCAG 2.2 (WP8.13 item 13).
  - This step's records commit: `docs/design/audit/wp8.13.json`, `docs/design/audit/wp8.13-criteria.md`, the
    guide's six pictures (`docs/guide/img/workbench-<suite>.png`, the `RUN`'s light shots, now 1440 × 900 where they
    were 1280 × 800), item 13 ticked, and this note.
- **Measured:**
  - The `RUN` at `fef0841`, over 111 states in seven files: K1 0 of 220 runs failing; K2 0 of 440; K11 met in 7 of 7
    files; no page error.
  - K3 in the `RUN`: 136 of 137 in each theme. Analysis's probe checks raced the map's marks; after `a7215d1`, 14 of
    14 in each theme in 4 of 4 runs.
  - K4: 55 criteria, 36 pass, 0 fail, 19 not applicable (A 20/0/11, AA 16/0/8). The walk found five faults, fixed at
    `51363eb`: 2.4.3 twice, 3.3.1, 4.1.3 and 1.4.10.
  - After `51363eb`, 10 frame states (Settings and Help): K1 0 of 18, K2 0 of 36, K3 20 of 20 in each theme.
    `test_gui_frame.py -k "ver102_e or ver102_w or ver102_x or ver102_y or ver102_f or settings"` and
    `test_gui_frame_side.py`, with the browser required: 16 passed.
- **Decided:**
  - The 1.4.10 fix changes a layout older than WP8.13: below 600 px the settings and the help are one column, the
    sections' list above the section (`web/src/frame/frame.css`). The keys' table alone scrolls sideways at 320 px,
    as a table of two dimensions.
  - A colour box takes only hex digits and #, so the new refusal ("#12 is not a colour, so Accent keeps its own. Write
    # and six hex digits, such as #5b3fd6.") meets only a short colour.
  - The digest (item 15) carries one look: a user's own theme takes any colour typed, so it can fall under 4.5:1. The
    shipped themes are measured; a user's choice is not content the workbench delivers.
  - For item 14: `changelog.d/wp8.13.md` should name the five fixes a user sees: the focus after *Duplicate this
    theme* and after a store question, the colour box's refusal, the empty *Modified only* said, and the one-column
    settings and help below 600 px.
  - On this host the pytest browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`;
    `kit.cjs` runs on Playwright's own browser, and `.claude/scripts/gui` needs `npm ci` for axe-core.
- **Open:** None.
- **Next:** Begin item 14 in `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md`, starting with
  `docs/guide/workbench.md`. Give the six pictures their alt texts there; they now show the rebuilt workbench at
  1440 × 900 (Molecular `protonation`, Meso `charge`, Continuum `mesh`, Physics `electrolyte`, Study `runs`, Analysis
  `map`). Then write the other records the item lists and run `uv run just docs`.
