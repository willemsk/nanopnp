# WP0.1202 — The trial of Dockview in Lumino's place

**Status: delivered, 30 December 2026; the merge takes `v0.10.0-alpha.6` where no other package merges first.** Drafted and finished by Opus 5.6 at `xhigh`, the author's choice in the
request, by one helper of `/np-carry` resumed with the author's answers. A fresh helper, on the same model and effort by the
author's choice, applied the findings of [its review](../../code_reviews/wp0.1202.md). It inherits RUL-p1150-22, RSK-20 and
Phase 8's [marks](../../design/trial/marks.md).

**Delivered.** Today's workbench was built on Dockview's free package and measured beside Lumino's, from one commit and with the
same scripts. Dockview met every mark but K4, where it fails three of the 55 criteria that Lumino passes, and it needs 12
workarounds against 10, with 156 fewer lines of the project's own code. [The report](../../design/dock-trial/report.md) therefore
recommends Lumino, and the author ruled that Lumino stays (RUL-0.1202-4). RSK-20 and ADR-004 say so. The trial's code has left
the tree, and the report names the commit that holds it. `kit.cjs` keeps the marks it gained: K6 and the saved form.

Live constraints for later packages: a switch of the dock, should one ever be ruled, is a package of its own (RUL-0.1202-2), and
what Dockview gives and lacks is in [the knowledge base](../../../knowledge/07-software-stack/dockviews-free-package-as-a-dock.md).
Open: five faults of today's workbench that the trial found, [REV-0.1202-1](../../project/review/REV-0.1202-1.md) to
[REV-0.1202-5](../../project/review/REV-0.1202-5.md), each for a chore.

The author's request to the planning command, on 30 December 2026: "the trial of Dockview in Lumino's place". The session
that carries it was created from the author's session `session_01DnBK7bpqpiiJxY44jtcimk`, which quotes the author's words:
"Can we start the two remaining independent WPs on the screens and the dockview trial? Use `Sonnet xhigh` subsessions for
both, planning goes to `Opus xhigh`." The package is the one that RUL-p1150-22 names
([the ruling](../../../specification/history/pr1150-v1-0-after-the-new-electrolyte.md)).

This plan has no phase plan above it: the author's request and rulings set its scope
([RUL-0.1202-1 to RUL-0.1202-3](../../../specification/history/wp0.1202-dockview-trial.md)). `SPECIFICATION.md` governs, every
identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Nothing you run. The tabs and split areas that hold your views come from a library called Lumino. This package
puts a rival, Dockview, under a copy of today's workbench, measures both the same way, and reports which to keep. You then
rule. The copy is thrown away.

**Cost.** One session, about 4 to 6 agent hours and 5 to 7 of your touches, judged from the first trial's measured 5.9 hours and
8 touches. About 80 minutes of solving run unattended, once. The time of the screen checks is not measured. Nothing is
added to the program.

**What could go wrong.** The Dockview copy could be built badly and lose for that reason: a second reader checks it before you
see a number, and the report names each fault left. The count of upkeep could favour one side: how to count is fixed in this
plan, before any number of Dockview's exists. No person with a screen reader tries either. Even if Dockview wins, Lumino's
library of commands and shortcuts stays, so the risk of losing its maintainers shrinks and does not go.

**Your call.** You settled the scope, who would make a switch, and what Dockview must show. Two things remain. Do you approve
this plan by merging it? *Recommendation:* yes, because it changes nothing you run. Once the report is there, which dock
should the workbench keep? *Recommendation:* the one that your rule names, which nobody can know yet.

## Scope

*Ruled by the author (RUL-0.1202-1).* Dockview is put under today's workbench in a throwaway build, both docks are
measured by the same scripts, and the author rules the dock on the report. Nothing that a user runs changes.

**It delivers:**

1. A build of today's workbench whose dock is Dockview's free package, kept as one patch outside `web/`, and removed after
   the author's verdict.
2. The marks of D4 for both docks, taken on one commit and one machine by the kept scripts.
3. The upkeep facts of D8, because RSK-20 is a risk of upkeep that no mark measures.
4. A report with a recommendation under the rule of D3, and the author's ruling on the dock, which settles RSK-20.

**It leaves out** the switch itself (D2), FlexLayout, Dockview's commercial package, windows of their own and floating areas, the
replacement of Lumino's command registry, and the marks that no dock can move (C1 to C3, K5, K7, K9, K10 and P2).

**It is complete when:**

1. Each mark of D4 but K4 has a number for each dock, both from the same commit, in a results file that the report links. K4
   is a walk: Dockview's is this package's, and Lumino's is WP8.19's (D4).
2. Each fact of D8 has a value for each dock, with the command or file that gives it.
3. The report states the recommendation that D3's rule gives, and the author has ruled the dock.
4. RSK-20 says what was ruled, and `spikes/wp0.1202/` has left the tree, with the last commit that holds it named in the
   report.

**Why it is neither a chore nor a phase's work.** It holds decisions for the author and more than one session of work, and
RUL-p1150-22 places it outside the phases. It changes no entry and no completion criterion of an open phase.

**What it overlaps:**

| Work | What it shares with this package | Order |
|---|---|---|
| WP0.1201, the screen items (pull request 1201) | Its draft changes how `web/src/platform/workspace.ts` lays views out in a narrow window (its D3), and its screens' states files are the ones measured here | Either order. This package pins its base commit and changes nothing under `web/`, so it neither waits for the other nor rebases on its screens. If both change `kit.cjs` or `render_workbench.py` of `.claude/scripts/gui/`, the later merge rebases |
| WP12.01 and WP15.02 | No file that their plans name: neither names RSK-20 or `kit.cjs` | Either order; the later merge rebases |

## Execution brief

The package depends on no other and defines no new requirement. It serves RSK-20, on QR-16's marks, under CON-09 and ADR-004's
NOTE on the front end rebuilt. Like the first trial it adds no test (§8.2.13 N1).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1. What is tried, and on what** | Dockview alone, under today's whole workbench, on the marks of D4 | The ruling says "on the marks Phase 8 used for FlexLayout". Phase 8 registered marks for FlexLayout as the alternative on a miss (RUL-P8.2-12), but no dock mark missed, so FlexLayout was never built and has no numbers; ruled by the author (RUL-0.1202-1) |
| **D2. What follows a verdict for Dockview** | This package ends with the ruling, and a switch is a package of its own | A trial that may become the product argues for its own survival (RUL-P8.1-4); ruled by the author (RUL-0.1202-2) |
| **D3. The rule for the recommendation, fixed before any number** | Recommend Dockview only if it passes every mark of D4 with no changed file and no commercial feature, and both U1 and U2 of D8 are lower for it than for Lumino. Otherwise, a tie included, recommend Lumino | A mark is registered before its number is known, and not argued again after (RUL-P7.1-8). The author rules either way; ruled by the author (RUL-0.1202-3), and U1 and U2 as its measures decided by the plan |
| **D4. The marks** | K1, K3, K4, K6 and K11, the marks whose miss sent the dock to FlexLayout; K2, which runs with K1; and P1 and P3, the views that a dock moves. Each number stays as registered in [the marks](../../design/trial/marks.md). K1, K2, K3 and K11 run over the nine states files, P1 over `gallery/views`, `meso` and `molecular`, and P3 over `gallery/views` and `analysis`, as WP8.19's D5 ran them. K6 runs over `gallery/views`: it has had no script since WP0.1151 and returns to `kit.cjs`, which keeps it. K4 is walked on Dockview alone (D9): Lumino's result is [WP8.19's walk](../../design/audit/wp8.19-criteria.md), 46 criteria passing and 9 not applicable. A fault of the adapter is fixed and every mark measured again, twice at most, and a miss left then stands. A fault of a script is not a miss of either dock: it is fixed, and both docks are measured again from the commit that fixes it | RUL-P8.2-12, which fixes a fault of the project's own code in the trial; RUL-P8.2-13; RUL-P8.1-4 keeps the measures. What the page has gained since WP8.19's walk stands in both copies alike. Without a limit the trial would become the switch; decided by the plan |
| **D5. Where the trial's code lives** | `spikes/wp0.1202/`: `dockview.patch`, the whole change to `web/`, its tests and the states files, and `trial.sh`, which makes two detached worktrees of one pinned commit outside the repository, applies the patch in one, and builds and measures each. Both files leave the tree after the verdict | `build.mjs` writes to one fixed folder, so two builds need two trees. A patch leaves `web/` untouched, so nothing of the trial can ship; decided by the plan |
| **D6. The packages** | `dockview-core` 8.11.1 for the code and `dockview` 8.11.1 for its style sheet, both MIT, pinned in the patch alone. `dockview-enterprise` is not installed | CON-09 refuses a proprietary dependency; both are npm's current release; decided by the plan |
| **D7. The adapter** | `workspace.ts` keeps every member it exports and the saved arrangement keeps its form, so the frame, the plugins and the project file do not change. Tabs are dragged by pointer events (`dndStrategy: "pointer"`), as Lumino's are. Maximising uses Dockview's `maximizeGroup`, and the project's code for it stays only where an existing assertion fails without it, which the report then names. Hidden views use `onlyWhenVisible`, and `always` only if P1 or P3 misses with it, which the report then says. A gap is closed by Dockview's own options first, then by the project's code, and never by a changed file | RUL-P8.2-9; the form of `SavedArea` is the project file's. Dockview writes the whole arrangement while an area is maximised, as the project's code does, so code kept for it would count in U1 for nothing; decided by the plan |
| **D8. The upkeep facts** | For each dock: **U1**, the project's own code, in lines of `web/src/`; **U2**, the workarounds, which are the rows of *The needs* that the project's code or a patch closes. Reported and deciding nothing: U3, the library's class names and private members that `web/src/` names; U4, the host's scripts and sheets, gzip; U5, maintainers, releases and major versions in a year, licence, and features moved to a paid package; U6, the tests that drive the dock, on Dockview: `web/tests/{frame,suites,views}`, and `test_gui_frame.py` and `test_gui_tree.py` of `tests/gui/frame/`, each test as passing unchanged, passing with a selector changed, or failing | The author's rule weighs "less of its own code and fewer workarounds" (RUL-0.1202-3), so each has one count, whose method is fixed here; decided by the plan |
| **D9. The walk and the check** | `np-reviewer`, a worker of the build, walks the 55 criteria of [WP8.19's walk](../../design/audit/wp8.19-criteria.md) over the Dockview build. Each line reads pass, fail or not applicable, as K4 is registered: on evidence of its own where the dock reaches the criterion, and otherwise on WP8.19's verdict, marked "not reached by the dock". The same worker checks the patch against D7 and recounts U1 and U2, before the author sees a number | K4; WP8.01's D10. The patch has left the tree when the ship's review reads it; decided by the plan |
| **D10. Delivery** | One pull request | Asked before the draft; ruled by the author (RUL-p986-1) |
| **D11. Lanes** | Serial | The marks need the adapter, and the adapter needs the two worktrees, so *No lane reads the other* fails for all but the tests' selectors, about 25 of 315 minutes, by judgement: lanes would take about 305. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Read at `4624e04`, since when no code has changed. Dockview's facts are from the published files of `dockview-core` and
`dockview` 8.11.1, because Context7 was not available. No build with Dockview was run for this plan.

**D1**

- `records/design/spike/kit-report.md`, *What none of it shows*: "FlexLayout, the fallback dock, was not built." In
  [the trial's report](../../design/trial/report.md) K1, K3, K6 and K11 pass, and K4 misses on a map's drawing alone.
- Phase 8's first spike built Dockview twice, on a small screen, at `c672c997` of `claude/kit-spike-1796411154`
  (`spikes/kit-spike/react/NOTES.md`): every check of that spike passed, with the keys and the tab written by hand.
- Lumino is more than the dock. `web/src/platform/commands.ts` and `web/src/frame/Settings.tsx` use `CommandRegistry` of
  `@lumino/commands`, so a workbench on Dockview still ships Lumino's commands.

**D4**

- `.claude/scripts/gui/kit.cjs` measures K1, K2, K3, K11, C3, P1 and P3 (`frameLooks`, `frameK3`, `frameK11`, `viewsP1`,
  `viewsP3`, `revolvedP3`) through `render_workbench.py --kit <out> --states <file>`, on the page's `window.__nanopnp`.
- K6's function is `k6` in that script at `2da6e04d3a11ed859cb99599c88e728d2b772d5f`, which a shallow clone fetches by its
  SHA. It drives the trial's old page: three areas, a tab moved, a separator dragged 64 px by the pointer, a reload, and
  each area's box within 2 px. Today `state()` gives `boxes`, `groups` and `pending`, which is 0 once the workspace's save is
  answered (`web/src/main.tsx`).
- `test_ver102_c_…` of `tests/gui/frame/test_gui_frame.py` holds the same promise with a separator moved by keys, and asks for
  equal boxes.
- `measuresPage` opens the states file's `measures.url` and plays its steps, and `gallery/views` names the commands that open
  its map, cut, outline and molecule in `measures.open`.
- `render_workbench.py:_asked` drops the states file's `measures` where `--only` names none of `c3`, `p1` and `p3`, and
  `kit.cjs:frameMain` then runs no mark that needs them and exits 0. K6 asked for alone would give no result and no error.
- `kit.cjs` prints one JSON object, which names its time and neither a commit nor a patch.
- `dockAria` reads roles and ARIA alone, with no class of Lumino's but one: it finds a close control by `[class*="lose"]`.
- Lumino's last numbers are in `records/design/audit/wp8.19.json`, 27 December 2026: K1 0 of 456 runs failing, K2 0 of 912,
  and K3, K11, P1 and P3 met. It holds no K6. The page has changed since, so both docks are measured again.
- `gallery/views` needs the fixture's run, which `render_workbench.py` refuses without. `fixture.sh` solved it once in
  66 minutes (WP8.01's item 1), and this container's git folder does not hold it. The `pore` project takes about 12 more.

**D5**

- `web/build.mjs`: `out` is `src/nanopnp/gui/workbench/static/` of its own tree.
- `just web-install` runs `npm ci`, whose `postinstall` applies `web/patches/`. The Lumino patch no longer applies once
  `@lumino/widgets` is gone, so `dockview.patch` deletes that file too and adds `web/patches/README.md`, one line, in its
  place. Without it the recipe's `cat package-lock.json patches/*` matches nothing and exits 1, so `just web` stops. Run on a
  copy of `web/`'s two package files, the recipe's line failed with no `patches/` and passed with the README, and
  `patch-package --error-on-fail` found no patch and exited 0.
- `render_workbench.py` finds the fixture and the built projects in the repository's common git folder, which the clone's
  worktrees share, so each is solved once.
- `just web` runs Biome, `knip`, the type check and the build, so both trees' code is formatted alike before it is counted.

**D6**

- `dockview` 8.11.1 depends on `dockview-core` alone and holds `dist/styles/dockview.css`, 161 kB, exported as
  `./dist/styles/*`. `dockview-core`'s module holds no style sheet; its minified module is 97 kB gzip.
- `web/licences/index.json` lists each shipped package's licence text, and `build.mjs` refuses one it lacks: the patch adds
  Dockview's.
- An option of the commercial package, `keyboardNavigation` among them, only logs an error in the free one.

**D7: what holds the dock today**

- `web/src/platform/dock.ts` (569 lines) and `workspace.ts` (934) alone import `@lumino/widgets` and `@lumino/messaging`;
  `web/src/main.tsx` imports its style sheet. The frame reaches the dock through the object `workspace`, `AREA_MENU` and
  the type `SavedArea`.
- Lumino's class names stand in more places than RSK-20 says: `App.tsx`, `frame.css`, `host.css`, five files of
  `web/tests/`, `tests/gui/frame/test_gui_frame.py` and four states files.
- `ViewWidget` builds its element once and mounts its kind into it on the first attach. Another suite's views are kept
  without a parent, so the adapter's content renderer returns that element and disposes nothing when a panel goes.
- `workspace.ts:graft` can leave a split inside one of its own direction in the project's file. On restoring, Lumino's
  `normalizeSplitAreaConfig` puts the inner split's shares, as they are, in the place of the one share that it had, and
  `normalizeSizes` divides all by their sum.
- `test_ver102_c_…` compares the project's file with `state().shownDock`. One adapter writes both, so a changed form passes it.
- In `tests/gui/`, `test_gui_frame.py` alone runs a command that splits an area or moves a tab, and alone names a class of
  Lumino's; `test_gui_tree.py` alone runs `workspace:close-view`. The other files open views in the dock and no more.

**D7: what Dockview gives and lacks**

- **Tabs:** `role="tab"`, `aria-selected`, `aria-controls` and a roving `tabindex` are native, and so are the arrows, Home,
  End, Enter, Space, Delete and Backspace (`_onKeyDown`). The default tab nests a `role="button"` in the tab, which K11
  refuses; `createTabComponent` replaces it. A hidden close mark passes K11 only if the tab has `aria-keyshortcuts`,
  which the adapter sets, as `dock.ts:TabRenderer` does.
- **A press:** a tab becomes current on `pointerdown` (`_activateOnPointerDown`), where WCAG 2.5.2 wants the release, as
  Lumino did. The handler returns if the event's default is prevented, so the tab's own element can prevent it and
  activate on `click`. With `dndStrategy: "pointer"` a drag still starts: `PointerDragSource._onPointerDown` does not ask
  whether the default was prevented. This was read and not run.
- **Separators:** `Splitview.addView` makes a bare `div.dv-sash` with a `pointerdown` listener: no role, name, value, focus
  or key, and no renderer or option for it. The adapter must find sashes by that class (the types mark
  `sashes` private). It moves one by the drag that the sash answers, played as three pointer events, and not through the
  group's `setSize`, as this plan first said: `setSize` takes the room from the split's last area rather than the
  neighbour, and it reaches no split whose two sides are both split again. Lumino's `createHandle` is a documented
  renderer for the same repair.
- **Order:** the sashes' container comes before the views' in the document, so `Dock.followOrder` is still needed.
- **Hidden views:** `onlyWhenVisible` takes the view's element out of the panel and puts the same element back, with
  `onShow` and `onHide`. `always` draws it in an overlay outside the element that has `role="tabpanel"`, so a screen
  reader would find the panel empty, which `dockAria` does not detect.
- **Arrangements:** `toJSON` and `fromJSON(…, { reuseExistingPanels: true })` hold a grid whose branches alternate their
  direction, with sizes in pixels. The adapter maps it to and from `SavedArea`, whose sizes are shares.
- **Maximising:** `maximizeGroup`, `exitMaximizedGroup` and `hasMaximizedGroup` are in the free package.
  `Gridview.serialize` leaves the maximised state while it writes, so `toJSON` holds every area at its own size, and
  `maximizedNode` beside them. Adding, moving or removing an area ends the state; today a split stays inside the maximised
  area, which no test asserts.
- **The area's menu:** `createRightHeaderActionComponent` gives each area's bar a place for the button.
- **Floating areas** open on a Shift-press unless `disableFloatingGroups` is set, so the adapter sets it.

**D8**

- npm, read on 30 December 2026: `dockview-core` has one maintainer, and 43 releases under four major versions (5 to 8) in
  the year before; `@lumino/widgets` lists seven accounts, and 7 releases under one major version. The kit's report
  counts three or four active maintainers of Lumino.
- Since 8.0 of August 2026, docking and moving between areas by the keyboard ship in `dockview-enterprise` alone.
- U1 for Lumino is 15,091 lines, of which `dock.ts` has 452 and `workspace.ts` 694, by *The counts*.
- U2 for Lumino is 10: nine rows of *The needs* closed in `dock.ts`, and one by
  `web/patches/@lumino+widgets+2.11.0.patch`, whose text for upstream is in
  [REV-8.16-3](../../project/review/REV-8.16-3.md) and is not sent.
- U3 for Lumino is 11 class names, five of them in TypeScript, and no private member.
- U4 for Lumino, at item 1's commit, is 443,765 bytes of scripts and 10,420 of sheets.

### Implementation details

**`trial.sh`.** `BASE` is item 1's commit, until a script's fault moves it (below). `T` is `nanopnp-dock-trial/` beside the
main checkout (the parent of the common git folder's parent), and `G` is `<common git folder>/wp0.1202`.

| Command | What it does |
|---|---|
| `make` | Where the worktrees stand, `save`, and both removed. Then `git worktree add --detach $T/<dock> $BASE` for `lumino` and `dockview`; `git apply --3way` of the patch in the second where the patch holds anything; in each, `uv sync --all-extras --frozen`, `uv run just web` and `npm ci --prefix .claude/scripts/gui` |
| `save` | Writes `dockview.patch` from the second worktree: `git add -A`, then `git diff --cached --binary HEAD` |
| `count` | Prints U1, U3 and U4 of both |
| `measure <dock>` | `save` for Dockview, `uv run just web` in that worktree, then the marks below, each command's JSON in `$G/<dock>/<key>/` |
| `serve <dock>` | `uv run nanopnp gui` from that worktree, for the author to try |
| `clean` | Removes both worktrees |

**What a result belongs to.** `<key>` is the first 12 digits of `BASE`, and for Dockview also the first 12 of the SHA-256 of
`dockview.patch`. A changed adapter or a moved `BASE` therefore starts an empty folder, and every mark is measured again, those
that had passed included. A command writes `<name>.part`, `<name>` being the states file's and the marks', such as `meso-p1`.
It becomes `<name>.json` only where the command exits 0 and `jq -e .when` reads the file; under the same key a `<name>.json` is
passed over, so a stopped run goes on where it was. `about.json` there holds `BASE` and the patch's SHA-256 in full, and
`results.json` copies both. While a fault is being fixed, one mark is tried by its own command, with its output outside `$G`.

**A fault of a script** (`kit.cjs`, `render_workbench.py`, or a states file's steps), at item 3 or later, is fixed in a commit
of its own. `BASE` moves to that commit, `make` builds both worktrees again, and both docks are measured again. It is not one
of the two rounds of D4, and the report names it.

**K6 in `kit.cjs`** (`viewsK6`, named by `--only k6`; it runs where the states file has `measures.open.cut`). On `measuresPage`:
open the map, then the cut; `workspace:split-right`; open the outline; `workspace:split-down`; open the molecule;
`workspace:move-to-next`. Drag the first visible `[data-region="views"] [role="separator"][aria-orientation="vertical"]`, a
toolbar's and a table's aside, by 64 px in 8 pointer moves. Wait for `state().pending` to be 0, reload, and wait for the
page to be ready with three areas. It is met with three areas, the molecule in another area than before its move, one box's
width changed by at least 60 px, and every box within 2 px after the reload, the areas matched by their views. `_asked` keeps
`measures` for `k6` too.

**The saved form**, which `viewsK6` then checks and reports as `form`, beside K6 and no part of its `met`. It writes each tree
below into the project, with `written(p, "frame/workspace", { root, workspace })`, `root` the project's folder from
`state().laidOut`, without which the server refuses the write, and `workspace` as `state().workspace` with the shown suite's
entry of `dock` replaced, reloads, and reads `state().shownDock`. `form` is met where each comes back as listed,
with the same splits, tabs and `current`, and each share within 0.01, which is 8 px of an 800 px host and covers a separator's
width and the rounding to pixels.

| Written | Comes back |
|---|---|
| `horizontal`, 0.4 and 0.6: the map and the cut, `current` 1; and a `vertical`, 0.4 and 0.6, of the outline and the molecule | As written |
| `horizontal`, 0.4 and 0.6: the map and the cut, `current` 1; and a `horizontal`, 0.5 and 0.5, of the outline and the molecule | One `horizontal` of three areas, 0.286, 0.357 and 0.357, as Lumino merges them |

**The marks** (D4), with `$R` for `uv run python .claude/scripts/gui/render_workbench.py`:

| Marks | Command |
|---|---|
| K1, K2, K3, K11 | For each of the nine states files, `$R --kit $G/<dock>/<key>/<name> --states <file> --json --only k1,k2,k3,k11` |
| K6, P1, P3 | `gallery/views` with `--only k6,p1,p3`; `meso` and `molecular` with `--only p1`; `analysis` with `--only p3` |

**The counts** (D8). U1 is the number of lines left of every `.ts`, `.tsx` and `.css` file under `web/src/` by
`grep -vE '^\s*($|//|/\*|\*)'`. U3's class names are the distinct matches of `(^|[^-A-Za-z])(lm|dv)-[A-Za-z-]+` in the same
files, so Dockview's theme variables, `--dv-…`, are not among them. U4 is the gzip size of the
`.js` and `.css` files in `src/nanopnp/gui/workbench/static/assets/`, where Vite writes the host and no plugin.

**The needs** (U2). A row counts for a dock where the project's own code or a patch closes it, and not where the library or one
of its options does. The list was drawn from Lumino's repairs, so it is open on Dockview's side: anything that Lumino gives and
the adapter has to make good becomes a further row, which counts for Dockview. Maximising an area is a feature and no repair
of Lumino's, so it has no row, and U1 alone counts its code.

| # | The workbench needs | Lumino today | Dockview, by its source |
|---|---|---|---|
| 1 | A tab names its panel | Own code | Given |
| 2 | A close mark hidden from a screen reader, and Delete closes the tab | Own code | Own tab |
| 3 | A separator with a role, a name, a value and the focus | Own code | Own code |
| 4 | A separator moved by the arrows | Own code | Own code |
| 5 | A tab current on the release, not on the press | Own code | Own code |
| 6 | Tab follows the areas as they are laid out | Own code | Own code |
| 7 | The current tab brought into sight in a bar that scrolls | Own code | Given (`_scrollTabIntoView`) |
| 8 | A tab dragged in a scrolled bar lands where it is let go | Patch | Not read |
| 9 | Areas keep their shares when the window changes size | Own code | Given (`proportionalLayout`) |
| 10 | A separator moved by a key is reported, so that it is saved | Own code | Not read |

**The adapter.** What must stay for the rest of the page:

- **Exports:** `dock.ts` gives `AREA_MENU` and `SavedArea`; `workspace.ts` gives `workspace` with every member, `viewId`,
  `parseViewId`, `mounts` and `revs`.
- **The page's marks:** the element `#workspace`, a view's `np-View`, `data-view-kind`, `data-view-id` and `data-active`, a
  bar's `data-active-area`, the menu's button `np-TabMenu`, and a tab's `title` with the whole title.
- **Options:** `defaultRenderer: "always"`, since P3 missed with `"onlyWhenVisible"` (item 7), `dndStrategy: "pointer"`,
  `disableFloatingGroups: true`, a theme class of the project's own over `tokens.css`, and every other option at its default
  but four, each of which closes a gap: the theme's `gap`, the room of 4 px that a separator fills; its
  `dndOverlayMounting: "absolute"`, because the mark of where a dragged tab
  would land is otherwise drawn under a view kept by `always`;
  `disableTabsOverflowList: true`, because the list of the tabs out of sight has no role, no name and no key, and `messages`,
  for the British spelling of what a screen reader hears as an area is maximised.
- **`SavedArea` to `fromJSON`:** a split is a branch and an area a leaf, its size the share of the host's present size, or of
  1,000 by 1,000 px where the host has none. A split inside one of its own direction is merged into it as Lumino merges it
  (*Grounding*), so that a project opens as it does today. `reuseExistingPanels` is true.
- **`toJSON` to `SavedArea`:** each branch's sizes are divided by their sum, a branch of one area is that area, and
  `maximizedNode` is left out.
- **Maximising:** `workspace.maximise` and `maximised` call Dockview's three methods, and `groups` and `boxes` give the
  maximised area alone, as today.
- **Tests and states files:** only a selector changes, `lm-…` to its counterpart. An assertion that would have to change is a
  failure under U6.

**The report** is `records/design/dock-trial/report.md`: the recommendation and the rule first; the marks and the upkeep facts,
each a row with both docks; *The needs* as found; every fault left, and every script's fault fixed; the versions, `BASE` and the
patch's SHA-256; six pictures; how to run either copy; what the trial does not show; and the last commit that holds
`spikes/wp0.1202/`. Beside it stand `criteria.md` (D9) and `results.json`, which holds each mark's numbers for both docks. The
pictures are the states `layout-a`, `stack-700` and `settings` of `frame`, in light, on each dock, stored with
`rounds.sh put dock-trial/round-1/shots <dir>` and shown by their `raw` address on the branch `design-rounds`.

### Work items

- [x] 1. `.claude/scripts/gui/kit.cjs`: K6 and the saved form as *Implementation details* says, with its header and usage line;
  `.claude/scripts/gui/render_workbench.py`: `_asked`, and the docstring's list of marks (D4, D7); done when the code and review
  say so, and item 3 measures both. **Executor:** main
- [x] 2. `spikes/wp0.1202/trial.sh` (D5); done when `make`, run twice, leaves two worktrees that build and `count` prints the
  U1 and U3 that *Grounding* gives for Lumino. **Executor:** main
- [x] 3. The instrument on Lumino (D4): `.claude/scripts/gui/fixture.sh`, then `trial.sh measure lumino`, each a `RUN` with
  `alone: no`; done when `$G/lumino/<key>/` holds every mark but K4. A mark that Lumino misses, or a `form` not met, is looked
  into before item 4, as a fault of the script (*A fault of a script*) or of the page, and recorded either way.
  **Executor:** main

  > **Outcome — one fault of a script, and `BASE` moved.** The first run, at `b76f693`, met every mark and the saved form but
  > K3 over `physics`, which missed the same actions when measured again alone: 3 of 26 in light and 6 of 26 in dark. In
  > `physics.states.json`, `term-out` pressed the right arrow once from the Nernst–Planck chip, where the switch of
  > migration now stands before Advection, so it turned migration off, and the problem that this left failed the later
  > actions. Two presses reach Advection, and all 26 are good in both themes. `BASE` is the fix's commit, `b6d427c`, and
  > every mark is measured again from it.
  >
  > **Outcome — Lumino meets every mark from `b6d427c`.** The second run took 53 minutes on 30 December 2026 and left 13 results
  > in `$G/lumino/b6d427c5c1a3/`. K1 fails in 0 of 458 runs and K2 in 0 of 916; K3 is met in both themes over all nine states
  > files; K11, K6, the saved form, P1 and P3 are met, and no page raised an error. Items 4 to 6 were built and tested on the
  > same machine meanwhile, which a mark that passes does not depend on.

- [x] 4. The adapter, in the second worktree and kept with `trial.sh save` (D6, D7): `web/package.json` and its lock,
  `web/patches/`, `web/vitest.config.mjs`, `web/licences/`, `web/src/platform/dock.ts` and `workspace.ts`, `web/src/main.tsx`;
  done when the type check passes there and the page opens, splits, moves, closes and restores views. **Executor:** main

  > **Outcome — the adapter stands, and one walk gives the same on both docks.** A throwaway script ran the same commands,
  > presses, keys and drags on Lumino's build and on Dockview's, and compared the areas, the active view, the focus and what
  > a screen reader is told. What Dockview lacked and the adapter now makes good, each a row for *The needs*: Escape during a
  > tab's drag, which Dockview drops all the same; an area hidden by maximising, and its separators, which stay in the
  > reading and keyboard order; a view's scroll position, lost because `onlyWhenVisible` takes its element out of the page;
  > the focus inside a view that a command moves, lost for the same reason; and the description of a view's keys, which the
  > area's one `tabpanel` has to take from the view shown. Maximising is Dockview's own and no code of the project's stays
  > for it. No commercial package is installed, `web/patches/` holds its README alone, and npm verified the signatures of
  > all 225 packages.

- [x] 5. The look and the selectors, kept the same way (D7): `web/src/host.css`, `web/src/frame/frame.css`,
  `web/src/frame/App.tsx`, the five files of `web/tests/`, `tests/gui/frame/test_gui_frame.py` and the four states files that
  *Grounding* names; done when `uv run just web` passes in the second worktree, and there
  `uv run just web-test tests/frame tests/suites tests/views` and `NANOPNP_REQUIRE_BROWSER=1 uv run pytest
  tests/gui/frame/test_gui_frame.py tests/gui/frame/test_gui_tree.py` have run, with U6 filled in and each failure that the
  adapter causes fixed or named. **Executor:** main

  > **Outcome — U6 filled in, and *The needs* as the adapter found them.** Of the 498 component tests, 482 pass unchanged,
  > 14 pass with a selector changed (seven of `tests/frame/tools.test.ts` through one helper) and two fail. Of the 16 browser
  > tests, 15 pass unchanged and one, `test_ver102_c_…`, with a selector changed. The changed selectors stand in seven files
  > of `web/tests/` and not five: `frame.ts` and `analysis.test.ts` found a hidden view by its element, which
  > `onlyWhenVisible` takes out of the page.
  >
  > - `test_ver117_l_vertices_…` fails for that same reason: it reads the rows of a table behind another tab. A user sees no
  >   difference.
  > - `test_ver121_j_a_tab_dragged_…` fails on its distance. It drags a tab by the whole width of its neighbour and expects
  >   the two to change places. Dockview decides by the neighbour's middle, which the pointer then misses by the gap; at
  >   1.05 widths the test passes, in the scrolled bar too.
  >
  > The project's code or a patch closes these rows for Dockview: 2, 3, 4, 5, 6, and 7, because Dockview brings the current tab
  > into sight as it becomes current and not as the bar narrows. Rows 1, 8, 9 and 10 are given. Six rows are new, each something
  > that Lumino gives:
  >
  > | # | The workbench needs | Dockview |
  > |---|---|---|
  > | 11 | Escape during a drag leaves the tab where it was | Own code |
  > | 12 | An area hidden by maximising, and its separators, leave the reading and keyboard order | Own style |
  > | 13 | A view keeps where it was scrolled while its tab is hidden | Own code |
  > | 14 | The focus stays in a view that a command moves | Own code |
  > | 15 | The panel is described by the keys of the view it shows | Own code |
  > | 16 | The dock's separators stay under the page's cards | Own style |
  >
  > Tried outside the results, K6, the saved form and K11 over `frame` are met on Dockview. The walk also found two faults of
  > today's workbench, which no mark counts and which the measures of Lumino leave as they are: its tabs draw no close mark
  > ([REV-0.1202-1](../../project/review/REV-0.1202-1.md)), and the active view may stand behind another
  > ([REV-0.1202-2](../../project/review/REV-0.1202-2.md)).
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. The marks on Dockview (D4): `trial.sh measure dockview`, a `RUN` with `alone: no`; faults of the adapter fixed, a `form`
  not met among them, and every mark measured again, twice at most, with `always` tried only on a miss of P1 or P3; done when
  `$G/dockview/<key>/` holds every mark but K4 under the key of the patch as committed. **Executor:** main

  > **Outcome — the first run missed K2, K11 and P3, and the first of D4's two rounds changes the adapter.** The run of patch
  > `d699fd422e29` took 47 minutes on 30 December 2026. K1, K3, K6, the saved form and P1 were met, and no page raised an
  > error. K2 failed in 850 of 916 runs, K11 over five of the nine states files, and P3 over `analysis`. K2 and K11 over
  > `continuum`, and P3 over `analysis`, gave the same when measured again alone.
  >
  > - **K2** found no marker on the current tab: the adapter drew its edge on an element inside the tab. The tab itself now has it.
  > - **K11** found a tab behind another whose panel did not name it, because Dockview gives the tabs of an area one panel, named
  >   by the current tab. Each view is now the panel of its own tab, and the area owns the view it shows (`aria-owns`).
  > - **P3** counts the canvases in the page, and `onlyWhenVisible` takes the map's out while the revolution stands before it.
  >   Neither context was lost. The mark stays as registered, and D7's `always` keeps both canvases in the page.
  >
  > Tried outside the results, K2 and K11 over `continuum`, P3 over `analysis`, and K6, the saved form, P1 and P3 over
  > `gallery/views` are met. The walk of item 4 gives the same as before the change.
  >
  > `always` alters *The needs* that item 5 found. Row 1 is now closed by the project's code. Rows 13 to 15 are given, because a
  > view no longer leaves the page. Two rows are new, each something that Lumino gives:
  >
  > | # | The workbench needs | Dockview |
  > |---|---|---|
  > | 17 | A view behind another is not drawn, and is laid out anew once shown | Own code |
  > | 18 | A view can take the focus as it is shown, not a frame later | Own style |
  >
  > The builder's U2 for Dockview is therefore 12 again: rows 1 to 7, 11, 12 and 16 to 18.
  >
  > U6 is taken again from the changed adapter. Of the 498 component tests, 489 pass unchanged, eight pass with a selector
  > changed, and one fails: `test_ver121_j_a_tab_dragged_…`, on its distance as before. `test_ver117_l_vertices_…` now passes with
  > a selector changed. The 16 browser tests are as item 5 gives them.
  >
  > **Outcome — Dockview meets every mark at the second run.** The run of patch `8f10a795e3da` from `b6d427c`, the commit that
  > Lumino was measured from, took 50 minutes on 30 December 2026 with nothing beside it, and left 13 results in
  > `$G/dockview/b6d427c5c1a3-8f10a795e3da/`. K1 fails in 0 of 458 runs and K2 in 0 of 916; K3 is met in both themes over all
  > nine states files, 440 of 440 actions; K11, K6, the saved form, P1 and P3 are met, and no page raised an error. After the
  > reload of K6 every box is where it was. The shares of the saved form come back within 0.001, where Lumino gives them
  > exactly; Dockview's boxes are whole pixels. One of D4's two rounds is spent and one is left.
- [x] 8. The walk and the check (D9): `records/design/dock-trial/criteria.md`; done when it holds 55 lines, and the worker's reply
  gives U1 and U2 as recounted and each departure from D7. A fault that it finds is fixed under item 7's limit.
  **Executor:** `np-reviewer`, a worker

  > **Outcome — K4 is not met.** [The walk](../../design/dock-trial/criteria.md) of patch `8f10a795e3da` holds 55 lines: 43 pass,
  > 9 are not applicable and 3 fail, each a fault of the adapter in a criterion that Lumino passes. They are 1.4.10 (four areas
  > side by side make the page 406 px wide at 320 px), 2.5.2 (a press on a tab's 1 px border acts before the release) and 2.5.7
  > (*Grow active area* and *Shrink active area* do nothing from the menu or the palette).
  >
  > **Outcome — D4's second round is skipped, on the author's word.** Offered the round on 30 December 2026, the author answered
  > "Skip, let's decide.", as the main session passed it on. No fix is in the patch, no mark is measured again, and the three
  > misses stand, with these faults that fail no criterion: a narrow window overwrites the saved shares, Backspace on an
  > area's only tab leaves the focus on the page, a middle click no longer closes a tab, and Escape before a pressed tab moves
  > does not cancel the press. Before the word came the build had tried fixes for all but the last. In one throwaway walk of
  > the changed copy none of those six faults showed. The fixes were then taken out, and no mark, test or criterion was run
  > to its end on them, so they count for nothing here.
  >
  > **Outcome — U1 and U2 recounted.** U1 is 15,091 lines for Lumino and 14,935 for Dockview, by the worker and by `trial.sh count`.
  > U2 is 10 for Lumino and 12 for Dockview: rows 1 to 7, 11, 16 and 18 to 20. The number is the builder's of item 7, and the
  > rows are not, because D8's method, applied to the code of both trees, gives:
  >
  > - Row 12 is struck: it follows from maximising, a feature that Lumino lacks and that has no row.
  > - Row 15 is struck: both trees describe a view by its keys with the same code of the project's.
  > - Row 17 is part of row 18, whose style undoes the hiding that Dockview gives.
  > - Row 19 is new: a tab's tooltip holds the whole title. Lumino draws it from `title.caption`; the adapter sets it.
  > - Row 20 is new: a saved tree is put in order as it opens, a split within one of its own direction merged and a view named
  >   twice kept once. Lumino's `normalizeAreaConfig` does it; the adapter's `pruned` does.
  >
  > Without rows 19 and 20 the two docks tie at 10, so U2 is not lower for Dockview on either count.
  >
  > **Outcome — the departures from D7.** The adapter leaves Dockview's least size of 100 px, which an option would lower, and does
  > not make good the middle click. It sets the theme's `gap`, which *The adapter* had not listed. All else holds: every
  > member of `workspace`, the saved form, the pointer's drag, Dockview's own maximising, no private member, no changed file
  > and no commercial package. It also rests on the order of Dockview's elements and on played pointer events.
  >
  > The walk found three faults of today's workbench: [REV-0.1202-3](../../project/review/REV-0.1202-3.md),
  > [REV-0.1202-4](../../project/review/REV-0.1202-4.md) and [REV-0.1202-5](../../project/review/REV-0.1202-5.md).
- [x] 9. The report, `results.json` and the pictures (D3, D8), with U5 read from npm again; done when completion criteria 1 to 3
  hold but for the author's ruling, and `uv run just docs` passes. **Executor:** main

  > **Outcome — [the report](../../design/dock-trial/report.md) recommends Lumino,** by D3's rule: Dockview fails K4 and its U2 is not
  > lower. It was written after the ruling of item 10 and says so. [`results.json`](../../design/dock-trial/results.json) holds
  > each mark for both docks, the six pictures are stored under `dock-trial/round-1/shots`, and npm gave the U5 of
  > *Grounding* again. The report leaves the last commit that holds `spikes/wp0.1202/` to item 11, which removes the folder.

- [x] 10. The author's ruling on the dock, an `ASK` once the report is pushed: "Lumino stays" or "Dockview, by a package of its
  own", the one that D3's rule names first, with the marks, U1 and U2 of both in the question; done when the answer is a row of
  `specification/history/wp0.1202-dockview-trial.md`. **Executor:** main

  > **Outcome — Lumino stays** ([RUL-0.1202-4](../../../specification/history/wp0.1202-dockview-trial.md)). The main session asked on
  > item 8's numbers, before the report was written, once the author had skipped the second round. The author also asked for
  > an artifact on the key differences between the two docks, which the main session makes.

- [x] 11. The close (D2), once the artifact of RUL-0.1202-4 is made, because it needs both copies: RSK-20 says that Lumino
  stays, and ADR-004's table of alternatives gains Dockview with its reason. The holds of RUL-p1150-22, RUL-0.1202-1,
  RUL-0.1202-3 and RUL-0.1202-4 follow; the report names the last commit that holds `spikes/wp0.1202/`; the words on the dock leave *Somebody else's* in
  `records/plans/current.md`, as WP0.1173's item 6 did with its own; a note in `knowledge/07-software-stack/` with its log
  entry; `changelog.d/wp0.1202.md`; `spikes/wp0.1202/` removed and `trial.sh clean` run first; done when completion
  criterion 4 holds and the code and review say so. **Executor:** main

  > **Outcome — the trial's code has left the tree.** Before `trial.sh clean` ran, the Dockview copy's staged change hashed to the
  > `8f10a795e3da…` of the report, and Lumino's copy held no change. The commit named in the report is the branch's head as
  > pushed before the removal. A rebase gives the branch's commits other names, so the report also says how to find the folder
  > in the history of `main`. RSK-20 now names the frame and the states files among the places that hold the dock's class
  > names, as *Grounding* found.

  > **Outcome — the ship's review.** [The review](../../code_reviews/wp0.1202-2.md) found no important fault and six nits.
  > Four are fixed. The joining of the hand-off commits is left to the land, and WP15.03's plan to
  > [REV-0.1202-6](../../project/review/REV-0.1202-6.md). D3's rule, applied again by hand, gives Lumino.
  >
  > **Outcome — cost.** `usage.py --summary` after the ship's review: 2 sessions, 14 sub-agents, 5.0 agent hours and 7 touches;
  > output tokens 0.52 M on Opus 5.6 and 0.23 M on Sonnet 5.6, with 67 M and 40 M read from the cache. The estimate was one
  > session, 4 to 6 agent hours and 5 to 7 touches. One item's first window of `/np-implement` read 11,449 words, over the
  > limit of 10,000.

### Verification

The package changes no code that ships and claims no `VER-` or `VAL-` identifier, so no test is written (§8.2.13 N1). Each
completion criterion is checked by a command whose output the pull request quotes.

| What | How it is checked | Oracle |
|---|---|---|
| K6's script | Item 3's run on Lumino, whose reload `tests/gui/frame/test_gui_frame.py` (VER-102 (c)) holds apart from it; and one run with `--only k6` alone | Met, every box within 2 px; the second run's JSON holds `k6` |
| Criterion 1, the marks | `results.json` against the JSON files in `$G/<dock>/<key>/`, each naming its script and its time | Each mark of D4 but K4 for both docks; the numbers registered in [the marks](../../design/trial/marks.md) |
| Criterion 1, one commit | `about.json` of both docks; `git show <the last commit that holds it>:spikes/wp0.1202/dockview.patch \| sha256sum` | One `BASE`; the patch's hash equals the one in `results.json` |
| K4 | `criteria.md` for Dockview; WP8.19's walk for Lumino | 55 lines, each pass, fail or not applicable, with its evidence or marked not reached by the dock |
| Criterion 2, the upkeep | `trial.sh count`; *The needs* read against `dock.ts` of each tree by the worker of item 8; `npm view` | The worker's count equals the report's |
| D6: no commercial package and no changed file | In the second worktree: `npm ls dockview-enterprise`, `ls web/patches`, and `npx --yes npm@12.2.3 audit signatures` | Empty; `README.md` alone; every signature verified |
| D7: a tree in today's form opens and is written the same on both docks | `form` in the JSON of K6 of each dock: Lumino's at item 3 shows that the listed trees are its own, Dockview's at item 7 that the adapter reads and writes them so | Both trees as *The saved form* lists them, on both docks |
| D7: the project's file holds what the page shows | `test_ver102_c_…` in the second worktree | Passes with a selector changed |
| D7: every member of `workspace` stays | In the second worktree: `git diff --cached --stat HEAD -- web/src/frame web/plugins`, and the type check that `just web` runs | `App.tsx` and `frame.css` alone; no error |
| Criterion 3, the rule | D3 applied to the table of the report by hand, by the ship's review | The recommendation that the rule gives |
| Criterion 4, nothing stays | `git ls-files spikes/wp0.1202` and `git diff origin/main...HEAD --stat -- web src tests`, whose three dots leave out what other packages merged | Both empty |

### Out of scope

| What | Who takes it |
|---|---|
| The switch to Dockview, if the author rules for it | A standalone package that the author starts (RUL-0.1202-2) |
| FlexLayout | Nobody; the author chose Dockview alone (RUL-0.1202-1) |
| Replacing `@lumino/commands` | Nobody; RSK-20 keeps the risk |
| Lumino's patch sent upstream | The author, with the text in [REV-8.16-3](../../project/review/REV-8.16-3.md) |
| C1 to C3, K5, K7, K9, K10 and P2 | Not measured: none of them depends on the dock |

### Open questions

None. The ruling on the dock is item 10's.
