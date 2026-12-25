// A simulated box that a reader can turn. The atoms are those of the still image over it.

const BLUE = "#8fc4d4";
const COLOURS = { na: "#5b3fd6", cl: "#c2570c" };
const RADII = { na: 0.115, cl: 0.18 };

/** Add a button that opens the box under its still image. */
export function turnable(host) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Turn the box yourself";
  const place = document.createElement("div");
  place.className = "turn";
  place.hidden = true;
  host.querySelector("figcaption").before(button, place);
  let begun = false;
  button.addEventListener("click", async () => {
    place.hidden = !place.hidden;
    button.textContent = place.hidden ? "Turn the box yourself" : "Close the turning box";
    if (begun) return;
    begun = true;
    try {
      const answer = await fetch(new URL(`../data/${host.dataset.atoms}.json`, import.meta.url));
      begin(place, await answer.json());
    } catch (error) {
      place.textContent = `The box could not be loaded: ${error.message}`;
    }
  });
}

function begin(place, { edge_nm: edge, water, na, cl }) {
  const canvas = document.createElement("canvas");
  canvas.tabIndex = 0;
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "The box at 1 mol/kg. Drag it, or press the arrow keys, to turn it.");
  const words = document.createElement("p");
  words.textContent = "Drag, or press the arrow keys, to turn it.";
  place.append(canvas, words);
  const context = canvas.getContext("2d");
  const half = edge / 2;
  const items = [];
  for (let i = 0; i < water.length; i += 9) items.push({ kind: "water", at: water.slice(i, i + 9).map((v) => v - half) });
  for (const [kind, list] of [["na", na], ["cl", cl]]) {
    for (let i = 0; i < list.length; i += 3) items.push({ kind, at: list.slice(i, i + 3).map((v) => v - half) });
  }
  const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1].map((v) => (v ? half : -half)));
  const edges = corners.flatMap((_, i) => [1, 2, 4].filter((bit) => !(i & bit)).map((bit) => [i, i | bit]));
  let [turn, tilt] = [0.42, 0.28];

  const draw = () => {
    const ratio = Math.min(devicePixelRatio || 1, 2);
    const size = canvas.clientWidth * ratio;
    if (canvas.width !== size) canvas.width = canvas.height = size;
    const scale = size / (edge * 1.78);
    const [ca, sa, cb, sb] = [Math.cos(turn), Math.sin(turn), Math.cos(tilt), Math.sin(tilt)];
    const to = (x, y, z) => {
      const [u, v] = [x * ca - y * sa, x * sa + y * ca];
      return [size / 2 + u * scale, size / 2 - (z * cb + v * sb) * scale, z * sb - v * cb];
    };
    context.clearRect(0, 0, size, size);
    context.lineCap = "round";
    context.strokeStyle = "#7c8290";
    context.lineWidth = ratio;
    const seen = corners.map((c) => to(...c));
    for (const [a, b] of edges) {
      context.beginPath();
      context.moveTo(seen[a][0], seen[a][1]);
      context.lineTo(seen[b][0], seen[b][1]);
      context.stroke();
    }
    const placed = items.map((item) => ({ item, first: to(item.at[0], item.at[1], item.at[2]) })).sort((a, b) => a.first[2] - b.first[2]);
    for (const { item, first } of placed) {
      const near = 0.35 + 0.65 * Math.min(Math.max((first[2] + edge * 0.7) / (edge * 1.4), 0), 1);
      context.globalAlpha = item.kind === "water" ? near * 0.55 : 0.4 + 0.6 * near;
      if (item.kind === "water") {
        const [h1, h2] = [to(...item.at.slice(3, 6)), to(...item.at.slice(6, 9))];
        context.strokeStyle = BLUE;
        context.lineWidth = 0.035 * scale;
        context.beginPath();
        context.moveTo(h1[0], h1[1]);
        context.lineTo(first[0], first[1]);
        context.lineTo(h2[0], h2[1]);
        context.stroke();
      } else {
        const r = RADII[item.kind] * scale;
        const shade = context.createRadialGradient(first[0] - r * 0.35, first[1] - r * 0.35, r * 0.1, first[0], first[1], r);
        shade.addColorStop(0, "#ffffff");
        shade.addColorStop(0.35, COLOURS[item.kind]);
        shade.addColorStop(1, COLOURS[item.kind]);
        context.fillStyle = shade;
        context.strokeStyle = "#16181d";
        context.lineWidth = ratio;
        context.beginPath();
        context.arc(first[0], first[1], r, 0, 2 * Math.PI);
        context.fill();
        context.stroke();
      }
    }
    context.globalAlpha = 1;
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
  canvas.addEventListener("pointermove", (event) => {
    if (event.buttons) by(event.movementX * 0.008, event.movementY * 0.008);
  });
  canvas.addEventListener("keydown", (event) => {
    const step = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[event.key];
    if (!step) return;
    event.preventDefault();
    by(...step);
  });
  new ResizeObserver(soon).observe(canvas);
  draw();
}
