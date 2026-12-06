# WP8.02 hand-off

**Step.** Implement: items 1 to 8 of [the plan](wp8.02-the-alternative-measured.md) are ticked; item 9's report,
renders and docs build are done, and its page waits on the publish, handed back `BLOCKED` to the main session,
which holds the Artifact tool this helper lacks (as WP8.01's item 11).

**Done.**

- `d6e6a8c docs: WP8.02 items 6 and 7 measured again on c3103a8`: the three result files replaced, items 6 and
  7's Outcomes rewritten.
- `docs: WP8.02 hand-off, implement item 9 blocked`: `docs/design/trial/map-report.md`, `map-renders/` (six
  PNGs and `index.json`), item 9's Outcome without its tick, and this note.

**Measured.**

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 6 M cached,
  claude-opus-5-5 0.03 M out, 4 M cached.
- Implement, items 1 to 5: 1 session, 2 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.10 M out,
  16 M cached.
- Reading before the first edit: item 1's helper 9,129 words; items 2 to 5's helper 4,655 words.
- The runs again on `c3103a8`: both container runs and the T4's exit 0, the same marks met and missed; the T4
  0.00 compute units (599.81 before and after), `frames.cjs` 249.8 s.
- `uv run just docs`: exit 0, 9.2 s build.
- The gallery: 26 MB, the digest's 3 picks and the static build of 25 MB.

**Decided.**

- The renders are named `<route>-map-and-cut-in-two-groups-<theme>.png`, as the three routes' shots share a name.
- The digest has three picks, one a route, each standing for its two themes and linking the page
  (`live: static/index.html`); its verdicts are `prefer`, `borrow` and `reject`, input to D9's round at the ship.
- The report flags the zoom's 47 ms as a possible floor of a wheel step: on the T4 no renderer may meet 33 ms by
  this protocol. D9's round should carry it.

**Open.** The `BLOCKED`: the main session publishes `.git/wp8.02-gallery/` by `/np-gui publish`, step 6
(`index.html` at the root, `shots/`, the page under `static/`, the `verdicts` collection), and records the URL in
its scratchpad's `gallery/wp8.02-map/url`.

**Next.** Read the URL in the prompt. In `docs/plans/phase-8/wp8.02-the-alternative-measured.md`, item 9's
Outcome: replace "The page waits on its publish: … built in `.git/wp8.02-gallery/`." with "The page and the
digest published: <url>, one private page with the `verdicts` collection; the digest at its root, the static build
of `c3103a8` under `static/`, 26 MB." Tick item 9 `[x]`; commit `docs: tick WP8.02 item 9, the page published`.
Item 10 runs at the ship, after the review (D9): read `.claude/skills/np-implement/finish.md`, *Finishing*, open
or update the package's PR with the URL under **Verification**, and hand back as it says.
