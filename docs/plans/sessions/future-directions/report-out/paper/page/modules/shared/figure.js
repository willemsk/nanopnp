// Puts one figure's module into the deck: loads its table, builds its controls and its
// player, draws it at the width it has, and keeps its text alternative's rows in step.

const DATA = new URL("../../data/", import.meta.url);
const STEP_MS = 1100;

/** Load a figure's module and its table, which a schematic does not have. */
export async function load(id) {
  const module = await import(`../${id}.js`);
  if (module.default.schematic) return { figure: module.default, data: null };
  const answer = await fetch(new URL(`${id}.json`, DATA));
  if (!answer.ok) throw new Error(`${id}: its table answers ${answer.status}`);
  return { figure: module.default, data: await answer.json() };
}

/** Wait for both typefaces, because the drawings measure their labels. */
export async function typefaces() {
  await Promise.all(
    ['400 16px "Inter"', '650 16px "Inter"', '400 16px "JetBrains Mono"'].map((each) => document.fonts.load(each)),
  );
}

/** Make an HTML element with its properties and children. */
export function make(tag, properties = {}, ...children) {
  const made = document.createElement(tag);
  for (const [name, value] of Object.entries(properties)) {
    if (name.includes("-")) made.setAttribute(name, value);
    else made[name] = value;
  }
  made.append(...children);
  return made;
}

/** Return the state a figure opens in. A slide's ``labels`` may name the controls' options. */
export function opening(figure, data, labels = {}) {
  const state = {};
  for (const control of figure.controls?.(data, labels) ?? []) state[control.key] = control.opening;
  if (figure.frames) state.frame = figure.openingFrame?.(data) ?? 0;
  return state;
}

/**
 * Mount a figure into its host.
 *
 * The host is a ``<figure data-figure>`` that the generated deck holds, with places for the
 * controls and the drawing. ``data-width`` and ``data-size`` fix the drawing's width and type on a
 * slide, where the drawing is scaled as a whole; without them the width is the host's own.
 * ``data-labels`` gives the labels that the slide's entry puts in place of the figure's own.
 */
export async function mount(host) {
  const id = host.dataset.figure;
  const { figure, data } = await load(id);
  const place = host.querySelector(".drawing");
  const rows = host.querySelector(".alternative .rows");
  const description = host.querySelector(".alternative p")?.textContent ?? "";
  const fixed = host.dataset.width ? Number(host.dataset.width) : null;
  const size = Number(host.dataset.size ?? 13);
  const height = host.dataset.height ? Number(host.dataset.height) : null;
  const labels = JSON.parse(host.dataset.labels ?? "{}");
  const state = { ...opening(figure, data, labels), ...JSON.parse(host.dataset.state ?? "{}") };

  const draw = () => {
    const width = fixed ?? Math.floor(place.clientWidth);
    if (!width) return;
    const drawing = figure.draw(data, state, { width, size, height, title: id, description, labels, bare: Boolean(fixed) });
    if (fixed && drawing instanceof SVGElement) {
      drawing.removeAttribute("width");
      drawing.removeAttribute("height");
    }
    place.replaceChildren(drawing);
    if (rows && figure.rows) rows.replaceChildren(tableOf(figure.rows(data, state, labels)));
  };

  const box = host.querySelector(".controls");
  if (box && figure.controls) buildControls(box, figure, data, state, id, labels, draw);
  if (box && figure.frames) buildPlayer(box, figure, data, state, draw, labels.swept ?? figure.swept);
  if (box && !box.childElementCount) box.remove();
  draw();
  if (!fixed) {
    let last = place.clientWidth;
    new ResizeObserver(() => {
      if (place.clientWidth === last) return;
      last = place.clientWidth;
      draw();
    }).observe(place);
  }
  host.dataset.ready = "";
}

function tableOf(parts) {
  const all = document.createDocumentFragment();
  for (const { title, columns, rows } of parts) {
    const head = make("tr", {}, ...columns.map((name) => make("th", { scope: "col", textContent: name })));
    const body = rows.map((row) => make("tr", {}, ...row.map((cell) => make("td", { textContent: cell }))));
    const table = make("table", {}, make("caption", { textContent: title }), make("thead", {}, head), make("tbody", {}, ...body));
    all.append(make("div", { className: "wide", tabIndex: 0, role: "region", "aria-label": title }, table));
  }
  return all;
}

let made = 0;

/** Return the controls a host offers: a slide's ``labels.controls`` names the ones it keeps. */
function offered(figure, data, labels) {
  const all = figure.controls(data, labels);
  const kept = labels.controls;
  return kept ? all.filter(({ key }) => kept[key]).map((control) => ({ ...control, ...kept[control.key] })) : all;
}

/**
 * Build a group of buttons for each control.
 *
 * A control takes one of its options, or any number but none where it is ``multiple``. ``barred``
 * says that an option was never run, or gives the word that stands in place of *not run*.
 */
function buildControls(box, figure, data, state, id, labels, draw) {
  const groups = [];
  const refresh = () => {
    // An option that no run covers is offered as disabled, and a choice left on one moves off it.
    for (const { control, inputs } of groups) {
      const barred = control.options.map(([value]) => figure.barred?.(data, state, control.key, value) ?? false);
      const free = control.options.map(([value]) => value).filter((_, i) => !barred[i]);
      if (control.multiple) {
        const kept = free.filter((value) => state[control.key].includes(value));
        state[control.key] = kept.length ? kept : free.slice(0, 1);
      } else if (!free.includes(state[control.key])) [state[control.key]] = free;
      const on = [state[control.key]].flat();
      inputs.forEach(({ input, words }, i) => {
        const [value, label] = control.options[i];
        input.disabled = barred[i];
        input.checked = on.includes(value);
        words.textContent = barred[i] ? `${label}, ${barred[i] === true ? "not run" : barred[i]}` : label;
      });
    }
  };
  for (const control of offered(figure, data, labels)) {
    made += 1;
    const name = `${id}-${control.key}-${made}`;
    const inputs = control.options.map(([value]) => {
      const input = make("input", { type: control.multiple ? "checkbox" : "radio", name });
      const words = make("span");
      input.addEventListener("change", () => {
        if (control.multiple) state[control.key] = input.checked ? [...state[control.key], value] : state[control.key].filter((each) => each !== value);
        else state[control.key] = value;
        refresh();
        draw();
      });
      return { input, words };
    });
    groups.push({ control, inputs });
    box.append(
      make(
        "fieldset",
        { "data-control": control.key },
        make("legend", { textContent: control.label }),
        ...inputs.map(({ input, words }) => make("label", {}, input, words)),
      ),
    );
  }
  refresh();
}

function buildPlayer(box, figure, data, state, draw, swept) {
  const count = figure.frames(data);
  const play = make("button", { type: "button", textContent: "Play" });
  const back = make("button", { type: "button", textContent: "Previous" });
  const on = make("button", { type: "button", textContent: "Next" });
  const slider = make("input", { type: "range", min: 0, max: count - 1, step: 1, "aria-label": swept });
  const shown = make("output");
  let timer = null;

  const show = (frame) => {
    state.frame = Math.max(0, Math.min(count - 1, frame));
    slider.value = state.frame;
    shown.textContent = figure.frameName(data, state.frame);
    slider.setAttribute("aria-valuetext", shown.textContent);
    back.disabled = state.frame === 0;
    on.disabled = state.frame === count - 1;
    draw();
  };
  const pause = () => {
    clearInterval(timer);
    timer = null;
    play.textContent = "Play";
  };
  const start = () => {
    if (state.frame === count - 1) show(0);
    play.textContent = "Pause";
    timer = setInterval(() => {
      show(state.frame + 1);
      if (state.frame === count - 1) pause();
    }, STEP_MS);
  };
  play.addEventListener("click", () => (timer ? pause() : start()));
  back.addEventListener("click", () => {
    pause();
    show(state.frame - 1);
  });
  on.addEventListener("click", () => {
    pause();
    show(state.frame + 1);
  });
  slider.addEventListener("input", () => {
    pause();
    show(Number(slider.value));
  });
  box.append(make("div", { className: "player" }, play, back, on, slider, shown));
  show(state.frame);
}

/** Show the words of the mark under the pointer. */
export function tips() {
  const tip = make("div", { className: "tip", hidden: true, "aria-hidden": "true" });
  document.body.append(tip);
  const move = (event) => {
    const words = event.target.closest?.("[data-tip]")?.dataset.tip;
    tip.hidden = !words;
    if (!words) return;
    tip.textContent = words;
    const { offsetWidth: w, offsetHeight: h } = tip;
    tip.style.left = `${Math.max(6, Math.min(event.clientX + 14, innerWidth - w - 6))}px`;
    tip.style.top = `${event.clientY + 18 + h > innerHeight ? event.clientY - h - 10 : event.clientY + 18}px`;
  };
  document.addEventListener("pointermove", move);
  document.addEventListener("pointerdown", move);
  document.addEventListener("scroll", () => (tip.hidden = true), true);
}
