// Puts one figure's module into its slide: loads its table, builds its controls and its player, and
// draws it at the size that the slide gives it. The drawing is scaled as a whole with the slide.

const DATA = new URL("../../data/", import.meta.url);
const STEP_MS = 1100;

/** Wait for the typeface, because the drawings measure their labels. */
export async function typefaces() {
  await Promise.all(["400", "600", "700"].map((weight) => document.fonts.load(`${weight} 16px "Inter"`)));
}

/** Make an HTML element with its properties and children. */
export function make(tag, properties = {}, ...children) {
  const made = document.createElement(tag);
  for (const [name, value] of Object.entries(properties)) {
    if (name.includes("-") || name === "role") made.setAttribute(name, value);
    else made[name] = value;
  }
  made.append(...children);
  return made;
}

/** Mount a figure into its host, a ``<figure data-figure>`` that the built page holds. */
export async function mount(host) {
  const id = host.dataset.figure;
  const { default: figure } = await import(`../${id}.js`);
  const tables = await Promise.all(
    [figure.table ?? []].flat().map(async (name) => {
      const answer = await fetch(new URL(`${name}.json`, DATA));
      if (!answer.ok) throw new Error(`the table ${name} answers ${answer.status}`);
      return answer.json();
    }),
  );
  const data = Array.isArray(figure.table) ? tables : tables[0];
  const place = host.querySelector(".drawing");
  const view = { title: id };
  view.description = document.getElementById(host.getAttribute("aria-describedby"))?.textContent ?? "";
  const controls = figure.controls?.(data) ?? [];
  const state = Object.fromEntries(controls.map(({ key, opening }) => [key, opening]));
  if (figure.frames) state.frame = figure.openingFrame?.(data) ?? 0;

  await Promise.all((figure.ready ?? []).map((picture) => picture.decode()));
  const draw = () => {
    if (figure.draw) place.replaceChildren(figure.draw(data, state, view));
  };
  const box = host.querySelector(".controls");
  for (const control of controls) box.append(choice(id, control, state, draw));
  if (figure.frames) box.append(player(figure, data, state));
  if (!box.childElementCount) box.remove();
  // A drawing has a size of its own, which is scaled into its place, or it fills the place that the
  // slide leaves. Either way it is made in px of a slide of 1280 by 720.
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
  const [width, height] = figure.size ?? [place.clientWidth / rem, place.clientHeight / rem];
  Object.assign(view, { width, height });
  if (figure.mount) figure.mount(place, data, view);
  state.redraw = draw;
  view.redraw = draw;
  draw();
}

/** Build one row of choices. ``control.barred`` tells which options the other choices rule out. */
function choice(id, control, state, draw) {
  const buttons = control.options.map(([value, words]) => {
    const input = make("input", { type: "radio", name: `${id}-${control.key}`, checked: value === state[control.key] });
    input.addEventListener("change", () => {
      state[control.key] = value;
      for (const bar of state.bars ?? []) bar();
      draw();
    });
    if (control.barred) {
      const bar = () => (input.disabled = control.barred(value, state));
      (state.bars ??= []).push(bar);
      bar();
    }
    return make("label", {}, input, make("span", { textContent: words }));
  });
  return make("fieldset", { "data-control": control.key }, make("legend", { textContent: control.label }), ...buttons);
}

function player(figure, data, state) {
  const count = figure.frames(data);
  const play = make("button", { type: "button", textContent: "Play" });
  const back = make("button", { type: "button", textContent: "‹", "aria-label": "Previous step" });
  const on = make("button", { type: "button", textContent: "›", "aria-label": "Next step" });
  const slider = make("input", { type: "range", min: 0, max: count - 1, step: 1, "aria-label": figure.swept });
  const shown = make("output");
  let timer = null;

  const show = (frame) => {
    state.frame = Math.max(0, Math.min(count - 1, frame));
    slider.value = state.frame;
    shown.textContent = figure.frameName(data, state.frame);
    slider.setAttribute("aria-valuetext", shown.textContent);
    back.disabled = state.frame === 0;
    on.disabled = state.frame === count - 1;
    state.redraw?.();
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
      // A slide that has left the screen stops its animation.
      if (play.closest("[inert]")) return pause();
      show(state.frame + 1);
      if (state.frame === count - 1) pause();
    }, STEP_MS);
  };
  play.addEventListener("click", () => (timer ? pause() : start()));
  for (const [button, step] of [[back, -1], [on, 1]]) {
    button.addEventListener("click", () => {
      pause();
      show(state.frame + step);
    });
  }
  slider.addEventListener("input", () => {
    pause();
    show(Number(slider.value));
  });
  show(state.frame);
  return make("div", { className: "player" }, play, back, on, slider, shown);
}
