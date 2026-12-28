// The same numbers as text, and the lines of the case file that give the state.
import { species } from "./terms.mjs";
import { change, el, ion, listed, pA } from "./words.mjs";

/** @param {import("./study.mjs").Explainer} explainer */
export default function table(explainer) {
  const body = el("tbody", {});
  const lines = el("code", {});
  const copy = el("button", { type: "button" }, "Copy");
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(lines.textContent ?? "");
      copy.textContent = "Copied";
    } catch {
      copy.textContent = "Select the text to copy it";
    }
  };
  const full = explainer.index.switches.length > 0;
  /**
   * A current, or why there is none: a term that a solved state lacks is off or without effect.
   * @param {import("./study.mjs").State} state @param {number | null | undefined} current @param {string} name
   */
  const said = (state, current, name) => {
    if (typeof current === "number") return pA(current);
    return state.status === "solved" ? explainer.absent(name) : "no result";
  };
  explainer.watch(() => {
    const state = explainer.state();
    const base = explainer.state(0);
    /** @param {string} name @param {number | null | undefined} now @param {number | null | undefined} then @param {string} [kind] */
    const row = (name, now, then, kind) =>
      el(
        "tr",
        { class: kind },
        el("th", { scope: "row" }, name),
        el("td", {}, said(state, now, name)),
        full ? el("td", {}, said(base, then, name)) : null,
        full ? el("td", {}, typeof now === "number" ? change(now, then) : "") : null,
      );
    /** A net current is round-off where nothing drives an ion, though its terms are not. @param {import("./study.mjs").State} held @param {number | null | undefined} current */
    const net = (held, current) => (typeof current === "number" && !held.driven ? 0 : current);
    body.replaceChildren(
      row("Current", net(state, state.current_A), net(base, base.current_A)),
      ...species(explainer).flatMap((name) => [
        row(ion(name), net(state, state.currents_A[name]), net(base, base.currents_A[name])),
        ...Object.keys({ ...base.terms_A[name], ...state.terms_A[name] }).map((term) =>
          row(term, state.terms_A[name]?.[term], base.terms_A[name]?.[term], "np-x-term"),
        ),
      ]),
    );
    lines.textContent = changed(explainer) || "# This state is the base case itself.";
    copy.textContent = "Copy";
  });
  return el(
    "div",
    { class: "np-x-text" },
    el(
      "details",
      {},
      el("summary", {}, "Numerical values"),
      el(
        "table",
        {},
        el(
          "thead",
          {},
          el(
            "tr",
            {},
            ...["", "This state", ...(full ? ["Full model", "Change in magnitude"] : [])].map((each) =>
              el("th", { scope: "col" }, each),
            ),
          ),
        ),
        body,
      ),
    ),
    el(
      "details",
      {},
      el("summary", {}, "Reproduce this state"),
      el("p", {}, "To compute this state yourself, change the following lines of the base case and run it:"),
      el("pre", { tabindex: 0 }, lines),
      copy,
      el(
        "details",
        {},
        el("summary", {}, "Base case"),
        el("pre", { tabindex: 0 }, el("code", {}, explainer.index.base)),
      ),
    ),
  );
}

/** The lines of the case that differ from the base's. @param {import("./study.mjs").Explainer} explainer */
export function changed(explainer) {
  const { index } = explainer;
  /** @type {Map<string, import("./study.mjs").Value>} */
  const found = new Map();
  /** The switches that a path's value leaves out of a list, by the path. @type {Map<string, string[]>} */
  const gone = new Map();
  for (const [path, value] of Object.entries(index.points[explainer.point].at)) {
    // The base is a person's own file, so its value may stand anywhere on a line.
    const written = new RegExp(`(?:^|[{,\\s])${path.split(".").at(-1)}:\\s*([^,}\\s]+)`, "m").exec(index.base)?.[1];
    if (written !== String(value) && Number(written) !== value) found.set(path, value);
  }
  for (const key of explainer.off()) {
    for (const [path, value] of Object.entries(index.switches[key].without)) {
      const held = found.get(path);
      if (Array.isArray(value)) gone.set(path, [...(gone.get(path) ?? []), explainer.named(key)]);
      // Two terms off leave what both their lists hold.
      found.set(
        path,
        Array.isArray(value) && Array.isArray(held) ? held.filter((each) => value.includes(each)) : value,
      );
    }
  }
  /** @type {{[key: string]: any}} */
  const tree = {};
  for (const [path, value] of found) {
    const keys = path.split(".");
    let into = tree;
    for (const key of keys.slice(0, -1)) into = into[key] ??= {};
    into[keys[keys.length - 1]] = value;
  }
  return yaml(tree, "", "", gone);
}

/**
 * A list says what it lacks, since a reader cannot see that in it.
 * @param {{[key: string]: any}} held @param {string} indent @param {string} above @param {Map<string, string[]>} gone
 * @returns {string}
 */
function yaml(held, indent, above, gone) {
  return Object.entries(held)
    .map(([key, value]) => {
      const lacks = gone.get(above + key);
      if (Array.isArray(value))
        return `${indent}${key}:${lacks ? `  # without ${listed(lacks)}` : ""}\n${value.map((each) => `${indent}  - ${each}`).join("\n")}`;
      if (typeof value === "object" && value !== null)
        return `${indent}${key}:\n${yaml(value, `${indent}  `, `${above}${key}.`, gone)}`;
      return `${indent}${key}: ${value}`;
    })
    .join("\n");
}
