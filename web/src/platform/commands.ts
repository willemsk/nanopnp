// The commands and their keys: Lumino's CommandRegistry underneath, the interface's Command on top. Key
// notation is Lumino's ("Accel K"); a sequence of chords is separated by commas ("Accel K, Accel S").

import { CommandRegistry } from "@lumino/commands";
import type { IDisposable } from "@lumino/disposable";
import type { Command } from "../workbench-api";
import { keys } from "./keys";

const registry = new CommandRegistry();
const owners = new Map<string, { command: Command; owner: string; bound: IDisposable[] }>();
const changes = new Set<() => void>();

// Bind a command's chords, the user's over its defaults, in its view's panels or anywhere.
function bind(command: Command): IDisposable[] {
  const selector = command.view === undefined ? "body" : `[data-view-kind="${CSS.escape(command.view)}"]`;
  return keys
    .of(command.id, command.keys ?? [])
    .map((chord) => registry.addKeyBinding({ command: command.id, keys: chord.split(/\s*,\s*/), selector }));
}

keys.on(() => {
  for (const entry of owners.values()) {
    for (const each of entry.bound.splice(0)) each.dispose();
    entry.bound.push(...bind(entry.command));
  }
  for (const listener of [...changes]) listener();
});

function enabled(command: Command): boolean {
  try {
    return command.enabled?.() ?? true;
  } catch {
    return false;
  }
}

const MODIFIERS = new Set(["Accel", "Alt", "Cmd", "Ctrl", "Meta"]);

/** The title bar's menus a command may join. */
const MENUS = new Set<string>(["file", "edit", "view", "go", "help"]);

/** Whether a value names a kind of item: the library's own, as `molecular`, or a plugin's `<plugin>:<noun>`. */
const isKind = (kind: unknown): boolean =>
  typeof kind === "string" && /^[a-z][a-z0-9-]*(:[a-z][a-z0-9-]*)?$/.test(kind);

/**
 * Whether a chord holds Ctrl, Alt, Meta or Accel, the last Ctrl or Cmd by platform, or is a function
 * key, which types nothing.
 */
const modified = (chord: string): boolean =>
  /^F([1-9]|1[0-9]|2[0-4])$/.test(chord.trim()) || chord.split(/\s+/).some((part) => MODIFIERS.has(part));

/** Whether a key event's target takes typed text. */
function typing(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  if (target.isContentEditable || target instanceof HTMLTextAreaElement) return true;
  if (!(target instanceof HTMLInputElement)) return false;
  return !["button", "checkbox", "radio", "range", "color", "file", "submit", "reset"].includes(target.type);
}

// The box typed in since it took the focus and since a write took its value, anew at each key. A box the frame focused
// itself, as a field's once its *Reset* hides, has no text of its own to undo, so that Ctrl+Z there takes back the reset.
let typedIn: { box: EventTarget | null } | null = null;

/** Whether the page runs on macOS, where Option and an arrow move a text box's caret. */
export const onMac = (): boolean => /Mac|iPhone|iPad/.test(navigator.platform);

/**
 * Whether a key event in a box that takes typed text is a chord left to the box: one of a command marked `outsideText`,
 * while what is typed there is not yet committed, and on macOS Option alone with an arrow always.
 */
function leftToText(event: KeyboardEvent): boolean {
  if (!typing(event.target)) return false;
  if (event.altKey && !event.ctrlKey && !event.metaKey && event.key.startsWith("Arrow") && onMac()) return true;
  if (event.target !== typedIn?.box) return false;
  const stroke = CommandRegistry.keystrokeForKeydownEvent(event);
  return registry.keyBindings.some(
    (binding) => binding.keys[0] === stroke && owners.get(binding.command)?.command.outsideText === true,
  );
}

export const commands = {
  /**
   * Add a command of `owner`'s, with its keys; returns what removes both. A command of a view kind
   * binds its keys in that kind's panels alone; a command of none may not take a bare key, which
   * would steal what a user types anywhere on the page.
   */
  register(command: Command, owner: string): () => void {
    if (!command.id.startsWith(`${owner}:`) || !/^[a-z][a-z0-9-]*:[\w-]+$/.test(command.id)) {
      throw new Error(`the command id "${command.id}" is not ${owner}:<verb>`);
    }
    const taken = owners.get(command.id);
    if (taken) throw new Error(`the command ${command.id} is already registered by ${taken.owner}`);
    if (command.menu !== undefined && !MENUS.has(command.menu)) {
      throw new Error(
        `the command ${command.id} names the menu "${command.menu}", not one of ${[...MENUS].join(", ")}`,
      );
    }
    if (command.items !== undefined && !(Array.isArray(command.items) && command.items.every(isKind))) {
      throw new Error(`the command ${command.id} lists items that are not kinds of item`);
    }
    const sequences = (command.keys ?? []).map((keys) => keys.split(/\s*,\s*/));
    if (command.view === undefined) {
      const bare = sequences.flat().find((chord) => !modified(chord));
      if (bare !== undefined) {
        throw new Error(`the command ${command.id} binds the bare key "${bare}" outside a view; name its view`);
      }
    }
    const added = registry.addCommand(command.id, {
      label: command.label,
      isEnabled: () => enabled(command),
      execute: (args) => {
        const { _luminoEvent, ...rest } = (args ?? {}) as Record<string, unknown>;
        void _luminoEvent;
        return command.run(rest);
      },
    });
    const entry = { command, owner, bound: bind(command) };
    owners.set(command.id, entry);
    for (const listener of [...changes]) listener();
    return () => {
      owners.delete(command.id);
      added.dispose();
      for (const each of entry.bound) each.dispose();
      for (const listener of [...changes]) listener();
    };
  },

  /** Run a command; one that does not apply now is refused, whoever asks. */
  async execute(id: string, args: Record<string, unknown> = {}): Promise<unknown> {
    const entry = owners.get(id);
    if (!entry) throw new Error(`there is no command ${id}`);
    if (!enabled(entry.command)) throw new Error(`the command ${id} does not apply now`);
    return registry.execute(id, args as never);
  },

  has: (id: string): boolean => owners.has(id),

  /** Whether a command applies now. */
  enabled: (id: string): boolean => {
    const entry = owners.get(id);
    return entry !== undefined && enabled(entry.command);
  },

  /** A command as it registered it: its label, its default keys and where it is listed. */
  get: (id: string): Command | undefined => owners.get(id)?.command,

  /** The commands a title-bar menu lists after its own, in the order they were added (D8). */
  ofMenu: (menu: NonNullable<Command["menu"]>): string[] =>
    [...owners.values()].filter(({ command }) => command.menu === menu).map(({ command }) => command.id),

  /** The commands a row of the kind `kind` lists in its menu, in the order they were added (D8). */
  ofKind: (kind: string): Command[] =>
    [...owners.values()].filter(({ command }) => command.items?.includes(kind) === true).map(({ command }) => command),

  /** Listen for a command added, removed or rebound. */
  onChange(listener: () => void): () => void {
    changes.add(listener);
    return () => void changes.delete(listener);
  },

  list(): { id: string; label: string; keys: string[] }[] {
    return [...owners.values()].map(({ command }) => ({
      id: command.id,
      label: command.label,
      keys: registry.keyBindings.filter((b) => b.command === command.id).map((b) => b.keys.join(", ")),
    }));
  },

  /**
   * Called as a form sends a value: returns what to call once the write took it, after which the box that it was typed
   * in has no text of its own to undo, unless more was typed there meanwhile.
   */
  committing(): () => void {
    const sent = typedIn;
    return () => {
      if (typedIn === sent) typedIn = null;
    };
  },

  /**
   * Listen at the capture phase: Lumino's tab bar stops the arrow keys whatever the modifiers, so a
   * binding on them would never be seen in the bubble phase. A Ctrl+Alt chord typed in a text field is
   * left to the field: it is AltGr on many European keyboards, which types a character there (WB-70). So is the
   * chord of a command marked `outsideText`, as Ctrl+Z, which undoes the field's own text while what is typed there
   * is not yet committed.
   */
  listen(): void {
    document.addEventListener("focusin", (event) => {
      if (event.target !== typedIn?.box) typedIn = null;
    });
    document.addEventListener("input", (event) => {
      typedIn = { box: event.target };
    });
    document.addEventListener(
      "keydown",
      (event) => {
        if (event.ctrlKey && event.altKey && typing(event.target)) return;
        if (leftToText(event)) return;
        registry.processKeydownEvent(event);
      },
      true,
    );
    document.addEventListener("keyup", (event) => registry.processKeyupEvent(event), true);
  },
};
