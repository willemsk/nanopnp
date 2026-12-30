# The trial of Dockview in Lumino's place: the report

30 December 2026. WP0.1202 put Dockview's free package under a copy of today's workbench and measured both docks with the same
scripts, from one commit and on one machine ([the plan](../../plans/standalone/wp0.1202-dockview-trial.md)). The dock is the
library that holds the views: its tabs, its split areas and the separators between them.

**The recommendation is Lumino.** The rule was fixed before any number of Dockview's was known (RUL-0.1202-3): recommend Dockview
only if it passes every mark with its free package, unmodified, and leaves the project less of its own code and fewer
workarounds. Two of its conditions fail. Dockview's copy fails three accessibility criteria that Lumino passes (K4), and it
needs 12 workarounds where Lumino needs 10. It does need less code of the project's own, by 156 lines in 15,091.

**You ruled "Lumino stays"** ([RUL-0.1202-4](../../../specification/history/wp0.1202-dockview-trial.md)), on the numbers below as the
session gave them to you and before this page was written.

## The marks

Each number stands as Phase 8 registered it in [the marks](../trial/marks.md), and [`results.json`](results.json) holds what each
script printed in short.

| Mark | Lumino | Dockview |
|---|---|---|
| K1 The audit tool | Met: 0 of 458 runs with an axe-core violation | Met: 0 of 458 |
| K2 The project's measures | Met: 0 of 916 runs failing | Met: 0 of 916 |
| K3 Keyboard alone | Met: 440 of 440 actions, over nine states files and both themes | Met: 440 of 440 |
| **K4 The 55 criteria** | Met: 46 pass, 9 not applicable ([WP8.19's walk](../audit/wp8.19-criteria.md)) | **Not met**: 43 pass, 3 fail, 9 not applicable ([the walk](criteria.md)) |
| K6 The arrangement over a reload | Met: every area back within 0 px | Met: within 0 px |
| The saved form, beside K6 | Met: the shares come back exactly | Met: within 0.001 |
| K11 The dock's structure | Met over nine states files. Its tabs draw no close mark, so none is counted | Met over nine, every close mark good |
| P1 The molecule moved and hidden | Met: drawn once, one canvas, no context lost, in three states files | Met, the same |
| P3 A 3D view moved and hidden | Met: drawn once, one canvas, no context lost, in two states files | Met, the same, once every view stays in the page |

No page raised an error on either dock. K4 was walked on Dockview alone, and the steps that failed there were then run on Lumino.

**How Dockview got there.** Its first run missed K2, K11 and P3. K2 and K11 were faults of the copy, and P3 was met once
Dockview was told to keep hidden views in the page (its option `always`). The second run met them all. A further round of fixes
was allowed for K4's misses, and you skipped it.

## The upkeep facts

U1 and U2 decide under the rule; the others are given and decide nothing.

| Fact | Lumino | Dockview |
|---|---|---|
| **U1** The project's own code in `web/src/`, in lines | 15,091 (`dock.ts` 452, `workspace.ts` 694) | 14,935 (426 and 542) |
| **U2** Workarounds, the rows below that the project closes | 10 | 12 |
| U3 The library's class names in `web/src/` | 11, of which 5 in TypeScript | 12, of which 10 in TypeScript |
| U3 The library's private members | None | None, but the copy rests on the order of Dockview's elements and plays pointer events to move a separator |
| U4 The host's scripts and sheets, gzip | 443,765 and 10,420 bytes | 490,541 and 19,762 bytes |
| U5 Accounts that publish it on npm | 7; the first trial counted three or four active maintainers | 1 |
| U5 Releases and major versions in the last year | 7 releases, all of version 2 | 43 releases, versions 5 to 8 |
| U5 Licence | BSD-3-Clause | MIT |
| U5 Moved to a paid package | None known | Docking and moving between areas by the keyboard, since 8.0 of August 2026 |
| U6 Component tests, of 498 | All of them are written for it | 489 pass unchanged, 8 with a selector changed, 1 fails |
| U6 Browser tests of the frame, 16 | All of them are written for it | 15 pass unchanged, 1 with a selector changed |

U1 and the class names are `trial.sh count`'s, U5 is `npm view`'s on 30 December 2026, and U2 is the table below. The one test
that fails, `test_ver121_j_a_tab_dragged_…`, drags a tab by its neighbour's width and expects the two to change places; Dockview
changes them a few pixels later.

A workbench on Dockview would still ship `@lumino/commands`, which runs the commands and shortcuts.

### The needs

A row counts for a dock where the project's own code, its style or a patch closes it.

| # | The workbench needs | Lumino | Dockview |
|---|---|---|---|
| 1 | A tab names its panel | Counts | Counts |
| 2 | A close mark hidden from a screen reader, and Delete closes the tab | Counts | Counts |
| 3 | A separator with a role, a name, a value and the focus | Counts | Counts |
| 4 | A separator moved by the arrows | Counts | Counts |
| 5 | A tab current on the release, not on the press | Counts | Counts |
| 6 | Tab follows the areas as they are laid out | Counts | Counts |
| 7 | The current tab brought into sight in a bar that scrolls | Counts | Counts, as the bar narrows |
| 8 | A tab dragged in a scrolled bar lands where it is let go | Counts, by the patch | Given |
| 9 | Areas keep their shares when the window changes size | Counts | Given, but not under 100 px |
| 10 | A separator moved by a key is reported, so that it is saved | Counts | Given |
| 11 | Escape during a drag leaves the tab where it was | Given | Counts |
| 13 | A view keeps where it was scrolled while its tab is hidden | Given | Given, by `always` |
| 14 | The focus stays in a view that a command moves | Given | Given, by `always` |
| 16 | The dock's separators stay under the page's cards | Given | Counts |
| 18 | A view can take the focus as it is shown, and one behind another is not drawn | Given | Counts |
| 19 | A tab's tooltip holds its whole title | Given | Counts |
| 20 | A saved arrangement is put in order as it opens | Given | Counts |
| | **U2** | **10** | **12** |

The build had numbered rows 12, 15 and 17 as well. The second reader's recount struck two and folded the third into row 18, and it
added rows 19 and 20 ([the plan's item 8](../../plans/standalone/wp0.1202-dockview-trial.md) gives the reasons). The count turns on
such choices: without rows 19 and 20 the docks tie at 10. The rule asks for fewer, so a tie also recommends Lumino.

## What is wrong with either

**Left in Dockview's copy.** The first three are K4's misses. All were found on the copy as measured, and none is fixed in it.

1. *Grow active area* and *Shrink active area* do nothing from the *View* menu or the *Commands* palette, so a pointer that cannot
   drag cannot move a separator (2.5.7).
2. At 320 × 256 four areas side by side make the page 406 px wide, because the copy leaves Dockview's least size of 100 px (1.4.10).
3. A press on a tab's 1 px border brings it to the front before the release (2.5.2).
4. A window narrow enough to meet that 100 px overwrites the project's saved shares at the next change.
5. Backspace on an area's only tab leaves the keyboard focus on the page.
6. A middle click no longer closes a tab.
7. Escape, pressed before a pressed tab has moved, does not cancel the press.

These are faults of the copy more than limits of Dockview. Before you skipped the round, the build had tried fixes for the first
six, and in one throwaway walk none of the six showed. The fixes were taken out and never measured. Closing the sixth would have
been one more workaround.

**Found in today's workbench, on Lumino.** Each has a review item of its own:

- No tab draws its close mark ([REV-0.1202-1](../../project/review/REV-0.1202-1.md)).
- The active view may stand behind another ([REV-0.1202-2](../../project/review/REV-0.1202-2.md)).
- The focus is lost as a view closes or moves by its tab ([REV-0.1202-3](../../project/review/REV-0.1202-3.md)).
- *Grow active area* and *Shrink active area* do nothing from the palette ([REV-0.1202-4](../../project/review/REV-0.1202-4.md)).
- A wide equation has no keyboard stop at 320 px, on both docks ([REV-0.1202-5](../../project/review/REV-0.1202-5.md)).

**Fixed in a script.** The first run on Lumino missed K3 over Physics, because a step of `physics.states.json` pressed an arrow once
where the screen now needs two presses. Both docks were measured from the commit that fixed it.

## How they look

The same three states of the frame in light, Lumino first. Dockview's tabs show their close mark, and Lumino's should
(REV-0.1202-1).

| State | Lumino | Dockview |
|---|---|---|
| Two areas side by side | ![Two areas side by side on Lumino](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/layout-a-lumino.png) | ![Two areas side by side on Dockview](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/layout-a-dockview.png) |
| A window 700 px wide | ![A 700 px window on Lumino](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/stack-700-lumino.png) | ![A 700 px window on Dockview](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/stack-700-dockview.png) |
| The settings over the views | ![The settings on Lumino](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/settings-lumino.png) | ![The settings on Dockview](https://github.com/willemsk/nanopnp/raw/design-rounds/dock-trial/round-1/shots/settings-dockview.png) |

## What was measured, and how to run it

| | |
|---|---|
| Commit of both copies | `b6d427c5c1a39ba7167a2224ba621029c9523e34` |
| Dockview's change, `dockview.patch` | SHA-256 `8f10a795e3dada6420522bc93ed661daede4106c5bbd9d0c3fc3e5f299774a67` |
| Lumino | `@lumino/widgets` 2.11.0, with the project's patch |
| Dockview | `dockview-core` and `dockview` 8.11.1, no changed file and no `dockview-enterprise` |
| Machine | The sessions' container, Chromium 159.0.8154.112 on SwiftShader, 1440 × 900 unless a state names its own size |

The package's close removed `spikes/wp0.1202/`, which held Dockview's change and the script that builds both copies. The last
commit that holds it is `3f5481aecfb577244bbd1e4005f2e9ad85cae9e5`, of the build's branch as it was pushed. To run either copy:

```bash
git fetch origin 3f5481aecfb577244bbd1e4005f2e9ad85cae9e5
git worktree add --detach <a new folder> 3f5481aecfb577244bbd1e4005f2e9ad85cae9e5
cd <that folder>
spikes/wp0.1202/trial.sh make             # builds both copies in nanopnp-dock-trial/, beside the main checkout
spikes/wp0.1202/trial.sh serve dockview   # or lumino: starts one to try
spikes/wp0.1202/trial.sh clean            # removes both
```

That commit is not on `main`, where the branch's commits have other names. Should GitHub no longer serve it, take the parent of the
commit that `git log -1 --format=%H main -- spikes/wp0.1202` names, and set `BASE` in the script to the commit on `main` titled
*fix: Physics' key walk takes Advection out again*.

## What the trial does not show

- **A finished switch.** The copy is a trial's code. A switch would have been planned and built afresh, with its own tests.
- **A screen reader in use.** No person tried either dock with one. What it would say was read from Chromium's accessibility tree.
- **Another browser, or touch.** Both docks were driven in Chromium alone, with a mouse and keys.
- **Speed.** No mark here times the dock, and none that does was run.
- **FlexLayout.** It was not built, by your choice (RUL-0.1202-1).
