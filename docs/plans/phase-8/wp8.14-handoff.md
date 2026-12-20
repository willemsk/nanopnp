# WP8.14 hand-off, implement item 22

- **Step:** Implement. Items 1 to 22 are built and ticked; item 23 (the digest) is next and last.
  No package PR is open yet: `finish.md` opens it after item 23.
- **Done:** `d3ac0d8` item 22, the records (the ledger's 4.1-1 to 4.1-7, 4.1-9 and 4.1-10 fixed; REV-243 and
  REV-265 fixed, REV-240, REV-242 and REV-274 fixed in part; `changelog.d/wp8.14.md`; the workbench, structures,
  charge, plugins and running guides; the knowledge note
  `knowledge/07-software-stack/the-structures-layers-and-moleculars-second-pass.md` with its log line;
  `current.md`); `0c22213` its tick; and this note.
- **Measured:** `uv run just docs` passes (0 broken paths, 0 user-docs findings, strict build); `pytest -m records`
  6 passed; the knowledge, ledger and written-architecture tests 27 passed; the fast static Tier 1 checks 38 passed
  in 31 s.
- **Decided:**
  - The running guide's `nanopnp project` row gains `fetch`, a fifth guide beyond the four item 22 names.
  - The branch is 17 commits behind `main` (the bibliography waves). `git merge-tree` of `origin/main` and this
    head reports no conflict, though `main` also edits `docs/guide/charge.md` and `docs/guide/structures.md`.
- **Open:** none.
- **Next:** the main session lands these commits with `--onto-main`. The next helper, on Opus 5.5 at high, resumes
  with `/np-implement wp 8.14` at item 23: it reads `.claude/skills/np-gui/SKILL.md`, `render.md` and `publish.md`,
  renders the seven new states of `molecular.states.json` and `meso.states.json` (the audit's `about` in
  `docs/design/audit/wp8.14.json` names them; the host runs the kit with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
  after `npm ci` in `.claude/scripts/gui/`, and the whole pore is cached at `<git common dir>/wp8.08/pore-9e4dc0b6acdb`,
  its build otherwise 190 s, so a render over 4 minutes is a `RUN` hand-back), and
  builds the next round of the `molecular` topic (`docs/design/molecular/round-2/` holds the last), with a card for
  each of the audit's two `looks`. It hands back `WORKER` for the describers and `PUBLISH` once step 9 is committed.
