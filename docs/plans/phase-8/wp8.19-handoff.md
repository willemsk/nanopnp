# WP8.19 hand-off, implement, item 50's fixes made, its second run on the card asked for

- **Step:** Implement, part 4 of the stack (D2), at item 50. Items 48, 49, 51, 52, 54, 57 and 58 are open.
- **Done:** four commits on `1b56aeb`: the ruling RUL-8.19-9; the redraw's fix; the instrument's corrections; this one.
  What was found, with every number, is in REV-258.
- **Measured** in software, median / 95th percentile: the charge map's redraw 85 / 98 ms, 131 / 979 before; the empty
  page's zoom 44.5 / 45.3 ms, the map's 43.7 / 45.0. With page and server on one core and the molecule refused its
  context, the redraw takes 175 / 271 ms, 281 / 328 before, so a card whose molecule loses its context again may miss.
- **Decided,** for every helper until part 4 ends: the author is away since the evening of 26 December and wrote: "I will
  go to bed now. Work autonomously. Take decisions using your best judgement, and in the long-term usability and
  maintainability of the program." The main session answers an `ASK`, recorded as its choice on that delegation, never as
  the author's ruling. Merging remains the author's alone.
- **Item 48:** the final audit at `1b56aeb` holds on every mark but one K3 action, Molecular's `residue` in the light
  theme, which held six times of six in `recheck/molecular-1` to `-3.json`. The fixes change only the order in which
  reads are answered. K3 and K11 were run again on them for Meso, Continuum, Analysis and Physics, and P1 for Meso: every
  one holds, so no states file need run again.
- **Scripts of the runs,** in `<git common dir>/wp8.19/`, untracked: `speed.sh` (item 49) passes over what has its
  result; `<result>.head` holds the commit measured.
- **The card:** three runs at most are left. `card/` and `card-run.log`, the first run's, stay as they are.
- **After item 50:** the six `open:` lines that name it (AR7, RUL-P8.1-5, RUL-P8.3-7, RUL-8.15-5, RUL-8.19-2, RUL-8.19-9).
- **Item 57:** `docs/project/speed-up.json` holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54): time
  `whole` again, or say that they cannot be compared.
- **Tools:** browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Run `uv run just web` after a change under
  `web/`.
- **Open:** nothing.
- **Next:**
  1. Read `<git common dir>/wp8.19/card-2/wp8.15-t4.json` and `card-run-2.log`.
     - `marks.control.zoom` over 33 ms: the zoom gates nothing and is reported beside it (RUL-P8.3-7).
     - `marks.redraw.beside_lost` 0: the redraw gates at 200 ms. Where it misses, each click's reads and long tasks in
       `raw.meso.redraw.steps` say whether the server or the page took the time.
     - `beside_lost` above 0: no measure, through Vulkan and OpenGL both. `graphics_said`, in `raw.meso` and
       `raw.meso-vulkan`, may say why the browser took the context.
  2. Write the numbers into REV-258, the phase plan's criterion 7 and item 50; tick item 50 where each line that gates
     holds.
  3. Tick item 48, then close item 54: fifteen rows of `docs/design/audit/wp8.19-criteria.md` read "awaits item 48":
     1.1.1, 1.3.1, 2.5.3, 3.3.2 and 4.1.2 (K1), 1.4.3, 1.4.11 and 2.5.8 (K2), 2.1.1, 2.1.2, 2.4.3, 2.4.7 and 2.4.11 (K3),
     2.5.7 (K11), 2.4.6 (`words`). Write each number, make the row `pass`, and correct the introduction's counts.
  4. Hand back item 49's `RUN` (`alone: yes`) of `speed.sh`, with nothing beside it.
