// What each term of the flux adds to each ion's current: a bar from a common zero, labelled where it stands, with ticks
// where the full model has it. The scale moves with no switch, so that a switch's effect shows.
import { hue, patterned, species, terms } from "./terms.mjs";
import { el, ion, NONE_A, number, pA } from "./words.mjs";

/** @typedef {import("./study.mjs").Explainer} Explainer */

/** @param {Explainer} explainer */
export default function shares(explainer) {
  const names = terms(explainer);
  const ions = species(explainer);
  const [low, high] = explainer.index.band_nm;
  const compares = explainer.index.switches.length > 0;
  const box = el("div", { class: "np-x-shares" });
  /** @type {{ion: string, name: string, key: number, row: HTMLElement, bar: HTMLElement, line: HTMLElement, zero: HTMLElement, value: HTMLElement}[]} */
  const rows = [];
  for (const each of ions) {
    const title = `${ion(each)} current`;
    const group = el("div", { class: "np-x-share", role: "group", "aria-label": title });
    group.append(el("h4", { class: each.endsWith("-") ? "np-x-anion" : "np-x-cation" }, title));
    names.forEach((name, at) => {
      const bar = el("i", { class: patterned(at) ? "np-x-bar np-x-pattern" : "np-x-bar" });
      const line = el("i", { class: "np-x-full" });
      const zero = el("i", { class: "np-x-none-line" });
      const value = el("span", { class: "np-x-value" });
      const row = el(
        "div",
        { class: "np-x-row", style: `--np-x-hue: ${hue(at)}` },
        el("span", { class: "np-x-term-name" }, name),
        el("span", { class: "np-x-track", "aria-hidden": "true" }, zero, bar, line),
        value,
      );
      group.append(row);
      rows.push({ ion: each, name, key: explainer.keyOf(name), row, bar, line, zero, value });
    });
    box.append(group);
  }
  box.append(
    el(
      "p",
      { class: "np-x-note" },
      `The bars show averages over the part of the pore inside the membrane, from z = ${number(low, 1)} to ${number(high, 1)} nm. The contribution of each mechanism varies along the pore, whereas their sum, the current of the ion, is the same at every height.`,
      compares
        ? " When a part of the model is switched off, short marks show the contributions in the full model."
        : null,
    ),
  );
  explainer.watch(() => {
    const state = explainer.state();
    const full = explainer.state(0);
    const [from, to] = range(explainer);
    const place = (/** @type {number} */ value) => ((Math.min(Math.max(value, from), to) - from) / (to - from)) * 100;
    // Without a result there is nothing to share out, and the refusal takes the room.
    box.hidden = state.status !== "solved";
    for (const { ion: each, name, key, row, bar, line, zero, value } of rows) {
      const now = state.terms_A[each]?.[name];
      const then = full.terms_A[each]?.[name];
      const at = place(now ?? 0);
      zero.style.left = `${place(0)}%`;
      bar.style.left = `${Math.min(at, place(0))}%`;
      bar.style.right = `${100 - Math.max(at, place(0))}%`;
      // The least that shows a colour beside the zero, on the side of its sign.
      bar.classList.toggle("np-x-some", Math.abs(now ?? 0) >= NONE_A);
      bar.classList.toggle("np-x-down", (now ?? 0) < 0);
      bar.classList.toggle("np-x-past", (now ?? 0) < from || (now ?? 0) > to);
      line.hidden = !compares || explainer.combination === 0 || then === undefined;
      line.style.left = `${place(then ?? 0)}%`;
      // A term that is off itself is struck, and one that lacks what it needs is grey.
      row.classList.toggle("np-x-off", key >= 0 && !explainer.isOn(key));
      row.classList.toggle("np-x-idle-row", now === undefined);
      // Where nothing drives an ion its net current alone is none: its terms may be large and cancel.
      value.textContent = box.hidden ? "" : now === undefined ? explainer.absent(name) : pA(now);
    }
  });
  return box;
}

/**
 * The currents that the track spans: those of the full model and of each state one press from it at this point; a bar
 * that goes past them ends in a point. A study without switches takes every point of its longest axis.
 * @param {Explainer} explainer @returns {[number, number]}
 */
function range(explainer) {
  const { switches } = explainer.index;
  const states =
    switches.length > 0
      ? [explainer.state(0), ...switches.map((_, key) => explainer.state(explainer.closed(1 << key)))]
      : explainer.along();
  const every = states.flatMap((each) => Object.values(each.terms_A).flatMap((held) => Object.values(held)));
  const [low, high] = [Math.min(0, ...every), Math.max(0, ...every)];
  return high > low ? [low, high] : [-1, 1];
}
