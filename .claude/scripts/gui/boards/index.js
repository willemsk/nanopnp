// The design round's stand-in plugin (`render_workbench.py`): Analysis's tool list and two views, each a
// picture of the trial's map renders with a form, so that a board shows the frame full. It holds no physics;
// its values change only what the form shows.
//
// Plain JavaScript against the workbench's interface, version 0. `render_workbench.py` installs it as a
// fixture distribution with its pictures, `map-<scheme>.png` and `cut-<scheme>.png`, beside it.

const VIEWS = [
  { kind: "boards:map", noun: "map", title: "potential φ (r, z)", alt: "The potential's map over r and z" },
  { kind: "boards:cut", noun: "cut", title: "potential φ cut at z = 0 nm", alt: "The potential along r at z = 0 nm" },
];

const QUANTITIES = [
  { value: "potential", label: "potential φ" },
  { value: "na", label: "Na+ concentration" },
  { value: "cl", label: "Cl- concentration" },
  { value: "pressure", label: "pressure p" },
];

// The values the forms show: one store for the plugin, kept for the tab.
const values = {
  quantity: "potential",
  contours: true,
  mesh: false,
  colour_min: -0.282,
  colour_max: 0.4303,
  cut_z: 0,
  points: 400,
  label: "",
};
const DEFAULTS = { ...values };

function field(workbench, id, label, kind, extra, redraw) {
  const value = values[id];
  return {
    id,
    label,
    kind,
    value,
    default: DEFAULTS[id],
    changed: value === DEFAULTS[id] ? undefined : "value",
    ...extra,
    set(next) {
      if (kind === "number" && (typeof next !== "number" || !Number.isFinite(next))) {
        return Promise.reject({ refusal: `${label} takes a number` });
      }
      if (id === "points" && next < 2) return Promise.reject({ refusal: "a cut takes at least 2 points" });
      values[id] = next;
      workbench.state.set("values", values);
      redraw();
    },
    reset() {
      values[id] = DEFAULTS[id];
      workbench.state.set("values", values);
      redraw();
    },
  };
}

function mapForm(workbench, redraw) {
  return {
    sections: [
      {
        title: "Field",
        fields: [
          field(workbench, "quantity", "Quantity", "choice", { choices: QUANTITIES }, redraw),
          field(workbench, "contours", "Contours", "toggle", {}, redraw),
          field(workbench, "mesh", "Mesh", "toggle", {}, redraw),
        ],
      },
      {
        title: "Colour range",
        fields: [
          field(workbench, "colour_min", "Lowest", "number", { unit: "V", step: 0.0001, digits: 4 }, redraw),
          field(workbench, "colour_max", "Highest", "number", { unit: "V", step: 0.0001, digits: 4 }, redraw),
        ],
      },
    ],
  };
}

function cutForm(workbench, redraw) {
  return {
    sections: [
      {
        title: "Cut",
        fields: [
          field(
            workbench,
            "cut_z",
            "Cut position z",
            "number",
            { unit: "nm", step: 0.5, digits: 2, help: "The height of the cut along r." },
            redraw,
          ),
          field(workbench, "points", "Points along r", "number", { step: 50, digits: 0 }, redraw),
          field(workbench, "label", "Label", "text", {}, redraw),
        ],
      },
    ],
  };
}

// What sits with a view (REV-273 point 5): its tools' strip above it, with its keys, and the line that
// reads the value under the pointer below it. The stand-in moves nothing and reads no value: a number
// no artefact supplies is not shown.
const STRIP_CSS =
  "display:flex;align-items:center;gap:4px;padding:4px 8px;border-bottom:1px solid var(--line);font-size:12px;";
const TOOL_CSS =
  "font:inherit;min-height:24px;padding:0 8px;border:1px solid transparent;border-radius:6px;background:none;color:var(--ink);white-space:nowrap;";

function strip(view) {
  const bar = document.createElement("div");
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", `${view.title}: view tools`);
  bar.style.cssText = STRIP_CSS;
  const tools = view.noun === "map" ? ["Pan", "Zoom", "Probe"] : ["Pan", "Zoom"];
  const buttons = tools.map((name, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = name;
    button.style.cssText = TOOL_CSS;
    button.setAttribute("aria-pressed", String(index === 0));
    if (index === 0) button.style.borderColor = "var(--accent)";
    button.addEventListener("click", () => {
      for (const other of buttons) {
        other.setAttribute("aria-pressed", String(other === button));
        other.style.borderColor = other === button ? "var(--accent)" : "transparent";
      }
    });
    return button;
  });
  const reset = document.createElement("button");
  reset.type = "button";
  reset.textContent = "Reset view";
  reset.style.cssText = TOOL_CSS;
  const spacer = document.createElement("span");
  spacer.style.flex = "1";
  const keys = document.createElement("span");
  keys.style.cssText = "color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;";
  keys.textContent = "Drag pans · wheel zooms · R resets";
  bar.append(...buttons, reset, spacer, keys);
  return bar;
}

function readout(view) {
  const line = document.createElement("p");
  line.setAttribute("aria-live", "polite");
  line.style.cssText = "margin:0;padding:4px 8px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);";
  line.textContent =
    view.noun === "map"
      ? "Under the pointer: r, z and the value, from the run's field"
      : "Under the pointer: r and the value, from the run's cut";
  return line;
}

const plugin = {
  name: "boards",
  api: 0,
  activate(workbench) {
    const kept = workbench.state.get("values");
    if (kept && typeof kept === "object") Object.assign(values, kept);
    const opened = new Set();
    const redraw = () => {
      for (const id of opened) workbench.views.changed(id);
    };
    for (const view of VIEWS) {
      workbench.views.register({
        kind: view.kind,
        keys: "Tab reaches the picture's caption.",
        title: () => view.title,
        mount(element, context) {
          opened.add(context.id);
          const figure = document.createElement("figure");
          figure.className = "boards-figure";
          figure.style.cssText = "margin:0;height:100%;display:flex;flex-direction:column;";
          const picture = document.createElement("img");
          picture.alt = view.alt;
          picture.style.cssText = "flex:1;min-height:0;width:100%;object-fit:contain;";
          const caption = document.createElement("figcaption");
          caption.style.cssText = "padding:4px 8px;font-size:12px;color:var(--muted);";
          caption.textContent = "A picture of the trial's render stands in for the view.";
          figure.append(strip(view), picture, readout(view), caption);
          element.append(figure);
          const show = () => {
            picture.src = workbench.plugin.asset(`${view.noun}-${workbench.state.theme()}.png`);
          };
          show();
          picture.addEventListener("load", () => workbench.drawn(context.id), { once: true });
          const stop = workbench.state.on("theme", show);
          return {
            properties: () => (view.noun === "map" ? mapForm(workbench, redraw) : cutForm(workbench, redraw)),
            dispose() {
              stop();
              opened.delete(context.id);
              element.replaceChildren();
            },
          };
        },
      });
    }
    workbench.tools.register({
      id: "boards:map",
      suite: "analysis",
      title: "Field map",
      views: ["boards:map"],
      pane: () => mapForm(workbench, redraw),
    });
    workbench.tools.register({
      id: "boards:cut",
      suite: "analysis",
      title: "Cut",
      views: ["boards:cut"],
      pane: () => cutForm(workbench, redraw),
    });
    workbench.commands.register({
      id: "boards:open",
      label: "Open the boards' map and cut",
      group: "app",
      run() {
        workbench.views.open("boards:map");
        workbench.views.open("boards:cut");
      },
    });
    workbench.commands.register({
      id: "boards:show-map",
      label: "Show the boards' map",
      group: "app",
      run() {
        workbench.views.open("boards:map");
      },
    });
  },
};

export default plugin;
