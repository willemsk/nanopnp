# Phase 8 plan: the record

The amended text of [the Phase 8 plan](phase-8-the-workbench-rebuilt.md), quoted as it stood before each amendment
restated it to its current scope (§8.2.16 R4). Read it on demand; the plan states what holds now. A later amendment
appends a dated section below.

**Status: a record of replaced text, last added to on 5 December 2026 (RUL-P8.2-1 to RUL-P8.2-14); it states nothing that holds now.**

---

## Amended 5 December 2026 (RUL-P8.2-1 to RUL-P8.2-14)

Before the plan's pull request merged, the author ruled the kit of the rebuilt workbench, the project's own thin
platform in place of NiceGUI ([the record](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md)).
The plan as planned on 4 December tried NiceGUI on thirteen marks. Its In brief opened:

> **What changes.** Phase 8 rebuilds the workbench, and starts by testing what the rebuild would stand on. One
> package builds the hardest screen the design asks for: a tree of results, a properties pane, and views that
> split and hold tabs, with a map of a hundred thousand cells, a line along a cut, the molecule viewer moved
> between panes and an outline's point dragged. It is built with today's kit and chart library and measured
> against thirteen pass marks fixed today: an accessibility audit, every action by keyboard alone, a state of its
> own in each browser tab, speed, exact values and the look. You see the result before anything else is planned.
> The screen is then thrown away; the scripts and the report stay. Phase 7 goes on beside it.
>
> **Cost.** One session, 5 to 10 agent hours and 6 to 9 times you act. A few Colab compute units for each run on
> a graphics card.
>
> **What could go wrong.** The kit could miss a mark; then a second package builds the
> same screen as a TypeScript application, measured the same way, and you choose. The chart library could be too
> slow on a large map; then the map is drawn another way and you choose. The graphics-card run could fail on
> login or drivers; the report says so and the software number decides.

Its question read:

> This plan answers one question: **do NiceGUI and Plotly carry the workbench's hardest view, accessibly and at a
> production size, before about fifteen packages are built on them?** Its gate is §8.1's, whose first clause is
> the trial. Phase 7 is in flight (WP7.12 to WP7.17 remain), and Phase 8 opens beside it with the trial alone
> (RUL-P8.1-2).

Its last line of *True of the codebase today* read:

> - **The pin has moved.** `uv.lock` holds NiceGUI 4.1.0, whose bundle holds plotly.js 4.2.0; the design document
>   names NiceGUI 3.18 and plotly.js 3.1.1.

Its *Design decisions* closed with:

> | The audit | axe-core, a keyboard script, a walk of each A and AA criterion | The first spike measured none (RUL-P8.1-6) |
> | A miss | Kit marks and chart marks judged apart, each with its alternative | Two rulings chose them (RUL-P8.1-7; ADR-004; WB-57) |

Its first convention read:

> - **JavaScript is a renderer's bridge and nothing else; a renderer is served unmodified, as separate files**
>   (ADR-004's NOTE; CON-09). **No request leaves the server's origin** (VER-78).

The WP8.01 entry read:

> ### WP8.01 — The kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-8)
>
> 1. **Its plan, before any build**, starts from [the round's survey](wp8.01-the-kits-trial.md), fixes each mark's
>    protocol and changes no number: the script, the states, the
>    counts, the list of keyboard actions (K3). It vets axe-core and Google's Colab command-line tool as
>    development tools, with the tool's price in compute units, and names the fixture: a run the library solved on
>    a mesh of at least 100,000 triangles, from example 07's 2WCD, whose default mesh has about 52,000; which
>    model, and its machine time, are registered there.
> 2. **The view**, in `spikes/wp8.01/`, on the locked NiceGUI: a tree of results, a properties pane and a view area
>    of Quasar's splitter and tabs (WB-33); a state per browser tab and an event bus in place of polling; the
>    field map, its contours, outline and mesh in Plotly, each drawing route Plotly offers measured (a 3D mesh seen
>    from above, a raster, contours), and the line along a cut. The layout assumes REV-273's proposals and rules
>    none.
> 3. **The probes**: Mol* moved between two slots; an outline's vertex dragged, stepped by the arrow keys and typed.
> 4. **The measures**, kept under `.claude/scripts/gui/`: the audit, the keyboard run, the frames, the response,
>    the two tabs, and the same run on a Colab T4, which records the renderer string.
> 5. **The report**, `docs/design/trial/report.md`: thirteen lines, each with its number, machine and renderer; the
>    criteria's table; what the build taught; the renders, published for the author's verdict (K8).
> 6. **After the author's ruling**: the view leaves the tree, its last commit named in the report; REV-284 and
>    REV-287 are fixed or ruled; the design document's renderer row and the knowledge base's note take the
>    versions measured; Appendix A's QR-16 row names the audit.
>
> No `VER-` or `VAL-` is proposed and no Tier 3 leg: the trial ships nothing.

The WP8.02 entry read:

> ### WP8.02 — The alternative, measured (provisional; on a miss alone; RUL-P8.1-7)
>
> On a kit mark's miss, the same view as a TypeScript application with React; on a chart mark's miss, the same map
> by another renderer inside NiceGUI, vtk.js or the workbench's own canvas. Each is measured by WP8.01's scripts,
> and the author rules. It waits on WP8.01's report; with every mark passed it is not built.

The foundations' provisional entry read:

> - **The workbench's foundations**: the survey's steps, a state and a link bus per browser client, view hosts with
>   Plotly, one form, the workspace, the views moved suite by suite, the style in the shared parts.

Open decisions 3, 4 and 7 read:

> | 3 | The marks: smoothness, the audit, a miss, the table | **Settled**: RUL-P8.1-5 to RUL-P8.1-8 |
> | 4 | The sequence | **Settled**: one trial package (RUL-P8.1-9) |
> | 7 | The kit, on a kit mark's miss; the chart library, on a chart mark's; whether trame is measured | The author, on WP8.01's report and WP8.02's |

*The pass marks* held thirteen marks. Twelve keep their numbers and their passing clauses; K5's idle clause and
K8 read:

> | K5 | A state per tab | Two tabs hold different selections and shown runs, each kept over a reload; an idle page receives only the kit's heartbeat for 10 s | The survey's seam 4 | Passes |
> | K8 | The look | Built at `tokens.css` in both themes and densities; no file of NiceGUI, Quasar or Plotly modified; JavaScript in a renderer's bridge alone; and the author's verdict that the kit does not limit the design | ADR-004's NOTE; CON-09; BC13 | The author's |

P1's passing clause read "Moved between two slots, its scene is built once". Its *On a miss* read:

> **On a miss.** A K mark: WP8.02 builds the TypeScript application, and the author rules ADR-004's NOTE. A C mark:
> WP8.02 draws the map by another renderer, and the author rules WB-57. P1: Mol* keeps a fixed pane in the
> workspace's design. P2: the outline editor keeps its canvas, and the author rules WB-57's reach. No number is
> argued again once it is known; a mark is changed only by a ruling before a run.

Its predictions for K1, K3 and K7 read "Faults in the kit's tree and splitter, fixed through its options", "The
canvas actions need paths the trial writes" and "50 to 100 ms; the spike's front end took 26 ms"; P1's read
"Unknown".
