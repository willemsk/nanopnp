# WP8.09 hand-off

**Step**: implement, item 11: its records and its digest committed, its publish the main session's (`PUBLISH`).
Item 11 is not ticked.

**Done**

- `342f979c` docs: the records of WP8.09: guide, QR-16's row and NOTE, changelog, knowledge, review items (WP8.09
  item 11)
- `1c175364` chore: Meso's deployed state waits for its drawing (WP8.09 item 11)
- `ed4f278e` docs: the digest of WP8.09, round 1 (WP8.09 item 11)

**Measured**

- The digest's shots, `kit.cjs --phase frame --only k1` over `meso.states.json` in four batches of states (each a
  filtered copy of the file): 30 runs, 0 failing, 0 page errors; 55 s, 124 s for two batches, 24 s.
- The *before*, today's Meso on a copy of `.git/wp8.08/pore` (`.git/wp8.09/classic.py`, into `.git/wp8.09/classic/`):
  7 of 8 shots in 122 s, 1280 × 800, light; `charge-subunit` did not load and left the index.
- The deployed charge drawn directly on a copy of the pore's project: 2.2 s.
- `uv run just docs`: exit 0.

**Decided**

- The digest is the topic `meso`, round 1, no URL yet. Built into `<s>/gallery/meso/` (`<s>` =
  `/tmp/claude-0/s/575269441776/scratchpad`); its picks are `docs/design/meso/round-1/picks.json`, whose `earlier`
  names `/home/user/nanopnp/.git/wp8.09/classic/index.json` (a worktree's `.git` is a file).
- `kit.cjs --shots` rewrites `index.json` with the last run's shots alone: the index was rebuilt from the PNGs.
- The crops were checked by eye (a helper has no agent tool).
- The Status lines, the phase plan's WP8.09 line and the stream's `current.md` wait for item 12, as WP8.08's did.
- Seen and not fixed, for item 12 (a small finding each, fixed by the package): while the deployed charge draws, the
  map says "The deployed charge is read from the charge's run record. Build the charge map to write one." though the
  record exists (`plane.py:NO_DEPLOYED`; `meso.py` passes `deployed=model.elements()` alone), and that note runs
  across the colour bar's column; the molecule opens small in its view, where today's fills its column (card
  `molecule`).

**Open**

None put to the author.

**Next**

The prompt gives the published page's URL. Add to item 11's Outcome in `docs/plans/phase-8/wp8.09-meso.md` "The main
session published it, round 1 with the `db` capability, at <url>.", tick item 11 in its own commit, then start item 12
by handing back `MARKS` with `url:` that URL, `topic: meso`, `round: 1`, `digest: docs/design/meso/round-1/digest.json`.
First command: `git log --oneline -5`.
