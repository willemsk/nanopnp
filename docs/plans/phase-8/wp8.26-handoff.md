# WP8.26 hand-off, item 14's cards

- **Step:** Implement. Items 1 to 13 are built and ticked. Item 14, round 2 of the `meso` digest, is built and
  committed under `docs/design/meso/round-2/`, and it is with the main session to publish (`PUBLISH`, steps 7 and 8).
- **Done:** `docs: WP8.26 hand-off, item 14's cards` (this commit), with round 2's `picks.json`, `digest.json` and
  the four light shots its cards show.
- **Measured:** `render_workbench.py --kit <r> --states <copy> --json --only k1 --shots <r>/shots` over a copy of
  `meso.states.json` that holds only `outline-edit`, `outline-selected`, `outline-vertices` and `charge-probed`, with
  the dock and keys on `edited` and no measures: 47 s, K1 0 of 8 runs failing, no page error or console entry.
  `digest.py build`: 10 cards (2 `feel`, 8 `detail`) over 4 of 8 shots, the dark shots `unjudged`.
- **Decided:**
  - Steps 2 and 6 (the Haiku describers and the crop check) were replaced by my own inspection of every shot, crop
    and thumbnail, because a helper starts no agents (as in WP8.25's round 2).
  - `earlier` is round 1's shots (`docs/design/meso/round-1/shots`). Four cards set round 1's region beside the new
    one: `vertex-tools`, `selection`, `isolevel-line` and `outline-form`.
  - The cards are `outline-editor` and `charge-probe` (feel); `vertex-tools` (D6, D8), `selection` (D2, D11),
    `isolevel-line` (D10, the measures' look), `outline-form` (D6's form order, D12's words), `label-cut`,
    `vertices-table` (D6, D7), `probe-mark` (D9, the measures' look) and `probe-residues` (D9).
  - Two findings came from picking. Neither is mended, and the author is asked on its card:
    - `outline-form`: during an edit, Outline's form puts the *Edit outline* section (the chosen vertex's r and z,
      *Discard edit*, *Save edit*) after *Layers* (`suites/meso.py`, the outline form's `sections()` list). At
      1440 × 900 it is out of sight until the form scrolls. Round 1 put it straight after *View*. The verdicts are
      `keep` or `change`.
    - `label-cut`: *Simplification* is cut short by its box in the form, which is 232 px wide. The check named
      `cut` measures values, not labels. The defect is older than WP8.26, since no commit of the package touches a
      form's width. The verdicts are `wrap it`, `mend it another way` and `leave it`.
  - The selected run is drawn filled in the outline's colour. At native size it is hard to tell apart from the other
    marks, so `selection` asks whether it reads.
  - The gallery to publish (`index.html`, `shots/`, `cards/`, plus `picks.json`) is copied to
    `<git common dir>/wp8.26/gallery/meso/`, because a helper's scratchpad is not the main session's.
- **Open:** None.
- **Next:** The main session lands this commit. It then publishes `<git common dir>/wp8.26/gallery/meso/` as round 2
  of the `meso` topic (`/np-gui publish` steps 7 and 8). It republishes to round 1's URL if one is known, and saves
  the URL as `<git common dir>/wp8.26/gallery/meso/url`. It then reads the marks (`/np-gui collect`). The next helper
  (Opus 5.5 at high) starts `/np-implement wp 8.26` at item 14's collect with those rows. It acts on them, mending
  `outline-form` or `label-cut` if the author asks, in `src/nanopnp/gui/workbench/suites/meso.py` or the form's
  stylesheet. It then ticks item 14.
