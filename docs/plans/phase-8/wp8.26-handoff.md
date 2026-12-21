# WP8.26 hand-off, items 12 and 13

- **Step:** Implement: items 1 to 13 are built and ticked; item 14, the digest, is next.
- **Done:** `5bfc77f` test: Meso's measures and walk for the outline editor and charge probe (WP8.26 item 12);
  `2f21a5e` test: Analysis's number boxes measured again after their width (WP8.26 item 12); `ef65e84` docs: tick
  WP8.26 item 12; `b71c8ae` docs: WP8.26's records, the ledger, the design rows, the changelog and the guides (WP8.26
  item 13); `12dcaa1` docs: tick WP8.26 item 13; `docs: WP8.26 hand-off, items 12 and 13` (this commit).
- **Measured:** the kit over Meso's 19 states, 5 min 49 s: K1 0 of 38 runs failing, K2 0 of 76, cut 0 of 76, K11
  met; K3 26 of 26 in each theme after the states file was mended (2 min 19 s); after the walk's fixes K1 0 of 8 and
  K2 0 of 16 over four states; Analysis's K2 and cut 0 of 80 each (2 min 58 s); K4 39 pass, 16 not applicable. The
  pore's project built into the shared cache (`<git dir>/wp8.08/pore-9e4dc0b6acdb`) in 3 min 46 s. Browser tests:
  `test_gui_views_map.py` 29 passed; `test_gui_meso.py` 28 passed twice on 4 workers after the re-aim (2 of 3 runs
  failed before); `test_gui_views_others.py` and `test_gui_analysis.py` passed; the fast static checks 41 passed;
  `records` 7 passed; `just docs` passed.
- **Decided:**
  - The helper ran the measures itself rather than handing back `RUN`, each run under 6 minutes, as WP8.25's did.
  - `charge-probed` probes at r = 3.75 nm, z = −1.88 nm, chosen from `ResidueCharges.probe` over the pore's charged
    residues: five residues of both signs with shares from 36 % to 1.6 %, a showcase for the digest.
  - The walk's two faults were fixed in the item, both older than WP8.26: the tooltip's Escape (`chrome.ts`, a
    capture listener that hides it without consuming Escape) and a number box's width, `calc(10ch + 1.2em + 10px)`.
  - VER-117 (k)'s flake was a stale aim, fixed in the test; the product's writes are already serialised.
  - `current.md` waits for the finish, as in WP8.23. `docs/guide/workbench.md` was also amended (Outline's *Undo*
    and *Redo* had moved off the form).
  - The digest's looks are in `wp8.26.json`: the probe's text crossed by a check's line, and the isolevel's line
    hidden under the outline at the model's own level.
- **Open:** None.
- **Next:** The main session lands these commits. The next helper (Opus 5.5 at high) starts `/np-implement wp 8.26`
  at item 14: run `uv run just web`, `npm ci` in `.claude/scripts/gui` if `node_modules` is absent there (axe-core),
  set `NANOPNP_CHROMIUM` to
  `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`, then read
  `.claude/skills/np-gui/publish.md` and build the digest on the topic `meso` from `outline-selected`,
  `outline-vertices`, `charge-probed` and `outline-edit` of `meso.states.json` (steps 1 to 6 and 9), and hand back
  `PUBLISH`.
