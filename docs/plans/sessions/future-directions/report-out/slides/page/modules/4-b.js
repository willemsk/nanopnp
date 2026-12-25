// 4-b, the simulated box at 1 mol/kg, which can be turned, and 4-a, two boxes to one scale.

import { INK, MUTED } from "./shared/draw.js";
import { CL, NA } from "./shared/kit.js";
import { make } from "./shared/figure.js";

const OPENING = [0.42, 0.28];
const [WATER, WIRE] = ["#8fc4d4", "#a9d3df"];
const RADII = { na: 0.115, cl: 0.18, oxygen: 0.075, hydrogen: 0.045 };
const COLOURS = { na: NA, cl: CL, oxygen: WATER, hydrogen: "#ffffff" };
const SHELL = { na: 0.32, cl: 0.38 }; // nm from the ion to the oxygens of its first shell
// The two pictures have one scale, 31.3 px for each nm.
const SMALL = [
  ["box-b1", 143.2, 143.7, ["1 mol/kg:", "20 pairs of ions,", "1,110 waters, 3.24 nm"]],
  ["box-b01", 220.4, 221.3, ["0.1 mol/kg:", "8 pairs of ions,", "4,441 waters, 5.11 nm"]],
];

/** Return what the box holds, about its centre: ions, the waters round them, and all other waters. */
function contents({ edge_nm: edge, water, na, cl }) {
  const ions = [["na", na], ["cl", cl]].flatMap(([kind, list]) => Array.from({ length: list.length / 3 }, (_, i) => ({ kind, at: list.slice(3 * i, 3 * i + 3) })));
  const items = ions.map(({ kind, at }) => ({ kind, at: at.map((v) => v - edge / 2) }));
  for (let i = 0; i < water.length; i += 9) {
    const [oxygen, one, two] = [0, 3, 6].map((k) => water.slice(i + k, i + k + 3));
    // The box repeats itself, so an ion at the other side may be the nearest.
    const near = ions.some(({ kind, at }) => at.reduce((sum, v, k) => sum + (v - oxygen[k] - edge * Math.round((v - oxygen[k]) / edge)) ** 2, 0) < SHELL[kind] ** 2);
    const [o, a, b] = [oxygen, one, two].map((each) => each.map((v) => v - edge / 2));
    if (near) items.push({ kind: "oxygen", at: o }, { kind: "hydrogen", at: a }, { kind: "hydrogen", at: b });
    else items.push({ kind: "wire", at: o, ends: [a, b] });
  }
  return items;
}

export default {
  table: "box-b1",
  mount(place, data) {
    const canvas = make("canvas", { tabIndex: 0, role: "img", className: "turning", "aria-label": "The box at 1 mol/kg. Drag it, or press the arrow keys, to turn it." });
    const reset = make("button", { type: "button", textContent: "Reset the view" });
    const rows = SMALL.map(([name, width, height, lines]) =>
      make("div", { className: "small" }, make("img", { src: `pictures/${name}.png`, alt: "", style: `width:${width / 16}rem;height:${height / 16}rem` }), make("p", {}, ...lines.flatMap((line, i) => (i ? [document.createElement("br"), line] : [line])))),
    );
    const key = make("div", { className: "key" }, ...[["Na⁺", NA], ["Cl⁻", CL], ["water", WATER]].map(([words, colour]) => make("span", {}, make("i", { style: `background:${colour}` }), words)));
    const hint = make("div", { className: "hint" }, make("span", { textContent: "Drag to turn the box" }), reset);
    place.append(make("div", { className: "boxes" }, make("div", { className: "large" }, key, canvas, hint), make("div", { className: "both" }, ...rows)));

    const edge = data.edge_nm;
    const items = contents(data);
    const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1].map((v) => (v ? edge / 2 : -edge / 2)));
    const edges = corners.flatMap((_, i) => [1, 2, 4].filter((bit) => !(i & bit)).map((bit) => [i, i | bit]));
    const context = canvas.getContext("2d");
    let [turn, tilt] = OPENING;

    const draw = () => {
      const size = Math.round(canvas.clientWidth * Math.min(devicePixelRatio || 1, 2));
      if (!size) return;
      if (canvas.width !== size) canvas.width = canvas.height = size;
      const scale = size / (edge * 1.62);
      const [ca, sa, cb, sb] = [Math.cos(turn), Math.sin(turn), Math.cos(tilt), Math.sin(tilt)];
      const to = ([x, y, z]) => {
        const [u, v] = [x * ca - y * sa, x * sa + y * ca];
        return [size / 2 + u * scale, size / 2 - (z * cb + v * sb) * scale, z * sb - v * cb];
      };
      const line = (points, colour, width) => {
        context.strokeStyle = colour;
        context.lineWidth = width;
        context.beginPath();
        points.forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
        context.stroke();
      };
      context.clearRect(0, 0, size, size);
      context.lineCap = "round";
      const seen = corners.map(to);
      const front = seen.indexOf(seen.reduce((a, b) => (b[2] > a[2] ? b : a)));
      const sides = (inFront) => {
        for (const [a, b] of edges) if ((a === front || b === front) === inFront) line([seen[a], seen[b]], INK, size / 420);
      };
      sides(false);
      const placed = items.map((item) => ({ item, at: to(item.at) })).sort((a, b) => a.at[2] - b.at[2]);
      for (const { item, at } of placed) {
        const near = Math.min(Math.max((at[2] + edge * 0.7) / (edge * 1.4), 0), 1);
        if (item.kind === "wire") {
          context.globalAlpha = 0.12 + 0.4 * near;
          line([to(item.ends[0]), at, to(item.ends[1])], WIRE, 0.03 * scale);
          continue;
        }
        const ion = item.kind === "na" || item.kind === "cl";
        context.globalAlpha = ion ? 0.55 + 0.45 * near : 0.3 + 0.65 * near;
        const r = RADII[item.kind] * scale;
        const shade = context.createRadialGradient(at[0] - r * 0.35, at[1] - r * 0.35, r * 0.1, at[0], at[1], r);
        for (const [stop, colour] of [[0, "#ffffff"], [0.4, COLOURS[item.kind]], [1, COLOURS[item.kind]]]) shade.addColorStop(stop, colour);
        context.fillStyle = shade;
        context.strokeStyle = ion ? INK : MUTED;
        context.lineWidth = size / (ion ? 700 : 1100);
        context.beginPath();
        context.arc(at[0], at[1], r, 0, 2 * Math.PI);
        context.fill();
        context.stroke();
      }
      context.globalAlpha = 1;
      sides(true);
    };
    let due = false;
    const soon = () => {
      if (due) return;
      due = true;
      requestAnimationFrame(() => {
        due = false;
        draw();
      });
    };
    const by = (across, down) => {
      turn += across;
      tilt = Math.max(-1.5, Math.min(1.5, tilt + down));
      soon();
    };
    canvas.addEventListener("pointerdown", (event) => canvas.setPointerCapture(event.pointerId));
    canvas.addEventListener("pointermove", (event) => event.buttons && by(event.movementX * 0.008, event.movementY * 0.008));
    canvas.addEventListener("keydown", (event) => {
      const step = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[event.key];
      if (!step) return;
      event.preventDefault();
      by(...step);
    });
    reset.addEventListener("click", () => {
      [turn, tilt] = OPENING;
      soon();
    });
    new ResizeObserver(soon).observe(canvas);
    draw();
  },
};
