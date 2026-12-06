// The fields plugin: the (r, z) map by five routes (renderer.ts) and the cut line, written with React
// (its own copy); the cut line is drawn by Plotly. It knows the host only through WorkbenchApi. Every value it shows
// is the server's: a probe asks the server, which reads the solved field by its cell's basis (D5).

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import type { CutData, Probe, Tree } from "./shared/api";
import { plotCut, purgePlot, resizePlot, SCALES, type Scale } from "./shared/plots";
import { create, type MapRenderer } from "./renderer";
import type { Plugin, ViewContext, WorkbenchApi } from "./shared/workbench-api";
import { LAYERS, prepare, ROUTES, type Layer, type Marks, type Point, type Prepared, type Range, type Route } from "./routes";
import "./fields.css";

let wb: WorkbenchApi;
let tree: Tree = { projects: [], window: { r: [0, 10], z: [-10, 15] } };

const find = (ctx: { run: string; quantity: string }) => {
  const run = tree.projects.flatMap((p) => p.runs).find((r) => r.id === ctx.run);
  return { run, quantity: run?.quantities.find((q) => q.id === ctx.quantity) };
};

const ROUTE_NAMES: Record<Route, string> = { heatmap: "Raster", contour: "Filled contours", mesh3d: "Triangles", canvas: "Canvas", vtk: "vtk.js" };
const PAN = 0.1, ZOOM = 0.8, NUDGE = 0.02;
// A map opened with a route draws its first frame by it: C1 times each route from its open (D4).
const openWith = new Map<string, Route>();

/** One open map: its look, the range asked for, the marks, and the draws, one at a time, in order, by
 *  one MapRenderer. A route change disposes the renderer at the next full draw and creates the next. */
class MapView {
  route: Route;
  layers: Layer[] = [...LAYERS];
  scale: Scale = "Viridis";
  range: Range;
  marks: Marks;
  probes: Probe[] = [];
  prepared: Prepared | null = null;
  private queue = Promise.resolve();
  private scheduled = false;
  private full = true;
  private parts = new Set<"move" | "mark" | "cut">();
  private renderer: MapRenderer | null = null;
  private drawing: Route | null = null;
  private listeners = new Set<() => void>();
  private version = 0;

  constructor(readonly element: HTMLElement, readonly ctx: ViewContext, readonly label: string, readonly unit: string) {
    this.route = openWith.get(ctx.id) ?? "heatmap";
    openWith.delete(ctx.id);
    this.range = { r: [...tree.window.r], z: [...tree.window.z] };
    this.marks = { cutZ: wb.state.cut(ctx.run), probes: [], crosshair: null };
  }

  /** For React: a number that changes whenever something the head shows changes. */
  subscribe = (listener: () => void) => (this.listeners.add(listener), () => void this.listeners.delete(listener));
  snapshot = () => this.version;
  private changed(): void {
    this.version++;
    this.listeners.forEach((listener) => listener());
  }

  request(kind: "full" | "move" | "mark" | "cut"): void {
    if (kind === "full") this.full = true;
    else this.parts.add(kind);
    this.flush();
  }

  /** Draw what was asked, once the data is in and the element has a size; the host's resize() calls it again. */
  flush(): void {
    if (this.scheduled || !this.prepared || this.element.offsetWidth === 0) return;
    if (!this.full && this.parts.size === 0) return;
    this.scheduled = true;
    this.queue = this.queue
      .then(async () => {
        this.scheduled = false;
        const full = this.full, parts = new Set(this.parts);
        this.full = false;
        this.parts.clear();
        if (full) {
          // A drag or a wheel moved the renderer's range alone: a full draw keeps it, where no key asked another.
          if (!parts.has("move")) this.range = this.shown();
          if (this.drawing !== this.route) {
            this.renderer?.dispose();
            this.renderer = null;
            this.drawing = null;
            this.renderer = create(this.route, this.element);
            this.drawing = this.route;
          }
          await this.renderer!.draw(this.prepared!, this.look(), this.range, this.marks);
        } else if (this.renderer) {
          if (parts.has("move")) await this.renderer.move(this.range);
          if (parts.has("cut")) await this.renderer.cut(this.marks.cutZ);
          if (parts.has("mark")) await this.renderer.mark(this.marks);
        }
        this.range = this.shown();
        wb.drawn(this.ctx.id);
        this.changed();
      })
      .catch((error) => console.error(`${this.ctx.id}: draw failed`, error));
  }

  /** The range a pointer's drag or wheel left on the renderer shown, so that the keys, a full draw and
   *  the next route start from it. On `mesh3d` a gesture moves the camera and not the axes' ranges,
   *  and the keys keep the range they asked for. */
  shown(): Range {
    const shown = this.drawing === "mesh3d" ? null : this.renderer?.range();
    return shown && Number.isFinite(shown.r[0]) ? { r: [...shown.r], z: [...shown.z] } : this.range;
  }

  resize(): void {
    this.renderer?.resize();
    this.flush();
  }

  dispose(): void {
    this.renderer?.dispose();
    this.renderer = null;
    this.drawing = null;
  }

  look() {
    return { route: this.route, layers: this.layers, scale: this.scale, label: this.label, unit: this.unit };
  }

  setRoute(route: Route): void {
    if (!ROUTES.includes(route)) throw new Error(`no route ${route}; the routes are ${ROUTES.join(", ")}`);
    this.route = route;
    this.request("full");
    this.changed();
  }
  setLayer(layer: Layer, shown: boolean): void {
    this.layers = LAYERS.filter((l) => (l === layer ? shown : this.layers.includes(l)));
    this.request("full");
  }
  setScale(scale: Scale): void {
    this.scale = scale;
    this.request("full");
  }

  pan(dr: number, dz: number): void {
    const { r, z } = this.shown(), sr = (r[1] - r[0]) * PAN * dr, sz = (z[1] - z[0]) * PAN * dz;
    this.range = { r: [r[0] + sr, r[1] + sr], z: [z[0] + sz, z[1] + sz] };
    this.request("move");
  }
  zoom(factor: number): void {
    const { r, z } = this.shown(), cr = (r[0] + r[1]) / 2, cz = (z[0] + z[1]) / 2;
    const hr = ((r[1] - r[0]) / 2) * factor, hz = ((z[1] - z[0]) / 2) * factor;
    this.range = { r: [cr - hr, cr + hr], z: [cz - hz, cz + hz] };
    this.request("move");
  }

  /** The crosshair: shown at the range's centre, moved by the arrows, placed by Enter. */
  aim(point: Point | null): void {
    this.marks = { ...this.marks, crosshair: point };
    this.request("mark");
    this.changed();
  }
  nudge(dr: number, dz: number): void {
    const at = this.marks.crosshair;
    if (!at) return;
    const { r, z } = this.shown();
    this.aim({ r: Math.max(0, at.r + (r[1] - r[0]) * NUDGE * dr), z: at.z + (z[1] - z[0]) * NUDGE * dz });
  }

  /** Ask the server for the value at a point and show it: the float64 it returns, unchanged. */
  async place(point: Point): Promise<Probe> {
    const probe = await wb.data.probe(this.ctx.run, this.ctx.quantity, point.r, point.z);
    this.probes = [...this.probes, probe];
    this.marks = { ...this.marks, probes: [...this.marks.probes, point] };
    this.request("mark");
    this.changed();
    return probe;
  }

  cut(z: number): void {
    this.marks = { ...this.marks, cutZ: z };
    this.request("cut");
  }

  probe(): Record<string, unknown> {
    return {
      route: this.route,
      layers: this.prepared ? [...this.layers] : [],
      triangles: this.prepared ? this.prepared.data.mesh.triangles.length / 3 : 0,
      range: this.drawing === this.route && this.renderer ? this.renderer.range() : this.range,
      probes: this.probes.map(({ r, z, value, unit }) => ({ r, z, value, unit })),
      // The canvas route's last crisp bitmap, in ms (WP8.02's D4); absent on the other routes.
      crisp_ms: (this.renderer as { crispMs?: number } | null)?.crispMs,
    };
  }
}

const maps = new Map<string, MapView>();

function activeMap(): MapView {
  const view = wb.views.active();
  const map = view && maps.get(view.id);
  if (!map) throw new Error("the active view is not a map");
  return map;
}

function useTopic<T>(topic: "cut" | "theme", read: () => T): T {
  return useSyncExternalStore((listener) => wb.state.on(topic, listener), read);
}

const fmt = (x: number) => (Math.abs(x) < 1e-3 && x !== 0 ? x.toExponential(5) : x.toPrecision(6));

function MapHead({ map, ctx, runLabel }: { map: MapView; ctx: ViewContext; runLabel: string }) {
  useSyncExternalStore(map.subscribe, map.snapshot);
  const z = useTopic("cut", () => wb.state.cut(ctx.run));
  const last = map.probes.at(-1);
  return (
    <>
      <div className="fields-head">
        <span className="fields-title">
          {map.label} <span className="fields-muted">{runLabel}</span>
        </span>
        <span className="fields-muted">cut at z = {z}{" "}nm</span>
        <span className="fields-spacer" />
        <label className="fields-select">
          Route{" "}
          <select value={map.route} onChange={(e) => map.setRoute(e.target.value as Route)}>
            {ROUTES.map((r) => (
              <option key={r} value={r}>{ROUTE_NAMES[r]}</option>
            ))}
          </select>
        </label>
        <fieldset className="fields-layers">
          <legend className="sr-only">Layers</legend>
          {LAYERS.map((layer) => (
            <label key={layer} className="fields-check">
              <input type="checkbox" checked={map.layers.includes(layer)} onChange={(e) => map.setLayer(layer, e.target.checked)} /> {layer[0].toUpperCase() + layer.slice(1)}
            </label>
          ))}
        </fieldset>
        <label className="fields-select">
          Colour map{" "}
          <select value={map.scale} onChange={(e) => map.setScale(e.target.value as Scale)}>
            {SCALES.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
      </div>
      <p className="fields-readout" aria-live="polite">
        {last
          ? `Probe ${map.probes.length} at r = ${last.r.toFixed(3)} nm, z = ${last.z.toFixed(3)} nm: ${map.label} = ${last.value === null ? "outside its domain" : `${fmt(last.value)} ${last.unit}`}. `
          : "No probe placed. "}
        {map.marks.crosshair
          ? `Crosshair at r = ${map.marks.crosshair.r.toFixed(3)} nm, z = ${map.marks.crosshair.z.toFixed(3)} nm: arrows move it, Enter places a probe, Escape leaves.`
          : "In the map: arrows pan, + and − zoom, P shows a crosshair."}
      </p>
    </>
  );
}

function MapPane({ ctx, link }: { ctx: ViewContext; link: { resize: () => void; probe: () => Record<string, unknown> } }) {
  const plot = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<MapView | null>(null);
  const [error, setError] = useState<string | null>(null);
  const theme = useTopic("theme", () => wb.state.theme());
  const { run, quantity } = find(ctx);
  const label = quantity?.label ?? ctx.quantity;

  useEffect(() => {
    const element = plot.current!;
    const view = new MapView(element, ctx, label, quantity?.unit ?? "");
    maps.set(ctx.id, view);
    link.resize = () => view.resize();
    link.probe = () => view.probe();
    setMap(view);
    Promise.all([wb.data.mesh(ctx.run, ctx.quantity), wb.data.raster(ctx.run, ctx.quantity), wb.data.outline(ctx.run)]).then(
      ([mesh, raster, outline]) => {
        view.prepared = prepare({ mesh, raster, outline });
        view.request("full");
      },
      (e) => setError(e.message),
    );
    const stopCut = wb.state.on("cut", () => view.cut(wb.state.cut(ctx.run)));
    return () => {
      stopCut();
      view.dispose();
      maps.delete(ctx.id);
    };
  }, []);
  useEffect(() => map?.request("full"), [theme]);

  function onKey(event: React.KeyboardEvent) {
    if (!map) return;
    const arrows: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    const step = event.shiftKey ? 10 : 1;
    if (event.key in arrows) {
      const [dr, dz] = arrows[event.key];
      if (map.marks.crosshair) map.nudge(dr * step, dz * step);
      else map.pan(dr, dz);
    } else if (event.key === "+" || event.key === "=") map.zoom(ZOOM);
    else if (event.key === "-") map.zoom(1 / ZOOM);
    else if (event.key === "p" || event.key === "P") map.aim(map.marks.crosshair ? null : centre(map.shown()));
    else if (event.key === "Enter" && map.marks.crosshair) void map.place(map.marks.crosshair);
    else if (event.key === "Escape" && map.marks.crosshair) map.aim(null);
    else return;
    event.preventDefault();
    event.stopPropagation();
  }

  const help = `fields-help-${ctx.id.replace(/\W/g, "_")}`;
  return (
    <div className="fields-view">
      {map && <MapHead map={map} ctx={ctx} runLabel={run?.label ?? ctx.run} />}
      {error && <p className="fields-error">The data did not arrive: {error}</p>}
      <p id={help} className="sr-only">Arrows pan, plus and minus zoom, P shows a crosshair; with it, arrows move it and Enter places a probe.</p>
      <div className="fields-plot" ref={plot} tabIndex={0} role="application" aria-roledescription="map" aria-label={`${label}, map over r and z`} aria-describedby={help} onKeyDown={onKey} />
    </div>
  );
}

const centre = (range: Range): Point => ({ r: (range.r[0] + range.r[1]) / 2, z: (range.z[0] + range.z[1]) / 2 });

function CutPane({ ctx, link }: { ctx: ViewContext; link: { resize: () => void } }) {
  const plot = useRef<HTMLDivElement>(null);
  const z = useTopic("cut", () => wb.state.cut(ctx.run));
  const theme = useTopic("theme", () => wb.state.theme());
  const [cut, setCut] = useState<CutData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const { run, quantity } = find(ctx);
  const label = quantity?.label ?? ctx.quantity;
  const pending = useRef<CutData | null>(null);
  const [point, setPoint] = useState<{ r: number; value: number; unit: string } | null>(null);

  const draw = () => {
    const element = plot.current!;
    const data = pending.current;
    if (!data || element.offsetWidth === 0) return;
    pending.current = null;
    const onHover = (i: number) => setPoint({ r: data.r[i], value: data.values[i], unit: data.unit });
    plotCut(element, data, label, onHover).then(() => wb.drawn(ctx.id), (e) => console.error(`${ctx.id}: draw failed`, e));
  };
  useEffect(() => {
    const element = plot.current!;
    link.resize = () => (pending.current ? draw() : resizePlot(element));
    return () => purgePlot(element);
  }, []);
  useEffect(() => {
    let current = true;
    wb.data.cut(ctx.run, ctx.quantity, z).then(
      (data) => current && (setError(null), setCut(data)),
      (e) => current && setError(e.message),
    );
    return () => void (current = false);
  }, [z]);
  useEffect(() => {
    if (!cut) return;
    pending.current = cut;
    draw();
  }, [cut, theme]);

  return (
    <div className="fields-view">
      <div className="fields-head">
        <span className="fields-title">
          {label} <span className="fields-muted">{run?.label ?? ctx.run}</span>
        </span>
        <span className="fields-muted">along r at z = {z}{" "}nm</span>
      </div>
      {/* The pointer's point, in a line that covers nothing, where Plotly's label would cover the plot (1.4.13). */}
      <p className="fields-readout">
        {point ? `At r = ${point.r.toFixed(2)} nm: ${label} = ${fmt(point.value)} ${point.unit}` : "Point at the line to read a value; the table view lists them all."}
      </p>
      {error && <p className="fields-error">The data did not arrive: {error}</p>}
      <div className="fields-plot" ref={plot} role="img" aria-label={`${label} along r at z = ${z} nm`} />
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

const onMap = () => wb.views.active()?.kind === "map";

const plugin: Plugin = {
  name: "fields",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    tree = await wb.data.tree();
    wb.views.register({
      kind: "map",
      title: (ctx) => `${find(ctx).quantity?.label ?? ctx.quantity} (r, z) · ${find(ctx).run?.label ?? ctx.run}`,
      mount(element, ctx) {
        const link = { resize: () => {}, probe: (): Record<string, unknown> => ({}) };
        const root = createRoot(element);
        root.render(<MapPane ctx={ctx} link={link} />);
        return { resize: () => link.resize(), probe: () => link.probe(), dispose: () => root.unmount() };
      },
    });
    wb.views.register({
      kind: "cut",
      title: (ctx) => `${find(ctx).quantity?.label ?? ctx.quantity} cut · ${find(ctx).run?.label ?? ctx.run}`,
      mount(element, ctx) {
        const link = { resize: () => {} };
        const root = createRoot(element);
        root.render(<CutPane ctx={ctx} link={link} />);
        return { resize: () => link.resize(), dispose: () => root.unmount() };
      },
    });
    wb.commands.register({
      id: "fields:open-map",
      label: "Open map (r, z)",
      run: (args) => {
        const { run, quantity } = target(args);
        const route = args?.route;
        if (route !== undefined) {
          if (!ROUTES.includes(route as Route)) throw new Error(`no route ${String(route)}; the routes are ${ROUTES.join(", ")}`);
          openWith.set(`map:${run}:${quantity}`, route as Route);
        }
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
    const pans: [string, string, number, number][] = [["left", "←", -1, 0], ["right", "→", 1, 0], ["up", "↑", 0, 1], ["down", "↓", 0, -1]];
    for (const [way, key, dr, dz] of pans) {
      wb.commands.register({ id: `fields:pan-${way}`, label: `Pan the map ${way} (${key} in the map)`, group: "view", enabled: onMap, run: () => activeMap().pan(dr, dz) });
    }
    wb.commands.register({ id: "fields:zoom-in", label: "Zoom the map in (+ in the map)", group: "view", enabled: onMap, run: () => activeMap().zoom(ZOOM) });
    wb.commands.register({ id: "fields:zoom-out", label: "Zoom the map out (− in the map)", group: "view", enabled: onMap, run: () => activeMap().zoom(1 / ZOOM) });
    wb.commands.register({
      id: "fields:probe",
      label: "Place a probe (P, then Enter, in the map)",
      group: "view",
      enabled: onMap,
      run: (args) => {
        const map = activeMap();
        if (typeof args?.r === "number" && typeof args?.z === "number") return map.place({ r: args.r, z: args.z });
        map.aim(map.marks.crosshair ? null : centre(map.shown()));
        map.element.focus();
        return undefined;
      },
    });
    wb.commands.register({
      id: "fields:route",
      label: "Draw the map by the next route",
      group: "view",
      enabled: onMap,
      run: (args) => {
        const map = activeMap();
        map.setRoute(typeof args?.route === "string" ? (args.route as Route) : ROUTES[(ROUTES.indexOf(map.route) + 1) % ROUTES.length]);
      },
    });
  },
};

export default plugin;
