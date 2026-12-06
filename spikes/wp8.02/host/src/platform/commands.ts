// The command registry and its key bindings: @lumino/commands underneath (already in the tree through
// @lumino/widgets), the contract's Command on top. Key notation is Lumino's: "Accel K", "Alt Shift T";
// a binding of several chords separates them with commas ("Accel K, Accel S").

import { CommandRegistry } from "@lumino/commands";
import type { Command } from "../shared/workbench-api";

const registry = new CommandRegistry();
const owners = new Map<string, { command: Command; owner: string }>();
const changed = new Set<() => void>();

function enabled(command: Command): boolean {
  try {
    return command.enabled?.() ?? true;
  } catch {
    return false;
  }
}

export const commands = {
  register(command: Command, owner: string): void {
    if (!/^[\w-]+:[\w-]+$/.test(command.id)) throw new Error(`command id "${command.id}" is not <owner>:<verb>`);
    if (registry.hasCommand(command.id)) throw new Error(`command ${command.id} is already registered by ${owners.get(command.id)!.owner}`);
    owners.set(command.id, { command, owner });
    registry.addCommand(command.id, {
      label: command.label,
      isEnabled: () => enabled(command),
      execute: (args) => {
        const { _luminoEvent, ...rest } = (args ?? {}) as Record<string, unknown>;
        return command.run(rest);
      },
    });
    for (const keys of command.keys ?? []) {
      registry.addKeyBinding({ command: command.id, keys: keys.split(/\s*,\s*/), selector: "body" });
    }
    changed.forEach((listener) => listener());
  },

  /** Run a command. A disabled one is refused, whoever asks: a key, the palette, a plugin or the server. */
  async execute(id: string, args: Record<string, unknown> = {}): Promise<unknown> {
    const entry = owners.get(id);
    if (!entry) throw new Error(`no command ${id}`);
    if (!enabled(entry.command)) throw new Error(`${id} does not apply now`);
    const result = await registry.execute(id, args as any);
    changed.forEach((listener) => listener());
    return result;
  },

  list(): { id: string; label: string; keys: string[] }[] {
    return [...owners.values()].map(({ command }) => ({
      id: command.id,
      label: command.label,
      keys: registry.keyBindings.filter((b) => b.command === command.id).map((b) => b.keys.join(", ")),
    }));
  },

  /** For the frame: the commands with their state now. */
  entries(): { id: string; label: string; keys: string[]; group: string; enabled: boolean }[] {
    return commands.list().map((c) => {
      const { command } = owners.get(c.id)!;
      return { ...c, group: command.group ?? "app", enabled: enabled(command) };
    });
  },

  /** A chord as the user's platform writes it: "Accel K" is "Ctrl+K" here and "⌘K" on a Mac. */
  format: (keys: string): string => keys.split(/\s*,\s*/).map((k) => CommandRegistry.formatKeystroke(k)).join(", "),

  onChange(listener: () => void): () => void {
    changed.add(listener);
    return () => void changed.delete(listener);
  },

  /**
   * Listen at the capture phase: Lumino's TabBar stops ArrowLeft and ArrowRight whatever the modifiers,
   * so a binding on them would never be seen in the bubble phase.
   */
  listen(): void {
    document.addEventListener("keydown", (event) => registry.processKeydownEvent(event), true);
    document.addEventListener("keyup", (event) => registry.processKeyupEvent(event), true);
  },
};
