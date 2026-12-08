// The map of the (r, z) plane (ADR-004's *Renderers*; D3, D4, D7): it reads its scene from its
// subject's source, draws it on one WebGL canvas, and draws its axes, bars, points and labels over
// it. The canvas is made once and kept while the view is moved, hidden and shown again.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../../src/workbench-api";
import { frame, readout } from "../chrome";
import { Source } from "../source";
import { type Camera, type Colour, Drawing, type Look } from "./draw";
import { Furniture, type Layout, layout } from "./furniture";
import { type MapScene, sceneOf } from "./scene";

// A role's line: its token and its width in CSS pixels, as the Conditions view drew them.
const ROLES: Record<string, [string, number]> = {
  contour: ["--accent", 2],
  pore: ["--canvas-plot-ink", 1.5],
  membrane: ["--muted", 1.5],
  exclusion: ["--changed", 1.5],
  reservoir: ["--muted", 1],
  probe: ["--warn", 1.5],
  lumen: ["--ok", 1.5],
  original: ["--muted", 1.5],
  picked: ["--accent", 3],
  domain: ["--canvas-plot-ink", 1],
  boundary: ["--canvas-plot-ink", 2.5],
  worst: ["--warn", 1.5],
  plane: ["--muted", 1.5],
  outline: ["--canvas-plot-ink", 1],
  edited: ["--accent", 2],
  mesh: ["--muted", 0.5],
};

/** A CSS colour, `#rgb`, `#rrggbb` or `rgb()`, as channels in [0, 1]; black where it is none. */
export function parseColour(text: string): Colour {
  const value = text.trim();
  const hex = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(value);
  if (hex) {
    const digits = hex[1].length === 3 ? [...hex[1]].map((d) => d + d).join("") : hex[1];
    return [0, 2, 4].map((k) => Number.parseInt(digits.slice(k, k + 2), 16) / 255) as Colour;
  }
  const rgb = /^rgba?\(([^)]+)\)$/i.exec(value);
  if (rgb) {
    const parts = rgb[1]
      .split(/[\s,/]+/)
      .filter(Boolean)
      .slice(0, 3)
      .map(Number);
    if (parts.length === 3 && parts.every(Number.isFinite)) return parts.map((p) => p / 255) as Colour;
  }
  return [0, 0, 0];
}

/** The theme's look, read from the tokens on `element`. */
export function lookOf(element: HTMLElement, theme: "light" | "dark"): Look {
  const style = getComputedStyle(element);
  const token = (name: string): Colour => parseColour(style.getPropertyValue(name) || "#000000");
  const ink = token("--canvas-plot-ink");
  return {
    theme,
    background: token("--canvas-plot"),
    ink,
    role(role) {
      const [name, width] = ROLES[role] ?? ["--canvas-plot-ink", 1.5];
      return { colour: token(name), width };
    },
    parse: parseColour,
  };
}

/** The map's kept settings in the tab: each layer's shown state by its id. */
interface Kept {
  layers?: Record<string, boolean>;
}

export async function mount(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): Promise<ViewHandle> {
  const { body, bottom } = frame(element, "map");
  const line = readout();
  bottom.append(line.element);
  const root = document.createElement("div");
  root.className = "np-map";
  root.tabIndex = 0;
  root.setAttribute("role", "application");
  root.setAttribute("aria-roledescription", "map");
  root.setAttribute("aria-label", "Map of the (r, z) plane");
  const plot = document.createElement("div");
  plot.className = "np-map-plot";
  root.append(plot);
  body.append(root);
  const drawing = new Drawing(plot);
  // How many canvases this view made: one, kept while it is moved, hidden and shown again.
  const canvasCreated = 1;
  const furniture = new Furniture(root);

  const keptKey = `map:${context.id}`;
  const kept = (workbench.state.get(keptKey) as Kept | undefined) ?? {};
  const shown = (id: string): boolean =>
    kept.layers?.[id] ?? scene?.head.layers.find((each) => each.id === id)?.shown ?? true;

  let scene: MapScene | null = null;
  let look = lookOf(root, workbench.state.theme());
  let camera: Camera | null = null;
  // Whether the camera is still the window's fit, which a resize fits again.
  let fitted = true;
  let at: Layout = layout(0, 0, false);
  let frameAsked = 0;

  const hasColumn = (found: MapScene): boolean =>
    found.head.layers.some(
      (layer) =>
        ((layer.kind === "surface" || layer.kind === "grid") && Boolean(layer.bar)) ||
        (layer.kind === "cells" && (Boolean(layer.bar) || Boolean(layer.legend?.length))),
    ) || found.head.notes.length > 0;

  const fit = (): void => {
    if (scene === null || at.plot.width <= 0 || at.plot.height <= 0) return;
    const [r0, r1, z0, z1] = scene.head.window_nm;
    const scale = Math.min(at.plot.width / Math.max(r1 - r0, 1e-9), at.plot.height / Math.max(z1 - z0, 1e-9));
    camera = { centre: [(r0 + r1) / 2, (z0 + z1) / 2], scale };
    fitted = true;
  };

  const place = (): void => {
    const { width, height } = root.getBoundingClientRect();
    at = layout(width, height, scene !== null && hasColumn(scene));
    Furniture.place(plot, at.plot);
    drawing.resize(at.plot.width, at.plot.height);
    if (fitted || camera === null) fit();
  };

  const render = (): void => {
    frameAsked = 0;
    if (scene === null || camera === null) return;
    drawing.look(camera);
    if (!drawing.render()) return;
    furniture.draw(scene, look, at, camera, shown);
    workbench.drawn(context.id);
  };

  const schedule = (): void => {
    if (frameAsked === 0) frameAsked = requestAnimationFrame(render);
  };

  const source = new Source(workbench, context, "arrays", (read) => {
    const found = sceneOf(read);
    const first = scene === null;
    scene = found;
    root.setAttribute("aria-label", `Map of ${found.head.title || "the (r, z) plane"}`);
    drawing.setScene(found, look, shown);
    place();
    if (first) fit();
    schedule();
  });

  const stopTheme = workbench.state.on("theme", () => {
    look = lookOf(root, workbench.state.theme());
    drawing.restyle(look);
    schedule();
  });
  const observer = new ResizeObserver(() => {
    place();
    schedule();
  });
  observer.observe(root);

  await source.read();

  return {
    resize() {
      place();
      schedule();
    },
    probe() {
      return {
        layers: scene?.head.layers.map((layer) => layer.id) ?? [],
        shown: scene?.head.layers.filter((layer) => shown(layer.id)).map((layer) => layer.id) ?? [],
        triangles: drawing.triangles(),
        range: scene ? Object.values(scene.head.bars).map((bar) => [bar.low, bar.high]) : [],
        theme: look.theme,
        camera,
        plot: at.plot,
        pixels: [drawing.canvas.width, drawing.canvas.height],
        frames: drawing.frames,
        canvasCreated,
        contextLost: drawing.contextLost,
      };
    },
    dispose() {
      if (frameAsked) cancelAnimationFrame(frameAsked);
      observer.disconnect();
      stopTheme();
      source.dispose();
      drawing.dispose();
    },
  };
}
