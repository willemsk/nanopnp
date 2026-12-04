// The properties of the active view: native, labelled form controls.

import { Widget } from "@lumino/widgets";
import { SCALES, type Scale } from "./shared/plots";
import type { View } from "./views";

export interface PropsHost {
  z(run: string): number;
  describe(run: string, quantity: string): { label: string; context: string };
  options(id: string): { scale: Scale; contours: boolean };
  setCut(run: string, z: number): void;
  setOptions(id: string, options: { scale: Scale; contours: boolean }): void;
  open(kind: "cut" | "table"): void;
}

export class Properties extends Widget {
  private view: View | null = null;
  private readonly field = <T extends HTMLElement>(name: string) => this.node.querySelector(`[data-f=${name}]`) as T;

  constructor(private readonly host: PropsHost) {
    super({ node: document.createElement("aside") });
    this.node.dataset.region = "properties";
    this.node.setAttribute("aria-labelledby", "props-title");
    this.node.innerHTML = `<h2 class="panel-title" id="props-title">Properties</h2>
      <p class="empty" data-f="empty">No view is active. Select a quantity in the results tree and press Enter to open its map.</p>
      <div class="props" data-f="form">
        <dl><dt>View</dt><dd data-f="view"></dd><dt>Run</dt><dd data-f="run"></dd><dt>Quantity</dt><dd data-f="quantity"></dd></dl>
        <label for="p-z">Cut position z (nm)</label>
        <input id="p-z" data-f="z" type="number" min="-10" max="10" step="0.1" aria-describedby="p-z-hint">
        <p class="hint" id="p-z-hint">−10 to 10. Enter applies it to every view of the run.</p>
        <div data-f="maponly">
          <label for="p-scale">Colour scale</label>
          <select id="p-scale" data-f="scale">${SCALES.map((s) => `<option>${s}</option>`).join("")}</select>
          <label class="check"><input type="checkbox" data-f="contours"> Contours</label>
        </div>
        <div class="actions"><button type="button" data-open="cut">Open cut line</button><button type="button" data-open="table">Open table</button></div>
      </div>`;
    const z = this.field<HTMLInputElement>("z");
    z.addEventListener("keydown", (e) => {
      if (!this.view) return;
      if (e.key === "Escape") z.value = String(host.z(this.view.run));
      if (e.key !== "Enter") return;
      e.preventDefault();
      if (z.checkValidity() && z.value !== "") host.setCut(this.view.run, z.valueAsNumber);
      else z.reportValidity();
    });
    const commitOptions = () =>
      this.view && host.setOptions(this.view.id, { scale: this.field<HTMLSelectElement>("scale").value as Scale, contours: this.field<HTMLInputElement>("contours").checked });
    this.field("scale").addEventListener("change", commitOptions);
    this.field("contours").addEventListener("change", commitOptions);
    this.node.addEventListener("click", (e) => {
      const kind = (e.target as HTMLElement).closest<HTMLElement>("[data-open]")?.dataset.open;
      if (kind) host.open(kind as "cut" | "table");
    });
  }

  render(view: View | null): void {
    this.view = view;
    this.field("empty").hidden = !!view;
    this.field("form").hidden = !view;
    if (!view) return;
    this.field("view").textContent = view.id;
    this.field("run").textContent = this.host.describe(view.run, view.quantity).context;
    this.field("quantity").textContent = this.host.describe(view.run, view.quantity).label;
    this.field<HTMLInputElement>("z").value = String(this.host.z(view.run));
    this.field("maponly").hidden = view.kind !== "map";
    const options = this.host.options(view.id);
    this.field<HTMLSelectElement>("scale").value = options.scale;
    this.field<HTMLInputElement>("contours").checked = options.contours;
  }

  /** Puts focus on the cut position, ready to type over. */
  focus(): void {
    const z = this.field<HTMLInputElement>("z");
    if (!this.view) return;
    z.focus();
    z.select();
  }
}
