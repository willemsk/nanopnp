# WP8.01 hand-off

## Step

Implement, item 11: the report, the renders and the plugin interface are committed; D9's page and the renders'
digest wait for the main session to publish them (`BLOCKED`: this helper has no Artifact tool). Item 12 is the
ship's.

## Done

- `becf907 docs: tick WP8.01 item 10b`: the walk a third time, 37 pass, 1 fail (1.4.5), 17 not applicable; K4 met.
- `4233e50 docs: the trial's report and the renders of K1's states (WP8.01 item 11)`: `docs/design/trial/report.md`,
  `renders/` (14 PNGs and `index.json`), `kit.cjs --shots`, the interface's note on item 10b, 11's Outcome.
- `docs: WP8.01 hand-off, implement item 11 blocked`: this note.

## Measured

- `kit.cjs --phase full --only k1 --shots` on the served build of `f50b49d`: 29 s, K1 0 of 12, no page error;
  `--phase failcheck` with the three failcheck wheels: K1 0 of 2. The wheels were removed after; the trial's
  `.venv` holds the five plugins.
- `uv run just docs`: exit 0, 23 s.
- The static build `spikes/wp8.01/host/static/`: 19 MB, six frozen answers.

## Decided

- **The author's answer** to "Accessibility fails" stands: "Fix all the rule allows (Recommended)"; 1.4.5 on
  `mesh3d` alone stays as measured.
- **The report's count:** fifteen marks pass, C2 misses (RUL-P8.2-12: WP8.02 and WB-57), K4 passes on the routes
  used, K8 is the author's verdict. The report states K8's gaps as closed by the trial's own code, for the author
  to judge against "a library's own options".
- **The digest:** eight picks, built at `/tmp/claude-0/s/189822102685/scratchpad/gallery/wp8.01-trial/`
  (`index.html`, `digest.json`, `shots/`) from `.../scratchpad/digest/wp8.01-trial/picks.json` and
  `docs/design/trial/renders/index.json`. The map's pick has `live: static/index.html`, the static build published
  beside it. Rebuild where the scratchpad is gone: `uv run python .claude/scripts/gui/digest.py build <picks.json>
  docs/design/trial/renders/index.json <out>`; the picks are one per light shot and one dark for `trial-*-dark`.
- **The server** peaks near 13 GB while it warms; start a browser only after both "potential held" lines.

## Open

The `BLOCKED` handed back: the main session publishes D9's page and the digest by `/np-gui publish`, step 6, and
records the URL in `<s>/gallery/wp8.01-trial/url`.

## Next

Read the URL in the prompt. Add it to item 11's Outcome in `docs/plans/phase-8/wp8.01-the-kits-trial.md` ("the
page and the digest published: <url>"), tick item 11 `[x]`, commit `docs: tick WP8.01 item 11`. Item 12 runs at
the ship after the verdict (D11): read `.claude/skills/np-implement/finish.md`, *Finishing*, open or update the
package's PR with the URL under **Verification**, and hand back as it says.
