# WP8.16: hand-off

**Step:** Implement, part 4. Every item but 28 is done. The digest's first round is built and waits to be published and
marked.

**Done:**

- `84863a5` docs: every screen's keys measured, the last checkpoint (item 26)
- `88c6e8a` docs: WP8.16's records, its review items closed or carried (item 27)
- `docs: WP8.16 hand-off, the digest's first round`: `docs/design/polish/round-1/`, the plan's Outcome and this note

**Measured:**

- Study's walk of the regions takes 67 presses forward and 72 back in both themes, and Meso's 61 and 62, on `85f8d7c`.
- The static Tier 1 checks: 38 passed. The `records` tests: 14 passed. `just docs` passed on item 27's tree.
- The digest: 15 cards (3 feel, 12 detail) from 30 shots of `88c6e8a`, with no page error. The earlier pictures are of
  `35e8e8b`, the commit of `main` that part 1 was built on.

**Decided:**

- REV-8.15-2 stays open for WP8.19. Its fix is built, but the big project was not measured again.
- No Haiku describer ran for the digest, because a builder may start `np-surveyor` alone. The builder read every shot
  and crop instead.

**Open:** Facts, no ruling:

- **A difference's colours.** They were blue to red about zero and are now viridis in the digest's example (the plan's
  Outcome). The card `difference` asks. If the author marks it `change`, centre an untyped difference on zero in
  `scenes.py:difference` and `api/project/exports.py:_map`, with a test under VER-125 (d) and a line in WB-53.
- **Record's rows.** The card `record` shows Protonation's list, whose rows *chains, A: A* say little.
- `pdflatex` is not installed, so no table copied as LaTeX was compiled. The pull request is to say it.
- REV-p1058-1's comparison of cost and findings is the ship's. REV-8.16-2 (Phase 8's) and REV-8.16-3 (a chore's) stay
  open.
- Part 4 lies behind `main`, as the whole stack does. `stack.md` (*Updating the stack*) says how it is brought up.

**Next:**

1. The main session lands, publishes the page and tells the author.
2. Once the author has marked it, a fresh helper hands back `MARKS` for the topic `polish`, round 1, and goes on with
   `/np-gui collect` step 2. It fixes what is marked `change`, and builds a round 2 only where a fix needs the author's
   eye. `<git dir>/wp8.16/digest/` holds `render.py`, which renders the cards' states
   (`python3 render.py <tree> <out> after [<suites>]`, after `npm ci` in `.claude/scripts/gui/` and `uv run just web`),
   `mk.py`, which writes the picks, and the round's render.
3. Then finish the package: tick item 28; set the plan's status line to `delivered`, dropping the awaited marks, and
   `docs/plans/phase-8/current.md`'s from *built*; run the static Tier 1 checks; write part 4's pull request to
   `np-pr-title`, `np-pr.md` and `np-pr-base` (`claude/happy-thompson-86we2s-part3`), with the chain above its In brief;
   and hand back `DONE` with `land: yes`. The phase plan's entry already reads *Delivered*.

A later fix of the page or the server is measured by `bash "$(git rev-parse --git-common-dir)/wp8.16/audit26.sh"
<chunks>`, such as `molecular-2,study-keys`, on a clean tree. The results' folder is named by the trees of `web` and
`src`, so set `NEW` in `write26.py` to a new one.

How to work, learned here:

- For `tests/gui/` set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` and `NANOPNP_REQUIRE_BROWSER=1`, or a
  run that skips all reads as a pass. For the kit set `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)`.
- Record answers with `OMP_NUM_THREADS` and its like unset, and put back each file whose words did not change; but keep
  `gallery/solved` and `analysis/solved` whole or not at all.
- Commit in a call of its own, after `uv run ruff check .`: the hook refuses the whole call.
