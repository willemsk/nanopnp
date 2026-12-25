// What the four animations share: the words that say what they are, and a strip of three frames.

import { INK, Sheet, element } from "./draw.js";

export const ILLUSTRATION = "Illustration solved for this report";

/** Draw frames of a figure one above the other or side by side, for the illustrated report. */
export function strip(figure, data, frames, view, across) {
  const sheet = new Sheet(view);
  const gap = view.size * 1.8;
  const each = across ? (view.width - (frames.length - 1) * gap) / frames.length : view.width;
  let [x, y, tallest] = [0, 0, 0];
  for (const frame of frames) {
    const drawing = figure.draw(data, { frame }, { ...view, width: each, height: null });
    const tall = Number(drawing.getAttribute("height"));
    drawing.setAttribute("x", x);
    drawing.setAttribute("y", y);
    drawing.removeAttribute("role");
    for (const words of drawing.querySelectorAll("title, desc")) words.remove();
    sheet.root.append(drawing);
    if (across) {
      if (x) sheet.root.append(element("line", { x1: x - gap / 2, x2: x - gap / 2, y1: 0, y2: tall, stroke: INK, "stroke-opacity": 0.15 }));
      x += each + gap;
      tallest = Math.max(tallest, tall);
    } else {
      y += tall + gap;
      tallest = y - gap;
    }
  }
  return sheet.finish(tallest);
}
