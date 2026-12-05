// The interface a workbench hands to a plugin, version 1: all a plugin's source may depend on besides
// its own libraries. A plugin is a module whose default export is a `Plugin`;
// it builds inside the element it is given with whatever tools its author likes.
//
// Types only: a plugin imports this file with `import type`, so nothing of the host is bundled into it.

import type { Contour, CutData, Field3D, MapData, MeshData, Outline, Probe, RasterData, Tree } from "./api";

/** One open view: `id` is `<kind>:<run>:<quantity>`. */
export interface ViewContext { id: string; kind: string; run: string; quantity: string }

/**
 * A number of the active view's that the properties pane shows and sets, in the host's own field. `set`
 * gets the value the user committed; the view says it changed by `views.changed`.
 */
export interface ViewProperty { id: string; label: string; value: number; step?: number; digits?: number; set(value: number): void }

/** What a mounted view gives back. The host calls these; each is optional but `dispose`. */
export interface ViewHandle {
  /** The view's box changed, or it was shown again after being hidden. */
  resize?(): void;
  /** Numbers the measures read, for example a renderer's `{ frames, contextLost, canvasCreated }`. */
  probe?(): Record<string, unknown>;
  /** The numbers the properties pane shows while this view is active; none where absent. */
  properties?(): ViewProperty[];
  /** The view is closed for good. A move between groups, a split or a hidden tab never calls it. */
  dispose(): void;
}

export interface ViewKind {
  kind: string;
  title(context: ViewContext): string;
  /** Build the view inside `element`, once. The host owns the element and moves it; the plugin owns its content. */
  mount(element: HTMLElement, context: ViewContext): ViewHandle | Promise<ViewHandle>;
}

export interface Command {
  /** `<owner>:<verb>`, for example `table:open`. */
  id: string;
  label: string;
  /** Default key chords, in the host's notation; the host may rebind them. */
  keys?: string[];
  /** `view` commands act on the active view and are offered in the properties pane. */
  group?: "view" | "workspace" | "app";
  /** Whether the command applies now; absent means always. */
  enabled?(): boolean;
  run(args?: Record<string, unknown>): unknown;
}

export interface WorkbenchApi {
  /** The interface's version. A plugin states the one it was written for. */
  readonly version: 1;
  data: {
    tree(): Promise<Tree>;
    map(run: string, quantity: string): Promise<MapData>;
    cut(run: string, quantity: string, z: number): Promise<CutData>;
    field3d(run: string, quantity: string, frame?: number, n?: number): Promise<Field3D>;
    mesh(run: string, quantity: string): Promise<MeshData>;
    raster(run: string, quantity: string, cells?: number): Promise<RasterData>;
    outline(run: string): Promise<Outline>;
    /** The server's float64 at one point: the value a view shows. */
    probe(run: string, quantity: string, r: number, z: number): Promise<Probe>;
    contour(run: string): Promise<Contour>;
    /** The prepared structure, as PDB text. */
    structure(run: string): Promise<string>;
  };
  views: {
    register(kind: ViewKind): void;
    /** Open the view, or show it if it is open. */
    open(kind: string, run: string, quantity: string): void;
    active(): ViewContext | null;
    /** The view's `properties()` changed: the pane reads them again. */
    changed(viewId: string): void;
  };
  commands: {
    register(command: Command): void;
    execute(id: string, args?: Record<string, unknown>): Promise<unknown>;
    list(): { id: string; label: string; keys: string[] }[];
  };
  state: {
    /** A run's cut position z, in nm: one per run, shared by every view of it. */
    cut(run: string): number;
    setCut(run: string, z: number): void;
    theme(): "light" | "dark";
    /** The selected tree item's id, or null. */
    selection(): string | null;
    /** Listen for a change; returns the function that stops listening. */
    on(event: "cut" | "theme" | "selection" | "runs", listener: () => void): () => void;
  };
  /** For the measures: say when a view's content has finished a draw. The host counts mounts itself. */
  drawn(viewId: string): void;
}

export interface Plugin {
  name: string;
  /** The `WorkbenchApi.version` it was written for; the host refuses a plugin it cannot serve. */
  api: 1;
  activate(workbench: WorkbenchApi): void | Promise<void>;
}
