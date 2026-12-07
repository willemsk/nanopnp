// The interface the workbench hands to a plugin, version 0 until nanopnp's v1.0: all a plugin's source
// may depend on besides its own libraries. A plugin is an ES module whose default export is a `Plugin`;
// it builds inside the element it is given with whatever tools its author likes.
//
// Declarations only: a plugin imports this file with `import type`, so nothing of the host is bundled
// into it. The built workbench carries a copy beside its page, `workbench-api.d.ts`.

/** A read's parameters, sent as the query of its address. */
export type Parameters = Record<string, string | number | boolean>;

/** One named array of a binary read, its values in a typed array of its dtype. */
export interface NamedArray {
  name: string;
  dtype: "float64" | "float32" | "int64" | "int32" | "uint32" | "uint8";
  shape: number[];
  values: Float64Array | Float32Array | BigInt64Array | Int32Array | Uint32Array | Uint8Array;
}

/** A binary read: the head the Python side sent, and its arrays by name. */
export interface Arrays {
  head: Record<string, unknown>;
  arrays: Record<string, NamedArray>;
}

/** One open view: `id` is `<kind>?<key>=<value>&…` over the sorted subject, the kind alone without one. */
export interface ViewContext {
  id: string;
  kind: string;
  subject: Record<string, string>;
}

/** A value of a field: a number, a text, a choice's value or a toggle's state. */
export type Value = number | string | boolean;

/**
 * One value the host's form draws: a number with its unit, a text, a choice or a toggle, with its
 * default, its changed mark, its reset and its refusal. `set` gets the value the user committed; a
 * `set` that rejects with `{ refusal }` shows the refusal at the field.
 */
export interface Field {
  id: string;
  label: string;
  kind: "number" | "text" | "choice" | "toggle";
  value: Value;
  /** The unit a number is in, drawn beside it, for example `nm` or `mol/L`. */
  unit?: string;
  /** A choice's values, each with its label. */
  choices?: { value: string; label: string }[];
  default?: Value;
  /** `value` where it is away from its default, `override` where it overrides a model's. */
  changed?: "value" | "override";
  /** Why the value is refused, shown at the field; null or absent where it is not. */
  refusal?: string | null;
  /** One sentence the field's help shows. */
  help?: string;
  /** The ids of the glossary's terms the help uses: the first word of the help that starts with each is marked. */
  terms?: string[];
  step?: number;
  digits?: number;
  set(value: Value): void | Promise<void>;
  /** Take the value back to its default; the host offers a reset where it is given. */
  reset?(): void | Promise<void>;
}

/** The host's one form: sections of fields, each section with its title. */
export interface Form {
  sections: { title?: string; fields: Field[] }[];
}

/** A suite's id, as the suites' bar lists them: `molecular`, `meso`, `continuum`, `physics`, `study`, `analysis`. */
export type Suite = string;

/** A tool of a suite: the host lists it in the suite's tools and draws its pane as a form. */
export interface Tool {
  /** `<plugin>:<noun>`, for example `example:settings`. */
  id: string;
  suite: Suite;
  title: string;
  /** The tool's values; the host calls it again after `views.changed` of a view it opens. */
  pane(): Form;
  /** The view kinds the tool opens beside its pane. */
  views?: string[];
}

/** What a mounted view gives back. The host calls these; each is optional but `dispose`. */
export interface ViewHandle {
  /** The view's box changed, or it was shown again after being hidden. */
  resize?(): void;
  /** Numbers the measures read, for example a renderer's `{ frames, contextLost }`. */
  probe?(): Record<string, unknown>;
  /** The values the properties pane shows, as one form, while this view is active; none where absent. */
  properties?(): Form;
  /** The view is closed for good. A move between groups, a split or a hidden tab never calls it. */
  dispose(): void;
}

export interface ViewKind {
  /** `<plugin>:<noun>`, for example `example:summary`. */
  kind: string;
  /** The keys the view answers, in words, which the host gives its panel as its description. */
  keys?: string;
  title(context: ViewContext): string;
  /**
   * Build the view inside `element`, once. The host owns the element and moves it; the plugin owns
   * its content. A mount that throws or rejects shows its reason in the panel.
   */
  mount(element: HTMLElement, context: ViewContext): ViewHandle | Promise<ViewHandle>;
}

export interface Command {
  /** `<plugin>:<verb>`, for example `example:open`. */
  id: string;
  label: string;
  /**
   * Default key chords, in Lumino's notation (`Accel K`). Bound in the panels of `view` where it is
   * given; without it, a chord with none of Ctrl, Alt, Meta or Accel is refused at `register`.
   */
  keys?: string[];
  /** The view kind whose panels the keys are bound in. */
  view?: string;
  /** `view` commands act on the active view and are offered in the properties pane. */
  group?: "view" | "workspace" | "app";
  /** Whether the command applies now; absent means always. */
  enabled?(): boolean;
  run(args?: Record<string, unknown>): unknown;
}

/** A plugin as the server lists it: the page loaded it where `error` is null. */
export interface PluginEntry {
  name: string;
  package: string;
  version: string;
  error: string | null;
}

export interface WorkbenchApi {
  /** The interface's version. A plugin states the one it was written for. */
  readonly version: 0;
  plugin: {
    /** The plugin's own name. */
    name: string;
    /** The address of a file of the plugin's folder, for an image, a worker or a data file. */
    asset(path: string): string;
  };
  /** Every plugin the server listed, with why the page refused it. */
  plugins(): PluginEntry[];
  server: {
    /**
     * Call a read of the plugin's Python side, `name`, or another plugin's, `<plugin>/<name>`. A
     * refusal rejects with `{ refusal }`.
     */
    read<T>(name: string, parameters?: Parameters): Promise<T>;
    /** Call a read that returns arrays. */
    arrays(name: string, parameters?: Parameters): Promise<Arrays>;
    /** Call a write, its values as the body. */
    write<T>(name: string, values?: Record<string, unknown>): Promise<T>;
    /** Listen for a write's topic; returns the function that stops listening. */
    on(topic: string, listener: () => void): () => void;
  };
  views: {
    register(kind: ViewKind): void;
    /**
     * Open the view, or show it if it is open. A subject's `item`, `<kind>/<name>` as the project tree names it,
     * ties the view to that row: selecting the row brings the view forward, and the view made active selects it.
     */
    open(kind: string, subject?: Record<string, string>): void;
    active(): ViewContext | null;
    /** The view's `properties()` changed: the pane draws them again. */
    changed(viewId: string): void;
    /** Show the reason a view's read was refused in its panel, or clear it with null. */
    refused(viewId: string, reason: string | null): void;
  };
  commands: {
    register(command: Command): void;
    execute(id: string, args?: Record<string, unknown>): Promise<unknown>;
    list(): { id: string; label: string; keys: string[] }[];
  };
  state: {
    /** The plugin's own value under `key`, kept for the browser tab. */
    get(key: string): unknown;
    set(key: string, value: unknown): void;
    theme(): "light" | "dark";
    /** The selected item's id, or null. */
    selection(): string | null;
    select(id: string | null): void;
    /** Listen for a change; returns the function that stops listening. */
    on(event: "theme" | "selection" | "state", listener: () => void): () => void;
  };
  tools: {
    /** List a tool in its suite; the id starts with the plugin's name. */
    register(tool: Tool): void;
  };
  /**
   * Tell the user something in a notice that goes by itself, with a link that runs a command where
   * one is given. A notice never holds the only copy of what it says: the log keeps it too.
   */
  notify(text: string, link?: { label: string; command: string; args?: Record<string, unknown> }): void;
  /**
   * A glossary marker for a view's own words: the term `id` as `text`, or as its name, underlined, its meaning on
   * hover, opening the help's glossary at it. An id the glossary does not list fails the frame's test.
   */
  term(id: string, text?: string): HTMLElement;
  /** For the measures: say when a view's content has finished a draw. The host counts mounts itself. */
  drawn(viewId: string): void;
}

export interface Plugin {
  name: string;
  /** The `WorkbenchApi.version` it was written for; the host refuses a plugin it cannot serve. */
  api: 0;
  activate(workbench: WorkbenchApi): void | Promise<void>;
}
