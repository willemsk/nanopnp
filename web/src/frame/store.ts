// The frame's store: what the frame's plugin on the server reads, kept here and read again when a write
// names its topic. The page polls nothing: it reads once at the start and after each topic.

import { useSyncExternalStore } from "react";
import { server } from "../platform/server";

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
}

export interface Problem {
  item: string | null;
  path: string | null;
  message: string;
  suite: string | null;
}

export interface ChangedItem {
  item: string;
  changes: { path: string; kind: "value" | "override"; owner: string; value: string; default: string }[] | null;
}

export interface QueueView {
  entries: { number: number; label: string; status: string; suite: string; study: string; progress: string }[];
  status: string;
}

export interface Line {
  number: number;
  time: number;
  entry: number | null;
  text: string;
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
}

export interface GlossaryTerm {
  id: string;
  name: string;
  meaning: string;
}

export interface FrameSizes {
  rail_px: number;
  bottom_px: number;
  properties_px: number;
  rail_folded: boolean;
  bottom_folded: boolean;
  bottom_tab: "queue" | "log" | "problems" | "changes";
}

export type Dialog =
  | null
  | "settings"
  | "palette"
  | "help"
  | "open-project"
  | "new-project"
  | "import-case"
  | "export"
  | "quit";

export interface FrameState {
  project: ProjectView | null;
  problems: Problem[];
  changes: ChangedItem[];
  queue: QueueView;
  log: Line[];
  settings: SettingView[];
  glossary: GlossaryTerm[];
  frame: FrameSizes;
  suite: string;
  dialog: Dialog;
  /** The settings' search, the palette's text, or the help's section and term (`glossary#<id>`), a dialog opens with. */
  opening: string;
}

export const FRAME_DEFAULTS: FrameSizes = {
  rail_px: 240,
  bottom_px: 280,
  properties_px: 280,
  rail_folded: false,
  bottom_folded: true,
  bottom_tab: "queue",
};

const OWNER = "frame";

let current: FrameState = {
  project: null,
  problems: [],
  changes: [],
  queue: { entries: [], status: "Queue empty" },
  log: [],
  settings: [],
  glossary: [],
  frame: { ...FRAME_DEFAULTS },
  suite: "molecular",
  dialog: null,
  opening: "",
};
const listeners = new Set<() => void>();

function set(patch: Partial<FrameState>): void {
  current = { ...current, ...patch };
  for (const listener of [...listeners]) listener();
}

const read = <T>(name: string, parameters?: Record<string, string | number>): Promise<T> =>
  server.read<T>(OWNER, name, parameters);

export const store = {
  get: (): FrameState => current,
  set,
  subscribe(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },

  async project(): Promise<void> {
    set({ project: await read<ProjectView>("project") });
  },
  async problems(): Promise<void> {
    set({ problems: await read<Problem[]>("problems") });
  },
  async changes(): Promise<void> {
    set({ changes: await read<ChangedItem[]>("changes") });
  },
  async queue(): Promise<void> {
    set({ queue: await read<QueueView>("queue") });
  },
  async log(): Promise<void> {
    const after = current.log.length;
    const { lines } = await read<{ lines: Line[]; next: number }>("log", { after });
    if (lines.length > 0) set({ log: [...current.log, ...lines] });
  },
  async settings(): Promise<void> {
    set({ settings: await read<SettingView[]>("settings") });
  },
  async glossary(): Promise<void> {
    set({ glossary: await read<GlossaryTerm[]>("glossary") });
  },

  /** Read everything once, then again on each topic a write names. */
  async start(): Promise<void> {
    const topics: Record<string, () => Promise<void>> = {
      "frame:project": store.project,
      "frame:problems": store.problems,
      "frame:changes": store.changes,
      "frame:queue": store.queue,
      "frame:log": store.log,
      "frame:settings": store.settings,
    };
    for (const [topic, again] of Object.entries(topics)) {
      server.on(topic, () => void again().catch((error: unknown) => console.error(`${topic} failed`, error)));
    }
    await Promise.all([...Object.values(topics).map((each) => each()), store.glossary()]);
  },

  /** Call a write of the frame's plugin. */
  write: <T>(name: string, values: Record<string, unknown> = {}): Promise<T> => server.write<T>(OWNER, name, values),

  /** A setting's value, or its default where the settings are not read yet. */
  setting(id: string): unknown {
    return current.settings.find((each) => each.id === id)?.value;
  },
};

export const useFrame = (): FrameState => useSyncExternalStore(store.subscribe, store.get);
