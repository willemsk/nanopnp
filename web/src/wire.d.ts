// What the workbench's server sends the page (src/nanopnp/gui/workbench/app.py). Every address is
// relative to the page.

/** `GET api/plugins`. */
export interface Listing {
  /** The plugin interface version the server's host serves. */
  interface: number;
  plugins: ListedPlugin[];
}

/** One plugin: the project's own first by name, then the installed by package and name. */
export interface ListedPlugin {
  name: string;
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
 * head, zero padding to 8 bytes, then each array, little-endian, at `offset` bytes after the padding.
 */
export interface ArraysHead {
  head: Record<string, unknown>;
  arrays: { name: string; dtype: string; shape: number[]; offset: number }[];
}

/** `GET api/events`, the event `changed`: the topics one write named. */
export interface Changed {
  topics: string[];
}
