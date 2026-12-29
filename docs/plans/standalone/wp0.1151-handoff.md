# WP0.1151 hand-off

- **Step:** Implement, part 9 of 10 built. The branch is `claude/serene-volta-6tp9jg-part9`, on the base
  `claude/serene-volta-6tp9jg-part8` (#1161, reviewed). Part 10, the top part, is next.
- **Done:** Items 47 to 50 from the two lanes, the join `docs: join lanes A and B` (item 51), and `fix: take a split class's
  statements where it is made` (item 51), which mends two faults of `same_tree.mjs`.
- **Measured:** From the lanes' base, each lane's last commit came after 10 minutes. The Outcomes of items 48 to 51 hold the
  comparison and the test runs. The strict documentation build and the `records` tests passed on the join.
- **Decided:** By the session, none of it a ruling of the author's:
  - `tables`, `canvasesSeen`, `listed`, `read`, one `store.subscribe` and `forgetItem` stay in the file they came from, against
    the plan's table of parts (Outcomes of items 49 and 50).
  - The two faults of `same_tree.mjs` are fixed in part 9, whose own code it is.
- **For item 58,** the rule on splitting a TypeScript module, beside the steps of *How each TypeScript split is made*:
  - A statement that runs as its module loads, such as `store.subscribe(…)` or `window.addEventListener(…)`, must keep its place
    in the order in which modules load. Moving it to a part that another module imports earlier makes it run earlier.
    `same_tree.mjs` does not compare that order, and neither do the compiler and Knip, so list the modules in the order that
    `web/src/main.tsx` loads them, before and after the split. The case met: `places.ts` imports `selecting.ts` and subscribes to
    the store, so a subscription moved from `commands.ts` to `selecting.ts` would have run before that of `places.ts`.
  - A variable that the remaining function sets stays with that function, because no module can set a variable that it imports.
- **For item 58,** the changelog: `changelog.d/wp0.1151.md` still says that a list names "the older files" over the limit. It now
  names three development tools alone.
- **Open:** Nothing blocks.
- **Next:** The main session lands this part, opens its pull request from `np-pr-title`, `np-pr.md` and `np-pr-base`, links it to
  the stack, and branches `claude/serene-volta-6tp9jg-part10` from the landed head. A fresh helper then builds part 10 serially
  from item 53, maps read with gemmi: read D12 and its grounding in the plan first, then
  `src/nanopnp/density/map.py:_read_interchange` and `src/nanopnp/density/grid.py:_read_griddata`. gemmi 0.7.5 misreads
  big-endian maps of modes 0, 1, 6 and 12 without an error, so their values are read with NumPy. Item 54 names a Sonnet worker, so
  it is handed back as `WORKER`.
