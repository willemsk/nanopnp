// The suites of the bar and the kinds of item, as the server's listing declares them (D1, D2): the own plugins'
// seven suites and four kinds first, then each installed plugin's. The frame draws the bar, its chords, *Go*, the
// project tree's branches and each kind's words from here alone. A suite whose plugin the page refuses stays in the
// bar, where its banner says its plugin did not load.

import type { ListedKind, ListedSuite, Listing } from "../wire";

/** A suite as the page holds it: its icon's name as `Icon` takes it, and the chord's place in the bar. */
export interface HeldSuite extends ListedSuite {
  /**
   * Its place among the listing's suites that build or use a model, from 1, which names its chord Ctrl+Alt+1 to 9;
   * null past 9. The Library, which heads the bar, has place 0, so that its coming moved no other chord.
   */
  place: number | null;
}

/** How many suites take a chord, Ctrl+Alt+1 to 9. */
const CHORDS = 9;

let suites: HeldSuite[] = [];
let kinds: ListedKind[] = [];
let version = 0;
const listeners = new Set<() => void>();

function changed(): void {
  version += 1;
  for (const listener of [...listeners]) {
    try {
      listener();
    } catch (error) {
      console.error("a listener of the suites failed", error);
    }
  }
}

/** An icon of a plugin's folder, `<name>.svg`, as the address under which the page reads it. */
const iconOf = (plugin: string, icon: string): string => (icon.endsWith(".svg") ? `plugins/${plugin}/${icon}` : icon);

export const suitebox = {
  /** Take the listing's suites and kinds, in its order. */
  set(listing: Pick<Listing, "suites" | "kinds">): void {
    let placed = 0;
    const placeOf = (suite: ListedSuite): number | null => {
      if (suite.group === "library") return 0;
      placed += 1;
      return placed <= CHORDS ? placed : null;
    };
    suites = listing.suites.map((suite) => ({
      ...suite,
      icon: iconOf(suite.plugin, suite.icon),
      place: placeOf(suite),
    }));
    kinds = listing.kinds.map((kind) => ({ ...kind, icon: iconOf(kind.plugin, kind.icon) }));
    changed();
  },

  /** Every suite, in the bar's order. */
  all: (): HeldSuite[] => suites,

  /** A suite by its id; undefined where none is listed. */
  get: (id: string): HeldSuite | undefined => suites.find((suite) => suite.id === id),

  /** The kind of item a suite's tools edit; undefined where they edit none, or the suite is not listed. */
  kindOf: (suite: string): string | undefined => suites.find((each) => each.id === suite)?.kind ?? undefined,

  /** Every kind of item, in the bar's order. */
  kinds: (): ListedKind[] => kinds,

  /** A kind by its id; undefined where none is listed. */
  kind: (id: string): ListedKind | undefined => kinds.find((kind) => kind.kind === id),

  /** The suite a kind belongs to; undefined where the kind is not listed. */
  homeOf: (kind: string): string | undefined => kinds.find((each) => each.kind === kind)?.suite,

  /** A count that moves at each change, for a component that draws from the suites. */
  version: (): number => version,

  /** Listen for the suites or the kinds changed; returns the function that stops listening. */
  on(listener: () => void): () => void {
    listeners.add(listener);
    return () => void listeners.delete(listener);
  },
};

/**
 * A kind's words for one and for more as the bar's count says them: its own kind's name, which the bar's icon says
 * already, left out (`model`, `models`), and a plugin's kind's words as they are.
 */
export function countWords(kind: ListedKind): { one: string; more: string } {
  const own = `${kind.kind} `;
  const cut = (words: string): string => (words.startsWith(own) ? words.slice(own.length) : words);
  return { one: cut(kind.one), more: cut(kind.more) };
}
