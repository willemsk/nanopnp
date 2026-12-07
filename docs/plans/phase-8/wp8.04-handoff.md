# WP8.04 hand-off

**Step.** Implement: items 9 to 11 done and ticked; item 12 not started.

**Done.**

- 555affc feat: nanopnp gui opens the rebuilt workbench, --classic today's (WP8.04 item 9)
- 4cea3e2 docs: tick WP8.04 item 9
- 5415eda feat: the background server, nanopnp gui --detach and --stop (WP8.04 item 10)
- d3e0fc0 docs: tick WP8.04 item 10
- a0da5b0 docs: tick WP8.04 item 11, the checkpoint
- docs: WP8.04 hand-off, items 9 to 11 done (this commit)

**Measured.**

- `test_gui_screens.py` with `--classic`, `-n 4`: 153 passed in 136 s. `test_gui_frame.py`, `test_gui_workbench.py`,
  `test_gui_plugins.py`, the CLI test and the selftest: 33 passed in 25 s.
- `test_gui_detach.py`: 5 passed in 3.2 s. `nanopnp gui --detach` returns in 1.9 s on the empty workbench;
  `--stop` in 0.6 s.
- The gate's Tier 1 at the item 10 commit: passed (2005 passed in about 2 min, before its two VER-88 fixes).

**Decided.**

- Item 9: the server's and `build_app`'s flag is `classic` (default off), `NANOPNP_GUI_CLASSIC` for `--dev`. The
  selftest starts `--classic`, as only today's shell serves the mesh renderer it checks. `require_built`'s refusal
  names `--classic` too. `docs/guide/plugins.md` and `examples/plugin/README.md` dropped `--next` (item 13 still
  writes those pages).
- Item 10, as the plan's new Outcome under *The background server* says: a server is found by its health answering
  the record's token, and `/api/stop` is a guarded route of every server. *Quit* stops a detached server as `--stop`
  does (ADR-004's NOTE and WB-69 amended); `frame.py:quit_workbench` now uses `_thread.interrupt_main(SIGTERM)`, so
  Windows stops gracefully too. The detach test serves `--classic`, because the nightly macOS and Windows legs build
  no front end. A start failure raises `background.ServerStartError`, exit 1.
- With a background server running, `nanopnp gui` given a project, `--state`, `--port`, `--dev` or `--classic`
  refuses, naming `--stop`.

**Open.** None.

**Next.** Item 12 (`docs/plans/phase-8/wp8.04-the-frame.md`, *Work items*; D10; Verification): run `kit.cjs` over
`frame.states.json` (`ls .claude/scripts/gui/` and the plan's *Implementation details* name them), fix each fault,
write `docs/design/audit/wp8.04.json` with K1 to K3 and K11, and hand back `WORKER` for K4's walk by `np-reviewer`.
Item 13's guide must give the detached server's route from another computer: `nanopnp gui --detach --port <port>`
there, then `ssh -L <port>:localhost:<port>`, VS Code's port forwarding, WSL's `localhost`.
