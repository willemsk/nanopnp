# WP8.17 hand-off

**Step.** Ship: preflight done and part 3's review handed back. Part 3 is pull request 1089, the top of the stack of 1084,
1086 and 1089.

**Done.** This note alone, `docs: WP8.17 hand-off, ship`.

**Measured.** Nothing new.

**Decided.** The review reads base `5839e883b3c7b8440eea887a7fde5578782b2947` (part 2's head) to head
`01415aba925b72ab10f1bdb9a881801def951ede`, and its report is `docs/code_reviews/wp8.17-4.md`. The digest `route`
(`docs/design/reviews/2026-12-26-route.md`) covers the stack's screens, so a new gallery is published only where a screen
that it does not show changes. Preflight found nothing to change.

**Open.** The full CI and the whole browser suite have not run on part 3.

**Next.** The main session runs the early run on `claude/gracious-clarke-cz4b39-part3` and the `/code-review` hunt on the
two SHAs above, then `np-reviewer`. The next ship helper takes `np-ship/SKILL.md` section 4 from its reply: steps 1 to 6, with this note deleted at step 3,
then *Making the stack ready* in `.claude/workflow/stack.md`, from part 1
up. A browser test in a cloud session needs `NANOPNP_CHROMIUM` set to the `chrome-headless-shell` under
`/opt/pw-browsers/`, and `uv run just web` first.
