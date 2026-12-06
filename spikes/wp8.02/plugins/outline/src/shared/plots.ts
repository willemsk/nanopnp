// The cut's drawing and the plot element's life; the map's routes are the fields plugin's own
// (routes.ts). The host owns the element's life (when it is created, resized, moved, removed) and
// counts its own mounts and redraws. Each function resolves once Plotly has drawn.

import Plotly from "plotly.js-dist-min";
import type { CutData } from "./api";

export type Scale = "Viridis" | "Cividis" | "RdBu";
export const SCALES: Scale[] = ["Viridis", "Cividis", "RdBu"];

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

function layout(xTitle: string, yTitle: string) {
  const t = tokens();
  const axis = { color: t.ink, gridcolor: t.line, zerolinecolor: t.line, linecolor: t.ink };
  return {
    paper_bgcolor: t.paper,
    plot_bgcolor: t.paper,
    font: { color: t.ink, family: "inherit", size: 12 },
    margin: { l: 64, r: 16, t: 12, b: 48 },
    xaxis: { ...axis, title: { text: xTitle } },
    yaxis: { ...axis, title: { text: yTitle } },
    showlegend: false,
  };
}

const CONFIG = { responsive: false, displaylogo: false, displayModeBar: false };

/** The point under the pointer: the index into the cut's arrays, which hold the server's values. */
export type CutHover = (index: number) => void;

/**
 * The value along the cut, against r. Plotly draws no hover label: its label covers the plot, stays
 * after Escape and goes when the pointer moves onto it (WCAG 1.4.13). The point under the pointer is
 * handed to `onHover`, whose view shows it in a line of its own that covers nothing.
 */
export async function plotCut(element: HTMLElement, data: CutData, label: string, onHover?: CutHover): Promise<void> {
  const t = tokens();
  const trace = { type: "scatter", mode: "lines", x: data.r, y: data.values, line: { color: t.accent, width: 2 }, hoverinfo: "none" };
  await Plotly.react(element, [trace], { ...layout("r (nm)", `${label} (${data.unit})`), hovermode: "x" }, CONFIG);
  const plot = element as HTMLElement & { on?(name: string, f: (e: any) => void): void; removeAllListeners?(name: string): void };
  plot.removeAllListeners?.("plotly_hover");
  if (onHover) plot.on?.("plotly_hover", (event: any) => typeof event?.points?.[0]?.pointIndex === "number" && onHover(event.points[0].pointIndex));
}

/** Call when the element's box changed (a split dragged, a tab shown). */
export function resizePlot(element: HTMLElement): void {
  if (element.isConnected && element.offsetWidth > 0) Plotly.Plots.resize(element);
}

/** Call before the element is thrown away for good. */
export function purgePlot(element: HTMLElement): void {
  Plotly.purge(element);
}
