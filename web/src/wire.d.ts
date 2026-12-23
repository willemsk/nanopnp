// What the workbench's server sends the page (src/nanopnp/gui/workbench/app.py). Every address is
// relative to the page.

/** `GET api/plugins`. */
export interface Listing {
  /** The plugin interface version the server's host serves. */
  interface: number;
  plugins: ListedPlugin[];
  /** The suites of the bar, in its order: the own as they are drawn, then the installed plugins', by package and name. */
  suites: ListedSuite[];
  /** The kinds of item, in the bar's order, each the branch of the project tree its suite's items stand in. */
  kinds: ListedKind[];
}

/** One plugin: the project's own first by name, then the installed by package and name. */
export interface ListedPlugin {
  name: string;
  /** Its name in words, as the settings' section of its own settings is titled. */
  title: string;
  package: string;
  version: string;
  /** `plugins/<name>/`, under which its folder's files are served. */
  base: string;
  /** The interface version its front end is written for. */
  api: number;
  /** Its ES module, relative to `base`. */
  module: string;
  /** Its style sheets, relative to `base`. */
  styles: string[];
  /** Why its folder or module is missing, or null. */
  error: string | null;
}

/** A suite of the bar, `<plugin>` or `<plugin>-<noun>`, declared by its plugin. */
export interface ListedSuite {
  id: string;
  plugin: string;
  title: string;
  /** `library` for the workbench's own suite over every model; else whether it builds a model or uses one. */
  group: "library" | "build" | "use";
  /** A host icon's name, or an `.svg` of the plugin's folder, relative to its `base`. */
  icon: string;
  /** The kind of item its tools edit, or null where they edit none. */
  kind: string | null;
}

/** A kind of item, `<kind>` for the library's own or `<plugin>:<noun>`, declared by its plugin. */
export interface ListedKind {
  kind: string;
  plugin: string;
  /** Its branch's head in the project tree: `Continuum models`. */
  title: string;
  /** One of it, as a sentence names it: `continuum model`. */
  one: string;
  /** More than one, as a sentence names them. */
  more: string;
  /** A host icon's name, or an `.svg` of the plugin's folder, relative to its `base`. */
  icon: string;
  /** The suite it belongs to, whose bar icon counts its items while the tree is folded. */
  suite: string;
  /** The command its branch's + runs with `{kind}`, or null where the branch has no +. */
  add: string | null;
  /** Whether each item's row has a menu that clones, renames or deletes it. */
  managed: boolean;
}

/** `GET api/read/<plugin>/<name>` and `POST api/write/<plugin>/<name>`, answered as JSON. */
export interface Answer {
  value: unknown;
}

/** A 422 or a 404: a refusal to show its user. */
export interface Refusal {
  refusal: string;
}

/** A 500: the exception's type, which the server logged. */
export interface Failure {
  error: string;
}

/**
 * The JSON head of an `application/vnd.nanopnp.arrays` answer: a little-endian uint32 length, this
 * head, zero padding to 8 bytes, then each array, little-endian, at `offset` bytes after the padding. `key` is a digest
 * of the array's dtype, shape and bytes; an array whose key the read's `X-Nanopnp-Held` header names has a null
 * `offset` and no bytes.
 */
export interface ArraysHead {
  head: Record<string, unknown>;
  arrays: { name: string; dtype: string; shape: number[]; key: string; offset: number | null }[];
}

/**
 * `GET api/events`, the event `boot`, the stream's first: the server's boot, new at each start of its worker, and how
 * many rebuilds of the front end a `--dev` server's watch has made, 0 elsewhere.
 */
export interface Boot {
  boot: string;
  builds: number;
}

/** `GET api/events`, the event `built`, sent by a `--dev` server alone: the front end's parts built again. */
export interface Built {
  built: string[];
}

/** `GET api/events`, the event `changed`: the topics one write named. */
export interface Changed {
  topics: string[];
}

/** A `stream` event: a message a plugin's Python side sent on one of its channels, `<plugin>:<name>`. */
export interface Streamed {
  channel: string;
  data: unknown;
}
