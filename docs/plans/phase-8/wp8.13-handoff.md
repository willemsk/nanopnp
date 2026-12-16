# WP8.13 hand-off, item 13's states and its RUN

- **Step:** Implement, item 13 (the measures) under way, unticked. Its Settings states are added and measured alone;
  the whole `RUN` of `render_workbench.py --kit` over the seven states files is handed back as `RUN`. No package PR is
  open yet: `finish.md` opens it at the package's end.
- **Done:** `ef08b43` fix: Settings' themes and store measured by the kit (WP8.13 item 13); this note.
  - `frame.states.json`: six states, `settings-modified` (*Modified only* on, significant figures set to 5),
    `settings-colours` (the system's choice), `theme-shipped` (light's read-only colours with *Duplicate this
    theme*), `theme-yours` (a copy of dark, its colour fields), `settings-store` and `store-ask` (*Remove every
    result…* asking), on four new servers `modified`, `themed-light`, `themed` and `stored` (state `solved`).
  - The `open-split` macro no longer clicks `.np-Row[data-item="continuum/charged-tube"]`: since item 9 Analysis
    holds no tool and its tree is WP8.12's results tree, so every frame state using the macro failed in the kit.
  - A state may name `theme`: `kit.cjs` and the boards shoot and measure it in that theme alone, since a chosen
    theme does not follow the browser's scheme (`render.md`, the states file's `about`).
  - `Settings.tsx`: *Colours* is a plain button, not a quiet one (K2's miss, below).
- **Measured:** `--kit --only k1,k2 --state-ids` over the six new states and `settings` at the landed head before
  the fix: K1 0 of 12 runs failing; K2 8 of 24 failing, all on *Colours* open under the pointer, its hover fill
  #f6f7f9 on #ffffff 1.07:1 (light) and #14171c on #1c2027 1.1:1 (dark) against 3:1. After the fix, the six new
  states: K1 0 of 10, K2 0 of 20, no page error, every request on the servers' origins. Smoke runs, K1 alone:
  `study.states.json` `overview` and `analysis.states.json` `map`, 0 of 2 each. `test_gui_frame.py -k "ver102_e or
  ver102_w or ver102_x or ver102_y"` with the browser required: 6 passed.
- **Decided:**
  - The guide's six pictures come from the `RUN`'s light shots, `<file>/shots/frame-<state>-light.png`: Molecular
    `protonation`, Meso `charge`, Continuum `mesh`, Physics `electrolyte`, Study `runs`, Analysis `map`, copied over
    `docs/guide/img/workbench-<suite>.png`; their alt texts are item 14's, with the guide.
  - On this host the pytest browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`;
    `kit.cjs` runs on Playwright's own browser. `.claude/scripts/gui` needs `npm ci` for axe-core.
- **Open:** None.
- **Next:** Read the `RUN`'s log (`/home/user/nanopnp/.git/wp8.13/run.log`) and each `<git common dir>/wp8.13/<file>.json`
  (`frame`, `molecular`, `meso`, `continuum`, `physics`, `study`, `analysis`): K1, K2, K3, K11, `page_errors`,
  `origins`. Fix a miss and measure it again with `--state-ids`, or hand back `ASK` (RUL-P7.1-8). Then walk K4, WCAG
  2.2's 55 A and AA criteria, over what WP8.13 changes (About's licence line, *Modified only*, the plugin's message
  `NoTools`, *Colours* and a user's theme, *The store* and its two questions) into
  `docs/design/audit/wp8.13-criteria.md`, as `wp8.22-criteria.md` does; copy the six pictures; write
  `docs/design/audit/wp8.13.json` in `wp8.22.json`'s form; commit, tick item 13 and hand back `land: yes`.
