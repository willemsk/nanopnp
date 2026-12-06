// The commands and their keys: Lumino's CommandRegistry underneath, the interface's Command on top. Key
// notation is Lumino's ("Accel K"); a sequence of chords is separated by commas ("Accel K, Accel S").

import { CommandRegistry } from "@lumino/commands";
import type { Command } from "../workbench-api";

const registry = new CommandRegistry();
const owners = new Map<string, { command: Command; owner: string }>();

function enabled(command: Command): boolean {
  try {
    return command.enabled?.() ?? true;
  } catch {
    return false;
  }
}

const MODIFIERS = new Set(["Accel", "Alt", "Cmd", "Ctrl", "Meta"]);

/** Whether a chord holds Ctrl, Alt, Meta or Accel, the last Ctrl or Cmd by platform. */
const modified = (chord: string): boolean => chord.split(/\s+/).some((part) => MODIFIERS.has(part));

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
    const sequences = (command.keys ?? []).map((keys) => keys.split(/\s*,\s*/));
    if (command.view === undefined) {
      const bare = sequences.flat().find((chord) => !modified(chord));
      if (bare !== undefined) {
        throw new Error(`the command ${command.id} binds the bare key "${bare}" outside a view; name its view`);
      }
    }
    const selector = command.view === undefined ? "body" : `[data-view-kind="${CSS.escape(command.view)}"]`;
    const added = [
      registry.addCommand(command.id, {
        label: command.label,
        isEnabled: () => enabled(command),
        execute: (args) => {
          const { _luminoEvent, ...rest } = (args ?? {}) as Record<string, unknown>;
          void _luminoEvent;
          return command.run(rest);
        },
      }),
      ...sequences.map((keys) => registry.addKeyBinding({ command: command.id, keys, selector })),
    ];
    owners.set(command.id, { command, owner });
    return () => {
      owners.delete(command.id);
      for (const each of added) each.dispose();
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

  list(): { id: string; label: string; keys: string[] }[] {
    return [...owners.values()].map(({ command }) => ({
      id: command.id,
      label: command.label,
      keys: registry.keyBindings.filter((b) => b.command === command.id).map((b) => b.keys.join(", ")),
    }));
  },

  /**
   * Listen at the capture phase: Lumino's tab bar stops the arrow keys whatever the modifiers, so a
   * binding on them would never be seen in the bubble phase.
   */
  listen(): void {
    document.addEventListener("keydown", (event) => registry.processKeydownEvent(event), true);
    document.addEventListener("keyup", (event) => registry.processKeyupEvent(event), true);
  },
};
