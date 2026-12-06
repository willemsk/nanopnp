// The workspace: Lumino's dock and the views in it. A view is a Lumino widget whose content element the
// host hands to its kind's `mount` once; a move, a split or a hidden tab never builds it again. The dock
// names each panel by its tab, which shows the title the view's kind returns.

import { DockPanel, Widget } from "@lumino/widgets";
import type { ViewContext, ViewHandle, ViewKind, ViewProperty } from "../workbench-api";

/** How many times each view was mounted, and how many draws each reported, for the measures. */
export const mounts: Record<string, number> = {};
export const revs: Record<string, number> = {};

const kinds = new Map<string, ViewKind>();
const views = new Map<string, ViewWidget>();
const dock = new DockPanel();
dock.id = "workspace";
const propertyListeners = new Set<() => void>();
let active: string | null = null;
let serial = 0;

const message = (error: unknown): string => (error instanceof Error ? error.message : String(error));

/**
 * A view's id: its kind, then `?` and its subject as sorted `key=value` pairs joined by `&`, each key and
 * value URI-encoded, so that a value holding `&` or `=` names no other subject.
 */
export function viewId(kind: string, subject: Record<string, string>): string {
  const pairs = Object.keys(subject)
    .sort()
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(subject[key])}`);
  return pairs.length > 0 ? `${kind}?${pairs.join("&")}` : kind;
}

class ViewWidget extends Widget {
  handle: ViewHandle | null = null;
  readonly content = document.createElement("div");
  private readonly refusal = document.createElement("p");
  private mounted = false;

  constructor(
    readonly context: ViewContext,
    readonly kind: ViewKind,
  ) {
    super();
    serial += 1;
    this.id = `view-${serial}`;
    this.title.label = kind.title(context);
    this.title.caption = this.title.label;
    this.title.closable = true;
    this.addClass("np-View");
    this.node.dataset.viewKind = context.kind;
    this.node.dataset.viewId = context.id;
    if (kind.keys) {
      const keys = document.createElement("p");
      keys.id = `${this.id}-keys`;
      keys.hidden = true;
      keys.textContent = kind.keys;
      this.node.setAttribute("aria-describedby", keys.id);
      this.node.append(keys);
    }
    this.refusal.className = "np-ViewRefusal";
    this.refusal.setAttribute("role", "alert");
    this.refusal.hidden = true;
    this.content.className = "np-ViewContent";
    this.node.append(this.refusal, this.content);
  }

  /** Show why the view's read was refused above its content, or clear it with null. */
  refuse(reason: string | null): void {
    this.refusal.textContent = reason ?? "";
    this.refusal.hidden = reason === null;
  }

  protected onAfterAttach(): void {
    if (this.mounted) return;
    this.mounted = true;
    mounts[this.context.id] = (mounts[this.context.id] ?? 0) + 1;
    Promise.resolve()
      .then(() => this.kind.mount(this.content, this.context))
      .then((handle) => {
        if (this.isDisposed) return handle.dispose();
        this.handle = handle;
        this.resize();
      })
      .catch((error: unknown) => {
        console.error(`${this.context.id}: the view failed to open`, error);
        this.refuse(`This view failed to open: ${message(error)}`);
      });
  }

  protected onAfterShow(): void {
    this.resize();
  }

  protected onResize(): void {
    this.resize();
  }

  protected onActivateRequest(): void {
    active = this.context.id;
  }

  protected onCloseRequest(): void {
    this.dispose();
  }

  private resize(): void {
    if (!this.isVisible) return;
    try {
      this.handle?.resize?.();
    } catch (error) {
      console.error(`${this.context.id}: its resize failed`, error);
    }
  }

  dispose(): void {
    if (this.isDisposed) return;
    try {
      this.handle?.dispose();
    } catch (error) {
      console.error(`${this.context.id}: its dispose failed`, error);
    }
    views.delete(this.context.id);
    super.dispose();
    if (active === this.context.id) active = firstShown();
  }
}

function firstShown(): string | null {
  for (const bar of dock.tabBars()) {
    const owner = bar.currentTitle?.owner;
    if (owner instanceof ViewWidget) return owner.context.id;
  }
  return null;
}

export const workspace = {
  attach(host: HTMLElement): void {
    Widget.attach(dock, host);
    new ResizeObserver(() => dock.update()).observe(host);
    dock.node.addEventListener("focusin", (event) => {
      for (const widget of views.values()) {
        if (widget.node.contains(event.target as Node)) active = widget.context.id;
      }
    });
  },

  /** Add a view kind; returns what removes it and closes its views. */
  register(kind: ViewKind, owner: string): () => void {
    if (!kind.kind.startsWith(`${owner}:`) || !/^[a-z][a-z0-9-]*:[\w-]+$/.test(kind.kind)) {
      throw new Error(`the view kind "${kind.kind}" is not ${owner}:<noun>`);
    }
    if (kinds.has(kind.kind)) throw new Error(`the view kind ${kind.kind} is already registered`);
    kinds.set(kind.kind, kind);
    return () => {
      kinds.delete(kind.kind);
      for (const widget of [...views.values()]) if (widget.context.kind === kind.kind) widget.dispose();
    };
  },

  /** Open the view, or show it where it is open. */
  open(kind: string, subject: Record<string, string> = {}): void {
    const viewKind = kinds.get(kind);
    if (!viewKind) throw new Error(`there is no view kind ${kind}`);
    const id = viewId(kind, subject);
    let widget = views.get(id);
    if (!widget) {
      widget = new ViewWidget({ id, kind, subject: { ...subject } }, viewKind);
      views.set(id, widget);
      const ref = views.get(active ?? "");
      dock.addWidget(widget, ref ? { mode: "tab-after", ref } : {});
    }
    dock.activateWidget(widget);
    active = id;
  },

  active: (): ViewContext | null => {
    const context = views.get(active ?? "")?.context;
    return context ? { ...context, subject: { ...context.subject } } : null;
  },

  refused(id: string, reason: string | null): void {
    const widget = views.get(id);
    if (!widget) throw new Error(`there is no open view ${id}`);
    widget.refuse(reason);
  },

  /** A view's properties changed: whoever shows the active view's reads them again. */
  changed(id: string): void {
    if (!views.has(id)) throw new Error(`there is no open view ${id}`);
    if (id !== active) return;
    for (const listener of [...propertyListeners]) listener();
  },

  onProperties(listener: () => void): () => void {
    propertyListeners.add(listener);
    return () => void propertyListeners.delete(listener);
  },

  activeView: (): string | null => active,

  empty: (): boolean => views.size === 0,

  groups(): { views: string[]; active: string | null }[] {
    return [...dock.tabBars()].map((bar) => ({
      views: bar.titles.map((title) => (title.owner as ViewWidget).context.id),
      active: bar.currentTitle ? (bar.currentTitle.owner as ViewWidget).context.id : null,
    }));
  },

  probes(): Record<string, Record<string, unknown>> {
    const found: Record<string, Record<string, unknown>> = {};
    for (const [id, widget] of views) {
      try {
        const probe = widget.handle?.probe?.();
        if (probe) found[id] = probe;
      } catch {
        /* a probe that throws reports nothing */
      }
    }
    return found;
  },

  /** The active view's numbers for the properties pane; none where it gives none or throws. */
  properties(): ViewProperty[] {
    try {
      return views.get(active ?? "")?.handle?.properties?.() ?? [];
    } catch (error) {
      console.error(`${active}: its properties failed`, error);
      return [];
    }
  },
};
