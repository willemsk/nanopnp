// The scenes the shared views draw, part of the plugin interface, version 0 until nanopnp's v1.0. A
// read that a view's subject names by `source` returns one; `nanopnp.gui.workbench.scenes` builds each
// on the Python side, whose Pydantic heads mirror these declarations.
//
// A map's scene is a binary read (`Arrays`): its head is a `MapHead`, and every string a layer or a
// bar holds where an array is meant names one of the read's arrays. Points are float32 pairs (r, z) in
// nm, `[n, 2]`; triangles uint32 `[m, 3]`; values float32 in their bar's coordinate (the display unit on a
// linear scale), NaN drawn clear; a colour table uint8 `[n, 4]`, RGBA. A revolution's scene is a binary read too,
// its head a `RevolvedHead`. The plot's, the molecule's, the equations' and the table's scenes are JSON.
//
// Every number a view shows as text is the server's, in the user's figures and number style: the
// page computes positions and axis ticks alone.

/**
 * What a map's colour bar shows: its quantity, its ends and their texts, its scale and its two tables. Every bar
 * offers the user its colour map, scale, range and a symmetric log's linear width, which the map sends as its
 * source read's parameters `<bar>.palette`, `<bar>.scale` (`linear`, `log` or `symlog`), `<bar>.low` with
 * `<bar>.high`, and `<bar>.width`, `<bar>` the bar's name in `MapHead.bars`; the server answers with the scene
 * they ask for.
 */
export interface Bar {
  quantity: string;
  unit: string;
  /** The ends as values, in the display unit, `low` the lesser. */
  low: number;
  high: number;
  low_text: string;
  high_text: string;
  /** Values beyond an end take the end's colour, at either end. */
  clipped: boolean;
  /** Whether values lie beyond the low end, then the high: that end's text is marked ≤ or ≥. */
  clipped_ends: [boolean, boolean];
  /**
   * The scale the colours are spread evenly over: the value itself, log10 of it, or sign(v)·log10(1 + |v|/w) for
   * `symlog`. The layer's values, its contour levels and the ticks are in this coordinate.
   */
  scale: "linear" | "log" | "symlog";
  /** The scales the bar offers: one centred on zero, as a difference's is, offers no `log`. */
  scales: ("linear" | "log" | "symlog")[];
  /** The ends in the bar's coordinate, which its tables span from first entry to last. */
  span: [number, number];
  /** Where each tick stands in the bar's coordinate, and its value's text; none on a linear scale. */
  ticks: { at: number; text: string }[];
  /**
   * The range was typed from its greater end: `low` is still the lesser and stands at the bar's foot, but the tables
   * run from the colour map's last colour to its first, so *Colours from* holds `high` and *Colours to* `low`.
   */
  reversed: boolean;
  /** The arrays of its light and its dark theme's colour table. */
  light: string;
  dark: string;
}

/** A field's contour lines: each level in its bar's coordinate, and its text. */
export interface Contours {
  levels: number[];
  texts: string[];
}

/** A grid's contour lines, traced by the server: `lines` names their segments, two points each. */
export interface GridContours extends Contours {
  lines: string;
}

/** One label at a point of the plane. */
export interface Label {
  text: string;
  at_nm: [number, number];
  /**
   * The segments that bound the domain the label names, two points each: with the label's point out of view, the map
   * names the part of the domain in view, and hides the name where none is. A label without one is hidden then.
   */
  outline?: string | null;
}

/** One layer of a map; `shown` is whether it is drawn as the map opens. */
export type Layer = { id: string; title: string; shown: boolean } & (
  | {
      /** A field's nodal values on linear triangles, interpolated before they are coloured. */
      kind: "surface";
      points: string;
      triangles: string;
      values: string;
      bar: string;
      contours: Contours;
    }
  | {
      /** One value per triangle: by `bar`'s table, or by `palette`'s colours where it is a category. */
      kind: "cells";
      points: string;
      triangles: string;
      values: string;
      bar?: string;
      palette?: string[];
      legend?: string[];
      /** Triangles' indices, uint32: those it holds keep their colours, the rest recede in grey. */
      focus?: string | null;
      /** Triangles' indices, uint32: those it holds stand edged over the rest, washed by the canvas. */
      outlined?: string | null;
      /** Whether every cell's edges are drawn; true where absent. */
      edges?: boolean;
    }
  | {
      /** One value per quad: `r` and `z` the quads' edges, n + 1 each; `values` `[nz, nr]`, a row per z. */
      kind: "grid";
      r: string;
      z: string;
      values: string;
      bar: string;
      contours?: GridContours | null;
    }
  | {
      /**
       * A polyline, or with `segments` each pair of points a segment of its own, drawn in `colour`,
       * `#rrggbb`, where given and in its role's colour otherwise; `keyed` names it by its title, in
       * that colour, in the map's key. `pick` names it to a pick: a click within 6 px of it, or `[`,
       * `]` and Enter by keys, write `Marks.writes.pick` with it. `label` is written on a level line, one
       * across the map at one z, over its right end: its height, which the key leaves out. A `cased`
       * line stands over a picture: it is drawn over a wider casing in the ground's colour, and it and
       * its key take its colour moved towards the ink until it reads on that casing.
       */
      kind: "lines";
      points: string;
      segments: boolean;
      role: string;
      colour?: string | null;
      keyed?: boolean;
      pick?: string | null;
      label?: string;
      cased?: boolean;
    }
  | {
      /**
       * A region's rings, each an outline or a hole; `pick` names it to a pick. Where `fill`, `#rrggbb`,
       * is given, the region is filled in it under its rings and named in the map's key: `points` and
       * `triangles` are the triangles of its area, even-odd. `also` names its parts, each a row of the key too.
       */
      kind: "regions";
      rings: string[];
      role: string;
      pick?: string | null;
      fill?: string | null;
      also?: string[];
      points?: string | null;
      triangles?: string | null;
    }
  | { kind: "points"; points: string; role: string; colours?: string[] }
  | { kind: "labels"; labels: Label[] }
);

/**
 * A choice a view's strip draws, as the run a plot group draws or the point of its sweep: a choice made is sent to
 * the write `write`, `<plugin>/<name>`, as `context` with `key` set to the value chosen.
 */
export interface Chooser {
  id: string;
  label: string;
  value: string;
  choices: { value: string; label: string }[];
  write: string;
  context: Record<string, unknown>;
  key: string;
  /** Where given, the chooser is a set of checks: the values checked, each choice pressed to toggle it. */
  checked?: string[] | null;
}

/**
 * A command of the workbench a view's strip draws as an icon alone after its tools, as a plot group's Python: pressed,
 * it runs `command` with `args`, and the view's readout says a refusal.
 */
export interface SceneCommand {
  id: string;
  label: string;
  /** One of the strip's icons: a code sign or a notebook and pen. */
  icon: "python" | "notebook";
  command: string;
  args?: Record<string, unknown>;
  /** What the command does, beyond its label, said in its tooltip. */
  hint?: string | null;
}

/**
 * The button a view draws where its scene has nothing to draw yet: `command`, `<plugin>:<verb>`, run with `args`, leads
 * to what is missing, as the tool that builds it or the field that names it.
 */
export interface NextAction {
  id: string;
  label: string;
  command: string;
  args?: Record<string, unknown>;
}

/** The head of a map's scene. */
export interface MapHead {
  title: string;
  axes: [string, string];
  /** `[r_low, r_high, z_low, z_high]` the map opens on, in nm. */
  window_nm: [number, number, number, number];
  layers: Layer[];
  bars: Record<string, Bar>;
  /**
   * The read, `<plugin>/<name>`, that lists the map's `Marks`, called with the view's own parameters;
   * absent where the map has none.
   */
  marks?: string;
  /**
   * The read, `<plugin>/<name>`, that gives the value under the pointer as a `Hovered`, called with the view's own
   * parameters and `r_nm` and `z_nm`; absent where the map reads none.
   */
  values?: string | null;
  /** The topics whose writes make the view read its scene again. */
  topics: string[];
  notes: string[];
  /** The choices the view's strip draws beside its tools. */
  choosers?: Chooser[];
  /** The commands the view's strip draws after its tools. */
  commands?: SceneCommand[];
  /** What makes the results shown out of date, said in one line over the view; absent where nothing does. */
  stale?: string | null;
  /** The places the strip lists under *Zoom to*, each fitting the camera to its window. */
  places?: Place[];
  /** The button under the first note where a stage is not built yet, which leads to what builds it; absent for none. */
  next?: NextAction | null;
}

/** A place of a map *Zoom to* lists: `window_nm` is `[r_low, r_high, z_low, z_high]` in nm, placed by the server. */
export interface Place {
  id: string;
  label: string;
  window_nm: [number, number, number, number];
}

/**
 * One surface of a revolution's scene. Its strings name the read's arrays: points float32 `[n, 3]`, (x, y, z) in nm with
 * z along the pore's axis; triangles uint32 `[m, 3]`; values float32 in the bar's coordinate, one per point.
 */
export interface RevolvedPart {
  /** A material's name in the mesh, `faces` where no mesh names them, or `boundary`, the fluid's boundary swept. */
  id: string;
  title: string;
  points: string;
  triangles: string;
  /** None where the field does not map the part: it is drawn in `colour`, or the theme's grey where that is null. */
  values: string | null;
  /** `#rrggbb`, or null for the theme's grey. */
  colour: string | null;
  /** From 0, clear, to 1, opaque. */
  opacity: number;
  /** Whether it is drawn as the view opens. */
  shown: boolean;
}

/**
 * The head of a revolution's scene, a binary read: a field on two cut faces, at 0° and at `sweep_deg` about the axis,
 * parted by material, and the fluid's boundary swept between, so that a quarter is cut away (WB-56, WB-118).
 */
export interface RevolvedHead {
  title: string;
  sweep_deg: number;
  parts: RevolvedPart[];
  /** The bar the parts with values are coloured by, `field`, as a map's. */
  bars: Record<string, Bar>;
  topics: string[];
  notes: string[];
  /** What makes the results shown out of date, said in one line over the view; absent where nothing does. */
  stale?: string | null;
}

/** The answer of a map's `values` read: the value at the point in the display unit, null for none, and its text. */
export interface Hovered {
  value: number | null;
  text: string;
}

/** The probes, cuts, an outline's vertices and the handles of a map, and the writes that move them. */
export interface Marks {
  /** Each probe and the server's value there, null outside the field or where the probe reads another quantity. */
  probes: { r_nm: number; z_nm: number; value: number | null; text: string }[];
  /** A cut is the line at `axis` = `at_nm`, and at minus it too where `mirrored`, on a map of two runs' halves. */
  cuts: { id: string; axis: "r" | "z"; at_nm: number; text: string; mirrored?: boolean }[];
  /**
   * An outline's vertices in their order along it; `closed` joins the last to the first. `layer` names
   * the scene's layer that draws the outline: the map hides it while a vertex is dragged and draws the
   * outline's edges from these points, following the pointer, until the scene is read again. `chosen` is the index
   * of the vertex the server holds chosen, which the map draws chosen; the page's own choice where absent. `selected`
   * are the indices of the vertices the server holds selected, the chosen one among them, drawn after the rest.
   */
  vertices?: {
    points: [number, number][];
    closed?: boolean;
    layer?: string | null;
    chosen?: number | null;
    selected?: number[];
  };
  /**
   * A handle is the segment at `axis` = `at_nm` over `span_nm` of the other axis, which moves along its axis
   * alone: dragged, stepped by the arrow keys once `[` or `]` chose it, or moved by a click. `text` says its
   * label and position. A `relative` grip's value counts from its drawn place, as the membrane's centre in the
   * region's own frame: each arrow key's step is sent from there, not from the step before.
   */
  handles?: {
    id: string;
    label: string;
    axis: "r" | "z";
    at_nm: number;
    span_nm: [number, number];
    text: string;
    relative?: boolean;
  }[];
  /** The tools the map's strip draws after *Move* as icons alone, each pressed to act on the selected vertices. */
  tools?: MarkTool[];
  /**
   * The writes, `<plugin>/<name>`, that place a probe, move a cut, a vertex or a handle, pick and clear; and that
   * choose a vertex, insert one on an edge and remove one, which the map's keys and its double click send; and that
   * select vertices, move the selected ones together, press a tool and paste rows over the selected run.
   */
  writes: {
    probe?: string;
    cut?: string;
    vertex?: string;
    handle?: string;
    pick?: string;
    clear?: string;
    choose?: string;
    insert?: string;
    remove?: string;
    select?: string;
    shift?: string;
    tool?: string;
    paste?: string;
  };
  /** The topics whose writes make the view read its marks again. */
  topics: string[];
  /**
   * Values the map sends back with each write, beside the write's own, such as `root`, the project's folder,
   * and the model the map shows; none where absent.
   */
  context?: Record<string, string>;
}

/**
 * A tool of a map's marks, drawn on the strip as its icon alone and named by `label` in its tooltip and to assistive
 * technology. A press sends the write `tool` with `id`, or, where `clipboard` is set, reads the clipboard's text and
 * sends the write `paste` with it. `held` says why it cannot act, and holds it; null where it can.
 */
export interface MarkTool {
  id: string;
  label: string;
  icon:
    | "vertex-insert"
    | "vertex-delete"
    | "select-all"
    | "smooth"
    | "snap-contour"
    | "align-r"
    | "align-z"
    | "paste"
    | "undo"
    | "redo";
  held?: string | null;
  clipboard?: boolean;
}

/** What a map's pick may answer: the item and the case path of the field the part picked sets. */
export interface PickAnswer {
  item: string;
  field: string;
}

/**
 * The values each of `Marks.writes` takes. The server rounds a position to 0.01 nm and names a topic
 * of `Marks.topics`; the view draws what it reads back, never what it sent.
 */
export interface MarkWrites {
  probe: { r_nm: number; z_nm: number };
  /** A cut moved, or with no `id` a new one placed. */
  cut: { id?: string; axis: "r" | "z"; at_nm: number };
  vertex: { index: number; r_nm: number; z_nm: number };
  /** A handle moved to `at_nm` along its axis. */
  handle: { id: string; at_nm: number };
  /**
   * A line or a region picked by its `pick`, or null for none. A pick that answers a `PickAnswer` has the map show
   * that field, focused (`app:show-field`).
   */
  pick: { id: string | null };
  clear: Record<string, never>;
  /** A vertex chosen by `[`, `]` or a click, or null for none. */
  choose: { index: number | null };
  /** A vertex inserted at the midpoint of the edge from vertex `edge` to the next. */
  insert: { edge: number };
  /** A vertex removed. */
  remove: { index: number };
  /**
   * Vertices selected: `index` chosen alone, or with `span` the run from the chosen vertex to it the shorter way round;
   * `extend` adds the next vertex past the chosen vertex's run, 1 forward or -1 back; `box_nm`, `[r0, r1, z0, z1]`,
   * selects every vertex inside; `all` every vertex; none of them clears the selection.
   */
  select: { index?: number; span?: boolean; extend?: 1 | -1; box_nm?: [number, number, number, number]; all?: boolean };
  /** Every selected vertex moved by `(dr_nm, dz_nm)` as one step. */
  shift: { dr_nm: number; dz_nm: number };
  /** A tool of `Marks.tools` pressed. */
  tool: { id: string };
  /** The rows of pasted text placed over the selected run, or over the whole loop where none is selected. */
  paste: { text: string };
}

/** The writes of a table, each `<plugin>/<name>`: a row picked, a number cell's text typed, and text pasted. */
export interface TableWrites {
  pick?: string | null;
  edit?: string | null;
  paste?: string | null;
  fold?: string | null;
}

/** One axis of a plot's panel. */
export interface PlotAxis {
  label: string;
  scale: "linear" | "log" | "sqrt";
  range: [number, number] | null;
  ticks: number[];
}

/** One cell of a plot's table: the value, and the server's text of it. */
export interface Cell {
  value: number | null;
  text: string;
}

/** A plot's scene: `nanopnp.gui.workbench.scenes.Chart`'s JSON with its topics, its cut and its table. */
export interface PlotScene {
  panels: { x: PlotAxis; y: PlotAxis }[];
  series: {
    id: string;
    label: string;
    x: number[];
    y: (number | null)[];
    colour: string;
    dash: number[];
    marks: boolean;
    panel: number;
    /** Drawn flat from each x to the next: its last x closes the last interval, its y there null. */
    steps?: boolean;
    /** An error bar's half-length per sample, drawn above and below it; null or absent draws none. */
    errors?: (number | null)[] | null;
    /** Whether the samples are joined by a line; false draws markers alone. Absent is true. */
    joined?: boolean;
    /** Drawn faded, as a curve of what is not applied, its label saying so. Absent is false. */
    muted?: boolean;
  }[];
  bands: {
    id: string;
    x: [number, number];
    label: string;
    short: string;
    note: string;
    title: string;
    shaded: boolean;
    panel: number;
  }[];
  /** What the bands' labels name, written at the left end of their row; empty or absent writes nothing. */
  banded?: string;
  rules: { id: string; x: number; title: string; panel: number }[];
  notes: string[];
  omitted: number;
  label: string;
  /** Where each panel's key stands: beside it on its right, as where absent, or above it in one row. */
  key?: "beside" | "above";
  topics: string[];
  /** The cut the plot draws along: while it moves, the view reads its source again with `parameter` set. */
  follows: { cut: string; parameter: string } | null;
  table: { columns: string[]; rows: Cell[][] };
  /** By a series' id, each point's key, null for one that picks nothing; absent or null where no point picks. */
  picks?: Record<string, (string | null)[]> | null;
  /**
   * The write a point clicked, or chosen and Enter pressed, is sent to with `context` and `key`; where it answers
   * `{said}`, a sentence, the plot's readout says it.
   */
  writes?: { pick: string | null };
  context?: Record<string, string>;
  /** The choices the view's strip draws beside its tools. */
  choosers?: Chooser[];
  /** The commands the view's strip draws after its tools. */
  commands?: SceneCommand[];
  /** What makes the results shown out of date, said in one line over the view; absent where nothing does. */
  stale?: string | null;
  /** The least time in ms between two reads that the topics ask for, the last never dropped; absent for none. */
  pace_ms?: number | null;
  /** The button under the notes where nothing is drawn, which leads to what is missing; absent for none. */
  next?: NextAction | null;
}

/**
 * A molecule's scene: a MolViewSpec document, the addresses of the files it names, its background, the residues
 * drawn selected and the colour bar under it. The view loads the document again only where it or its files'
 * names changed; a scene that changes its background or its picks alone is drawn with no file read again.
 */
export interface MoleculeScene {
  document: Record<string, unknown>;
  /** Each name the document holds, by the address, relative to the page, the view reads it from. */
  files: Record<string, string>;
  /** `#rrggbb`, or `theme`, the page's plot canvas, which follows the theme. */
  background: string;
  topics: string[];
  /** The residues drawn selected, each `<chain>:<number><insertion code>`, as `A:57`. */
  picked?: string[];
  /** The bar under the canvas: its title, its ends' texts and its colours from low to high, each `#rrggbb`. */
  bar?: { title: string; low: string; high: string; stops: string[] } | null;
  /**
   * Toggle buttons of the molecule's strip, each drawn pressed where `on`, as the strip's own `icon`, `subunit` or
   * `clip`, or as its label where it names none.
   */
  switches?: { id: string; label: string; on: boolean; icon?: string | null }[] | null;
  /** A key beside the bar: each text in its colour, `#rrggbb`. */
  keys?: { text: string; colour: string }[] | null;
  /** A residue clicked sends `{...context, key}` to `pick`; a switch pressed `{...context, id, on}` to `switch`. */
  writes?: { pick?: string; switch?: string };
  context?: Record<string, string>;
  /**
   * The view keeps its camera while this, and the `camera` node the document places, are unchanged, and stands
   * where the document says once either changes; the files' names where absent.
   */
  framing?: string | null;
  /** The structure's ends along z in Å, cis the high, which *Top (cis)* and *Bottom (trans)* look along. */
  axis?: [number, number] | null;
  /** A sentence shown in place of the canvas, where there is no structure to draw. */
  empty?: string | null;
  /** The button under `empty`, which leads to what is missing; absent for none. */
  next?: NextAction | null;
  /**
   * Where `empty` stands, a file dropped on it is sent to `write` as the part `file`, beside `context`; `accepts`
   * names the suffixes of the files it takes.
   */
  drop?: { write: string; context: Record<string, string>; accepts: string[] } | null;
}

/** What a chip that sets a switch of the case says of the switch, as a form's field would. */
export interface TermSwitch {
  /** The switch's case path, by which `app:show-field` finds the chip. */
  field: string;
  on: boolean;
  changed: "value" | "override" | null;
  /** Whether a reset stands beside the chip: `field` sent to the scene's `writes.set` with `reset`. */
  resets: boolean;
  help: string | null;
  /** Sentences in sight under the chips. */
  notes: string[];
  /** Whether the value is refused, and how. */
  tone: "blocks" | "preview" | null;
}

/** One term's chip on the equations: whether the term is in force, why not, and what a press does. */
export interface EquationTerm {
  name: string;
  /** `fixed` is a term that nothing switches: its place, in a block or not, says whether it is in force. */
  state: "on" | "off" | "fixed";
  /** Why the term is out of force or fixed; null while it is on. */
  why: string | null;
  /** Whether an analytic case verifies the term. */
  verified: boolean;
  /** The term's place in its block's `marked` equation; null for the block's own term and for one with no place. */
  mark: number | null;
  /** What a press sends to the scene's `writes.set`, beside the scene's `context`. */
  write: { field: string; value: boolean | string[] | null } | null;
  /** The field a press leads to, by `app:show-field`. */
  leads: { item: string; field: string; label: string } | null;
  /** The switch that the chip sets, for a term with one of its own; null for any other. */
  switch: TermSwitch | null;
}

/** A term that is not in force, or that the model lacks, as the column of terms to add shows it. */
export interface TermOffer {
  term: EquationTerm;
  /** The equation the term writes, or the part it adds to another. */
  latex: string;
  /** A sentence that names the equations the term adds to; empty where the model has none of them. */
  goes: string;
  /** `nanopnp`, or the package that registered the term, with its version. */
  package: string;
  /** Whether the button takes the term off the model's list, which names it though the model cannot solve it. */
  drops?: boolean;
}

/** One equation: its LaTeX, the symbols it defines and the notes under it. */
export interface EquationBlock {
  id: string;
  title: string;
  /** Empty for an equation that the model does not solve; a note then says why. */
  latex: string;
  defines: string[];
  /** Sentences, each with its mathematics between `$` signs. */
  notes: string[];
  /** The names of the block's terms, its own and the parts joined to it, that no analytic case verifies. */
  unverified?: string[];
  /** The equation with the place of each part that joins it in `\htmlData{term=<mark>}{…}`. */
  marked?: string;
  /** The chips of the block's terms, its own first. */
  terms?: EquationTerm[];
  /** The chips of the switches set at the equation that are no single term's of it. */
  switches?: EquationTerm[];
}

/**
 * The equations' blocks and the terms that can be added, then their lists and tables, each cell a sentence with its
 * mathematics between `$` signs.
 */
export interface EquationsScene {
  blocks: EquationBlock[];
  topics: string[];
  lists: { title: string; items: string[] }[];
  tables: { id: string; title: string; columns: string[]; rows: string[][] }[];
  /** The terms that can be added, each package's together. */
  offers?: TermOffer[];
  /** The write a chip pressed is sent to, with `context` and what the chip writes. */
  writes?: { set?: string | null };
  context?: Record<string, string>;
}

/**
 * A table alone, which `views:table` draws in a named, scrolling region: each cell a sentence with its
 * mathematics between `$` signs, every number the server's text, a cell with no `$` drawn as text. A table with
 * no row shows its first note.
 */
export interface TableScene {
  title: string;
  columns: string[];
  /** Whether the columns share the view's width, all in sight, a longer text cut with an ellipsis. */
  fit?: boolean;
  rows: string[][];
  notes: string[];
  topics: string[];
  /** Each row's key, null for a row that picks nothing: a keyed row picked by a click or Enter is written. */
  keys?: (string | null)[];
  /** The keys of the rows drawn picked; the first is scrolled into view. */
  picked?: string[];
  /** A box in the table's strip whose words keep the rows that hold each, with "n of N rows". */
  filter?: boolean;
  /**
   * A row picked sends `{...context, key}` to `pick`, `<plugin>/<name>`; a number cell's text typed sends
   * `{...context, key, field, value}` to `edit`, `value` the text as typed; text pasted on the table, out of a cell's
   * box, by Ctrl+V sends `{...context, text}` to `paste`; a row's button that shows or hides its own rows sends
   * `{...context, key, open}` to `fold`.
   */
  writes?: TableWrites;
  context?: Record<string, string>;
  /**
   * Each row's group, null for a row in none: a header row stands over the first row of each run of a group, and
   * a row's head that starts with its group and a dot shows the rest, its copy and tooltip the whole. The filter
   * keeps a header while one of its rows holds the words.
   */
  groups?: (string | null)[] | null;
  /** Each row's head's tooltip, null for none. */
  tips?: (string | null)[] | null;
  /** Each row's cells' numbers, null for a cell that holds none: a column's head sorts its rows by them. */
  values?: (number | null)[][] | null;
  /**
   * Each row's cells' fields, null for a cell drawn as text: a keyed row's cell that names one holds a box of its
   * text, which Enter, or leaving it changed, writes to `writes.edit`, and Escape gives back as read.
   */
  edits?: (string | null)[][] | null;
  /**
   * Each row's column whose cell ends in ", out of date", null for a row current: the words are drawn as a mark in the
   * warning's colour, with the row's tip as its tooltip, and stay in the cell's text and in the copies.
   */
  outdated?: (number | null)[] | null;
  /** Each row's level: 1 for a row under the nearest row of level 0 before it, in that row's group. */
  levels?: (0 | 1)[] | null;
  /**
   * Whether each row's own rows are shown, null for a row with no button: its button sends
   * `{...context, key, open}` to `writes.fold`, and the next read holds the rows under it or not.
   */
  opens?: (boolean | null)[] | null;
  /** The least time in ms between two reads that the topics ask for, the last never dropped; absent for none. */
  pace_ms?: number | null;
  /** What makes the results shown out of date, said in one line over the view; absent where nothing does. */
  stale?: string | null;
  /** The button under the first note where nothing is drawn, which leads to what is missing; absent for none. */
  next?: NextAction | null;
}
