// The map's furniture painted again on a 2D canvas, for a picture of the map: its boxes, shapes and texts as the page
// laid them out. And a drawn text broken into lines, which SVG does not do.

import { type Box, SVG } from "./layout";

// A wrapped text's line height, in its font's ems.
const LINE_EM = 1.2;

/**
 * Break a drawn text into lines no wider than `room`, at its spaces, centred on its first place and kept within
 * `height`: SVG wraps no text of its own. The lines' words, joined, are the text's.
 */
export function wrapWithin(element: SVGElement, room: number, height: number): void {
  const words = element.textContent ?? "";
  const width = element instanceof SVGTextElement ? element.getComputedTextLength() : 0;
  // A text not laid out, as in a hidden view, measures 0: it is drawn again when shown.
  if (!(width > room) || words.length === 0) return;
  // Each line is measured as it grows: a count of letters misjudges a line of wide ones.
  const measured = (line: string): number => {
    element.textContent = line;
    return (element as SVGTextElement).getComputedTextLength();
  };
  // A line keeps the space after it, which is drawn within the room too.
  const space = measured("n n") - measured("nn");
  const lines: string[] = [];
  let line = "";
  for (const word of words.split(" ")) {
    const longer = line ? `${line} ${word}` : word;
    if (line && measured(longer) > room - space) {
      lines.push(`${line} `);
      line = word;
    } else line = longer;
  }
  lines.push(line);
  element.textContent = words;
  if (lines.length < 2) return;
  const x = element.getAttribute("x") ?? "0";
  const y = Number(element.getAttribute("y") ?? 0);
  const size = Number.parseFloat(getComputedStyle(element).fontSize) || 12;
  const half = ((lines.length - 1) * LINE_EM * size) / 2;
  const top = Math.max(size / 2, Math.min(height - size / 2 - 2 * half, y - half));
  element.setAttribute("y", String(top));
  element.replaceChildren(
    ...lines.map((each, index) => {
      const span = document.createElementNS(SVG, "tspan");
      span.setAttribute("x", x);
      if (index > 0) span.setAttribute("dy", `${LINE_EM}em`);
      span.textContent = each;
      return span;
    }),
  );
}

/** Whether a computed colour paints anything: not transparent. */
function painted(colour: string): boolean {
  return colour !== "" && colour !== "transparent" && !/^rgba\(.*,\s*0\)$/.test(colour) && !/\/\s*0\)$/.test(colour);
}

/** A table's colours as a gradient over a box: up a tall strip, across a wide one. */
function paintStrip(context: CanvasRenderingContext2D, rows: Uint8Array, box: Box): void {
  const across = box.width > box.height;
  const { left, top, width, height } = box;
  const gradient = across
    ? context.createLinearGradient(left, 0, left + width, 0)
    : context.createLinearGradient(0, top + height, 0, top);
  const n = rows.length / 4;
  for (let k = 0; k < n; k += 1) {
    gradient.addColorStop(n === 1 ? 0 : k / (n - 1), `rgb(${rows[4 * k]}, ${rows[4 * k + 1]}, ${rows[4 * k + 2]})`);
  }
  context.fillStyle = gradient;
  context.fillRect(left, top, width, height);
}

const SIDES = ["Top", "Right", "Bottom", "Left"] as const;

/** Paint the fills and edges of `root` and the HTML elements in it, as laid out, a bar's strip from its table. */
export function paintBoxes(
  context: CanvasRenderingContext2D,
  root: HTMLElement,
  origin: DOMRect,
  table: (name: string) => Uint8Array,
): void {
  for (const element of [root, ...root.querySelectorAll<HTMLElement>("*")]) {
    if (!(element instanceof HTMLElement)) continue;
    const style = getComputedStyle(element);
    const rect = element.getBoundingClientRect();
    if (style.visibility === "hidden" || (rect.width === 0 && rect.height === 0)) continue;
    const box = { left: rect.left - origin.left, top: rect.top - origin.top, width: rect.width, height: rect.height };
    context.globalAlpha = Number.parseFloat(style.opacity) || 1;
    const named = element.dataset.table;
    if (element.classList.contains("np-map-bar-strip") && named) paintStrip(context, table(named), box);
    else if (painted(style.backgroundColor)) {
      context.fillStyle = style.backgroundColor;
      context.fillRect(box.left, box.top, box.width, box.height);
    }
    for (const side of SIDES) {
      const width = Number.parseFloat(style.getPropertyValue(`border-${side.toLowerCase()}-width`));
      const colour = style.getPropertyValue(`border-${side.toLowerCase()}-color`);
      if (!(width > 0) || style.getPropertyValue(`border-${side.toLowerCase()}-style`) === "none") continue;
      if (!painted(colour)) continue;
      context.fillStyle = colour;
      const { left, top, width: w, height: h } = box;
      if (side === "Top") context.fillRect(left, top, w, width);
      else if (side === "Bottom") context.fillRect(left, top + h - width, w, width);
      else if (side === "Left") context.fillRect(left, top, width, h);
      else context.fillRect(left + w - width, top, width, h);
    }
  }
  context.globalAlpha = 1;
}

/** Paint the SVG overlay's shapes, as drawn: their fills, then their strokes. */
export function paintShapes(context: CanvasRenderingContext2D, svg: SVGSVGElement, origin: DOMRect): void {
  const box = svg.getBoundingClientRect();
  context.save();
  context.translate(box.left - origin.left, box.top - origin.top);
  const number = (element: Element, name: string): number => Number(element.getAttribute(name) ?? 0);
  for (const element of svg.querySelectorAll("circle, line, rect, polygon, polyline")) {
    const style = getComputedStyle(element);
    if (style.visibility === "hidden" || style.display === "none") continue;
    const path = new Path2D();
    const tag = element.tagName.toLowerCase();
    if (tag === "circle") path.arc(number(element, "cx"), number(element, "cy"), number(element, "r"), 0, 2 * Math.PI);
    else if (tag === "line") {
      path.moveTo(number(element, "x1"), number(element, "y1"));
      path.lineTo(number(element, "x2"), number(element, "y2"));
    } else if (tag === "rect") {
      path.rect(number(element, "x"), number(element, "y"), number(element, "width"), number(element, "height"));
    } else {
      const points = (element.getAttribute("points") ?? "")
        .trim()
        .split(/\s+/)
        .map((pair) => pair.split(",").map(Number));
      for (const [k, [x, y]] of points.entries()) {
        if (k === 0) path.moveTo(x, y);
        else path.lineTo(x, y);
      }
      if (tag === "polygon") path.closePath();
    }
    context.globalAlpha = Number.parseFloat(style.opacity) || 1;
    if (style.fill !== "none" && painted(style.fill) && tag !== "line") {
      context.fillStyle = style.fill;
      context.fill(path);
    }
    const width = Number.parseFloat(style.strokeWidth);
    if (style.stroke !== "none" && painted(style.stroke) && width > 0) {
      context.strokeStyle = style.stroke;
      context.lineWidth = width;
      context.lineJoin = (style.strokeLinejoin as CanvasLineJoin) || "miter";
      const dashes = style.strokeDasharray;
      context.setLineDash(dashes && dashes !== "none" ? dashes.split(/[\s,]+/).map(Number.parseFloat) : []);
      context.stroke(path);
    }
  }
  context.setLineDash([]);
  context.globalAlpha = 1;
  context.restore();
}

/**
 * Paint every text in `root` where the page laid it out, a word at a time at its own box, so that a wrapped line
 * stays wrapped: each in its colour or fill, over its halo or stroke. The titles of the z axis and of an upright bar
 * are turned.
 */
export function paintTexts(context: CanvasRenderingContext2D, root: Element, origin: DOMRect): void {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
    const parent = node.parentElement;
    const text = node.textContent ?? "";
    if (parent === null || text.trim() === "") continue;
    const style = getComputedStyle(parent);
    if (style.visibility === "hidden") continue;
    context.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    context.textBaseline = "middle";
    context.textAlign = "left";
    const svg = parent instanceof SVGElement;
    const fill = svg ? style.fill : style.color;
    const stroke = svg ? style.stroke : style.webkitTextStrokeColor;
    const strokeWidth = Number.parseFloat(svg ? style.strokeWidth : style.webkitTextStrokeWidth) || 0;
    const turned = parent.closest(".np-map-axis-title-z, .np-map-bar-upright > .np-map-bar-title") !== null;
    const word = (start: number, end: number): void => {
      range.setStart(node, start);
      range.setEnd(node, end);
      const rects = range.getClientRects();
      if (rects.length === 0) return;
      // A word broken over two lines is drawn a letter at a time.
      if (rects.length > 1 && end - start > 1) {
        for (let k = start; k < end; k += 1) word(k, k + 1);
        return;
      }
      const rect = rects[0];
      if (turned) {
        context.save();
        context.translate(rect.left - origin.left + rect.width / 2, rect.top - origin.top + rect.height / 2);
        context.rotate(-Math.PI / 2);
        context.textAlign = "center";
        context.fillStyle = fill;
        context.fillText(text.slice(start, end), 0, 0);
        context.restore();
        return;
      }
      const [x, y] = [rect.left - origin.left, rect.top - origin.top + rect.height / 2];
      const words = text.slice(start, end);
      if (stroke !== "none" && painted(stroke) && strokeWidth > 0) {
        context.strokeStyle = stroke;
        context.lineWidth = strokeWidth;
        context.lineJoin = "round";
        context.strokeText(words, x, y);
      }
      context.fillStyle = fill;
      context.fillText(words, x, y);
    };
    for (const match of text.matchAll(/\S+/g)) word(match.index, match.index + match[0].length);
  }
}
