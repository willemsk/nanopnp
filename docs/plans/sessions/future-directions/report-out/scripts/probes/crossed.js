// Return the labels of a drawing that a line or a curve crosses, or that lie on a marker. A label with
// a halo of the ground's colour is clear of the axes and grid lines behind it. It is not clear of a
// curve or a marker, which its halo would hide, nor of what is drawn later.
(root) => {
  const all = [...root.querySelectorAll("svg text, svg line, svg path, svg rect")];
  const found = new Set();
  const inside = (box, x, y) => x > box.left + 1.5 && x < box.right - 1.5 && y > box.top + box.height * 0.27 && y < box.bottom - box.height * 0.27;
  const points = (e) => {
    const m = e.getScreenCTM();
    const length = e.getTotalLength();
    const count = Math.min(4000, Math.ceil(length));
    // A curve that is cut to a window is drawn inside it alone.
    const window = e.getAttribute("clip-path")?.match(/#([^)]+)/)?.[1];
    const held = window && document.getElementById(window).querySelector("rect");
    const [x0, y0, wide, tall] = held ? ["x", "y", "width", "height"].map((name) => Number(held.getAttribute(name))) : [];
    const seen = ({ x, y }) => !held || (x >= x0 && x <= x0 + wide && y >= y0 && y <= y0 + tall);
    return Array.from({ length: count + 1 }, (_, i) => e.getPointAtLength((length * i) / count))
      .filter(seen)
      .map((point) => point.matrixTransform(m))
      .map(({ x, y }) => [x, y]);
  };
  const strokes = all.map((e, i) => [e, i]).filter(([e]) => !e.closest("pattern") && (e.tagName === "line" || (e.tagName === "path" && e.getAttribute("fill") === "none")));
  const drawn = strokes.map(([e, i]) => [e, i, points(e)]);
  all.forEach((text, i) => {
    if (text.tagName !== "text") return;
    const box = text.getBoundingClientRect();
    // What a filled patch of its own size and place covers is not behind the label any more.
    const patch = all.findLastIndex((e, k) => k < i && e.tagName === "rect" && e.getAttribute("fill") !== "none" && ((b) => b.left <= box.left + 2 && b.right >= box.right - 2 && b.top <= box.top + 4 && b.bottom >= box.bottom - 4)(e.getBoundingClientRect()));
    for (const [e, k, at] of drawn) {
      if (k < i && ((e.tagName === "line" && text.getAttribute("paint-order")) || k < patch)) continue;
      if (at.some(([x, y]) => inside(box, x, y))) found.add(`a line crosses ${text.textContent}`);
    }
    for (const e of root.querySelectorAll("svg circle, svg polygon")) {
      const b = e.getBoundingClientRect();
      const across = Math.min(b.right, box.right) - Math.max(b.left, box.left);
      const down = Math.min(b.bottom, box.bottom - box.height * 0.27) - Math.max(b.top, box.top + box.height * 0.27);
      if (across > 1.5 && down > 1.5) found.add(`${text.textContent} lies on a marker`);
    }
  });
  return [...found];
}
