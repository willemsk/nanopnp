# WP8.23 hand-off, implement

- **Step:** implement; item 12, the measures, is built and its `RUN` handed back; the measures' record and K4's walk
  remain, then the tick. No PR is open for the package yet.
- **Done:**
  - `976e2a6` feat: the gallery's suite, kind, tab and fields, and three states measured (WP8.23 item 12)
  - this note, in `docs: WP8.23 hand-off, item 12's RUN`
- **Measured** (before the `RUN`, on `976e2a6`'s tree, in this container):
  - K1 and K2 over `plugin-suite`, `plugin-tab` and `plugin-menu` (`--state-ids`): K1 0 of 6 runs failing, K2 0 of
    12, K11 met, no page error.
  - K3 over `frame.states.json`'s keys: 28 of 28 key actions good in each theme, the six regions reached both ways
    (23 Tab and 25 Shift+Tab presses), every focus ringed and topmost.
  - Before the fix below, K3 found 26 of 28 in each theme: `row-menu` (the menu itself focused, no ring) and
    `level-up` (the measure's own gap).
  - `test_gui_frame.py` and the three `test_gui_views_*.py` files: 158 passed in 180 s (`-n 4 --dist load`).
  - The three fast static files: 38 passed in 32 s.
- **Decided:**
  - The gallery (`.claude/scripts/gui/gallery/gallery.py`, `index.js`, `gallery.svg`): suite `gallery` (Use, its
    own icon), kind `gallery:sample` (*Samples*, checked by `sample_checked`), tool `gallery:sample` holding
    `gallery.level` (slider), `.window` (range), `.tags` (multi), `.text` (code, 4 lines) and `.colour`, served by
    the reads `sample-form` and `samples` and the write `sample-set`; the bottom tab and view `gallery:samples`; the
    command `gallery:open-samples`, in the View menu and a sample's row menu.
  - `frame.states.json`: the server `plugin` (charged-tube) holds the three new states; the macro `sample` makes
    `first` (a write refused where it exists) and sets its level to 7. The keys' steps make `keyed` and reset its
    level and tags before each theme's run; eight actions follow the last `toggle-rail`: `suite-gallery`
    (Ctrl+Alt+7), `sample-tool`, `level-up`, `tag-pore`, `row-menu` (Shift+F10), `row-menu-run`, `bottom-tab`
    and `suite-back` again. `kit.cjs` gains their checks and `frameSnap().menu`.
  - Fault fixed (K3, 2.4.7 and 2.1.1 nearest): a row menu opened by Shift+F10 focused the menu, not an entry, so no
    ring showed; `Rail.tsx` now passes `autoFocus: "first"` when the key opened it. `test_gui_frame.py`'s plugin
    test asserts the focus is on *Clone…* and failed without the fix. The changelog says it.
  - The measure's gap: `kit.cjs:focusOf` read a slider's hidden input as covered; it now reads the ring on the
    thumb that React Aria marks `data-focus-visible`, as it reads a checkbox's on its label.
  - Looks for the walk and the digest: in Gallery, as in every suite, the tree lists every kind, and a molecular
    model selected there shows Molecular's tool; the colour's box writes `#2A78D6` in capitals.
  - In this container, `kit.cjs` needs `npm ci` in `.claude/scripts/gui` and `NODE_PATH=$(npm root -g)`.
- **Open:** none.
- **Next:**
  1. Read the `RUN`'s log, whose path the prompt gives, and the JSON files in `/home/user/nanopnp/.git/wp8.23/run/`
     (`frame`, `physics`, `continuum`, `molecular`, `meso`, `study`), the shots in `run/frame-shots/`.
  2. Fix any miss, or put it to the author (RUL-P7.1-8), measuring the fix again with `--state-ids`.
  3. Walk WCAG 2.2's 55 criteria over what WP8.23 changes into `docs/design/audit/wp8.23-criteria.md`, on
     `docs/design/audit/wp8.22-criteria.md`'s pattern, and write `docs/design/audit/wp8.23.json` on
     `wp8.22.json`'s, its `faults_fixed` naming `976e2a6`'s fix.
  4. Tick item 12 in its own commit and hand back `DONE` with `land: yes`.
