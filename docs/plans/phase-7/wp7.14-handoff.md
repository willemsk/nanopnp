# WP7.14 hand-off

**Step.** Implement, at the fan-out of lanes A (items 4 to 7) and B (items 8 to 11); the join, item 12, is next.

**Done.**

- `70d0d1a` feat: the reader of the plain style's counted rules (WP7.14 item 1)
- `ee83f94` docs: tick WP7.14 item 1
- `c098f55` refactor: the plain words of core/, io/ and pipeline/ (WP7.14 item 2)
- `0c82476` docs: tick WP7.14 item 2
- `a178b13` docs: WP7.14 hand-off, implement checkpoint (ticks item 3)
- this note's commit, docs: WP7.14 hand-off, fan-out. Its sha is the lanes' base.

**Measured.**

- `text_findings(Path('src/nanopnp'))`: 2,152 findings before item 2, 1,981 after it: 919 in lane A's subpackages,
  1,051 in lane B's, and 7 in `io/expressions.py:_admit`, the two rows below.
- By rule before item 2: capital 751, stop 751, semicolon 361, length 127, code 87, modal 75. By subpackage, the
  largest: `cli/` 379, `validation/` 288, `post/` 222, `charge/` 156, `physics/` 133.
- The commit hook's Tier 1 at item 2: 1,974 passed, 146 skipped (`test_gui_screens.py`, no browser), 145 s.

**Decided.**

- The reader reads a `raise` of a call's first positional argument unless the raise is an exact-path row of
  `BUILTIN_RAISES` (a `*:` row such as `ArgumentTypeError` stays read, per D1). A word holding `{}` passes `capital`
  and `stop` (a formatted value or name at either end, VER-88 (e)). `%(name)s` and printf conversions count as `{}`.
  `capital` reads the text's first word, not each sentence's; `code` reads each sentence for a bracket that closes
  it.
- A text that starts with a top-level case key (`models:`, `outputs`, `exposes:`, `variables:`) fails `capital`;
  item 2 rewrote each as `The models: block …`, `The list outputs: asks for …`, `The exposes: entry …`. The lanes
  follow the same form.
- `core/registry.py:_unknown` now gives `The <noun> '<name>' is unknown. The registered ones are <known>.`: a lane's
  test that matched `unknown <noun> '<name>'` or `the registered ones` follows it.
- STYLE_EXEMPT rows for item 13, from item 2: `io/expressions.py:_admit: capital` and `io/expressions.py:_admit:
  stop`, reason "the middle of a refusal that refuse() puts into a sentence, a fragment by design".
- Helper scripts are scratch: each lane lists its texts with the plan's one-liner (*Each group*, step 1).
- The fan-out found no worktree left under `.claude/worktrees/`; both lanes start whole. The four rulings above go
  into both lane prompts.

**Open.** None.

**Next.** With both lanes' replies in the prompt, follow `.claude/workflow/lanes.md`, *The join*, from step 1:
`git cherry-pick <base>..<lane A's branch>`, then lane B's, with the base this note's commit, then item 12's tick
commit with the replies' records, and hand back `DONE` with `land: yes`. Without both replies, or with a reply that
is neither `LANE` nor `NO WORKTREE`, run *The fan-out* again from step 1.
