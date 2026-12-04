// A third party's small panel, in plain DOM: the cut of the view's run and quantity as a real table of 20
// rows. Portable: it imports nothing but, as types, the workbench interface.

import type { Plugin, ViewContext, ViewHandle, WorkbenchApi } from "./shared/workbench-api";

const ROWS = 20;
let wb: WorkbenchApi;

function mount(element: HTMLElement, context: ViewContext): ViewHandle {
  const box = document.createElement("div");
  box.className = "cut-table";
  box.tabIndex = 0;
  box.setAttribute("role", "region");
  const table = document.createElement("table");
  const caption = table.createCaption();
  table.createTHead().innerHTML = `<tr><th scope="col">r (nm)</th><th scope="col">Value</th></tr>`;
  const body = table.createTBody();
  box.append(table);
  element.append(box);
  let quantity = context.quantity, version = 0;
  void wb.data.tree().then((t) => {
    quantity = t.projects.flatMap((p) => p.runs).find((r) => r.id === context.run)?.quantities.find((q) => q.id === context.quantity)?.label ?? quantity;
    void draw();
  });
  async function draw() {
    const mine = ++version, z = wb.state.cut(context.run);
    const cut = await wb.data.cut(context.run, context.quantity, z);
    if (mine !== version) return;
    const step = (cut.r.length - 1) / (ROWS - 1);
    caption.textContent = `${quantity} along r at z = ${z} nm, run ${context.run}: ${ROWS} of ${cut.r.length} points`;
    box.setAttribute("aria-label", `Table: ${quantity} along r`);
    table.tHead!.rows[0].cells[1].textContent = `${quantity} (${cut.unit})`;
    body.replaceChildren(...Array.from({ length: ROWS }, (_, i) => {
      const at = Math.round(i * step), row = document.createElement("tr");
      row.innerHTML = `<td>${cut.r[at].toFixed(2)}</td><td>${cut.values[at].toPrecision(4)}</td>`;
      return row;
    }));
    wb.drawn(context.id);
  }
  const off = wb.state.on("cut", () => void draw());
  void draw();
  return { dispose: () => { off(); version = -1; box.remove(); } };
}

const plugin: Plugin = {
  name: "table",
  api: 1,
  activate(workbench) {
    wb = workbench;
    wb.views.register({ kind: "table", title: (c) => `Table · ${c.run} · ${c.quantity}`, mount });
    wb.commands.register({
      id: "table:open", label: "Open the cut as a table", keys: ["Alt Shift T"], group: "view",
      enabled: () => wb.views.active() !== null,
      run: () => { const a = wb.views.active(); if (a) wb.views.open("table", a.run, a.quantity); },
    });
    const style = document.createElement("style");
    style.textContent = `
.cut-table { height: 100%; overflow: auto; padding: 4px 12px 12px; outline-offset: -2px; }
.cut-table table { border-collapse: collapse; font-size: var(--text-sm); min-width: 22rem; }
.cut-table caption { caption-side: top; text-align: left; padding: 6px 0 8px; color: var(--muted); }
.cut-table th { position: sticky; top: 0; background: var(--panel); text-align: right; font-weight: 600; padding: 4px 12px; border-bottom: 1px solid var(--control-edge); }
.cut-table td { text-align: right; padding: 2px 12px; font-family: var(--font-num); font-variant-numeric: tabular-nums; border-bottom: 1px solid var(--line); }`;
    document.head.appendChild(style);
  },
};
export default plugin;
