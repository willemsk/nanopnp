// The table plugin: a third party's small panel, plain DOM. Twenty rows of the server's cut, redrawn
// when the run's cut position moves; a point outside the quantity's domain says so.

import type { Plugin, ViewContext, WorkbenchApi } from "./shared/workbench-api";

const ROWS = 20;
let wb: WorkbenchApi;
// Each run's quantities, as the tree lists them: only those have a cut.
let fields = new Map<string, Set<string>>();

const STYLE = `
.tbl-view { height: 100%; overflow: auto; padding: 8px 12px; }
.tbl-view:focus-visible { outline: var(--focus-width) solid var(--focus); outline-offset: -2px; }
.tbl { border-collapse: collapse; font-size: var(--text-sm); min-width: 280px; }
.tbl caption { text-align: left; font-weight: 600; padding: 2px 0 8px; }
.tbl th { text-align: right; color: var(--muted); font-weight: 600; padding: 4px 16px 4px 0; border-bottom: 1px solid var(--line); }
.tbl-error { color: var(--err); margin: 0 0 8px; }
.tbl td { text-align: right; font-family: var(--font-num); font-variant-numeric: tabular-nums; padding: 3px 16px 3px 0; border-bottom: 1px solid var(--line); }
`;

function mount(element: HTMLElement, ctx: ViewContext) {
  const box = document.createElement("div");
  box.className = "tbl-view";
  box.tabIndex = 0; // a region that scrolls is reachable by keyboard
  box.setAttribute("role", "region");
  const table = document.createElement("table");
  table.className = "tbl";
  const caption = table.createCaption();
  caption.id = `tbl-caption-${ctx.id.replace(/\W/g, "_")}`;
  box.setAttribute("aria-labelledby", caption.id);
  const head = table.createTHead().insertRow();
  const body = table.createTBody();
  const error = Object.assign(document.createElement("p"), { className: "tbl-error", hidden: true });
  error.setAttribute("role", "alert");
  box.append(error, table);
  element.append(box);

  let asked = 0;
  let shown = NaN;
  async function draw() {
    const ticket = ++asked;
    const z = (shown = wb.state.cut(ctx.run));
    const data = await wb.data.cut(ctx.run, ctx.quantity, z);
    if (ticket !== asked) return;
    const run = (await wb.data.tree()).projects.flatMap((p) => p.runs).find((r) => r.id === ctx.run);
    const quantity = run?.quantities.find((q) => q.id === ctx.quantity);
    caption.textContent = `${quantity?.label ?? ctx.quantity}, ${run?.label ?? ctx.run}, along r at z = ${z} nm: ${ROWS} of ${data.r.length} points`;
    head.replaceChildren(...["r (nm)", `${quantity?.label ?? ctx.quantity} (${data.unit})`].map((text) => Object.assign(document.createElement("th"), { scope: "col", textContent: text })));
    body.replaceChildren(
      ...Array.from({ length: ROWS }, (_, i) => {
        const k = Math.round((i * (data.r.length - 1)) / (ROWS - 1));
        const row = document.createElement("tr");
        row.append(...[data.r[k].toFixed(2), Number.isNaN(data.values[k]) ? "outside the fluid" : data.values[k].toPrecision(4)].map((text) => Object.assign(document.createElement("td"), { textContent: text })));
        return row;
      }),
    );
    wb.drawn(ctx.id);
  }
  const drawOrSay = () =>
    draw().then(
      () => void (error.hidden = true),
      (e: unknown) => Object.assign(error, { hidden: false, textContent: `The cut did not arrive: ${e instanceof Error ? e.message : String(e)}` }),
    );
  const stop = wb.state.on("cut", () => void (wb.state.cut(ctx.run) !== shown && drawOrSay()));
  void drawOrSay();
  return { dispose: () => (stop(), element.replaceChildren()) };
}

const plugin: Plugin = {
  name: "table",
  api: 1,
  async activate(workbench) {
    wb = workbench;
    const runs = (await wb.data.tree()).projects.flatMap((p) => p.runs);
    fields = new Map(runs.map((r) => [r.id, new Set(r.quantities.map((q) => q.id))]));
    document.head.append(Object.assign(document.createElement("style"), { textContent: STYLE }));
    wb.views.register({ kind: "table", title: (ctx) => `Table · ${ctx.quantity} · ${ctx.run}`, mount });
    wb.commands.register({
      id: "table:open",
      label: "Open table of the cut",
      group: "view",
      enabled: () => {
        const view = wb.views.active();
        return view !== null && Boolean(fields.get(view.run)?.has(view.quantity));
      },
      run: () => {
        const view = wb.views.active();
        if (view) wb.views.open("table", view.run, view.quantity);
      },
    });
  },
};

export default plugin;
