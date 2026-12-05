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

/** The value along the cut, against r. */
export async function plotCut(element: HTMLElement, data: CutData, label: string): Promise<void> {
  const t = tokens();
  const trace = {
    type: "scatter", mode: "lines", x: data.r, y: data.values, line: { color: t.accent, width: 2 },
    hovertemplate: "r %{x:.2f} nm<br>%{y:.4g} " + data.unit + "<extra></extra>",
  };
  await Plotly.react(element, [trace], layout("r (nm)", `${label} (${data.unit})`), CONFIG);
}

/** Call when the element's box changed (a split dragged, a tab shown). */
export function resizePlot(element: HTMLElement): void {
  if (element.isConnected && element.offsetWidth > 0) Plotly.Plots.resize(element);
}

/** Call before the element is thrown away for good. */
export function purgePlot(element: HTMLElement): void {
  Plotly.purge(element);
}
