// What a new route draws around its map (WP8.02's D3): the drawing area's box, the axes with their
// ticks, grid and titles, the colour bar, the cut's line, the probes and the crosshair. Every word and
// number is the page's text, an HTML element placed around the drawing; lines and marks are SVG; the
// colour bar is a strip of the scale's table. The drawing area keeps Plotly's 2D margins, less the
// colour bar's column, and one nm is as long on both axes, the area shrunk to the range asked for.

import { table } from "./colours";
import type { MapLook, Marks, Range } from "./routes";

const MARGIN = { l: 64, r: 16, t: 12, b: 48 };
/** The colour bar's column, right of the drawing area: gap, strip, its labels and its title. */
const COLUMN = { gap: 12, bar: 16, labels: 72, title: 20 };
const COLUMN_WIDTH = COLUMN.gap + COLUMN.bar + COLUMN.labels + COLUMN.title;
const TICK_PX = 80;
const SVG = "http://www.w3.org/2000/svg";

/** The drawing area, in CSS px from the plot element's top left, and its scale in px per nm. */
export interface Box { left: number; top: number; width: number; height: number; scale: number }

export function tokens() {
  const style = getComputedStyle(document.documentElement);
  const read = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    paper: read("--canvas-plot", "#ffffff"),
    ink: read("--canvas-plot-ink", "#16181d"),
    line: read("--line", "#d9dce3"),
    accent: read("--accent", "#5b3fd6"),
    muted: read("--muted", "#4f5563"),
  };
}

/** Ticks of 1, 2 or 5 times a power of ten, about one in `px` pixels, inside [lo, hi]. */
export function ticks(lo: number, hi: number, length: number, px: number): { values: number[]; step: number } {
  const span = hi - lo;
  if (!(span > 0) || !(length > 0)) return { values: [], step: 1 };
  const raw = (span * px) / length, power = 10 ** Math.floor(Math.log10(raw)), f = raw / power;
  const step = (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * power;
  const values: number[] = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) values.push(Math.abs(v) < step * 1e-9 ? 0 : v);
  return { values, step };
}

const decimals = (step: number) => Math.max(0, -Math.floor(Math.log10(step) + 1e-9));
/** A negative number with the minus sign, as Plotly writes it. */
const minus = (text: string) => text.replace(/^-(0\.?0*)$/, "$1").replace(/^-/, "\u2212");
const label = (v: number, step: number) => minus(v.toFixed(decimals(step)));
const end = (v: number) => minus(v !== 0 && Math.abs(v) < 1e-3 ? v.toExponential(3) : Number(v.toPrecision(4)).toString());

/** A pool of absolutely placed text elements, reused frame to frame. */
class Labels {
  private items: HTMLSpanElement[] = [];
  private used = 0;
  constructor(private readonly parent: HTMLElement, private readonly className: string) {}
  begin(): void {
    this.used = 0;
  }
  put(text: string, x: number, y: number, align: "left" | "centre" | "right", middle: boolean): void {
    let span = this.items[this.used];
    if (!span) {
      span = document.createElement("span");
      span.className = this.className;
      this.parent.append(span);
      this.items.push(span);
    }
    this.used++;
    if (span.textContent !== text) span.textContent = text;
    const tx = align === "left" ? "0" : align === "centre" ? "-50%" : "-100%";
    span.style.transform = `translate(${x}px, ${y}px) translate(${tx}, ${middle ? "-50%" : "0"})`;
    span.hidden = false;
  }
  end(): void {
    for (let k = this.used; k < this.items.length; k++) this.items[k].hidden = true;
  }
}

export class Furniture {
  /** Fills the plot element; holds the layers in order: grid, the route's surface, lines and marks, text. */
  readonly root = document.createElement("div");
  /** The drawing area: a route puts its canvas here, sized to the box. */
  readonly surface = document.createElement("div");
  private readonly under = document.createElementNS(SVG, "svg");
  private readonly over = document.createElementNS(SVG, "svg");
  private readonly text = document.createElement("div");
  private readonly grid = document.createElementNS(SVG, "path");
  private readonly frame = document.createElementNS(SVG, "path");
  private readonly tickMarks = document.createElementNS(SVG, "path");
  private readonly cutLine = document.createElementNS(SVG, "path");
  private readonly probes = document.createElementNS(SVG, "path");
  private readonly crosshair = document.createElementNS(SVG, "path");
  private readonly bar = document.createElement("canvas");
  private readonly barTicks = document.createElementNS(SVG, "path");
  /** The numbers of r, of z and of the colour bar, each in its own group after its title. */
  private readonly tickLabels: [Labels, Labels, Labels];
  private readonly titles: HTMLSpanElement[];
  private colours = tokens();
  private extremes = { min: 0, max: 1 };
  private shown: Range | null = null;
  private marks: Marks = { cutZ: NaN, probes: [], crosshair: null };
  box: Box = { left: MARGIN.l, top: MARGIN.t, width: 0, height: 0, scale: 1 };

  constructor(private readonly element: HTMLElement) {
    this.root.className = "fields-furniture";
    this.surface.className = "fields-surface";
    this.text.className = "fields-text";
    for (const svg of [this.under, this.over]) {
      svg.setAttribute("class", "fields-svg");
      svg.setAttribute("aria-hidden", "true");
    }
    this.under.append(this.grid);
    this.over.append(this.frame, this.tickMarks, this.barTicks, this.cutLine, this.probes, this.crosshair);
    this.bar.className = "fields-bar";
    this.bar.setAttribute("aria-hidden", "true");
    this.bar.width = 1;
    this.bar.height = 256;
    // Placed by CSS, the text reads in the document's order: each title, then its own numbers (WCAG 1.3.2).
    const groups = [0, 1, 2].map(() => this.text.appendChild(document.createElement("div")));
    this.titles = groups.map((group) => {
      const span = document.createElement("span");
      span.className = "fields-axis-title";
      group.append(span);
      return span;
    });
    this.tickLabels = [new Labels(groups[0], "fields-tick"), new Labels(groups[1], "fields-tick"), new Labels(groups[2], "fields-tick")];
    this.root.append(this.under, this.surface, this.bar, this.over, this.text);
    element.append(this.root);
  }

  /** The colours, the scale and the titles of a full draw. */
  look(look: MapLook, min: number, max: number): void {
    this.colours = tokens();
    this.extremes = { min, max };
    const t = this.colours;
    this.root.style.background = t.paper;
    this.root.style.color = t.ink;
    this.grid.setAttribute("stroke", t.line);
    const thin = [this.frame, this.tickMarks, this.barTicks], bold = [this.cutLine, this.probes, this.crosshair];
    for (const path of thin) path.setAttribute("stroke", t.ink);
    for (const path of bold) path.setAttribute("stroke", t.accent);
    for (const path of [this.grid, ...thin, ...bold]) {
      path.setAttribute("fill", "none");
      path.setAttribute("stroke-width", bold.includes(path) ? "2" : "1");
    }
    this.cutLine.setAttribute("stroke-dasharray", "6 4");
    const strip = this.bar.getContext("2d")!, colours = table(look.scale), image = strip.createImageData(1, 256);
    for (let i = 0; i < 256; i++) image.data.set(colours.subarray(4 * (255 - i), 4 * (255 - i) + 4), 4 * i);
    strip.putImageData(image, 0, 0);
    this.titles[0].textContent = "r (nm)";
    this.titles[1].textContent = "z (nm)";
    this.titles[2].textContent = `${look.label} (${look.unit})`;
  }

  /** The drawing area for a range: the largest box of its aspect inside the margins, centred. */
  fit(range: Range): Box {
    const w = Math.max(0, this.element.clientWidth - MARGIN.l - MARGIN.r - COLUMN_WIDTH);
    const h = Math.max(0, this.element.clientHeight - MARGIN.t - MARGIN.b);
    const rs = range.r[1] - range.r[0], zs = range.z[1] - range.z[0];
    const scale = rs > 0 && zs > 0 ? Math.min(w / rs, h / zs) : 1;
    const width = rs * scale, height = zs * scale;
    this.box = { left: MARGIN.l + (w - width) / 2, top: MARGIN.t + (h - height) / 2, width, height, scale };
    Object.assign(this.surface.style, { left: `${this.box.left}px`, top: `${this.box.top}px`, width: `${width}px`, height: `${height}px` });
    return this.box;
  }

  /** The axes, ticks and grid of a range on the current box, and the marks over it. */
  paint(range: Range): void {
    this.shown = range;
    const { left, top, width, height, scale } = this.box, right = left + width, bottom = top + height;
    const x = (r: number) => left + (r - range.r[0]) * scale, y = (z: number) => top + (range.z[1] - z) * scale;
    const tr = ticks(range.r[0], range.r[1], width, TICK_PX), tz = ticks(range.z[0], range.z[1], height, TICK_PX);
    let grid = "", marks = "";
    const [rLabels, zLabels, barLabels] = this.tickLabels;
    rLabels.begin();
    for (const v of tr.values) {
      const px = x(v).toFixed(1);
      grid += `M${px} ${top}V${bottom}`;
      marks += `M${px} ${bottom}v5`;
      rLabels.put(label(v, tr.step), x(v), bottom + 7, "centre", false);
    }
    rLabels.end();
    zLabels.begin();
    for (const v of tz.values) {
      const py = y(v).toFixed(1);
      grid += `M${left} ${py}H${right}`;
      marks += `M${left} ${py}h-5`;
      zLabels.put(label(v, tz.step), left - 8, y(v), "right", true);
    }
    zLabels.end();
    // The colour bar: the server's min and max at its ends, the ticks of its scale between.
    const { min, max } = this.extremes, barLeft = right + COLUMN.gap, labelsLeft = barLeft + COLUMN.bar + 6;
    Object.assign(this.bar.style, { left: `${barLeft}px`, top: `${top}px`, width: `${COLUMN.bar}px`, height: `${height}px` });
    let barMarks = `M${barLeft} ${top}h${COLUMN.bar}v${height}h${-COLUMN.bar}Z`;
    const yv = (v: number) => bottom - ((v - min) / (max - min || 1)) * height;
    barLabels.begin();
    barLabels.put(end(min), labelsLeft, bottom, "left", true);
    const tv = ticks(min, max, height, TICK_PX);
    for (const v of tv.values) {
      const py = yv(v);
      if (py - top < 16 || bottom - py < 16) continue;
      barMarks += `M${barLeft + COLUMN.bar} ${py.toFixed(1)}h4`;
      barLabels.put(label(v, tv.step), labelsLeft, py, "left", true);
    }
    barLabels.put(end(max), labelsLeft, top, "left", true);
    barLabels.end();
    this.grid.setAttribute("d", grid);
    this.frame.setAttribute("d", `M${left} ${top}H${right}V${bottom}H${left}Z`);
    this.tickMarks.setAttribute("d", marks);
    this.barTicks.setAttribute("d", barMarks);
    const place = (span: HTMLSpanElement, px: number, py: number, turn: boolean) => {
      span.style.transform = `translate(${px}px, ${py}px) translate(-50%, -50%)${turn ? " rotate(-90deg)" : ""}`;
    };
    place(this.titles[0], (left + right) / 2, bottom + 34, false);
    place(this.titles[1], left - 50, (top + bottom) / 2, true);
    place(this.titles[2], labelsLeft + COLUMN.labels + COLUMN.title / 2, (top + bottom) / 2, true);
    this.drawMarks();
  }

  /** The cut's line, the probes and the crosshair, over the range last painted. */
  mark(marks: Marks): void {
    this.marks = marks;
    this.drawMarks();
  }

  private drawMarks(): void {
    const range = this.shown;
    if (!range) return;
    const { left, top, width, height, scale } = this.box, right = left + width, bottom = top + height;
    const x = (r: number) => left + (r - range.r[0]) * scale, y = (z: number) => top + (range.z[1] - z) * scale;
    const inside = (px: number, py: number) => px >= left && px <= right && py >= top && py <= bottom;
    const { cutZ, probes, crosshair } = this.marks;
    const cy = y(cutZ);
    this.cutLine.setAttribute("d", Number.isFinite(cy) && cy >= top && cy <= bottom ? `M${left} ${cy.toFixed(1)}H${right}` : "");
    let circles = "";
    for (const p of probes) {
      const px = x(p.r), py = y(p.z);
      if (inside(px, py)) circles += `M${(px - 7).toFixed(1)} ${py.toFixed(1)}a7 7 0 1 0 14 0a7 7 0 1 0 -14 0`;
    }
    this.probes.setAttribute("d", circles);
    const hx = crosshair ? x(crosshair.r) : NaN, hy = crosshair ? y(crosshair.z) : NaN;
    this.crosshair.setAttribute("d", crosshair && inside(hx, hy) ? `M${(hx - 7).toFixed(1)} ${hy.toFixed(1)}h14M${hx.toFixed(1)} ${(hy - 7).toFixed(1)}v14` : "");
  }

  dispose(): void {
    this.root.remove();
  }
}
