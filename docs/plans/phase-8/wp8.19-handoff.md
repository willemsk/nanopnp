# WP8.19 hand-off, implement, items 53, 55 and 56 done, item 48 to run on the final code

- **Step:** Implement, part 4 of the stack (D2). Items 53, 55 and 56 are ticked; no change that reaches the page is
  left to make unless a mark misses.
- **Done:** `533459c` fix: what the ledger's last walk found, and the walk's record (item 53); this commit.
- **Measured:** the audit at `3f070be`, 228 states: every mark holds but one K3 action, *route-back* in the
  light theme, which held three times of three at `d87e58d` with nothing beside it. The card's dry run at `533459c`
  passed in software: drag 28 ms, zoom 46 ms, redraw 1,091 ms at the 95th percentile; a check of the pack, no measure.
- **Decided,** for every helper until part 4 ends: the author is away since the evening of 26 December and wrote: "I will
  go to bed now. Work autonomously. Take decisions using your best judgement, and in the long-term usability and
  maintainability of the program." The main session answers an `ASK`, recorded as its choice on that delegation, never as
  the author's ruling. Merging remains the author's alone.
- **Scripts of the runs,** in `<git common dir>/wp8.19/`, untracked: `audit.sh` (item 48), `builds.sh` (done, `exit 0`),
  `speed.sh` (item 49). Each passes over what has its result; `<result>.head` holds the commit measured. `audit/` must be
  empty before item 48's run, for it holds a stopped run's files; `audit-3f070be/` stays as it is.
- **Item 50:** the author's words of 27 December (462 credits, no runtime active) allow it. The live run writes
  `<git common dir>/wp8.19/card/wp8.15-t4.json`, or `wp8.15-t4-failed.json` with its `failed_at`. A failure at `web`,
  `wheel`, `wheel-page`, `constraints`, `pack*`, `project-*`, `install*` or `login*` came before the session and spends no
  attempt; at `session`, `upload` or `exec`, or a `failed_at` inside `wp8.15-t4.json`, it is the second refusal, which
  REV-258 then holds (D3).
- **After item 50:** REV-258 and the five `open:` lines that name the item (AR7, RUL-P8.1-5, RUL-P8.3-7, RUL-8.15-5,
  RUL-8.19-2).
- **Item 57:** `docs/project/speed-up.json` holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54): time
  `whole` again, or say that they cannot be compared.
- **Tools:** browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Run `uv run just web` after a change under
  `web/`.
- **Open:** nothing.
- **Next:** Read the end of `<git common dir>/wp8.19/audit-run-final.log`: a line a states file, then `exit 0`.
  1. A failing mark is a fault (D6): fix it with its test. A K3 action that failed while something else ran is first
     measured again alone.
  2. Where every mark holds, tick item 48. Then close item 54: fifteen rows of `docs/design/audit/wp8.19-criteria.md` read
     "awaits item 48": 1.1.1, 1.3.1, 2.5.3, 3.3.2 and 4.1.2 (K1), 1.4.3, 1.4.11 and 2.5.8 (K2), 2.1.1, 2.1.2, 2.4.3, 2.4.7
     and 2.4.11 (K3), 2.5.7 (K11), 2.4.6 (`words`). Write each number, make the row `pass`, and correct the introduction's
     counts.
  3. Read the card's file, if it has run, and close item 50.
  4. Hand back item 49's `RUN` (`alone: yes`) of `speed.sh`, with nothing beside it.
