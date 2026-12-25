// The drawing kit every figure shares: colours, type, an SVG sheet, scales and axes.
// It places marks and writes labels. It computes no statistic: every number it is given is a
// table's.

const NS = "http://www.w3.org/2000/svg";

/** The colours of DESIGN.md, and the three series colours beside its accent. */
export const INK = "#16181d";
export const MUTED = "#4f5563";
export const LINE = "#d9dce3";
export const EDGE = "#7c8290";
export const PANEL = "#ffffff";
export const FRAME = "#f6f7f9";
export const PASS = "#1b7043";
export const FAIL = "#b4231a";
export const SERIES = ["#5b3fd6", "#c2570c", "#007fa3"];
export const DASHES = ["", "7 4", "2 4"];

/** One hue from light to dark, for a magnitude in steps. */
export const RAMP = ["#ffffff", "#f3f0fe", "#e2dafc", "#c8bbf6", "#a896ec", "#7b61dd", "#4a2fb8"];

export const SANS = 'Inter, system-ui, "Segoe UI", Roboto, sans-serif';
export const MONO = '"JetBrains Mono", ui-monospace, Menlo, Consolas, monospace';

/** Write a number with a true minus sign. */
export function number(value, digits) {
  const text = digits === undefined ? String(value) : value.toFixed(digits);
  return text.replace("-", "−");
}

const RAISED = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };

/** Write a power of ten, 10⁻³ and the like, and the small ones in full. */
export function power(exponent) {
  if (exponent >= -2 && exponent <= 3) return exponent < 0 ? (0.1 ** -exponent).toFixed(-exponent) : String(10 ** exponent);
  return `10${[...String(exponent)].map((c) => RAISED[c]).join("")}`;
}

const ruler = document.createElement("canvas").getContext("2d");

/** Return a text's width in px, at the size and weight it will be drawn. */
export function widthOf(text, size, { weight = 400, mono = false } = {}) {
  ruler.font = `${weight} ${size}px ${mono ? MONO : SANS}`;
  return ruler.measureText(text).width;
}

/** Break a text into lines no wider than a width. */
export function wrapped(text, size, width, options) {
  const lines = [];
  let line = "";
  for (const word of text.split(" ")) {
    const longer = line ? `${line} ${word}` : word;
    if (line && widthOf(longer, size, options) > width) {
      lines.push(line);
      line = word;
    } else line = longer;
  }
  if (line) lines.push(line);
  return lines;
}

/** Make an SVG element with its attributes. */
export function element(tag, attributes = {}, text) {
  const made = document.createElementNS(NS, tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (value !== undefined && value !== null && value !== "") made.setAttribute(name, value);
  }
  if (text !== undefined) made.textContent = text;
  return made;
}

const place = (value) => Math.round(value * 100) / 100;

/** One SVG drawing at a width in px, whose height is fixed when it is finished. */
export class Sheet {
  constructor({ width, size, title, description, bare = false }) {
    this.width = width;
    this.bare = bare; // on a slide, where the figure's identifier says nothing to a viewer
    this.size = size;
    this.root = element("svg", { xmlns: NS, role: "img", "font-family": SANS, "font-size": size, fill: INK });
    this.root.append(element("title", {}, title), element("desc", {}, description));
    this.into = this.root;
  }

  /** Draw into a group for as long as ``draw`` runs. */
  group(attributes, draw) {
    const outer = this.into;
    this.into = this.add("g", attributes);
    draw();
    const made = this.into;
    this.into = outer;
    return made;
  }

  add(tag, attributes, text) {
    const made = element(tag, attributes, text);
    this.into.append(made);
    return made;
  }

  text(x, y, text, { size = this.size, weight, anchor, fill, mono, tip, rotate, halo } = {}) {
    return this.add(
      "text",
      {
        x: place(x),
        y: place(y),
        "font-size": size === this.size ? undefined : place(size),
        "font-weight": weight,
        "text-anchor": anchor,
        "font-family": mono ? MONO : undefined,
        fill,
        "data-tip": tip,
        // A halo of the ground's colour keeps a label clear of the lines behind it.
        "paint-order": halo && "stroke",
        stroke: halo,
        "stroke-width": halo && place(size * 0.32),
        "stroke-linejoin": halo && "round",
        transform: rotate ? `rotate(${rotate} ${place(x)} ${place(y)})` : undefined,
      },
      text,
    );
  }

  /** Write lines one under the other and return the y below the last. */
  lines(x, y, lines, options = {}) {
    const step = (options.size ?? this.size) * 1.35;
    lines.forEach((line, i) => this.text(x, y + i * step, line, options));
    return y + lines.length * step;
  }

  line(x1, y1, x2, y2, attributes = {}) {
    return this.add("line", {
      x1: place(x1),
      y1: place(y1),
      x2: place(x2),
      y2: place(y2),
      stroke: LINE,
      ...attributes,
    });
  }

  rect(x, y, width, height, attributes = {}) {
    return this.add("rect", {
      x: place(x),
      y: place(y),
      width: place(Math.max(0, width)),
      height: place(Math.max(0, height)),
      ...attributes,
    });
  }

  /** Draw a line through points given in px. */
  curve(points, attributes = {}) {
    const d = points.map(([x, y], i) => `${i ? "L" : "M"}${place(x)} ${place(y)}`).join("");
    return this.add("path", {
      d,
      fill: "none",
      "stroke-width": 2,
      "stroke-linejoin": "round",
      "stroke-linecap": "round",
      ...attributes,
    });
  }

  /** Draw one of the marker shapes, so that no series is told by its colour alone. */
  marker(shape, x, y, r, attributes = {}) {
    const [a, b] = [place(x), place(y)];
    const given = { stroke: PANEL, "stroke-width": 1, ...attributes };
    if (shape === "circle") return this.add("circle", { cx: a, cy: b, r, ...given });
    const at = (points) => points.map(([dx, dy]) => `${place(x + dx * r)},${place(y + dy * r)}`).join(" ");
    const shapes = {
      square: [[-0.88, -0.88], [0.88, -0.88], [0.88, 0.88], [-0.88, 0.88]],
      diamond: [[0, -1.25], [1.25, 0], [0, 1.25], [-1.25, 0]],
      up: [[0, -1.2], [1.15, 0.85], [-1.15, 0.85]],
      down: [[0, 1.2], [1.15, -0.85], [-1.15, -0.85]],
    };
    return this.add("polygon", { points: at(shapes[shape]), ...given });
  }

  /** Return a label's width at the drawing's own type size. */
  measure(text, options) {
    return widthOf(text, options?.size ?? this.size, options);
  }

  /** Fix the height and hand the drawing over. */
  finish(height) {
    this.root.setAttribute("viewBox", `0 0 ${place(this.width)} ${Math.ceil(height)}`);
    this.root.setAttribute("width", place(this.width));
    this.root.setAttribute("height", Math.ceil(height));
    return this.root;
  }
}

/** Write what the figure is and its status, on the figure itself, and return the y below. */
export function heading(sheet, id, status) {
  const y = sheet.size * 1.05;
  if (!sheet.bare) sheet.text(0, y, id, { weight: 650 });
  const x = sheet.bare ? 0 : widthOf(id, sheet.size, { weight: 650 }) + sheet.size * 0.8;
  const lines = wrapped(status, sheet.size, sheet.width - x);
  sheet.lines(x, y, lines, { fill: MUTED });
  return y + (lines.length - 1) * sheet.size * 1.35 + sheet.size * 0.9;
}

/** A linear scale from a domain to px. */
export function linear([d0, d1], [r0, r1]) {
  const scale = (value) => r0 + ((value - d0) / (d1 - d0)) * (r1 - r0);
  scale.domain = [d0, d1];
  return scale;
}

/** A logarithmic scale from a domain to px. */
export function logarithmic([d0, d1], range) {
  const inner = linear([Math.log10(d0), Math.log10(d1)], range);
  const scale = (value) => inner(Math.log10(value));
  scale.domain = [d0, d1];
  return scale;
}

/** The powers of ten inside a domain. */
export function decades([d0, d1]) {
  const found = [];
  for (let e = Math.ceil(Math.log10(d0) - 1e-9); e <= Math.log10(d1) + 1e-9; e += 1) found.push(e);
  return found;
}

/** Report an axis with one number alone, which has no scale; the browser check reads the console. */
function scaled(ticks, label) {
  const told = ticks.map(label).filter((each) => each !== "");
  if (told.length === 1) console.warn(`an axis has ${told[0]} as its only number`);
}

/** Draw a horizontal axis under a plot: its ticks, their labels and its title. */
export function axisBelow(sheet, scale, ticks, { x0, x1, y, title, label = (t) => number(t), grid }) {
  scaled(ticks, label);
  for (const tick of ticks) {
    const x = scale(tick);
    if (grid !== undefined) sheet.line(x, grid, x, y);
    sheet.line(x, y, x, y + 4, { stroke: EDGE });
    sheet.text(x, y + 6 + sheet.size, label(tick), { anchor: "middle", fill: MUTED, mono: false });
  }
  sheet.line(x0, y, x1, y, { stroke: EDGE });
  if (title) sheet.text((x0 + x1) / 2, y + 10 + sheet.size * 2.3, title, { anchor: "middle" });
  return y + 10 + sheet.size * (title ? 2.7 : 1.3);
}

/** Draw a vertical axis left of a plot, with its grid lines; its title stands above the plot. */
export function axisLeft(sheet, scale, ticks, { x0, x1, y0, y1, title, label = (t) => number(t) }) {
  scaled(ticks, label);
  for (const tick of ticks) {
    const y = scale(tick);
    sheet.line(x0, y, x1, y);
    sheet.text(x0 - 7, y + sheet.size * 0.35, label(tick), { anchor: "end", fill: MUTED });
  }
  if (title) sheet.text(x0 - sheet.size * 2.2 < 0 ? 0 : x0 - sheet.size * 2.2, y0 - sheet.size * 1.05, title);
  sheet.line(x0, y0, x0, y1, { stroke: EDGE });
}

/** Draw a legend's entries from left to right, on as many rows as they need. */
export function legend(sheet, entries, x0, y0, width, gap = 1.4) {
  const size = sheet.size;
  let [x, y] = [x0, y0];
  for (const { name, draw, swatch = size * 1.9 } of entries) {
    const wide = swatch + 6 + widthOf(name, size);
    if (x > x0 && x + wide > x0 + width) {
      x = x0;
      y += size * 1.55;
    }
    draw(sheet, x, y - size * 0.36, swatch);
    sheet.text(x + swatch + 6, y, name);
    x += wide + size * gap;
  }
  return y + size * 0.9;
}

/** A legend's swatch for a line of a colour and a dash. */
export const stroke = (colour, dash, extra = {}) => (sheet, x, y, wide) =>
  sheet.line(x, y, x + wide, y, { stroke: colour, "stroke-width": 2.4, "stroke-dasharray": dash, ...extra });

/** Define a halo that takes one colour left of ``x`` and another right of it. */
export function grounds(sheet, name, x, [left, right]) {
  const id = `${name}-${Math.round(sheet.width)}-${Math.round(x)}-ground`;
  const both = element("linearGradient", { id, gradientUnits: "userSpaceOnUse", x1: 0, y1: 0, x2: place(sheet.width), y2: 0 });
  for (const colour of [left, right]) both.append(element("stop", { offset: x / sheet.width, "stop-color": colour }));
  const defs = element("defs");
  defs.append(both);
  sheet.root.append(defs);
  return `url(#${id})`;
}

/** Define a hatch on the drawing and return the fill that uses it. */
export function hatch(sheet, name, colour = EDGE) {
  const id = `${name}-${Math.round(sheet.width)}-hatch`;
  const pattern = element("pattern", { id, width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
  pattern.append(element("rect", { width: 6, height: 6, fill: PANEL }));
  pattern.append(element("line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: colour, "stroke-width": 1.6 }));
  const defs = element("defs");
  defs.append(pattern);
  sheet.root.append(defs);
  return `url(#${id})`;
}
