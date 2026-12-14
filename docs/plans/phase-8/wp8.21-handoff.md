# WP8.21 hand-off

**Step:** implement, item 13 done and ticked; item 14 (the digest) is next, and VER-106 (m) still fails after (e).

**Done:**
- `9a0c02a9` docs: WP8.21's records: the ledger's lines, two review items, the changelog, the plugin guide and a
  knowledge note (WP8.21 item 13).
- `9c125370` docs: WP8.21 item 13 ticked.

**Measured** (VER-106 (m), `NANOPNP_REQUIRE_BROWSER=1`, Chromium 1243 at `/opt/pw-browsers/`):
- `-k "ver106_e or ver106_m" -p no:randomly`, about 36 s a run: (m) failed 5 of 21 runs at the base; the whole file,
  about 163 s, failed (m) 2 of 2 times with the two trial fixes below.
- In a failing run `front` is `{picks: 16, ahead: 7}`: one atom each of `F:100`, `E:112`, `D:117`, `C:110`, `B:111`,
  `B:128` and `A:110`, Mol* objects 18 to 23 (chains A to F), standing 6 to 36 Å on the camera's side of the cut,
  at canvas points between (67, 221) and (361, 341) px. None is the picked `I:110`. A passing run gives
  `{picks: 19, ahead: 0}`.
- The canvas's ink (pixels sampled every 2 px, over 60 from the background) is 5429 in failing and passing runs alike,
  before and after a forced frame; the drawing shows the cut, and only Mol*'s pick reads the atoms in front of it.
- In a failing run, `canvas3d.requestDraw()` from the test, 500 ms and `still()` made `front` read `{19, 0}`.

**Decided:**
- Ruled out as the whole cause: the age of Mol*'s pick buffer and the view's cache of `front`. Marking the buffer
  stale after every `didDraw` (`setProps({pickPadding: p ± 1}, true)`, which runs `PickHelper.update()` and sets its
  `dirty`) failed 1 of 8 pair runs and the whole file; with `frontNow` computing on every probe as well, the whole file
  still failed. One more requested frame at the end of `show()` failed 2 of 3 pair runs. Every trial was reverted; the tree is clean at `9c125370`.
- The records' commit also points `.claude/agents/gui-reviewer.md`'s WB-85 rule at a finding, as REV-8.06-2 is fixed.

**Open:** none.

**Next:** item 14, the digest: read `.claude/skills/np-gui/publish.md` and `render.md`, and render from the kit's `RUN`
at `<git common dir>/wp8.21/kit/` or a new `RUN`. Pick cards from D1 to D10 and the inverted range (item 12's
Outcome), build, commit under `docs/design/wp8.21/round-1/`, and hand back `PUBLISH`. VER-106 (m) blocks a green CI
(task 22); an `np-builder` can take it in parallel. Its next experiment is to log, in `molecule/view.ts`'s `front`,
which Mol* render objects (`found.id.objectId`) carry the clip's values when the 7 atoms are read, against a frame
after `requestDraw`. The leading guess is that the pick pass draws chains A to F with a program that lacks the clip,
such as a pick variant compiled before the clip's define, until a frame drawn for a change (`Pn` in `Canvas3D`'s
`render`) sets it. A fix that asks a frame once the scene has stood still, such as one `requestDraw` 250 ms after the
last `didDraw` following `show()`, would also mend Mol*'s hover. To reproduce, run `uv run just web` and `NANOPNP_REQUIRE_BROWSER=1
NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome uv run pytest tests/tier1/test_gui_molecular.py -k
"ver106_e or ver106_m" -p no:randomly` several times, about a quarter failing, or the whole file, which fails every time.
Model: Opus 5.5 at high effort (the build role).
