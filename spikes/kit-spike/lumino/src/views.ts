// A view of the workspace: a map, a cut line or a table of one run's quantity. Its content is built
// once, in the constructor; the dock moves the widget between groups without rebuilding it.

import { Widget } from "@lumino/widgets";
import { api, type CutData, type MapData } from "./shared/api";
import { plotCut, plotMap, purgePlot, resizePlot, type Scale } from "./shared/plots";

export type Kind = "map" | "cut" | "table";
export interface ViewHost {
  z(run: string): number;
  describe(run: string, quantity: string): { label: string; context: string };
  options(id: string): { scale: Scale; contours: boolean };
  activated(view: View): void;
  close(view: View): void;
}

export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};
const mapData = new Map<string, Promise<MapData>>();

export class View extends Widget {
  readonly kind: Kind;
  readonly run: string;
  readonly quantity: string;
  private readonly body = document.createElement("div");
  private drawn = false;
  private seq = 0;

  constructor(id: string, private readonly host: ViewHost) {
    super();
    [this.kind, this.run, this.quantity] = id.split(":") as [Kind, string, string];
    const { label, context } = host.describe(this.run, this.quantity);
    this.id = id;
    this.addClass("view");
    this.title.label = id;
    this.title.caption = `${label}, ${context}`;
    this.title.closable = true;
    const head = document.createElement("div");
    head.className = "view-head";
    head.innerHTML = `<b></b><span></span>`;
    head.firstElementChild!.textContent = { map: "Map", cut: "Cut line", table: "Table" }[this.kind] + " · " + label;
    head.lastElementChild!.textContent = context;
    this.body.className = `view-body view-${this.kind}`;
    if (this.kind === "table") {
      this.body.tabIndex = 0;
      this.body.setAttribute("role", "region");
      this.body.setAttribute("aria-label", `${label} along the cut, table`);
      this.body.innerHTML = `<table><caption></caption><thead><tr><th scope="col">r (nm)</th><th scope="col"></th></tr></thead><tbody></tbody></table>`;
    } else {
      this.body.setAttribute("role", "img");
      this.body.setAttribute("aria-label", this.title.caption + (this.kind === "map" ? ", (r, z) map" : ", value along the cut"));
    }
    this.node.append(head, this.body);
    mounts[id] = (mounts[id] ?? 0) + 1;
  }

  /** Draws, or redraws, the content in place; counts a completed draw. */
  async draw(): Promise<void> {
    const seq = ++this.seq;
    const { label } = this.host.describe(this.run, this.quantity);
    const z = this.host.z(this.run);
    if (this.kind === "map") {
      const key = `${this.run}:${this.quantity}`;
      if (!mapData.has(key)) mapData.set(key, api.map(this.run, this.quantity));
      const data = await mapData.get(key)!;
      if (seq !== this.seq || this.isDisposed) return;
      await plotMap(this.body, data, { ...this.host.options(this.id), cutZ: z, label });
    } else {
      const data = await api.cut(this.run, this.quantity, z);
      if (seq !== this.seq || this.isDisposed) return;
      if (this.kind === "cut") await plotCut(this.body, data, label);
      else this.fillTable(data, label);
    }
    if (!this.drawn && this.kind !== "table") resizePlot(this.body);
    this.drawn = true;
    revs[this.id] = (revs[this.id] ?? 0) + 1;
  }

  private fillTable(data: CutData, label: string): void {
    const table = this.body.firstElementChild as HTMLTableElement;
    table.caption!.textContent = `${label} along the cut at z = ${data.z} nm (run ${this.run}), 20 evenly spaced rows`;
    table.tHead!.rows[0].cells[1].textContent = `${label} (${data.unit})`;
    const n = data.r.length;
    table.tBodies[0].innerHTML = Array.from({ length: 20 }, (_, i) => Math.round((i * (n - 1)) / 19))
      .map((i) => `<tr><td>${data.r[i].toFixed(3)}</td><td>${data.values[i].toPrecision(5)}</td></tr>`)
      .join("");
  }

  private refit(): void {
    if (this.drawn && this.kind !== "table") resizePlot(this.body);
  }

  protected onAfterAttach(): void {
    if (!this.drawn && this.seq === 0) void this.draw();
  }
  protected onAfterShow(): void {
    this.refit();
  }
  protected onResize(): void {
    this.refit();
  }
  protected onActivateRequest(): void {
    this.host.activated(this);
  }
  protected onCloseRequest(): void {
    this.host.close(this);
  }

  dispose(): void {
    if (this.isDisposed) return;
    if (this.kind !== "table") purgePlot(this.body);
    super.dispose();
  }
}
