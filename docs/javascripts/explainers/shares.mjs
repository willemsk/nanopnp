// What each term of the flux adds to each ion's current: a bar from a common zero, labelled where it stands, with a
// fine line where the full model has it. The scale is one for each point of the axes, so that a switch's effect shows.
import { hue, patterned, species, terms } from "./terms.mjs";
import { el, ion, number, pA } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function shares(explainer) {
  const names = terms(explainer);
  const ions = species(explainer);
  const [low, high] = explainer.index.band_nm;
  const box = el("div", { class: "np-x-shares" });
  /** @type {Map<string, {row: HTMLElement, bar: HTMLElement, line: HTMLElement, value: HTMLElement}>} */
  const rows = new Map();
  for (const each of ions) {
    const group = el("div", { class: "np-x-share", role: "group", "aria-label": `What carries ${ion(each)}` });
    group.append(el("h4", { class: each.endsWith("-") ? "np-x-anion" : "np-x-cation" }, `What carries ${ion(each)}`));
    names.forEach((name, at) => {
      const bar = el("i", { class: patterned(at) ? "np-x-bar np-x-pattern" : "np-x-bar" });
      const line = el("i", { class: "np-x-full" });
      const value = el("span", { class: "np-x-value" });
      const row = el(
        "div",
        { class: "np-x-row", style: `--np-x-hue: ${hue(at)}` },
        el("span", { class: "np-x-term-name" }, name),
        el("span", { class: "np-x-track", "aria-hidden": "true" }, bar, line),
        value,
      );
      group.append(row);
      rows.set(`${each}/${name}`, { row, bar, line, value });
    });
    box.append(group);
  }
  const compares = explainer.index.switches.length > 0;
  box.append(
    el(
      "p",
      { class: "np-x-note" },
      `Each is a mean from z = ${number(low, 1)} to ${number(high, 1)} nm, inside the membrane.`,
      compares ? " The fine line marks the full model." : null,
    ),
  );
  explainer.watch(() => {
    const state = explainer.state();
    const full = explainer.state(0);
    const reach = explainer.index.states
      .filter((each) => each.point === explainer.point)
      .flatMap((each) => Object.values(each.terms_A).flatMap((held) => Object.values(held)))
      .reduce((most, value) => Math.max(most, Math.abs(value)), 0);
    // Half of the track is one direction.
    const place = (/** @type {number} */ value) => 50 + (reach > 0 ? (value / reach) * 50 : 0);
    box.classList.toggle("np-x-empty", state.status !== "solved");
    for (const each of ions) {
      for (const name of names) {
        const held = /** @type {{row: HTMLElement, bar: HTMLElement, line: HTMLElement, value: HTMLElement}} */ (
          rows.get(`${each}/${name}`)
        );
        const value = state.terms_A[each]?.[name];
        const then = full.terms_A[each]?.[name];
        const at = place(value ?? 0);
        held.bar.style.left = `${Math.min(at, 50)}%`;
        held.bar.style.width = `${Math.abs(at - 50)}%`;
        held.line.hidden = !compares || then === undefined;
        held.line.style.left = `${place(then ?? 0)}%`;
        held.row.classList.toggle("np-x-off", value === undefined && state.status === "solved");
        held.value.textContent =
          value !== undefined ? pA(state.driven ? value : 0) : state.status === "solved" ? "off" : "\u2013";
      }
    }
  });
  return box;
}
