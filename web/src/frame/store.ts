// The frame's store: what the frame's plugin on the server reads, kept here and read again when a write
// names its topic. The page polls nothing: it reads once at the start, after each topic, and once the writes' events
// are heard again after their stream was lost. Of two reads of one name, the later one's answer is kept once it comes.

import { useSyncExternalStore } from "react";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { Refused, server } from "../platform/server";
import type { Accent } from "../platform/state";
import { reasonOf } from "../platform/words";
import type { Sending } from "../workbench-api";
import type { RequestsView } from "./asked";
import type { AssistantState, KeptList, Seen, Showing, Talk, Unheard } from "./assistant/held";

export interface Item {
  name: string;
  changed: boolean;
  refused: boolean;
}

export interface ProjectView {
  name: string | null;
  root: string | null;
  version: string;
  items: Record<string, Item[]>;
  current: string | null;
  recent: string[];
  /** The mark of a project the server made; absent where it only opened it. */
  made?: string;
}

export interface Problem {
  item: string | null;
  path: string | null;
  message: string;
  suite: string | null;
  /** The path's field as the forms label it; null where the problem names no path. */
  label: string | null;
  /** The item whose form holds the path: for a study's problem on a model's path, that model. */
  target: string | null;
  /** The tool whose form holds the path, where the path alone does not say so. */
  tool: string | null;
}

export interface Change {
  path: string;
  kind: "value" | "override";
  owner: string;
  value: string;
  default: string;
  /** The path's field as the forms label it. */
  label: string;
  /** The item whose form holds the value: for a study's value its model sets, that model. */
  target: string;
  /** The tool whose form holds the path, where the path alone does not say so. */
  tool: string | null;
}

export interface ChangedItem {
  item: string;
  changes: Change[] | null;
}

export interface Entry {
  number: number;
  label: string;
  status: string;
  /** Why a failed entry ended: a check `refused` it, a `fault`, or it was `dropped`; null for any other. */
  cause: "refused" | "fault" | "dropped" | null;
  suite: string;
  study: string;
  progress: string;
  /** When the log last said something of it, in seconds since the epoch. */
  time: number | null;
  /** The project item it builds or runs, `<kind>/<name>`; empty where it names none. */
  item: string;
  /** A finished run's folder, relative to the project's; empty where it has none. */
  result: string;
  /** The tool, `<plugin>:<noun>`, the entry's line opens under its item; empty where the line selects the item alone. */
  tool: string;
  /** A running run's rung, of its rungs; null where it reports none, as a build does. */
  steps?: { done: number; of: number } | null;
  /** Whether *Retry* can queue the failed entry's work again. */
  again?: boolean;
  /** Whether it is a plugin's job, whose label the frame shows as the plugin wrote it. */
  job?: boolean;
}

export interface QueueView {
  entries: Entry[];
  status: string;
}

export interface Line {
  number: number;
  time: number;
  entry: number | null;
  text: string;
  /** Whether its entry is a plugin's job, whose label the line shows as the plugin wrote it. */
  job?: boolean;
}

export interface SettingView {
  id: string;
  section: string;
  section_title: string;
  title: string;
  description: string;
  scope: "user" | "project" | "both";
  applies: string;
  default: unknown;
  value: unknown;
  source: "user" | "project" | "default";
  choices: Record<string, string> | null;
  /** The ids of the glossary's terms its description uses, each marked where it reads. */
  terms: string[];
  /** The words the settings' search and the palette find it by, besides its title and description. */
  keywords: string[];
  /** The unit at the right of a number's box; null where it has none. */
  unit: string | null;
  /** A warning, or what an empty box stands for, kept in sight; null where it has none. */
  hint: string | null;
  /** Why the page cannot change it now, as a value the environment gives; null where it can. */
  held: string | null;
}

/** One colour of the theme chosen: its token, its title in the settings and its value, `#rrggbb`. */
export interface ColourView {
  token: string;
  title: string;
  value: string;
}

/** The theme chosen, null where the page follows the system's or the theme is gone. */
export interface ThemeView {
  name: string;
  base: "light" | "dark";
  /** The accent the page draws with it: `violet` where a theme of the user's own sets one itself. */
  accent: Accent;
  /** Whether it is the user's own, whose colours the settings edit. */
  editable: boolean;
  /** The rule that sets a user's theme's colours on the root; empty for a shipped theme. */
  css: string;
  colours: ColourView[];
}

export interface GlossaryTerm {
  id: string;
  name: string;
  meaning: string;
  /** The documentation's section on it, under the site's own address; absent where it has none. */
  page?: string;
}

export interface FrameSizes {
  rail_px: number;
  bottom_px: number;
  properties_px: number;
  rail_folded: boolean;
  properties_folded: boolean;
  bottom_folded: boolean;
  /** *Focus*: the tree, the properties and the bottom panel folded together, each fold kept for its end. */
  focus: boolean;
  /** The frame's "queue", "log", "problems" or "changes", or a plugin's tab, `<plugin>:<noun>`. */
  bottom_tab: string;
  /** The assistant's column, folded until the user opens it. */
  assistant_px: number;
  assistant_open: boolean;
}

/**
 * How much room the window's width leaves the assistant's column (WB-103): `wide` for every pane beside it, `narrow`
 * where the properties fold for it, and `tight` where the tree folds too once the user unfolds the properties.
 */
export type Room = "wide" | "narrow" | "tight";

export type Dialog =
  | null
  | "settings"
  | "palette"
  | "help"
  | "open-project"
  | "new-project"
  | "new-study"
  | "new-model"
  | "clone-model"
  | "clone-study"
  | "rename-model"
  | "import-case"
  | "export"
  | "requests"
  | "quit"
  | "confirm"
  | "file"
  | "view";

/** What came of an answer to a request: in words, whether as a refusal, and a link that runs a command. */
export interface Said {
  text: string;
  refused?: boolean;
  link?: { label: string; command: string };
}

/** The question a `confirm` dialog puts before an action that changes the project on disk (WCAG 2.2 3.3.4). */
export interface Asking {
  title: string;
  text: string;
  /** The confirming button's word, as `Reset`. */
  action: string;
  run: () => void | Promise<void>;
  /** Whether the caller asked already, so that the action runs at once. */
  asked?: boolean;
  /** Called where the question is cancelled, so that a caller waiting on the answer hears it. */
  cancel?: () => void;
  /** Whether it is asked whatever the setting `confirm` says, as before a model is deleted. */
  always?: boolean;
  /** Whether the confirming button is drawn as dangerous, as before every stored result is deleted. */
  danger?: boolean;
}

/** What the `file` dialog chooses for a form's file field: its label, its suffixes, its folder and what takes the path. */
export interface Choosing {
  label: string;
  accepts?: string[];
  folder?: string;
  choose: (path: string) => void;
}

/** The view the `view` dialog shows for a plugin (`app:dialog`): its kind, its subject, the dialog's title and an icon. */
export interface Viewing {
  kind: string;
  subject: Record<string, string>;
  title: string;
  /** The host's icon drawn before the title, by name; empty for none. */
  icon: string;
}

/** A model a study names: its item, null for a file outside the project, and how many studies use it, null unknown. */
export interface NamedModel {
  name: string;
  item: string | null;
  fork: boolean;
  users: number | null;
}

/** A study of the project tree, with the model it names of each kind, and whether its charge map is its own pair's. */
export interface StudyRow {
  name: string;
  refused: boolean;
  models: Record<string, NamedModel>;
  paired: boolean;
  runs: number;
  sweep: boolean;
}

/** The project open by study, and the count of its models no study uses; null where it is not known. */
export interface TreeView {
  project: string | null;
  studies: StudyRow[];
  unused: number | null;
}

/** What the run records say: the studies and the finished runs an edit of each model reaches, and each study's own. */
export interface MarksView {
  models: Record<string, { studies: string[]; runs: number }>;
  studies: Record<string, { stale: number; headline: string | null; tip: string }>;
}

/** Where the tab stands: the suite shown, the study unfolded, the item selected, its form's tool and the view in front. */
export interface Place {
  suite: string;
  study: string | null;
  item: string | null;
  tool: string | null;
  /** The active view's id; null where the suite shows none. */
  view: string | null;
}

/** The project's history: the label of the step an undo would set back and of the one a redo would put back. */
export interface HistoryView {
  undo: string | null;
  redo: string | null;
}

/** Where the control of a step of the guided route stands, as the server's `RouteTarget`. */
export interface RouteTarget {
  item: string;
  tool: string;
  field: string | null;
  action: string | null;
  panel: string | null;
  run: string | null;
}

/** A step of the guided route: what its card says, whether it is done, and why *Next* waits, with what leads there. */
export interface RouteStep {
  id: string;
  title: string;
  lines: string[];
  target: RouteTarget;
  done: boolean;
  held: string | null;
  link: { label: string; command: string | null; args: Record<string, string> | null } | null;
}

/** The guided route over one study: its steps in their order, and the first one not done, `at`. */
export interface RouteView {
  study: string | null;
  at: string;
  steps: RouteStep[];
}

/** A first study under way: a file sent, with its share and what cancels it, or the study made of a structure. */
export interface FirstWork {
  text: string;
  sent: number | null;
  stop?: AbortController;
}

export interface FrameState {
  project: ProjectView | null;
  problems: Problem[];
  changes: ChangedItem[];
  queue: QueueView;
  /** The requests of an assistant and their budget; null before the first read. */
  requests: RequestsView | null;
  /** Why the last read of them failed; null where it did not. */
  unread: string | null;
  /** What the dialog of the requests says of the last answer given in it. */
  said: Said | null;
  /** The assistant's service, its switch and what runs or waits; null before the first read. */
  assistant: AssistantState | null;
  /** The conversation that the user's next words go on with; null before it is read. */
  talk: Talk | null;
  /** Why either of the two was not read. */
  unheard: Unheard;
  /** The kept conversations, and the one that the column shows of them. */
  kept: KeptList | null;
  page: Talk | null;
  /** Which page the assistant's column shows. */
  showing: Showing;
  /** Set as the settings open on the assistant's service, or on the box of its key; null for any other opening. */
  setup: "service" | "key" | null;
  /** How much of the current conversation the open column last showed, kept by the tab; null before the first read. */
  seen: Seen | null;
  /** What the user has written to the assistant and not sent, which stays as the column folds. */
  draft: string;
  log: Line[];
  settings: SettingView[];
  theme: ThemeView | null;
  glossary: GlossaryTerm[];
  history: HistoryView;
  frame: FrameSizes;
  room: Room;
  /** Whether the user unfolded the properties beside the assistant's column in a narrow window: never saved. */
  besideAssistant: boolean;
  suite: string;
  /** The tool selected in the tree under the selected item, by its id; null for the item's first tool. */
  tool: string | null;
  /** The project by study, as the tree draws it; null before the first read. */
  tree: TreeView | null;
  marks: MarksView;
  /** The study the tree unfolds; null where the user folded it, or the project holds none. */
  study: string | null;
  /** The tool last shown for each item, by item, which the item's own row shows again. */
  shown: Record<string, string>;
  /** The places *Back* returns to, the last the one before this. */
  trail: Place[];
  /** Whether the tree and the form show the changed values alone (WB-36). */
  changedOnly: boolean;
  /** Whether a pick folded the tree to its head, where the frame stands in one column: the page's own, never saved. */
  treeFolded: boolean;
  dialog: Dialog;
  /** Whether this tab shows the guided route over the workbench. */
  route: boolean;
  /** The first study under way, and why the last one asked for was not made. */
  first: { work: FirstWork | null; refusal: string | null };
  /** The question the `confirm` dialog shows. */
  asking: Asking | null;
  /** The file field the `file` dialog chooses for. */
  choosing: Choosing | null;
  /** Who waits for the item the naming dialog makes, null where it is cancelled; null where the frame selects it. */
  naming: ((item: string | null) => void) | null;
  /** The view the `view` dialog shows. */
  viewing: Viewing | null;
  /**
   * The settings' search, the palette's text, the help's section and term (`glossary#<id>`), the kind of model *New
   * model* makes, the model, `<kind>/<name>`, that *Clone* or *Rename* names, the study *Clone study* copies, or the
   * request of an assistant that *Details…* shows.
   */
  opening: string;
}

/** The frame's defaults: Wireframe A's tree and properties at 1280 px (WB-103). */
export const FRAME_DEFAULTS: FrameSizes = {
  rail_px: 188,
  bottom_px: 280,
  properties_px: 230,
  rail_folded: false,
  properties_folded: false,
  bottom_folded: true,
  focus: false,
  bottom_tab: "queue",
  assistant_px: 316,
  assistant_open: false,
};

/** The window's widths under which the properties fold for the assistant, and between which the tree may (WB-103). */
const NARROW_PX = 1360;
const TIGHT_PX = [960, 1124] as const;

const roomOf = (width: number): Room =>
  width >= TIGHT_PX[0] && width < TIGHT_PX[1] ? "tight" : width < NARROW_PX ? "narrow" : "wide";

/** Which panes are folded as drawn. */
export interface Folds {
  rail: boolean;
  properties: boolean;
  bottom: boolean;
  assistant: boolean;
}

/**
 * Which panes are folded as drawn: each by its own fold, all of them under *Focus*, and in a narrow window the
 * properties, or the tree in their place, while the assistant's column is open. The folds saved stay as they are, so
 * that each pane is as it was once the column closes.
 */
export function folds(frame: FrameSizes): Folds {
  const { room, besideAssistant, project } = current;
  const assistant = !frame.assistant_open || frame.focus || project?.name == null;
  const gives = !assistant && room !== "wide";
  return {
    rail: frame.rail_folded || frame.focus || (gives && besideAssistant && room === "tight"),
    properties: frame.properties_folded || frame.focus || (gives && !besideAssistant),
    bottom: frame.bottom_folded || frame.focus,
    assistant,
  };
}

const OWNER = "frame";
/** The tab's storage key of the restarts' notices still open when a rebuild reloads the page, as a JSON list of texts. */
const RESTART_CARRIED = "nanopnp/workbench/restart-notices";

/**
 * Read a value of the tab's storage, or with `value` write it, or with null remove it. A page whose storage is blocked
 * reads nothing and writes nothing.
 */
function sessionValue(key: string, value?: string | null): string | null {
  try {
    if (value === undefined) return window.sessionStorage.getItem(key);
    if (value === null) window.sessionStorage.removeItem(key);
    else window.sessionStorage.setItem(key, value);
  } catch {
    /* blocked or full: the notice is not carried */
  }
  return null;
}

/** The texts a reload carried, from the tab's storage; a value that is not a list of texts carries none. */
function carriedTexts(value: string | null): string[] {
  if (value === null) return [];
  try {
    const found: unknown = JSON.parse(value);
    return Array.isArray(found) ? found.filter((each): each is string => typeof each === "string") : [];
  } catch {
    return [];
  }
}

/** The frame's writes that act on the project open: each names the project this page laid out, by its folder. */
const PROJECT_WRITES = new Set([
  "setting",
  "workspace",
  "import-case",
  "new-study",
  "first-study",
  "clone-study",
  "delete-study",
  "fork-for-study",
  "export",
  "reset",
  "open-item",
  "new-model",
  "clone-model",
  "rename-model",
  "delete-model",
  "undo",
  "redo",
  "store-clean",
  "clear-deleted",
  "drop",
  "clear-finished",
  "cancel-all",
  "retry",
  "approve-request",
  "decline-request",
  "agent-budget",
]);

// The project this page laid out, by its folder, as the first read of the project found it; undefined before it.
// The server holds one project for every tab, and refuses a project's write from a page that laid out another.
let laidOut: string | null | undefined;
// Its mark, null where the server made no project there: one made since in the same folder has another.
let laidOutMark: string | null = null;

let current: FrameState = {
  project: null,
  problems: [],
  changes: [],
  queue: { entries: [], status: "Queue empty" },
  requests: null,
  unread: null,
  said: null,
  assistant: null,
  talk: null,
  unheard: { assistant: null, talk: null },
  kept: null,
  page: null,
  showing: { page: "talk" },
  setup: null,
  seen: null,
  draft: "",
  log: [],
  settings: [],
  theme: null,
  glossary: [],
  history: { undo: null, redo: null },
  frame: { ...FRAME_DEFAULTS },
  room: roomOf(window.innerWidth),
  besideAssistant: false,
  suite: "molecular",
  tool: null,
  tree: null,
  marks: { models: {}, studies: {} },
  study: null,
  shown: {},
  trail: [],
  changedOnly: false,
  treeFolded: false,
  dialog: null,
  route: false,
  first: { work: null, refusal: null },
  asking: null,
  choosing: null,
  naming: null,
  viewing: null,
  opening: "",
};
const listeners = new Set<() => void>();

function set(patch: Partial<FrameState>): void {
  current = { ...current, ...patch };
  for (const listener of [...listeners]) listener();
}

window.addEventListener("resize", () => {
  const room = roomOf(window.innerWidth);
  if (room !== current.room) set({ room });
});

const read = <T>(name: string, parameters?: Record<string, string | number>): Promise<T> =>
  server.read<T>(OWNER, name, parameters);

// The reads that one key counts, by it, and the count of the newest answer taken: an answer older than the one taken is
// dropped, and one whose later read has not answered is taken, so that a later read failing leaves the newest answer.
const generations = new Map<string, number>();
const taken = new Map<string, number>();

/** Whose read {@link latest} makes, with what parameters, and the key that it counts under, its name by default. */
interface Reading {
  owner?: string;
  parameters?: Record<string, string>;
  key?: string;
}

/** Read `name` and hand its answer to `take`, unless a later read under the same key has answered already. */
export async function latest<T>(name: string, take: (value: T) => void, reading: Reading = {}): Promise<void> {
  const { owner = OWNER, parameters, key = name } = reading;
  const generation = (generations.get(key) ?? 0) + 1;
  generations.set(key, generation);
  let value: T;
  try {
    value = await server.read<T>(owner, name, parameters);
  } catch (error) {
    // What a newer read brought stands, so an older one that fails late says nothing.
    if (generation <= (taken.get(key) ?? 0)) return;
    throw error;
  }
  if (generation <= (taken.get(key) ?? 0)) return;
  taken.set(key, generation);
  take(value);
}

/** What the notice says while the writes' events are not heard. */
const LOST = "Connection lost. Reconnecting…";

/**
 * A queue entry's label in plain words: `Build charged-tube, up to the charge stage`, `Run 3 of charged-tube`. A
 * plugin's job keeps the label its plugin wrote, which may end in `to 500` as a build's does.
 */
export function plainEntry({ label, job }: { label: string; job?: boolean }): string {
  if (job) return label;
  const build = /^(.+) to (\w+)$/.exec(label);
  if (build) return `Build ${build[1]}, up to the ${build[2]} stage`;
  const placed = /^(.+) run (\d+)$/.exec(label);
  if (placed) return `Run ${placed[2]} of ${placed[1]}`;
  const run = /^(.+) run$/.exec(label);
  return run ? `Run ${run[1]}` : label;
}

/**
 * What the notice says once the server restarted: the page read everything again, and the entries that were waiting
 * or running when the stream was lost went with the server's queue, which it keeps in memory alone.
 */
export function restarted(gone: { label: string; job?: boolean }[]): string {
  if (gone.length === 0) return "Server restarted. Page updated.";
  const said = "The server restarted, and its queue was lost.";
  const names = gone.map(plainEntry).join("; ");
  return gone.length === 1
    ? `${said} This entry did not finish: ${names}. Queue it again to run it.`
    : `${said} These entries did not finish: ${names}. Queue them again to run them.`;
}

/** A project's write refused because the server holds another project than the page laid out; a notice told why. */
export class Stale extends Refused {}

/** Whether `project` is another than this page laid out, in another folder or made since in the same. */
const another = ({ root, made }: ProjectView): boolean =>
  (root ?? null) !== (laidOut ?? null) || (made !== undefined && made !== laidOutMark);

// Whether the server holds another project than this page laid out; a failed read says it does not.
const stale = async (): Promise<boolean> =>
  read<ProjectView>("project").then(
    (now) => another(now),
    () => false,
  );

// The read of the project by study under way to start: one write names several of its topics, and asks it once.
let studied: Promise<unknown> | null = null;

/** Read the project by study again, and what its runs say. */
function byStudy(): Promise<unknown> {
  studied ??= Promise.resolve().then(() => {
    studied = null;
    return Promise.all([store.tree(), store.marks()]);
  });
  return studied;
}

/**
 * Read the requests again where their dialog or their tab is open: what one builds turns on its study, its models and
 * the runs.
 */
const asked = async (): Promise<void> => {
  const tab = !folds(current.frame).bottom && current.frame.bottom_tab === "requests";
  if (tab || current.dialog === "requests") await store.requests();
};

/** The runs a queue holds, each with its status. */
const ran = (queue: QueueView): string =>
  queue.entries
    .filter((entry) => entry.item.startsWith("study/"))
    .map((entry) => `${entry.number} ${entry.status}`)
    .join("\n");

/** Run a write of the project this page laid out, and say in a notice where the server holds another. */
export async function ofLaidOut<T>(call: (root: string | null) => Promise<T>): Promise<T> {
  try {
    return await call(laidOut ?? null);
  } catch (error) {
    if (!(error instanceof Refused) || !(await stale())) throw error;
    notices.notify(OWNER, error.refusal, { label: "Reload", command: "app:reload" });
    throw new Stale(error.refusal);
  }
}

export const store = {
  get: (): FrameState => current,
  set,
  subscribe(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },

  async project(): Promise<void> {
    await latest<ProjectView>("project", (project) => {
      if (laidOut === undefined) {
        laidOut = project.root;
        laidOutMark = project.made ?? null;
        server.laidOut(laidOutMark);
      }
      set({ project });
    });
  },

  /** The folder of the project this page laid out, null where it laid out none. */
  laidOut: (): string | null => laidOut ?? null,
  /** Its mark, by which what a tab keeps of it is told from what it kept of an earlier project in the same folder. */
  mark: (): string | null => laidOutMark,
  /** Whether what a tab kept with `mark` is an earlier project's; a server that made none in the folder tells of none. */
  outlived: (mark: string | null | undefined): boolean => laidOutMark !== null && mark !== laidOutMark,
  /** Whether the server came to hold another project than this page laid out, in another folder or the same. */
  replaced: (): boolean => (current.project === null ? store.laidOut() !== null : another(current.project)),
  async problems(): Promise<void> {
    await latest<Problem[]>("problems", (problems) => set({ problems }));
  },
  async tree(): Promise<void> {
    await latest<TreeView>("tree", (tree) => set({ tree }));
  },
  async marks(): Promise<void> {
    await latest<MarksView>("marks", (marks) => set({ marks }));
  },
  async changes(): Promise<void> {
    await latest<ChangedItem[]>("changes", (changes) => set({ changes }));
  },
  async queue(): Promise<void> {
    await latest<QueueView>("queue", (queue) => {
      const moved = ran(queue) !== ran(current.queue);
      set({ queue });
      // A run that started or ended moves what the run records say; its steps between do not.
      if (moved) byStudy().catch((error: unknown) => console.error("the project by study was not read", error));
      if (moved) void asked().catch((error: unknown) => console.error("the requests were not read", error));
    });
  },
  /** Read the requests of an assistant, which tells the server that this page shows them. */
  async requests(): Promise<void> {
    try {
      // `startAssistant` tells of them in a notice, once it knows whose cards are in sight.
      await latest<RequestsView>("requests", (requests) => set({ requests, unread: null }));
    } catch (error) {
      set({ unread: reasonOf(error) });
      throw error;
    }
  },
  async log(): Promise<void> {
    const { lines } = await read<{ lines: Line[]; next: number }>("log", { after: current.log.length });
    // Two reads may overlap, each from the same line: a line is kept once, by its number.
    const fresh = lines.filter((line) => line.number >= current.log.length);
    if (fresh.length > 0) set({ log: [...current.log, ...fresh] });
  },
  /** Read the settings and the theme chosen, which a change of either names together. */
  async settings(): Promise<void> {
    await Promise.all([
      latest<SettingView[]>("settings", (settings) => set({ settings })),
      latest<ThemeView | null>("theme", (theme) => set({ theme })),
    ]);
  },
  async glossary(): Promise<void> {
    await latest<GlossaryTerm[]>("glossary", (glossary) => set({ glossary }));
  },
  async history(): Promise<void> {
    await latest<HistoryView>("history", (history) => set({ history }));
  },

  /** Read the guided route over `study`, else over the project's first. */
  route: (study: string | null): Promise<RouteView> => read<RouteView>("route", { study: study ?? "" }),

  /** Read everything once, then again on each topic a write names. */
  async start(): Promise<void> {
    const topics: Record<string, () => Promise<unknown>> = {
      "frame:project": () => Promise.all([store.project(), byStudy()]),
      "frame:requests": store.requests,
      // A study's own write may name this alone, and moves the models it names.
      "study:study": () => Promise.all([byStudy(), asked()]),
      "molecular:model": asked,
      "continuum:model": asked,
      "physics:model": asked,
      "frame:store": asked,
      // A run that another program wrote is in no queue of this page's.
      "study:run": asked,
      // What an edit would leave out of date is counted without the runs that are so already.
      "study:stale": byStudy,
      "frame:problems": store.problems,
      "frame:changes": store.changes,
      "frame:queue": store.queue,
      "frame:log": store.log,
      // The marks write each study's current in the user's figures.
      "frame:settings": () => Promise.all([store.settings(), store.marks()]),
      "frame:history": store.history,
    };
    for (const [topic, again] of Object.entries(topics)) {
      server.on(topic, () => void again().catch((error: unknown) => console.error(`${topic} failed`, error)));
    }
    // A notice says the stream is lost until it opens again, when every topic is read again. The entries waiting or
    // running when it was lost are kept, so that a restart's notice names those its queue lost.
    let said: number | null = null;
    let unfinished: Entry[] = [];
    server.onLost((lost) => {
      if (lost && said === null) {
        said = notices.notify(OWNER, LOST, undefined, true).id;
        unfinished = current.queue.entries.filter((entry) => entry.status === "waiting" || entry.status === "running");
      }
      if (!lost && said !== null) {
        notices.withdraw(said);
        said = null;
      }
    });
    // A restart's notice stays until it is closed: what the queue lost is not seen anywhere else. Each still open when
    // a rebuild under `--dev` reloads the page is shown again after the reload, an earlier restart's among them.
    const restartsShown = new Set<number>();
    const carried = carriedTexts(sessionValue(RESTART_CARRIED));
    sessionValue(RESTART_CARRIED, null);
    for (const text of carried) restartsShown.add(notices.notify(OWNER, text, undefined, true).id);
    notices.onWithdrawn((id) => void restartsShown.delete(id));
    server.onRestart(() => {
      restartsShown.add(notices.notify(OWNER, restarted(unfinished), undefined, true).id);
      unfinished = [];
    });
    // A rebuild under `--dev` changed the files this page loaded at its start; the layout is the project's, so a
    // reload loses the selection alone.
    server.onBuilt(() => {
      const open = notices.list().filter((notice) => restartsShown.has(notice.id));
      if (open.length > 0) sessionValue(RESTART_CARRIED, JSON.stringify(open.map((notice) => notice.text)));
      void commands.execute("app:reload").catch(() => window.location.reload());
    });
    const once = Object.entries(topics).filter(([topic]) => topic !== "study:study");
    await Promise.all([...once.map(([, each]) => each()), store.glossary()]);
  },

  /**
   * Call a write of the frame's plugin; one that acts on the project names the project this page laid out. Where the
   * server refuses it for holding another, a notice says so wherever the write came from, with the reload that lays
   * out the project held, and the write fails with {@link Stale}.
   */
  async write<T>(name: string, values: Record<string, unknown> = {}): Promise<T> {
    if (!PROJECT_WRITES.has(name)) return server.write<T>(OWNER, name, values);
    return ofLaidOut((root) => server.write<T>(OWNER, name, { ...values, root }));
  },

  /** Call a write that acts on the project with a file of this computer beside its values, as {@link store.write}. */
  async upload<T>(name: string, file: File, sending: Sending): Promise<T> {
    return ofLaidOut(async (root) => (await server.upload<T>(OWNER, name, { root }, { file }, sending)).value);
  },

  /** A setting's value, or its default where the settings are not read yet. */
  setting(id: string): unknown {
    return current.settings.find((each) => each.id === id)?.value;
  },

  /**
   * Run an action that changes the project or the layout, first asking where the setting *Ask before resetting or
   * quitting* (`confirm`) is on, as it is by default and before the settings are read.
   */
  askFirst(asking: Asking): void {
    if (asking.asked || store.setting("confirm") === false) void Promise.resolve(asking.run()).catch(() => undefined);
    else set({ dialog: "confirm", asking });
  },
};

/**
 * Fold or unfold a pane, or set its size. Under *Focus*, each pane first keeps the fold *Focus* draws and *Focus*
 * ends, so that a pane unfolded from it is the one pane shown. The properties unfolded while the assistant's column
 * folds them stay beside it, until they or the column fold, or the tree that they folded in turn is unfolded.
 */
export function setFrame(patch: Partial<FrameSizes>): void {
  const { frame, room } = current;
  const base = frame.focus
    ? {
        ...frame,
        rail_folded: true,
        properties_folded: true,
        bottom_folded: true,
        assistant_open: false,
        focus: false,
      }
    : frame;
  const next = { ...base, ...patch };
  let { besideAssistant } = current;
  if (patch.properties_folded === false && next.assistant_open && room !== "wide") besideAssistant = true;
  if (
    patch.properties_folded === true ||
    patch.assistant_open !== undefined ||
    (patch.rail_folded === false && room === "tight")
  )
    besideAssistant = false;
  set({ frame: next, besideAssistant });
}

const ITEM_KINDS = ["molecular", "continuum", "physics", "study"];

/** Whether a project is open that holds no model and no study yet: its first study starts from one structure. */
export function unstarted(project: ProjectView | null): boolean {
  return project?.name != null && ITEM_KINDS.every((kind) => (project.items[kind] ?? []).length === 0);
}

export const useFrame = (): FrameState => useSyncExternalStore(store.subscribe, store.get);
