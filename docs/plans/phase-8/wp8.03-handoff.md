# WP8.03 hand-off

**Step.** Implement, at the second compaction checkpoint: items 1 to 7 done and ticked; item 8, the guide and
the scripts, is next.

**Done.**

- Items 1 to 4: `d879fd8`, `07f4576`, `5c45356` and their ticks, landed at `d274ccf`.
- `0f9c53c` feat: the workbench's host and its own plugin `about` (item 5); `419b1f3` its tick
- `1b4a8de` feat: the example workbench plugin, built and loaded at every gate (item 6); `971813a` its tick
- `30cf638` docs: Item 7: the compaction checkpoint, ticked

**Measured.**

- The PR's Measured so far, verbatim: Measured (plan): 1 session, 1 sub-agent, 0.6 agent hours, 4 touches;
  claude-fable-5-2 0.10 M out, 12 M cached, claude-opus-5-5 0.00 M out, 1 M cached. Measured (plan, second
  helper): 1 session, 1 sub-agent, 0.2 agent hours, 0 touches; claude-fable-5-2 0.07 M out, 7 M cached.
  Measured (implement, items 1 to 4): 1 session, 1 sub-agent, 0.5 agent hours, 0 touches; claude-opus-5-5
  0.07 M out, 12 M cached. Reading (first implement helper): 11,604 words of project text before the first
  edit (instructions 3,650; records 5,998; CLAUDE.md 1,956).
- `uv run just web` with the example: 2.6 s with the example's `npm ci`, 1.6 s with both locks unchanged.
  The example's `npm ci`: 17 packages (the plan's grounding measured 19). Its `index.js`: 1.36 kB; its wheel
  6 files.
- `tests/tier1/test_gui_plugins.py`, 9 tests: 3.8 s with Chromium. `uv run just docs`: 20 s.

**Decided.**

- `web/tsconfig.json` has `"types": ["vite/client"]`: TypeScript 7 refuses a CSS side-effect import without it.
- The host opens `about:open` where no view is open once the plugins are loaded (`web/src/main.ts`,
  `FIRST_VIEW`). A plugin's view kinds and command ids must start `<plugin>:`, checked at `register`.
  A bare-key check applies to every chord of a sequence (`Accel`, `Alt`, `Cmd`, `Ctrl` or `Meta`).
- The page's refusal of a plugin's interface version reads `it is written for interface <n>; this workbench
  serves 0`. A view's refusal and a failed mount show as one `role="alert"` paragraph above its content.
- The state's `layout` is kept in its shape and neither saved nor restored: the saved layout is WP8.04's.
- `window.__nanopnp` has `ready`, `error` (the start's failure or null), `execute` and `state()`;
  `state().commands` is the ids. The trial's `route`, `cut`, `runs` and `density` are gone: item 8's
  scripts read only what remains.
- The example's command `example:open` takes no keys; its view kind states `keys`. Its `pyproject.toml`
  depends on `nanopnp`. `docs/examples/index.md` lists it ("Eight examples").
- The browser tests run here with
  `NANOPNP_CHROMIUM=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)` and Node on
  `PATH=/opt/node22/bin:$PATH`; the commit hook skips them.

**Open.** None.

**Next.** Item 8: write `docs/guide/plugins.md` from `examples/plugin/` (D8's sentence on a plain ES module,
D9's duty of a view, the refusals of `web/src/platform/loader.ts`), add `- Plugins: guide/plugins.md` after
`guide/extensions.md` in `mkdocs.yml`'s nav, rename `window.__trial` to `window.__nanopnp` in
`.claude/scripts/gui/kit.cjs` and `frames.cjs`, then run `uv run just docs`.
