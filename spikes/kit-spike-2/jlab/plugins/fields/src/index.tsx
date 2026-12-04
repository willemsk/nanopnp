// The fields suite as a plugin: the (r, z) map and the cut line, drawn by Plotly through plots.ts, in React.
// Portable: it imports only its own libraries and, as types, the workbench interface.

import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { plotCut, plotMap, purgePlot, resizePlot } from "./shared/plots";
import type { Tree } from "./shared/api";
import type { Plugin, ViewContext, ViewHandle, WorkbenchApi } from "./shared/workbench-api";

let wb: WorkbenchApi;
let tree: Promise<Tree>;

async function labels(context: ViewContext) {
  const t = await tree;
  const project = t.projects.find((p) => p.runs.some((r) => r.id === context.run));
  const run = project?.runs.find((r) => r.id === context.run);
  return { quantity: run?.quantities.find((q) => q.id === context.quantity)?.label ?? context.quantity, run: `${project?.label ?? ""} · ${run?.label ?? context.run}` };
}

/** One drawing: redrawn when its run's z or the theme changes; it draws only while it has a size. */
function Plot({ context, resized }: { context: ViewContext; resized: { current: () => void } }) {
  const element = useRef<HTMLDivElement>(null);
  const [z, setZ] = useState(() => wb.state.cut(context.run));
  const [names, setNames] = useState({ quantity: context.quantity, run: context.run });
  useEffect(() => void labels(context).then(setNames), [context]);
  useEffect(() => {
    const offCut = wb.state.on("cut", () => setZ(wb.state.cut(context.run)));
    const pending = { stale: true };
    let drawing = false;
    const draw = async () => {
      const el = element.current;
      if (!el || el.offsetWidth === 0 || drawing) return;
      drawing = true;
      pending.stale = false;
      try {
        const cutZ = wb.state.cut(context.run), { quantity } = await labels(context);
        if (context.kind === "map") await plotMap(el, await mapData(context), { scale: "Viridis", contours: true, cutZ, label: quantity });
        else await plotCut(el, await wb.data.cut(context.run, context.quantity, cutZ), quantity);
        wb.drawn(context.id);
      } finally {
        drawing = false;
        if (pending.stale) void draw();
      }
    };
    const redraw = () => { pending.stale = true; void draw(); };
    const offTheme = wb.state.on("theme", redraw);
    resized.current = () => (pending.stale ? void draw() : element.current && resizePlot(element.current));
    redrawers.set(context.id, redraw);
    return () => { offCut(); offTheme(); redrawers.delete(context.id); };
  }, [context, resized]);
  useEffect(() => redrawers.get(context.id)?.(), [z, context.id]);
  return (
    <div className="fields-view">
      <div className="fields-head"><b>{names.quantity}</b><span>{names.run}</span><span className="fields-z">z = {z} nm</span></div>
      <div className="fields-plot" ref={element} role="img" aria-label={`${names.quantity}, ${context.kind === "map" ? "map in (r, z) with the cut marked" : `along r at z = ${z} nm`}`} />
    </div>
  );
}
const redrawers = new Map<string, () => void>();
const maps = new Map<string, ReturnType<WorkbenchApi["data"]["map"]>>();
const mapData = (c: ViewContext) => maps.get(`${c.run}:${c.quantity}`) ?? (maps.set(`${c.run}:${c.quantity}`, wb.data.map(c.run, c.quantity)), maps.get(`${c.run}:${c.quantity}`)!);

function mount(element: HTMLElement, context: ViewContext): ViewHandle {
  const root = createRoot(element);
  const resized = { current: () => {} };
  root.render(<Plot context={context} resized={resized} />);
  return {
    resize: () => resized.current(),
    dispose: () => { const plot = element.querySelector<HTMLElement>(".fields-plot"); if (plot) purgePlot(plot); root.unmount(); },
  };
}

const kind = (name: "map" | "cut", noun: string) => ({ kind: name, title: (c: ViewContext) => `${noun} · ${c.run} · ${c.quantity}`, mount });

const plugin: Plugin = {
  name: "fields",
  api: 1,
  activate(workbench) {
    wb = workbench;
    tree = wb.data.tree();
    wb.views.register(kind("map", "Map"));
    wb.views.register(kind("cut", "Cut"));
    wb.commands.register({
      id: "fields:open-map", label: "Open the map of a quantity", group: "view",
      enabled: () => wb.views.active() !== null,
      run: (args) => {
        const active = wb.views.active();
        const run = String(args?.run ?? active?.run ?? ""), quantity = String(args?.quantity ?? active?.quantity ?? "");
        if (run && quantity) wb.views.open("map", run, quantity);
      },
    });
    wb.commands.register({
      id: "fields:open-cut", label: "Open the cut line", keys: ["Alt Shift C"], group: "view",
      enabled: () => wb.views.active() !== null,
      run: () => { const a = wb.views.active(); if (a) wb.views.open("cut", a.run, a.quantity); },
    });
    const style = document.createElement("style");
    style.textContent = CSS;
    document.head.appendChild(style);
  },
};
export default plugin;

const CSS = `
.fields-view { display: flex; flex-direction: column; height: 100%; }
.fields-head { flex: none; display: flex; gap: 10px; align-items: baseline; padding: 6px 12px 2px; white-space: nowrap; overflow: hidden; font-size: var(--text-sm); }
.fields-head span { color: var(--muted); }
.fields-head .fields-z { margin-left: auto; font-family: var(--font-num); }
.fields-plot { flex: 1 1 0; min-height: 0; }
`;
