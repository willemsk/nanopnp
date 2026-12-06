// The user's key bindings, from the settings' `keys`: a command's id to its chord in Lumino's notation,
// `""` unbinding it. A user's chord wins over a default one: the command whose default it was loses it.

let chosen: Record<string, string> = {};
const listeners = new Set<() => void>();

export const keys = {
  /** The user's bindings. */
  chosen: (): Record<string, string> => ({ ...chosen }),

  /** Take the user's bindings, and rebind every command by them. */
  set(value: Record<string, string>): void {
    if (JSON.stringify(value) === JSON.stringify(chosen)) return;
    chosen = { ...value };
    for (const listener of [...listeners]) listener();
  },

  /** The chords a command runs on: the user's where given, else its defaults less any the user took. */
  of(id: string, defaults: string[]): string[] {
    if (id in chosen) return chosen[id] === "" ? [] : [chosen[id]];
    const taken = new Set(Object.values(chosen).filter((chord) => chord !== ""));
    return defaults.filter((chord) => !taken.has(chord));
  },

  on(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};
