// A table's look: its rules, the room its focus ring takes, and the widths set on its columns, which stand through
// every read and end with the page (WB-143).

// A button scrolled into view keeps its focus ring, 2 px wide and 1 px off it, inside the table.
export const RING_PX = 4;

// The widths set, in px, by the view and by the column's place and name, until the page is loaded again.
export const WIDTHS = new Map<string, Map<string, number>>();

export const RULES = `
/* The body is the container a name's cell measures its room against. */
.np-views-table-body { overflow: auto; container-type: inline-size; }
.np-views-table-body:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet { border-collapse: collapse; margin: var(--gap) var(--pad); font-family: var(--font-ui); }
.np-views-sheet caption { padding: var(--gap) var(--pad); text-align: start; font-weight: 600; }
/* A title, set as a pane's head is, takes the view's width, and gives the table none of it. */
.np-views-title {
  --wide: calc(100cqi - 4 * var(--pad)); display: block; width: var(--wide); margin-inline-end: calc(-1 * var(--wide));
  font-family: var(--font-display); font-size: 0.875rem; font-weight: 450;
}
[data-short] > .np-views-sheet { margin-block: 0; }
[data-short] > .np-views-sheet caption {
  position: absolute; width: 1px; height: 1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;
}
/* A name is whole while it takes under half the view's width; past that the ellipsis cuts it. */
.np-views-sheet .np-views-name { white-space: nowrap; max-width: max(16em, 50cqi); }
.np-views-name-line { display: flex; align-items: center; gap: 4px; min-width: 0; }
.np-views-sheet tr:not(:hover, :focus-within) .np-views-icon-button { opacity: 0; }
.np-views-name-line > code { min-width: 0; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-num); }
.np-views-sheet th, .np-views-sheet td {
  padding: 2px var(--pad); text-align: start; vertical-align: baseline; border-bottom: 1px solid var(--line);
}
.np-views-sheet thead th { position: sticky; top: 0; background: var(--bg); color: var(--muted); font-weight: 600; vertical-align: middle; }
.np-views-sheet tbody th { font-weight: 400; white-space: nowrap; }
/* A row's name breaks after the T of its date and time where the columns beside it need the room, and nowhere else. */
.np-views-time { white-space: normal; }
.np-views-time > span { white-space: nowrap; }
.np-views-sheet:is([data-windowed], [data-sized="fit"], [data-whole]) .np-views-time { white-space: nowrap; }
/* A column of numbers: end-aligned, each figure as wide as the next. */
.np-views-sheet .np-views-num { text-align: end; font-variant-numeric: tabular-nums; }
.np-views-sheet tbody .np-views-num { font-family: var(--font-num); }
/* A number in a column that also holds words, as a case's values, takes the face and keeps the column's start. */
.np-views-sheet tbody .np-views-figure { font-family: var(--font-num); }
/* A column's head is a button that sorts; its arrow shows how, out of its name, which aria-sort says. */
.np-views-sheet thead th > button {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 0;
  border: 0; background: none; color: inherit; font: inherit; cursor: pointer;
}
.np-views-sheet thead th.np-views-num > button { flex-direction: row-reverse; }
.np-views-sheet thead th > button::after { content: ""; width: 1em; text-align: center; }
.np-views-sheet thead th[aria-sort="ascending"] > button::after { content: "▲"; content: "▲" / ""; font-size: 0.75em; }
.np-views-sheet thead th[aria-sort="descending"] > button::after { content: "▼"; content: "▼" / ""; font-size: 0.75em; }
.np-views-sheet thead th > button:focus-visible,
.np-views-sheet tr.np-views-group button:focus-visible,
.np-views-sheet .np-views-opens:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px;
}
/* A folded group's rows stand hidden under its header, whatever the filter keeps. */
.np-views-sheet tbody tr[data-folded] { display: none; }
.np-views-sheet thead th, .np-views-sheet .np-views-one-line { white-space: nowrap; }
.np-views-sheet tbody tr[data-even] { background: var(--tint); }
/* A group's header, small and on its rows' left edge; its rows' heads set in under it. */
.np-views-sheet tr.np-views-group th {
  padding-top: var(--gap); font-size: 0.85em; font-weight: 600; color: var(--muted); white-space: nowrap;
}
/* A group's header, and the head of a row with rows of its own, is a button that hides and shows them, its chevron
   turned while they are shown. */
.np-views-sheet tr.np-views-group button, .np-views-sheet .np-views-opens {
  display: inline-flex; align-items: center; gap: 4px; min-height: var(--target-min, 24px); padding: 0;
  border: 0; background: none; color: inherit; font: inherit; cursor: pointer;
}
.np-views-sheet tr.np-views-group button::before, .np-views-sheet .np-views-opens::before { content: "▸"; content: "▸" / ""; display: inline-block; transition: transform var(--motion-fast) var(--ease); }
.np-views-sheet tr.np-views-group button[aria-expanded="true"]::before,
.np-views-sheet .np-views-opens[aria-expanded="true"]::before { transform: rotate(90deg); }
/* The name gives way to the columns beside it, down to a few words, before the table scrolls: on as many lines as
   leave a sweep's time in sight after two of words, and on one in a window's rows. */
.np-views-opens-name {
  display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 4; min-width: 8em; overflow: hidden;
  overflow-wrap: anywhere; text-align: start; white-space: normal;
}
.np-views-sheet[data-windowed] .np-views-opens-name { -webkit-line-clamp: 1; }
.np-views-sheet { --set-in: var(--pad); }
.np-views-sheet tr[data-group] { --set-in: calc(var(--pad) + 1em); }
.np-views-sheet tr[data-group] > th:first-child { padding-inline-start: var(--set-in); }
/* A row under another is set in on a guide line under its parent's chevron. */
.np-views-sheet tr[data-level="1"] > th:first-child {
  padding-inline-start: calc(var(--set-in) + 1.5em);
  background: linear-gradient(var(--line-strong, var(--line)), var(--line-strong, var(--line))) calc(var(--set-in) + 0.5em) 0 / 1px 100% no-repeat;
}
/* The rows drawn in a window: each on one line and as high as the next, a cell cut with an ellipsis. */
.np-views-sheet[data-windowed] tbody :is(th, td) {
  box-sizing: border-box; height: calc(var(--target-min, 24px) + 5px); max-width: max(16em, 50cqi);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap; vertical-align: middle;
}
.np-views-sheet[data-windowed] thead th { box-sizing: border-box; }
.np-views-sheet[data-windowed] tbody tr.np-views-space > td { height: 0; padding: 0; border: 0; }
.np-views-table-body:has(> [data-windowed]) { overflow-anchor: none; }
/* The grip at a head's right edge, over the room its cell leaves there. */
.np-views-grip {
  position: absolute; inset-block: 0; inset-inline-end: 0; width: 12px; cursor: col-resize; touch-action: none;
  user-select: none;
}
.np-views-grip::after {
  content: ""; position: absolute; inset-block: 25%; inset-inline-end: 0; width: 1px; background: var(--control-edge, var(--line));
}
.np-views-grip:hover::after, .np-views-grip:focus-visible::after, [data-sizing] .np-views-grip[data-held]::after {
  inset-block: 0; width: 3px; background: var(--accent);
}
.np-views-grip:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-table-body[data-sizing], .np-views-table-body[data-sizing] * { cursor: col-resize; user-select: none; }
/* Its columns' widths set: a text longer than its column is cut with an ellipsis. */
.np-views-sheet[data-sized] { table-layout: fixed; }
.np-views-sheet[data-sized] tbody :is(th, td) { max-width: none; }
.np-views-sheet[data-sized] tbody :is(th, td):not(:has(> input)) { overflow: hidden; text-overflow: ellipsis; }
.np-views-sheet[data-sized="fit"] tbody :is(th, td) { white-space: nowrap; }
.np-views-sheet[data-sized] :is(thead th > button, .np-views-opens) {
  max-width: 100%; outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet[data-sized] thead th > button > span { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.np-views-sheet[data-sized] .np-views-opens-name { min-width: 0; }
/* The copy a column's longest text is measured on: no name is cut, and no text wraps where the table's own do not. */
.np-views-sheet[data-whole] { visibility: hidden; }
.np-views-sheet[data-whole] tbody :is(th, td) { max-width: none; }
.np-views-sheet[data-whole="line"] tbody :is(th, td) { white-space: nowrap; }
.np-views-sheet[data-whole] .np-views-opens-name { display: block; white-space: nowrap; }
/* A row the keys reach stands clear of the sticky heads (WCAG 2.2 2.4.11). */
.np-views-sheet tbody tr { scroll-margin-top: calc(var(--target-min, 24px) + 6px); }
/* A result out of date: its words are read out, and the mark stands for them. */
.np-views-outdated::after { content: " ↻"; content: " ↻" / ""; color: var(--warn); }
/* In a narrow area the cells close up, the text is a step smaller and a head's arrow stands in the room between two,
   so that a table of a few short columns fits its area. */
@container (width < 34rem) {
  .np-views-sheet { margin-inline: 0; font-size: min(var(--text-sm), 1em); }
  .np-views-sheet caption { padding-inline: calc(var(--pad) / 2); }
  .np-views-title { --wide: calc(100cqi - var(--pad)); }
  .np-views-sheet th, .np-views-sheet td { padding-inline: calc(var(--pad) / 2); }
  .np-views-sheet { --set-in: calc(var(--pad) / 2); }
  .np-views-sheet tr[data-group] { --set-in: calc(var(--pad) / 2 + 1em); }
  .np-views-sheet tr[data-group] > th:first-child { padding-inline-start: var(--set-in); }
  .np-views-sheet tr[data-level="1"] > th:first-child { padding-inline-start: calc(var(--set-in) + 1.5em); }
  /* A head's button fills its cell, so that a head of one character is still a target 24 px wide (WCAG 2.2 2.5.8). */
  .np-views-sheet thead th { padding-inline: 0; min-width: calc(var(--target-min, 24px) + 8px); }
  /* The grip leaves such a head's button 24 px clear of it. */
  .np-views-grip { width: 8px; }
  .np-views-sheet thead th > button {
    gap: 0; min-width: var(--target-min, 24px); padding-inline: calc(var(--pad) / 2);
  }
  .np-views-sheet thead th > button::after { display: flex; width: 0; justify-content: flex-start; }
  .np-views-sheet thead th.np-views-num > button::after { justify-content: flex-end; }
}
/* The columns out of sight to the right, named in a button that scrolls to them: a scroll bar may not show. */
.np-views-table .np-views-bottom {
  display: flex; flex-wrap: wrap; align-items: center; border-top: 1px solid var(--line);
}
.np-views-table .np-views-readout { border-top: 0; }
.np-views-table-more {
  min-height: var(--target-min, 24px); margin-inline-start: auto; padding: 0 var(--pad); border: 0; background: none;
  color: var(--accent); font: inherit; text-align: end; text-decoration: underline; cursor: pointer;
}
.np-views-table-more[hidden] { display: none; }
.np-views-table-more:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-sheet-note { margin: var(--gap) var(--pad); color: var(--muted); }
.np-views-table-body[data-picks] .np-views-sheet tr[data-key] { cursor: pointer; }
/* A number cell's box: end-aligned as its column, its figures as wide as each other, ten characters wide, as
   -12.345678, under WCAG's text spacing (letters 0.12 em apart) as well as without it. */
.np-views-sheet input.np-views-cell-box {
  width: calc(10ch + 1.2em + 10px); min-height: var(--target-min, 24px); box-sizing: border-box; padding: 0 4px; font: inherit;
  text-align: end; font-variant-numeric: tabular-nums; color: var(--ink); background: var(--panel);
  border: 1px solid var(--control-edge, var(--line)); border-radius: var(--radius);
}
.np-views-sheet input.np-views-cell-box:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
.np-views-sheet input.np-views-cell-box[aria-invalid="true"] { border-color: var(--err); color: var(--err); }
.np-views-sheet tr[data-key]:focus-visible {
  outline: var(--focus-width, 2px) solid var(--focus); outline-offset: calc(-1 * var(--focus-width, 2px));
}
.np-views-sheet tbody tr[data-picked] { background: var(--sel); border-left: 3px solid var(--accent); }
.np-views-table-top { display: flex; flex-wrap: wrap; align-items: center; }
.np-views-filter { display: flex; align-items: center; gap: var(--gap); padding: 2px var(--pad); }
/* The display above would show a hidden filter: a table with no row, or none read yet, has none. */
.np-views-filter[hidden] { display: none; }
.np-views-filter input {
  min-width: 8em; min-height: var(--target-min, 24px); box-sizing: border-box; flex: 0 1 16em; font: inherit;
  padding: 2px 6px; color: var(--ink); background: var(--panel);
  border: 1px solid var(--control-edge); border-radius: var(--radius);
}
.np-views-filter input:focus-visible { outline: var(--focus-width, 2px) solid var(--focus); outline-offset: 1px; }
`;
