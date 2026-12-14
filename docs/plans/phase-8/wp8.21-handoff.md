# WP8.21 hand-off

**Step:** implement, item 12 done and ticked; item 13 (the records) is next.

**Done:**
- `2cedc60c` fix: a table's head keeps its focus in view, and a copy is said (WP8.21 item 12).
- `3d020b1c` chore: WP8.21's marks and the criteria's walk (WP8.21 item 12).
- `bf1c5310` docs: WP8.21 item 12 ticked.

**Measured** (the `RUN` at `07a1eedc`, `<git common dir>/wp8.21/kit/`; the reruns in the scratchpad):
- The marks as `docs/design/audit/wp8.21.json` holds them: K1 0 of 222, K2 0 of 444, K3 154 of 154 in each
  theme; C3's hover 20 of 20 shown, relative error 0.
- After `2cedc60c`, K3 and K11 (`--only k3,k11`) over Molecular and Study: 22 of 22 in each theme, the regions met;
  K11 (`--only k11`) over views, Continuum, Physics and Meso: met.
- `test_gui_views_linked.py`, `test_gui_views_others.py`, `test_gui_views_map.py`, `test_gui_study.py` and
  `test_gui_molecular.py` with the browser required, `-n 4 --dist load`: 102 passed, 1 failed in 216 s. The fast
  static Tier 1 checks: 38 passed in 47 s.
- The failure is VER-106 (m), `test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut`,
  `front["ahead"]` 7 where 0 is asserted. It fails at the base `07a1eedc` too (the front end built from it), so
  `2cedc60c` did not cause it. Results by run: the whole file failed 2 of 2 times (170 s each); (m) alone passed 2 of 2;
  (m) after (e), (f) or (h), four runs side by side, failed 3 of 3; after (g), passed; (e) then (m) run serially passed
  once. Tests (e), (f) and (h) each leave a residue picked (`I:110` after (e)).

**Decided:**
- A strip's `separator` is a static rule in a `toolbar`. K11 now counts only the dock's separators (`kit.cjs`'s
  `dockAria`). This fixes the measure; nothing in the product changed.
- *Copied*, or the refusal, is said by a polite `status` in the view (`chrome.ts`'s `sayCopied`). The tooltip still
  shows it.
- An inverted colour range ("100" typed in *Colours from* over "49.97" mV in *Colours to*) is taken as typed: the
  bar's ends are reversed and the map is drawn in one colour. It fails no criterion, so it goes to the digest's cards
  (item 14) for the author rather than to a fix; WB-111 does not say what an inverted range draws.

**Open:** none.

**Next:** item 13, the records, in `docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md` (the ledger,
REV-8.06-2 and REV-8.07-1, `changelog.d/`, `docs/guide/plugins.md`, the knowledge note, `current.md`). Begin by
reading the plan's item 13 and the outcomes of items 5 to 9, which name the facts the note and the changelog carry.
Put in the knowledge note that Chromium does not scroll a focused button in a `position: sticky` table head into
view along the row (`table/view.ts`'s `focusin`). Before the ship, VER-106 (m) needs a look: CI runs it after (e),
(f) and (h), where it fails here. Run `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_molecular.py -k
"ver106_e or ver106_m"` and compare `front` with the picked residue's atoms. The likely causes are that Mol*'s picked
residue is drawn without the clip, or that the pick buffer is older than the clip. On a fresh worktree, first run
`uv run just web` and `(cd .claude/scripts/gui && npm ci)`. Run the kit with `NODE_PATH=/opt/node22/lib/node_modules`
and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Model: Opus 5.5 at high effort (the
build role).
