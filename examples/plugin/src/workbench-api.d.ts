// The interface the workbench hands to a plugin, version 0 until nanopnp's v1.0: all a plugin's source
// may depend on besides its own libraries. A plugin is an ES module whose default export is a `Plugin`;
// it builds inside the element it is given with whatever tools its author likes.
//
// Declarations only: a plugin imports this file with `import type`, so nothing of the host is bundled
// into it. The built workbench carries a copy beside its page, `workbench-api.d.ts`.

/** A read's parameters, sent as the query of its address. */
export type Parameters = Record<string, string | number | boolean>;

/** How an upload goes: `progress` hears the share sent, from 0 to 1, and `signal` cancels it, writing nothing. */
export interface Sending {
  progress?(sent: number): void;
  signal?: AbortSignal;
}

/**
 * One named array of a binary read, its values in a typed array of its dtype. `key` is a digest of its dtype, shape
 * and bytes.
 */
export interface NamedArray {
  name: string;
  dtype: "float64" | "float32" | "int64" | "int32" | "uint32" | "uint8";
  shape: number[];
  key: string;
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

/**
 * A value of a field: a number, a text, a choice's value or a toggle's state; a range's `[low, high]`; a multiple
 * choice's values ticked.
 */
export type Value = number | string | boolean | number[] | string[];

/**
 * One value the host's form draws: a number with its unit, a text, a choice, a toggle or a file, with
 * its default, its changed mark, its reset and its refusal. `set` gets the value the user committed; a
 * `set` that rejects with `{ refusal }` shows the refusal at the field. A served tool's fields come
 * from its read, with no functions: the host sends each value and reset through the tool's write.
 */
export interface Field {
  /** The field's id; a served tool's is its case path, which `app:show-field` focuses. */
  id: string;
  label: string;
  /**
   * A `file` is drawn as the file's name, with *Browse…*, the frame's folder browser, and *From this computer…*,
   * the system's picker: a served tool's write takes `{field, value}`, a path on the workbench's computer, or
   * `{field, file}`, the chosen file sent as a part of the write, of any size, which its Python side is handed as
   * an `Upload`. The field shows the part sent and *Cancel*.
   *
   * A `slider` is a number between `min` and `max`, its value written beside it and sent once it is let go; a
   * `range` the two numbers `[low, high]` between them, each a thumb of its own; a `multi` the values of its
   * `choices` ticked, sent at each tick; a `code` a text of several lines in a fixed-width box of `lines` rows,
   * where Tab moves on, sent on leaving it; and a `colour` its `#rrggbb`, typed or shown on its swatch.
   */
  kind: "number" | "text" | "choice" | "toggle" | "file" | "slider" | "range" | "multi" | "code" | "colour";
  /** A file's suffixes, as `.pdb`, the browser lists; it lists every file where absent. */
  accepts?: string[];
  /** The folder on the workbench's computer the browser opens in; the project's where absent. */
  folder?: string;
  /** The value, or null where it is unset: an unset number is drawn empty. */
  value: Value | null;
  /** The unit a number is in, drawn beside it, for example `nm` or `mol/L`. */
  unit?: string;
  /**
   * The unit a number typed alone is read in, as `mol/m^3`: the host writes it after the number it sends, and in a
   * `text` box after each number of a list. Absent where `set` reads a bare number in the field's own unit.
   */
  reads?: string;
  /** Whether a `text` holds a list of values, as `-0.05, 0.05`: its box wraps a long one onto more lines. */
  lists?: boolean;
  /** A choice's values, each with its label, and with why it cannot be chosen where it cannot. */
  choices?: { value: string; label: string; held?: string }[];
  /** Whether a choice is found by typing: a box that filters its choices as the user types, in place of a list. */
  search?: boolean;
  default?: Value;
  /** `value` where it is away from its default, `override` where it overrides a model's. */
  changed?: "value" | "override";
  /** Why the value is refused, shown at the field; null or absent where it is not. */
  refusal?: string | null;
  /** `blocks` where the refusal stops a build, `preview` where it only warns; `blocks` where absent. */
  tone?: "blocks" | "preview";
  /** What the field does, in a sentence or two, which the host shows in a box behind an (i) symbol by its name. */
  help?: string;
  /** The ids of the glossary's terms the help uses: the first word of the help that starts with each is marked. */
  terms?: string[];
  /**
   * The id of the glossary's term that the label names: the box behind the (i) symbol holds its meaning after the help,
   * and a link to its page of the documentation where it has one. The label then has the symbol without a `help` too.
   */
  term?: string;
  /**
   * One sentence in sight under the box: a value, as what an empty box stands for or the largest it takes, its
   * mathematics between `$` signs. What explains the field is its `help`.
   */
  hint?: string;
  /** Why the field cannot be changed now: the host draws it disabled, with the reason under it. */
  held?: string;
  /** One sentence beside the field, set aside with the outlined diamond, as a value not applied. */
  aside?: string;
  step?: number;
  digits?: number;
  /** A slider's or a range's ends, which it needs. */
  min?: number;
  max?: number;
  /** The rows a code box shows; 6 where absent. */
  lines?: number;
  /** The columns a multiple choice's boxes stand in, 1 where absent; 2 stand as one in a narrow pane. */
  columns?: 1 | 2;
  /**
   * Take the value the user committed; a served tool's field has none, and its write takes it. A number is the text
   * typed, as `1e-6` or `100 mM`, with `reads` after a number typed alone, and null where its box is emptied: a
   * served tool's library reads it.
   */
  set?(value: Value | null): void | Promise<void>;
  /** Take the value back to its default; the host offers a reset where it is given. */
  reset?(): void | Promise<void>;
  /**
   * Take a file of this computer, sent as it is, `sending` hearing its progress and able to cancel it; a served
   * tool's field has none, and its write takes it.
   */
  send?(file: File, sending?: Sending): void | Promise<void>;
}

/** A button of a note, a row or a section. A served tool's action has no `run`: its write takes `{action: id}`. */
export interface Action {
  id: string;
  label: string;
  /** The button drawn as one of the host's icons, `label` its name and its tooltip: a cross or a bin. */
  icon?: "remove" | "delete";
  /** One of the host's icons drawn before `label`, which stays: a code sign or a notebook and pen. */
  symbol?: "python" | "notebook";
  /** The form's main action, drawn in the accent. */
  primary?: boolean;
  /** Drawn plain beside the form's main action, in the properties pane's footer; a form names one at most. */
  beside?: boolean;
  /** Why the action cannot run now: the host draws it disabled, with the reason under it. */
  held?: string;
  /** A case path of the form's item: the host draws the action as a link; a served tool's shows that field, focused. */
  field?: string;
  /** A question the host asks first, in its dialog: the action runs only where the user confirms it. */
  confirm?: string;
  run?(): void | Promise<void>;
}

/**
 * A note the form shows above its fields: its tone, its title, its sentences, a list and its actions. A note
 * marked `verdict` is the answer of the tool's checks, shown in the properties pane's footer beside the tool's
 * main action; `ok` is the tone of checks passed.
 */
export interface Note {
  id: string;
  tone: "info" | "ok" | "warning" | "error";
  verdict?: boolean;
  title?: string;
  /** Sentences, each with its mathematics between `$` signs. */
  lines: string[];
  list?: string[];
  /** The ids of the glossary's terms its sentences use: the first word of a sentence that starts with each is marked. */
  terms?: string[];
  actions?: Action[];
  /** Sentences shown folded under *Details*, one click away, as a library's full message beside the note's words. */
  detail?: string[];
  /** Where true, the pane does not say the note as it changes, as a count that moves with each step of a run. */
  quiet?: boolean;
}

/** One row of a table: its label and lines, its own fields, whether it is pressed, and its actions. */
export interface Row {
  id: string;
  /** A sentence, its mathematics between `$` signs. */
  label: string;
  lines?: string[];
  fields: Field[];
  /**
   * Where given, the row is a toggle: the host draws its label as a button, pressed where true, that runs its first
   * action, as a row that stands for what is picked.
   */
  pressed?: boolean;
  actions?: Action[];
  /**
   * The group the row stands in: a header that folds its rows away and shows them again stands over each run of
   * rows of one group, and a field's link unfolds it. A row in none where absent.
   */
  group?: string | null;
  /**
   * Whether the row is one line that opens in place: its switch, its swatch, its label with its lines and a
   * chevron, which shows its fields under it, one under another, and its actions. The host keeps which rows are
   * open, and a field's link opens its row.
   */
  folds?: boolean;
  /** The colours of a folding row's square, a stripe each: an empty square for none, no square where absent. */
  swatch?: string[];
  /** A folding row's switch, a `toggle` drawn in its line: whether what the row stands for is shown. */
  shown?: Field;
}

/** A table the form draws as one box of rows, its columns' heads above them. */
export interface Table {
  id: string;
  title?: string;
  columns: string[];
  rows: Row[];
  /** What the table says where it has no rows. */
  empty?: string;
  /** The button drawn under `empty`, which leads to what is missing. */
  next?: Action;
  /** Where true, the table's title is a button that folds its rows away and shows them again; it opens unfolded. */
  folds?: boolean;
  /** Where true, a table that folds opens folded, its rows' count beside its title. */
  folded?: boolean;
}

/** One section of a form: its title, its notes, its fields, its tables and its actions, in that order. */
export interface Section {
  title?: string;
  notes?: Note[];
  fields: Field[];
  tables?: Table[];
  actions?: Action[];
  /**
   * Where true, the section's title is a button that folds away all but its notes and shows them again; a field's
   * link unfolds it. A held reason its note says is for a reader alone at each field.
   */
  folds?: boolean;
  /** Where true, a section that folds opens folded, its notes shown; it folds again where a read folds it anew. */
  folded?: boolean;
}

/**
 * The host's one form: sections, each with its title. While it is narrower than 400 px, every name stands above its box.
 */
export interface Form {
  sections: Section[];
}

/** A view a tool opens: its kind and its subject. */
export interface ViewRef {
  kind: string;
  subject: Record<string, string>;
  /**
   * Opened newly where the dock has one area and the view area is 640 CSS px wide or more, the view stands in a
   * second area to the right of or under the first; it opens as a tab of the active area where absent, where the
   * dock is split already, or where the view area is narrower. `tab` opens it, newly, as a tab of the area of the view
   * named before it, which stays in front.
   */
  beside?: "right" | "down" | "tab";
  /** The part of the area split for it, above 0 and below 1, that a view opened `right` or `down` takes; half where absent. */
  share?: number;
}

/**
 * What a tool's row in the project tree says of the part the tool builds for the item: `none` where it builds
 * nothing, else its state, which the host draws as a glyph, with a bar along the row's foot while it builds; `stale`
 * is a part built, or a run solved, of values changed since; `word` says it in the row's name and tooltip, `tip` in the
 * tooltip alone, as the reason of a `blocked` tool. A tool that builds nothing is `none` with an empty `word`, which has no
 * mark; `none` with a word is a dash with that word as its reason. `held` is true where the tool's form lets no value of this item be set: an item selected by its own row
 * shows its first tool that is not held.
 */
export interface ToolState {
  state: "none" | "empty" | "building" | "built" | "stale" | "blocked";
  word: string;
  tip?: string | null;
  held?: boolean | null;
}

/**
 * A suite's id, as the suites' bar lists them: the own `molecular`, `meso`, `continuum`, `physics`, `study` and
 * `analysis`, then each installed plugin's, `<plugin>` or `<plugin>-<noun>`, as its Python side declares it.
 */
export type Suite = string;

/**
 * A tool of a suite: the host lists it as a row under each item of its suite's kind in the project tree, and draws
 * its form in the properties pane. A tool's form is its `pane`, or, where it is `served`, what its plugin's read
 * returns: the host calls the read with `item` and `tool`, and the write with `{root, item, tool}` and one of
 * `{field, value}`, `{field, file}`, `{field, reset: true}` and `{action}`; a refusal shows at the field, or for
 * an action in a notice. A write that answers `{select: "<kind>/<name>"}` has the host select that item, as a
 * variant just saved; one that answers `{select, tool: "<plugin>:<noun>"}` has the host run `app:show-tool` with
 * them, which shows that tool's suite and selects its row under the item. The host reads a served form again after
 * its own write and on each of `topics`, and draws what it read once no pointer is down, so that nothing moves
 * between a press and its release.
 *
 * Eight of the host's commands serve a plugin's own view: `app:show-tool` with `{item, tool, entry?}` shows the
 * tool's suite and selects its row under the item; `app:reopen-views` with `{item}`, where that node of the shown
 * suite's tree is selected, selects it again, so that its tool's views open and the node's views it no longer names
 * close; `app:ask` with `{question, label?}` asks the question in the host's dialog, its confirming button named
 * `label`, and resolves true once it is confirmed and false where it is cancelled; `app:dialog` with `{kind, subject?,
 * title, icon?}` shows a view of a registered kind in the host's dialog under its title, one of the host's icons
 * before it where `icon` names one, up to 900 CSS px wide; and
 * `app:dialog-close` closes that dialog, as Escape does. `app:new-model` with `{kind}`, and `app:clone-model` and
 * `app:rename-model` with `{item}`, ask for the name in the host's dialog; with `answer: true` they resolve with the
 * item made or renamed, or null where cancelled, and leave showing it to the caller.
 */
export interface Tool {
  /** `<plugin>:<noun>`, for example `example:settings`. */
  id: string;
  suite: Suite;
  title: string;
  /** The case paths the tool's form holds, which a link to a field selects it by. */
  paths?: string[];
  /** The topics whose writes make the host read a served form again. */
  topics?: string[];
  /** The tool's form for the item, `<kind>/<name>`, or for none; the host calls it again after `views.changed`. */
  pane?(item: string | null): Form | Promise<Form>;
  /**
   * The reads and writes of the plugin's Python side, `<plugin>/<name>`, that serve the form. `states`, where
   * given, is called with no `item` and returns, by item `<kind>/<name>`, a `ToolState` by tool id for every item
   * it knows, once a plugin; with `item`, that item's alone. The host reads it again on `topics`.
   * `shown`, where given, is a write the host sends `{root, item, tool}` each time the tool's row is selected, so
   * that views the tools share can follow the tool shown; where the row was selected by `app:show-tool` given an
   * `entry`, as a queue's line does, the next `shown` carries it too, `{root, item, tool, entry}`, the number of the
   * queue's entry.
   */
  served?: { read: string; write: string; states?: string; shown?: string };
  /** The views the tool opens for the item, with their subjects; the first is brought forward. */
  views?(item: string | null): ViewRef[];
}

/**
 * One node of a suite's tree: its id, `<plugin>/<branch>:<id>`, its label, an icon of the host's, the tool whose form
 * and views it shows, a mark and its word, its actions in its menu and its own nodes.
 */
export interface TreeNode {
  id: string;
  label: string;
  /** One of the host's icons by name; the node's branch's where absent. */
  icon?: string;
  /** `<plugin>:<noun>`: the tool whose form the properties pane shows for the node and whose views it opens. */
  tool?: string;
  /** A mark beside the label: `warning`, as a run's deviations, or `blocked`; `word` says it, `count` counts it. */
  mark?: "warning" | "blocked";
  word?: string;
  /** What makes the node's result out of date, drawn as ↻ in amber after the mark; absent where nothing does. */
  stale?: string;
  /** With no mark, how many the node stands for, after its label; none is drawn for null. */
  count?: number | null;
  /** The row's menu: each action is sent to the tree's write as `{root, node, action}`. */
  actions?: Action[];
  nodes?: TreeNode[];
}

/** One branch of a suite's tree: its head, an action its + runs, and its nodes. */
export interface TreeBranch {
  id: string;
  title: string;
  /** The head's +, sent to the tree's write as `{root, node: "<plugin>/<branch>", action}`. */
  add?: Action;
  nodes: TreeNode[];
}

/**
 * A suite's tree, drawn in place of the project's items while the suite is shown. Its read returns
 * `{branches: TreeBranch[], empty: Note | null, closed?: Note | null}`, `empty` shown where no branch holds a node: in
 * the view area while no view is open, the tree giving its title, else in the tree. `closed` is shown in the view area
 * while no view is open and a branch holds a node. The host reads it again on each of `topics`. A node selected shows its tool's
 * form, read with `item` the node's id, and opens its tool's views for the node; no project item is opened. A write
 * that answers `{select: <node id>}` selects that node, and `{select: <item>, tool, suite}` shows `suite` and selects
 * that project item and its tool; a node the read no longer lists closes its views.
 */
export interface Tree {
  suite: Suite;
  read: string;
  write: string;
  topics: string[];
  /**
   * Lay out the suite's views where its arrangement is empty: the first time the suite is shown, and after the
   * layout's reset, in place of its tools' views for none. It may open views, move them with `workspace:split-right`
   * and `workspace:split-down`, and fold or size the side panes with `app:toggle-rail` and `app:toggle-properties`
   * given `{folded, px}`: `folded` true or false, and `px` a width, held within the pane's limits. `shown` says whether
   * the suite is still the one shown: a layout that waited for a read asks it before it opens a view or selects an
   * item, which would else land in another suite or bring the user back.
   */
  layOut?(shown: () => boolean): void | Promise<void>;
  /**
   * Other layouts of the suite, each one command away while the suite is shown: the host registers
   * `<plugin>:lay-out-<id>`, labelled `Lay out as <label>`, in the palette and the View menu. Run, it asks first as
   * *Reset layout* does, closes the suite's views and runs `layOut`, which may do what the tree's `layOut` may.
   */
  layouts?: TreeLayout[];
}

/** A layout a suite's tree offers by command (`Tree.layouts`). */
export interface TreeLayout {
  /** The command's verb: `lay-out-<id>`. */
  id: string;
  /** The layout's name, as `Lay out as <label>` names its command. */
  label: string;
  layOut(shown: () => boolean): void | Promise<void>;
}

/**
 * A tab of the bottom panel, listed after the frame's own four while its suite is shown, or in every suite where it
 * names none. Its panel shows a view of a registered kind, mounted while the tab is shown, as a table of Analysis's
 * is; a tab saved that the shown suite does not list opens the queue. The host's hidden command `app:show-bottom`,
 * given `{tab}`, its id, opens the panel on it, as the console's `console:show` does.
 */
export interface BottomTab {
  /** `<plugin>:<noun>`, for example `example:counts`; the frame saves the tab shown by it. */
  id: string;
  title: string;
  /** The suite whose tab it is; every suite's where absent. */
  suite?: Suite;
  /** The view the tab's panel shows: a kind any plugin registered, and its subject. */
  view: { kind: string; subject?: Record<string, string> };
}

/** A canvas of a view and its drawing as shown, a PNG's data address, for the window's picture. */
export interface Drawing {
  canvas: HTMLCanvasElement;
  image: string;
}

/** What a mounted view gives back. The host calls these; each is optional but `dispose`. */
export interface ViewHandle {
  /** The view's box changed, or it was shown again after being hidden. */
  resize?(): void;
  /**
   * Numbers the measures read, for example a renderer's `{ frames, contextLost }`. The measures read it on every
   * poll, so it holds only what is cheap to find and small to pass.
   */
  probe?(): Record<string, unknown>;
  /** The measures too costly for `probe`, by name, each found afresh when the measures ask for it by name. */
  measures?: Record<string, () => unknown>;
  /** The values the properties pane shows, as one form, while this view is active; none where absent. */
  properties?(): Form;
  /**
   * The view's canvases whose drawing a copy of the page cannot read, as a WebGL canvas that keeps no drawing
   * buffer, each drawn once now and read in the same task. The window's picture draws each at its canvas's box.
   */
  drawings?(): Drawing[];
  /**
   * Give up the view's graphics memory, its WebGL context, while it is hidden. A view that has `rest` is a graphics
   * view: the workbench keeps at most 8 awake, and past that the hidden one shown longest ago rests, never one that is
   * shown. A view that rests goes on hearing its topics and the theme: it holds the newest scene and draws nothing.
   */
  rest?(): void;
  /**
   * The view is shown: draw what is held, with the camera as it was and no read. It is called whenever the view is
   * shown, moved or resized, before `resize`, so it does nothing to a view that is awake.
   */
  wake?(): void;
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
  /** The title bar's menu that lists the command, after the menu's own commands and a separator. */
  menu?: "file" | "edit" | "view" | "go" | "help";
  /**
   * The kinds of item, as `molecular` or `<plugin>:<noun>`, whose rows in the project tree list the command in their
   * menu, after the host's own; run there, it is given `{item}`, the row's `<kind>/<name>`. The menu opens by its
   * button, a right-click on the row, and Shift+F10.
   */
  items?: string[];
  /** Whether the command applies now; absent means always. */
  enabled?(): boolean;
  /** Kept out of the command palette, as a command run by a button or a key alone is. */
  hidden?: boolean;
  /**
   * Its chords are left to a box that takes typed text while it has the focus and holds text typed since it took it and
   * not yet committed, as Ctrl+Z undoes the box's own text there and the workbench's last edit elsewhere.
   */
  outsideText?: boolean;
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
    /**
     * Call a read that returns arrays. With `held`, an answer the caller holds, the server sends no array of it again:
     * the new answer's array then has the same `values` object.
     */
    arrays(name: string, parameters?: Parameters, held?: Arrays): Promise<Arrays>;
    /** Call a write, its values as the body. */
    write<T>(name: string, values?: Record<string, unknown>): Promise<T>;
    /**
     * Call a write with files of this computer, each sent as it is, of any size, as a part named by its key; the
     * Python side is handed each as an `Upload` beside `values`. `sending` hears the share sent and cancels it,
     * which writes nothing and rejects with an `AbortError`.
     */
    upload<T>(
      name: string,
      values: Record<string, unknown>,
      files: Record<string, File>,
      sending?: Sending,
    ): Promise<T>;
    /** Listen for a write's topic; returns the function that stops listening. */
    on(topic: string, listener: () => void): () => void;
    /**
     * How many writes' topics the page has heard. A read whose answer names the topics it listens on misses
     * a write made while it was in flight: where the count moved over the read, it reads again.
     */
    heard(): number;
    /**
     * Listen for the messages a plugin's Python side sends on `channel`, `<plugin>:<name>`, as a job's
     * `send` does, each its JSON data; returns the function that stops listening. A message sent while the
     * events were lost is not sent again, and a page too slow to read them misses some.
     */
    stream(channel: string, listener: (data: unknown) => void): () => void;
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
    /** Show the reason a view's read was refused in its panel, or clear it with null; a closed view's is dropped. */
    refused(viewId: string, reason: string | null): void;
    /** Name an open view anew: its tab and its panel take `title` in place of its kind's `title(context)`. */
    retitle(viewId: string, title: string): void;
  };
  commands: {
    register(command: Command): void;
    execute(id: string, args?: Record<string, unknown>): Promise<unknown>;
    list(): { id: string; label: string; keys: string[] }[];
  };
  state: {
    /**
     * The plugin's own value under `key` for the project open, kept for the browser tab: a tab that opens a project in
     * another folder finds none there, though the two name their items alike.
     */
    get(key: string): unknown;
    set(key: string, value: unknown): void;
    /** The plugin's own values for every project the browser tab opens, as a preference of its views. */
    shared: {
      get(key: string): unknown;
      set(key: string, value: unknown): void;
    };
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
  trees: {
    /** Draw a served tree in place of the project's items while its suite is shown. */
    register(tree: Tree): void;
  };
  bottom: {
    /** Add a tab to the bottom panel, after the frame's four: see `BottomTab`. */
    register(tab: BottomTab): void;
  };
  bus: {
    /**
     * Tell the page's listeners of `topic`, one of the plugin's own, `<plugin>:<name>`, the value; it goes to no
     * server and is kept nowhere, so that a listener added later hears only the values published after it.
     */
    publish(topic: string, value: unknown): void;
    /** Listen for a topic of any plugin's; returns the function that stops listening. */
    on(topic: string, listener: (value: unknown) => void): () => void;
  };
  settings: {
    /**
     * A setting's value, by its id: a plugin's own `<plugin>.<name>`, as its Python side declares it, or the
     * workbench's; its default where the user set none, and undefined for an id no setting has.
     */
    get(id: string): unknown;
    /** Listen for the settings changed; returns the function that stops listening. */
    on(listener: () => void): () => void;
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
  /**
   * Set `latex` with the host's KaTeX, as HTML and MathML, inline or as a `display` block; KaTeX loads at the
   * first call. A formula KaTeX cannot read is drawn as its source, marked as an error.
   */
  math(latex: string, display?: boolean): Promise<HTMLElement>;
  /**
   * A picture of the window as shown, a PNG at the screen's pixels per CSS pixel: the page copied, each shown view's
   * `drawings` at their canvases' boxes. A view whose `drawings` throws is copied as the page draws it.
   */
  picture(): Promise<Blob>;
}

export interface Plugin {
  name: string;
  /** The `WorkbenchApi.version` it was written for; the host refuses a plugin it cannot serve. */
  api: 0;
  activate(workbench: WorkbenchApi): void | Promise<void>;
}
