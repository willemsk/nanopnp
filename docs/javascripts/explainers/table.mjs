// The same numbers as text, and the lines of the case file that give the state.
import { species } from "./terms.mjs";
import { compared, el, ion, pA } from "./words.mjs";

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
  explainer.watch(() => {
    const state = explainer.state();
    const base = explainer.state(0);
    /** @param {string} name @param {number | null | undefined} now @param {number | null | undefined} then @param {string} [kind] */
    const row = (name, now, then, kind) =>
      el(
        "tr",
        { class: kind },
        el("th", { scope: "row" }, name),
        el("td", {}, typeof now === "number" ? pA(now) : "none"),
        full ? el("td", {}, typeof then === "number" ? pA(then) : "none") : null,
        full ? el("td", {}, typeof now === "number" ? capitalised(compared(now, then)) : "") : null,
      );
    body.replaceChildren(
      row("Current", state.current_A, base.current_A),
      ...species(explainer).flatMap((name) => [
        row(ion(name), state.currents_A[name], base.currents_A[name]),
        ...Object.keys({ ...base.terms_A[name], ...state.terms_A[name] }).map((term) =>
          row(term, state.terms_A[name]?.[term], base.terms_A[name]?.[term], "np-x-term"),
        ),
      ]),
    );
    lines.textContent = changed(explainer) || "# This is the base case as it stands.";
    copy.textContent = "Copy";
  });
  return el(
    "div",
    { class: "np-x-text" },
    el(
      "details",
      {},
      el("summary", {}, "The numbers as a table"),
      el(
        "table",
        {},
        el(
          "thead",
          {},
          el(
            "tr",
            {},
            ...["", "This state", ...(full ? ["Full model", "Compared"] : [])].map((each) =>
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
      el("p", {}, "Change these lines of the base case, then run it:"),
      el("pre", { tabindex: 0 }, lines),
      copy,
      el(
        "details",
        {},
        el("summary", {}, "The base case"),
        el("pre", { tabindex: 0 }, el("code", {}, explainer.index.base)),
      ),
    ),
  );
}

/** @param {string} text */
const capitalised = (text) => text.charAt(0).toUpperCase() + text.slice(1);

/** The lines of the case that differ from the base's. @param {import("./study.mjs").Explainer} explainer */
export function changed(explainer) {
  const { index } = explainer;
  /** @type {Map<string, import("./study.mjs").Value>} */
  const found = new Map();
  for (const [path, value] of Object.entries(index.points[explainer.point].at)) {
    // The base is a person's own file, so its value may stand anywhere on a line.
    const written = new RegExp(`(?:^|[{,\\s])${path.split(".").at(-1)}:\\s*([^,}\\s]+)`, "m").exec(index.base)?.[1];
    if (written !== String(value) && Number(written) !== value) found.set(path, value);
  }
  for (const key of explainer.off()) {
    for (const [path, value] of Object.entries(index.switches[key].without)) {
      const held = found.get(path);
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
  return yaml(tree, "");
}

/** @param {{[key: string]: any}} held @param {string} indent @returns {string} */
function yaml(held, indent) {
  return Object.entries(held)
    .map(([key, value]) => {
      if (Array.isArray(value)) return `${indent}${key}:\n${value.map((each) => `${indent}  - ${each}`).join("\n")}`;
      if (typeof value === "object" && value !== null) return `${indent}${key}:\n${yaml(value, `${indent}  `)}`;
      return `${indent}${key}: ${value}`;
    })
    .join("\n");
}
