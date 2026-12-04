// The results tree, hand-written to the WAI-ARIA tree view pattern: a flat list of treeitems with
// aria-level, aria-setsize and aria-posinset, one roving tab stop, selection following focus.

import { Widget } from "@lumino/widgets";
import type { Tree } from "./shared/api";

interface Item { id: string; level: number; label: string; size: number; pos: number; expanded?: boolean; status?: string; disabled?: boolean }

export interface TreeHost {
  selection: string | null;
  expanded: string[];
  changed(): void;
  open(quantityId: string): void;
}

export class ResultsTree extends Widget {
  private items: Item[] = [];
  private data: Tree = { projects: [] };
  private readonly list = document.createElement("div");

  constructor(private readonly host: TreeHost) {
    super({ node: document.createElement("nav") });
    this.node.dataset.region = "tree";
    this.node.setAttribute("aria-label", "Results");
    this.node.innerHTML = `<h2 class="panel-title" id="tree-title">Results</h2>`;
    this.list.setAttribute("role", "tree");
    this.list.setAttribute("aria-labelledby", "tree-title");
    this.node.append(this.list);
    this.list.addEventListener("keydown", (e) => this.onKey(e));
    this.list.addEventListener("click", (e) => {
      const row = (e.target as HTMLElement).closest<HTMLElement>("[role=treeitem]");
      if (row) this.choose(this.items.find((i) => i.id === row.dataset.id)!);
    });
  }

  get runs(): Record<string, "running" | "solved"> {
    return Object.fromEntries(this.data.projects.flatMap((p) => p.runs.map((r) => [r.id, r.status])));
  }

  render(data: Tree = this.data): void {
    this.data = data;
    const open = new Set(this.host.expanded);
    const items: Item[] = [];
    data.projects.forEach((p, pi) => {
      items.push({ id: p.id, level: 1, label: p.label, size: data.projects.length, pos: pi + 1, expanded: open.has(p.id) });
      if (!open.has(p.id)) return;
      p.runs.forEach((r, ri) => {
        items.push({ id: r.id, level: 2, label: r.label, size: p.runs.length, pos: ri + 1, expanded: open.has(r.id), status: r.status });
        if (!open.has(r.id)) return;
        r.quantities.forEach((q, qi) =>
          items.push({ id: `${r.id}:${q.id}`, level: 3, label: q.label, size: r.quantities.length, pos: qi + 1, disabled: r.status === "running" }),
        );
      });
    });
    this.items = items;
    const current = items.find((i) => i.id === this.host.selection) ? this.host.selection : items[0]?.id;
    const hadFocus = this.list.contains(document.activeElement);
    this.list.replaceChildren(
      ...items.map((item) => {
        const row = document.createElement("div");
        row.setAttribute("role", "treeitem");
        row.dataset.id = item.id;
        row.className = `level-${item.level}`;
        row.tabIndex = item.id === current ? 0 : -1;
        row.setAttribute("aria-level", String(item.level));
        row.setAttribute("aria-setsize", String(item.size));
        row.setAttribute("aria-posinset", String(item.pos));
        row.setAttribute("aria-selected", String(item.id === this.host.selection));
        if (item.expanded !== undefined) row.setAttribute("aria-expanded", String(item.expanded));
        if (item.disabled) row.setAttribute("aria-disabled", "true");
        const note = item.status === "running" ? "● running" : item.status ? "✓ solved" : item.disabled ? "unavailable" : "";
        row.innerHTML = `<span class="twisty" aria-hidden="true"></span><span class="label"></span><span class="note ${item.status ?? ""}"></span>`;
        row.children[1].textContent = item.label;
        row.children[2].textContent = note;
        return row;
      }),
    );
    if (hadFocus) this.focus();
  }

  /** Puts focus on the tree's one tab stop. */
  focus(): void {
    this.list.querySelector<HTMLElement>("[tabindex='0']")?.focus();
  }

  private select(item: Item, toggle?: boolean): void {
    this.host.selection = item.id;
    if (toggle && item.expanded !== undefined) {
      const set = new Set(this.host.expanded);
      if (!set.delete(item.id)) set.add(item.id);
      this.host.expanded = [...set];
    }
    this.host.changed();
    this.render();
    this.focus();
  }

  private choose(item: Item): void {
    this.select(item, item.level < 3);
    if (item.level === 3 && !item.disabled) this.host.open(item.id);
  }

  private onKey(event: KeyboardEvent): void {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const index = this.items.findIndex((i) => i.id === (event.target as HTMLElement).dataset.id);
    const item = this.items[index];
    if (!item) return;
    const parent = this.items.slice(0, index).reverse().find((i) => i.level < item.level);
    const go = (target?: Item) => target && this.select(target);
    const key = event.key;
    if (key === "ArrowDown") go(this.items[index + 1]);
    else if (key === "ArrowUp") go(this.items[index - 1]);
    else if (key === "Home") go(this.items[0]);
    else if (key === "End") go(this.items[this.items.length - 1]);
    else if (key === "ArrowRight") item.expanded === false ? this.select(item, true) : item.expanded && go(this.items[index + 1]);
    else if (key === "ArrowLeft") item.expanded ? this.select(item, true) : go(parent);
    else if (key === "Enter" || key === " ") this.choose(item);
    else if (key.length === 1 && key !== " ") {
      const after = [...this.items.slice(index + 1), ...this.items.slice(0, index + 1)];
      go(after.find((i) => i.label.toLowerCase().startsWith(key.toLowerCase())));
    } else return;
    event.preventDefault();
  }
}
