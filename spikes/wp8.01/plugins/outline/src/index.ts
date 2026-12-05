// The outline plugin: the protein's conditioned contour as an editor, drawn by Plotly in SVG. A vertex is
// selected by key or by pointer and moved by key, by pointer or by its r and z in the properties pane. The
// edits stay in the page: the trial measures the editor, not a geometry the solver reads.

import Plotly from "plotly.js-dist-min";
import type { Tree } from "./shared/api";
import { purgePlot, resizePlot } from "./shared/plots";
import type { Plugin, ViewContext, ViewProperty, WorkbenchApi } from "./shared/workbench-api";

let wb: WorkbenchApi;
let tree: Tree | null = null;

const STEP = 0.05; // nm a key moves the vertex; ten times with Shift
const HIT = 12; // px within which a press takes a vertex
const CONFIG = { responsive: false, displaylogo: false, displayModeBar: false };

const STYLE = `
.ol-view { display: flex; flex-direction: column; height: 100%; min-height: 0; }
.ol-head { display: flex; align-items: center; gap: 10px; padding: 4px 8px; min-height: 34px; border-bottom: 1px solid var(--line); font-size: var(--text-sm); }
.ol-title { font-weight: 600; }
.ol-muted { color: var(--muted); }
.ol-readout { margin: 0; padding: 2px 8px; min-height: 22px; font-size: var(--text-sm); color: var(--muted); border-bottom: 1px solid var(--line); font-variant-numeric: tabular-nums; }
.ol-plot { flex: 1; min-height: 0; position: relative; touch-action: none; }
.ol-plot:focus-visible { outline: var(--focus-width) solid var(--focus); outline-offset: -2px; }
.ol-error { color: var(--err); margin: 8px; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
`;

function tokens() {
  const style = getComputedStyle(document.documentElement);
  const read = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    paper: read("--canvas-plot", "#ffffff"),
    ink: read("--canvas-plot-ink", "#16181d"),
    line: read("--line", "#d9dce3"),
    accent: read("--accent", "#5b3fd6"),
  };
}

const runOf = (id: string) => tree?.projects.flatMap((p) => p.runs).find((r) => r.id === id);

class OutlineView {
  points: [number, number][] = [];
  selected = 0;
  private full = true;
  private moved = false;
  private busy = false;
  private stops: (() => void)[] = [];
  private dragging: number | null = null;

  constructor(readonly element: HTMLElement, readonly readout: HTMLElement, readonly ctx: ViewContext) {}

  async load(): Promise<void> {
    const { points } = await wb.data.contour(this.ctx.run);
    // A closed polygon may repeat its first point; the editor holds each vertex once.
    const [first, last] = [points[0], points.at(-1)!];
    this.points = points.length > 1 && first[0] === last[0] && first[1] === last[1] ? points.slice(0, -1) : points.map((p) => [...p] as [number, number]);
    this.stops.push(wb.state.on("theme", () => this.request(true)));
    this.listen();
    this.request(true);
  }

  /** Ask for a draw; one runs at a time, on the next frame, with the latest vertices. */
  request(full = false): void {
    if (full) this.full = true;
    else this.moved = true;
    if (this.busy || this.element.offsetWidth === 0 || this.points.length === 0) return;
    this.busy = true;
    requestAnimationFrame(() => {
      const full = this.full, moved = this.moved;
      this.full = this.moved = false;
      const work = full ? this.drawAll() : moved ? this.drawMoved() : Promise.resolve();
      work
        .then(() => {
          this.say();
          wb.drawn(this.ctx.id);
        })
        .catch((error) => console.error(`${this.ctx.id}: draw failed`, error))
        .finally(() => {
          this.busy = false;
          if (this.full || this.moved) this.request(this.full);
        });
    });
  }

  private traces(): { x: number[][]; y: number[][] } {
    const ring = [...this.points, this.points[0]];
    const [r, z] = this.points[this.selected];
    return { x: [ring.map((p) => p[0]), [r]], y: [ring.map((p) => p[1]), [z]] };
  }

  private async drawAll(): Promise<void> {
    const t = tokens();
    const { x, y } = this.traces();
    const rs = this.points.map((p) => p[0]), zs = this.points.map((p) => p[1]);
    const pad = 0.6;
    const axis = { color: t.ink, gridcolor: t.line, zerolinecolor: t.line, linecolor: t.ink, autorange: false, fixedrange: true };
    await Plotly.react(
      this.element,
      [
        { type: "scatter", mode: "lines+markers", x: x[0], y: y[0], line: { color: t.ink, width: 1.5 }, marker: { color: t.ink, size: 5 }, hoverinfo: "skip" },
        { type: "scatter", mode: "markers", x: x[1], y: y[1], marker: { color: t.accent, size: 13, line: { color: t.paper, width: 2 } }, hoverinfo: "skip" },
      ],
      {
        paper_bgcolor: t.paper, plot_bgcolor: t.paper, font: { color: t.ink, family: "inherit", size: 12 },
        margin: { l: 56, r: 16, t: 12, b: 44 }, showlegend: false, dragmode: false, hovermode: false,
        xaxis: { ...axis, title: { text: "r (nm)" }, range: [Math.max(0, Math.min(...rs) - pad), Math.max(...rs) + pad] },
        yaxis: { ...axis, title: { text: "z (nm)" }, range: [Math.min(...zs) - pad, Math.max(...zs) + pad], scaleanchor: "x", scaleratio: 1 },
      },
      CONFIG,
    );
  }

  private async drawMoved(): Promise<void> {
    const { x, y } = this.traces();
    await Plotly.restyle(this.element, { x, y }, [0, 1]);
  }

  /** The selected vertex as drawn: the centre of its marker on screen, in CSS pixels; null before a draw. */
  pixels(): [number, number] | null {
    const marker = this.element.querySelectorAll(".scatterlayer .trace")[1]?.querySelector("path.point");
    if (!marker) return null;
    const box = marker.getBoundingClientRect();
    return [box.left + box.width / 2, box.top + box.height / 2];
  }

  /** Screen pixels to nm, by the axes as last drawn. */
  private toNm(x: number, y: number): [number, number] | null {
    const full = (this.element as any)._fullLayout;
    if (!full) return null;
    const box = this.element.getBoundingClientRect();
    return [full.xaxis.p2l(x - box.left - full.xaxis._offset), full.yaxis.p2l(y - box.top - full.yaxis._offset)];
  }

  private nearest(x: number, y: number): number | null {
    const full = (this.element as any)._fullLayout;
    if (!full) return null;
    const box = this.element.getBoundingClientRect();
    let best: number | null = null, bestD = HIT * HIT;
    this.points.forEach(([r, z], k) => {
      const dx = box.left + full.xaxis._offset + full.xaxis.l2p(r) - x, dy = box.top + full.yaxis._offset + full.yaxis.l2p(z) - y;
      if (dx * dx + dy * dy <= bestD) (bestD = dx * dx + dy * dy), (best = k);
    });
    return best;
  }

  /** Press a vertex and drag it; a press elsewhere does nothing. */
  private listen(): void {
    const down = (event: PointerEvent) => {
      const hit = this.nearest(event.clientX, event.clientY);
      if (hit === null) return;
      event.preventDefault();
      event.stopPropagation();
      this.element.focus();
      this.select(hit);
      this.dragging = event.pointerId;
      this.element.setPointerCapture(event.pointerId);
    };
    const move = (event: PointerEvent) => {
      if (this.dragging !== event.pointerId) return;
      const at = this.toNm(event.clientX, event.clientY);
      if (at) this.place(at[0], at[1]);
    };
    const up = (event: PointerEvent) => {
      if (this.dragging !== event.pointerId) return;
      this.dragging = null;
      this.element.releasePointerCapture(event.pointerId);
    };
    this.element.addEventListener("pointerdown", down, true);
    this.element.addEventListener("pointermove", move);
    this.element.addEventListener("pointerup", up);
    this.element.addEventListener("pointercancel", up);
  }

  select(k: number): void {
    const n = this.points.length;
    this.selected = ((k % n) + n) % n;
    this.request();
    wb.views.changed(this.ctx.id);
  }

  /** Put the selected vertex at (r, z) nm; r stays on the axis's side. */
  place(r: number, z: number): void {
    if (!Number.isFinite(r) || !Number.isFinite(z)) return;
    this.points[this.selected] = [Math.max(0, r), z];
    this.request();
    wb.views.changed(this.ctx.id);
  }

  nudge(dr: number, dz: number, large: boolean): void {
    const [r, z] = this.points[this.selected], step = STEP * (large ? 10 : 1);
    this.place(r + dr * step, z + dz * step);
  }

  private say(): void {
    const [r, z] = this.points[this.selected];
    this.readout.textContent = `Vertex ${this.selected + 1} of ${this.points.length} at r = ${r.toFixed(3)} nm, z = ${z.toFixed(3)} nm.`;
  }

  properties(): ViewProperty[] {
    if (this.points.length === 0) return [];
    const [r, z] = this.points[this.selected];
    return [
      { id: "outline-r", label: "r (nm)", value: r, step: STEP, digits: 3, set: (v) => this.place(v, this.points[this.selected][1]) },
      { id: "outline-z", label: "z (nm)", value: z, step: STEP, digits: 3, set: (v) => this.place(this.points[this.selected][0], v) },
    ];
  }

  probe(): Record<string, unknown> {
    return { vertices: this.points.length, selected: this.selected, at: this.points[this.selected] ?? null, pixels: this.pixels() };
  }

  dispose(): void {
    this.stops.forEach((stop) => stop());
    purgePlot(this.element);
  }
}

const views = new Map<string, OutlineView>();

function activeOutline(): OutlineView {
  const view = wb.views.active();
  const outline = view && views.get(view.id);
  if (!outline) throw new Error("the active view is not an outline");
  return outline;
}

function mount(element: HTMLElement, ctx: ViewContext) {
  const run = runOf(ctx.run);
  const box = Object.assign(document.createElement("div"), { className: "ol-view" });
  const head = Object.assign(document.createElement("div"), { className: "ol-head" });
  head.append(
    Object.assign(document.createElement("span"), { className: "ol-title", textContent: "Protein outline" }),
    Object.assign(document.createElement("span"), { className: "ol-muted", textContent: run?.label ?? ctx.run }),
  );
  const readout = Object.assign(document.createElement("p"), { className: "ol-readout" });
  readout.setAttribute("aria-live", "polite");
  const help = Object.assign(document.createElement("p"), {
    className: "sr-only",
    id: `ol-help-${ctx.id.replace(/\W/g, "_")}`,
    textContent: "Right bracket and left bracket select the next and the previous vertex; arrows move it by 0.05 nm, with Shift by 0.5 nm. Its r and z are in the properties pane.",
  });
  const plot = Object.assign(document.createElement("div"), { className: "ol-plot", tabIndex: 0 });
  plot.setAttribute("role", "application");
  plot.setAttribute("aria-roledescription", "outline editor");
  plot.setAttribute("aria-label", `Protein outline of ${run?.label ?? ctx.run}, over r and z`);
  plot.setAttribute("aria-describedby", help.id);
  box.append(head, readout, help, plot);
  element.append(box);

  const view = new OutlineView(plot, readout, ctx);
  views.set(ctx.id, view);
  plot.addEventListener("keydown", (event) => {
    const arrows: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    if (event.key in arrows) view.nudge(...arrows[event.key], event.shiftKey);
    else if (event.key === "]") view.select(view.selected + 1);
    else if (event.key === "[") view.select(view.selected - 1);
    else return;
    event.preventDefault();
    event.stopPropagation();
  });
  view.load().catch((error) => box.append(Object.assign(document.createElement("p"), { className: "ol-error", textContent: `The outline did not arrive: ${error.message}` })));
  return {
    resize: () => (resizePlot(plot), view.request(true)),
    probe: () => view.probe(),
    properties: () => view.properties(),
    dispose: () => (views.delete(ctx.id), view.dispose(), element.replaceChildren()),
  };
}

/** The run to edit: the command's argument, the active view's or the tree's selected one. */
function targetRun(args?: Record<string, unknown>): string {
  if (typeof args?.run === "string") return args.run;
  const active = wb.views.active();
  if (active) return active.run;
  const run = (wb.state.selection() ?? "").split(":")[0];
  if (run) return run;
  throw new Error("choose a run in the results tree first");
}

const onOutline = () => wb.views.active()?.kind === "outline";

const plugin: Plugin = {
  name: "outline",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    tree = await wb.data.tree();
    document.head.append(Object.assign(document.createElement("style"), { textContent: STYLE }));
    wb.views.register({ kind: "outline", title: (ctx) => `Outline · ${runOf(ctx.run)?.label ?? ctx.run}`, mount });
    wb.commands.register({ id: "outline:open", label: "Open the protein's outline", group: "view", run: (args) => wb.views.open("outline", targetRun(args), "contour") });
    wb.commands.register({ id: "outline:select-next", label: "Select the next vertex (] in the outline)", group: "view", enabled: onOutline, run: () => activeOutline().select(activeOutline().selected + 1) });
    wb.commands.register({ id: "outline:select-previous", label: "Select the previous vertex ([ in the outline)", group: "view", enabled: onOutline, run: () => activeOutline().select(activeOutline().selected - 1) });
    const moves: [string, string, number, number][] = [["left", "←", -1, 0], ["right", "→", 1, 0], ["up", "↑", 0, 1], ["down", "↓", 0, -1]];
    for (const [way, key, dr, dz] of moves) {
      wb.commands.register({
        id: `outline:move-${way}`,
        label: `Move the vertex ${way} by 0.05 nm (${key} in the outline; with Shift, 0.5 nm)`,
        group: "view",
        enabled: onOutline,
        run: (args) => activeOutline().nudge(dr, dz, args?.shift === true),
      });
    }
  },
};

export default plugin;
