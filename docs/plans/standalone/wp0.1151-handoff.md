# WP0.1151 hand-off

- **Step:** Implement, part 10 of 10, the top part, on `claude/serene-volta-6tp9jg-part10`, whose base is
  `claude/serene-volta-6tp9jg-part9` (#1162). Item 53 is built. Item 54 is with a Sonnet worker. Items 55 to 58 follow, serially.
- **Done:** `fix: read CCP4 and MRC maps with gemmi (WP0.1151 item 53)`.
- **Measured:** Item 53's reader gives the values, origin and spacing of gridData bit for bit on 180 files. Its named tests passed,
  and so did the walk `tests/tier2/examples/test_examples_06_pdb_to_mesh.py --nightly` (7 tests, 86 s).
- **Decided:** By the session, none of it a ruling of the author's:
  - gemmi also misreads, without an error, a file whose extended header is no multiple of four bytes long, which the plan did not
    know. Its values are read with NumPy, as those of the big-endian files are.
  - Item 53's Outcome lists the six kinds of file that opened and are now refused in words. The pull request must list them too.
- **For item 54's tick:** the worker commits `kit.cjs`, `render.md` and REV-0.1151-3. The next helper runs
  `node --check .claude/scripts/gui/kit.cjs`, reads the marks that the worker compared, sets RUL-0.1151-11 in
  `specification/history/wp0.1151-tidy-codebase.holds.yaml` to `'the plan''s D12'`, takes "Open: WP0.1151" from the ruling's row, and
  ticks the item.
- **For item 58,** the rule on splitting a TypeScript module, beside the steps of *How each TypeScript split is made*:
  - A statement that runs as its module loads, such as `store.subscribe(…)` or `window.addEventListener(…)`, must keep its place
    in the order in which modules load. Moving it to a part that another module imports earlier makes it run earlier.
    `same_tree.mjs` does not compare that order, and neither do the compiler and Knip, so list the modules in the order that
    `web/src/main.tsx` loads them, before and after the split. The case met: `places.ts` imports `selecting.ts` and subscribes to
    the store, so a subscription moved from `commands.ts` to `selecting.ts` would have run before that of `places.ts`.
  - A variable that the remaining function sets stays with that function, because no module can set a variable that it imports.
- **For item 58,** the changelog: `changelog.d/wp0.1151.md` still says that a list names "the older files" over the limit. It now
  names three development tools alone. It also needs item 53: maps read with gemmi, the files now refused, and a field in a `.map` file.
- **For item 58,** the hand-back: write `np-pr-title`, `np-pr.md` and `np-pr-base` (`claude/serene-volta-6tp9jg-part9`).
- **Open:** Nothing blocks.
- **Next:** Check item 54 as above and tick it. Then build item 55, `nanopnp model updates`: read `_model_updates` and `_model_list` in
  `src/nanopnp/cli/models.py` and `_listed` in `src/nanopnp/api/project/library.py`, which passes over any refusal of a model's source.
