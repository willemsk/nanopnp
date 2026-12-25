// I0-1, the waves of the replan with their verdicts. Its text is the report's front table, cell by
// cell. No verdict takes a colour, a size or a weight that another does not.

import { make } from "./shared/figure.js";

const [ITEM, SPIKE, VERDICT, RULING, PLAN, CAVEAT, OPEN] = [0, 1, 2, 3, 4, 5, 6];

/** Turn the report's inline Markdown into elements: bold, which may hold italics, italics and code. */
export function inline(text) {
  const all = document.createDocumentFragment();
  for (const part of text.split(/(\*\*(?:[^*]|\*[^*]+\*)+\*\*|\*[^*]+\*|`[^`]+`)/)) {
    if (part.startsWith("**")) all.append(make("strong", {}, inline(part.slice(2, -2))));
    else if (part.startsWith("*")) all.append(make("em", { textContent: part.slice(1, -1) }));
    else if (part.startsWith("`")) all.append(make("code", { textContent: part.slice(1, -1) }));
    else if (part) all.append(part);
  }
  return all;
}

function field(columns, cells, index, kind) {
  return make(
    "div",
    { className: `field ${kind}` },
    make("span", { className: "name", textContent: columns[index] }),
    make("span", { className: "value" }, inline(cells[index])),
  );
}

function card(data, row, { open, links }) {
  const { columns } = data;
  const seen = [
    make(
      "div",
      { className: "item" },
      make("span", { className: "value" }, inline(row.cells[ITEM])),
      make("span", { className: "spike", textContent: `${columns[SPIKE]} ${row.cells[SPIKE]}` }),
    ),
    field(columns, row.cells, VERDICT, "verdict"),
    field(columns, row.cells, RULING, "ruling"),
  ];
  const more = make("div", { className: "more" }, ...[PLAN, CAVEAT, OPEN].map((i) => field(columns, row.cells, i, "")));
  if (open) return make("article", { className: "card open" }, ...seen, more);
  for (const section of row.sections) {
    const to = `Section on ${section.replace("spike-", "Spike ")}`;
    more.append(make("a", { href: links?.[section] ?? `#${section}`, textContent: to }));
  }
  return make("details", { className: "card" }, make("summary", {}, ...seen), more);
}

export default {
  draw(data, state, view) {
    const root = make("div", { className: "waves", role: "group", "aria-label": view.description });
    root.style.fontSize = `${view.size}px`;
    root.append(
      make(
        "p",
        { className: "status" },
        make("strong", { textContent: "I0-1" }),
        " registered; each ruling stands beside its verdict",
      ),
    );
    for (const { band, rows } of data.bands) {
      if (state.band && state.band !== band) continue;
      const shown = rows.filter((row) => !state.rows || state.rows.includes(row.cells[ITEM]));
      if (!shown.length) continue;
      root.append(
        make(
          "section",
          { className: "band" },
          make("h3", {}, inline(band)),
          make("div", { className: "cards" }, ...shown.map((row) => card(data, row, state))),
        ),
      );
    }
    return root;
  },

  rows(data) {
    const plain = (cell) => cell.replace(/\*\*|\*|`/g, "");
    const rows = data.bands.flatMap((each) => each.rows.map((row) => row.cells.map(plain)));
    return [{ title: "The front table", columns: data.columns, rows }];
  },
};
