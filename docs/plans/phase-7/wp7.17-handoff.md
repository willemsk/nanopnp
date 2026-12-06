# WP7.17 hand-off

**Step.** Implement, item 1 done; item 2's runs handed back as one `RUN` (Opus 5.5 at high). No pull request
exists yet: the branch restarted from `origin/main`, and its first land takes `--lease 2d5a58f9`.

**Done.**

- `feat: the comparison with the paper, its readers, bands, cases and record (WP7.17 item 1)`.
- `docs: WP7.17 hand-off, item 1 done and the comparison's runs handed back`: item 1 ticked with its Outcome; this
  note.

**Measured.**

- Plan, before the build: 1 session, 3 sub-agents, 1.1 agent hours, 5 touches; claude-fable-5-2 0.08 M out, 9 M
  cached, claude-opus-5-5 0.08 M out, 9 M cached.
- `nanopnp sweep plan` of the close sweep, the relabelled bundle: 11.5 s, 27 points in five waves.
- The timing run's four solved points against the paper's current: 0.1, 0.9, 1.1 and 0.3 %.

**Decided.**

- `G=$(git rev-parse --absolute-git-dir)/wp7.17`. The reference folder is `$G/reference`: four links into
  `will2018-data` and the 50 frames extracted from the `7z` archive. `$G/cases` holds the four files `paper cases`
  writes and the relabelled bundle; frame 0 matches the PDB's 3,432 residues, chain and residue name.
- The runs are `$G/close-runs.sh`, untracked: `paper cases`, then plan, run and collect of each sweep into
  `$G/sweeps/close` and `$G/sweeps/generated` (`--directory`), then `paper bar` into `$G/bar.json`. A step's
  output is `$G/<label>.log`; a `TIMED` line a step goes to the run's log.
- The record's rows are sorted by salt, then bias; the figure's lower row is each current over the paper's, less one.

**Open.** None.

**Next.** Read the `RUN`'s log, given in the prompt, and its `TIMED` lines; a step whose status is not 0 is read in
`$G/<label>.log`. Then write the record and the figure, from the worktree:

```bash
G=$(git rev-parse --absolute-git-dir)/wp7.17
NANOPNP_REFERENCE_DATA=$G/reference uv run python -m nanopnp.validation.paper table \
  --sweep "$G/sweeps/close" --generated "$G/sweeps/generated" --bar "$G/bar.json" --markdown "$G/table.md"
```

Read `docs/project/paper-comparison.svg` (render a PNG to look) and `$G/table.md`, tick item 2 with an Outcome that
names its machine seconds and any row over 20 %, and go on to item 3.
