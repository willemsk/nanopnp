// The fields plugin: the (r, z) map and the cut line, written with React (its own copy) and drawn by
// Plotly through plots.ts. It knows the host only through WorkbenchApi.

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import type { CutData, MapData, Tree } from "./shared/api";
import { plotCut, plotMap, purgePlot, resizePlot, SCALES, type Scale } from "./shared/plots";
import type { Plugin, ViewContext, WorkbenchApi } from "./shared/workbench-api";
import "./fields.css";

let wb: WorkbenchApi;
let tree: Tree = { projects: [], window: { r: [0, 10], z: [-10, 15] } };

const find = (ctx: { run: string; quantity: string }) => {
  const run = tree.projects.flatMap((p) => p.runs).find((r) => r.id === ctx.run);
  return { run, quantity: run?.quantities.find((q) => q.id === ctx.quantity) };
};

/**
 * Draws into one element, one draw at a time, and only when the element has a size: a draw asked for
 * while the view is hidden waits for the host's resize().
 */
function painter(element: HTMLElement, viewId: string) {
  let pending: (() => Promise<void>) | null = null;
  let queue = Promise.resolve();
  const flush = () => {
    if (!pending || element.offsetWidth === 0) return;
    const draw = pending;
    pending = null;
    queue = queue.then(draw).then(() => wb.drawn(viewId), (error) => console.error(`${viewId}: draw failed`, error));
  };
  return {
    draw(fn: () => Promise<void>) {
      pending = fn;
      flush();
    },
    resize() {
      if (pending) flush();
      else resizePlot(element);
    },
  };
}

function useTopic<T>(topic: "cut" | "theme", read: () => T): T {
  return useSyncExternalStore((listener) => wb.state.on(topic, listener), read);
}

function FieldView({ ctx, link }: { ctx: ViewContext; link: { resize: () => void } }) {
  const plot = useRef<HTMLDivElement>(null);
  const paint = useRef<ReturnType<typeof painter>>(null);
  const z = useTopic("cut", () => wb.state.cut(ctx.run));
  const theme = useTopic("theme", () => wb.state.theme());
  const [scale, setScale] = useState<Scale>("Viridis");
  const [contours, setContours] = useState(true);
  const [map, setMap] = useState<MapData | null>(null);
  const [cut, setCut] = useState<CutData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const { run, quantity } = find(ctx);
  const label = quantity?.label ?? ctx.quantity;

  useEffect(() => {
    const element = plot.current!;
    paint.current = painter(element, ctx.id);
    link.resize = () => paint.current?.resize();
    return () => purgePlot(element);
  }, []);
  useEffect(() => {
    if (ctx.kind === "map") wb.data.map(ctx.run, ctx.quantity).then(setMap, (e) => setError(e.message));
  }, []);
  useEffect(() => {
    if (ctx.kind !== "cut") return;
    let current = true;
    wb.data.cut(ctx.run, ctx.quantity, z).then((data) => current && setCut(data), (e) => setError(e.message));
    return () => void (current = false);
  }, [z]);
  const mapZ = ctx.kind === "map" ? z : null; // a cut line redraws on new data, not on z alone
  useEffect(() => {
    const element = plot.current!;
    if (ctx.kind === "map" && map) paint.current!.draw(() => plotMap(element, map, { scale, contours, cutZ: z, label }));
    if (ctx.kind === "cut" && cut) paint.current!.draw(() => plotCut(element, cut, label));
  }, [map, cut, mapZ, theme, scale, contours]);

  return (
    <div className="fields-view">
      <div className="fields-head">
        <span className="fields-title">
          {label} <span className="fields-muted">{run?.label ?? ctx.run}</span>
        </span>
        <span className="fields-muted">{ctx.kind === "map" ? `cut at z = ${z}\u202Fnm` : `along r at z = ${z}\u202Fnm`}</span>
        <span className="fields-spacer" />
        {ctx.kind === "map" && (
          <>
            <label className="fields-check">
              <input type="checkbox" checked={contours} onChange={(e) => setContours(e.target.checked)} /> Contours
            </label>
            <label className="fields-select">
              Colour map{" "}
              <select value={scale} onChange={(e) => setScale(e.target.value as Scale)}>
                {SCALES.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
          </>
        )}
      </div>
      {error && <p className="fields-error">The data did not arrive: {error}</p>}
      <div className="fields-plot" ref={plot} role="img" aria-label={`${label}, ${ctx.kind === "map" ? "map over r and z" : `along r at z = ${z}\u202Fnm`}`} />
    </div>
  );
}

/** The view to open from command arguments, the active view or the tree's selected quantity. */
function target(args?: Record<string, unknown>): { run: string; quantity: string } {
  if (typeof args?.run === "string" && typeof args?.quantity === "string") return { run: args.run, quantity: args.quantity };
  const active = wb.views.active();
  if (active) return active;
  const [run, quantity] = (wb.state.selection() ?? "").split(":");
  if (run && quantity) return { run, quantity };
  throw new Error("choose a quantity in the results tree first");
}

const plugin: Plugin = {
  name: "fields",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    tree = await wb.data.tree();
    for (const kind of ["map", "cut"] as const) {
      wb.views.register({
        kind,
        title: (ctx) => `${find(ctx).quantity?.label ?? ctx.quantity} ${kind === "map" ? "(r, z)" : "cut"} · ${find(ctx).run?.label ?? ctx.run}`,
        mount(element, ctx) {
          const link = { resize: () => {} };
          const root = createRoot(element);
          root.render(<FieldView ctx={ctx} link={link} />);
          return { resize: () => link.resize(), dispose: () => root.unmount() };
        },
      });
    }
    wb.commands.register({
      id: "fields:open-map",
      label: "Open map (r, z)",
      run: (args) => {
        const { run, quantity } = target(args);
        wb.views.open("map", run, quantity);
      },
    });
    wb.commands.register({
      id: "fields:open-cut",
      label: "Open cut line",
      group: "view",
      enabled: () => wb.views.active() !== null,
      run: (args) => {
        const { run, quantity } = target(args);
        wb.views.open("cut", run, quantity);
      },
    });
  },
};

export default plugin;
