// A suite's arrangement as the project file holds it, a tree of view ids, and the column it stands as in a narrow
// window (WB-162): the areas one under another, which `stacked` makes of the wide tree, and the wide tree that the
// column stands for once a view was opened, closed or moved in it, which `widened` makes. Pure: the dock is
// `workspace.ts`'s.

import type { SavedArea } from "./dock";

/** An area of the column as it holds its views now, and the path in the wide tree of the area it was laid from. */
export interface ColumnArea {
  tabs: string[];
  current: number;
  /** Null for an area made since. */
  from: number[] | null;
}

/** The view ids a saved tree names. */
export function idsOf(tree: SavedArea): string[] {
  return "tabs" in tree ? tree.tabs : tree.children.flatMap(idsOf);
}

/**
 * `tree` with the area at `path` replaced by `area`, and each view `area` holds taken out of the others, or with a
 * null `path` each view `taken` names taken out; an area left empty is left out, and a split left with one area is
 * that area.
 */
export function graft(
  tree: SavedArea,
  path: number[] | null,
  area: SavedArea | null,
  taken?: (id: string) => boolean,
): SavedArea | null {
  const held = new Set(area === null ? [] : idsOf(area));
  const out = taken ?? ((id: string) => held.has(id));
  const walk = (at: SavedArea, rest: number[] | null): SavedArea | null => {
    if (rest !== null && rest.length === 0) return area;
    if ("tabs" in at) {
      const tabs = at.tabs.filter((id) => !out(id));
      if (tabs.length === 0) return null;
      // The tab shown stays shown; else the one that took its place, as the project's own deletion keeps it.
      const before = at.tabs.slice(0, at.current).filter((id) => !out(id)).length;
      return { tabs, current: Math.min(before, tabs.length - 1) };
    }
    const children: SavedArea[] = [];
    const sizes: number[] = [];
    at.children.forEach((child, index) => {
      const made = walk(child, rest !== null && rest[0] === index ? rest.slice(1) : null);
      if (made === null) return;
      children.push(made);
      sizes.push(at.sizes[index] ?? 1);
    });
    if (children.length === 0) return null;
    if (children.length === 1) return children[0];
    return { split: at.split, children, sizes };
  };
  return walk(tree, path);
}

/** The path of child indices from the tree's root to the area that holds the view `id`; null where none does. */
export function pathTo(tree: SavedArea, id: string): number[] | null {
  if ("tabs" in tree) return tree.tabs.includes(id) ? [] : null;
  for (const [index, child] of tree.children.entries()) {
    const rest = pathTo(child, id);
    if (rest !== null) return [index, ...rest];
  }
  return null;
}

/** The areas of a tree in the order in which it nests them. */
function areasOf(tree: SavedArea): SavedArea[] {
  return "tabs" in tree ? [tree] : tree.children.flatMap(areasOf);
}

/** Areas one under another, each of the same height; one alone is itself, and none is null. */
function column(areas: SavedArea[]): SavedArea | null {
  if (areas.length <= 1) return areas[0] ?? null;
  return { split: "vertical", children: areas, sizes: areas.map(() => 1) };
}

/** The areas of `wide` one under another, in the order in which it nests them. */
export function stacked(wide: SavedArea): SavedArea {
  return column(areasOf(wide)) ?? wide;
}

/**
 * The wide tree that `column` stands for, its areas from the top, null where it has none. An area laid from one of
 * `wide` takes that place with the views it holds now. One made since stands below the area over it, or above the next
 * where none is over it, and shares that area's room equally. An area of `wide` that none comes from is left out.
 */
export function widened(wide: SavedArea | null, areas: ColumnArea[]): SavedArea | null {
  const tabs = ({ tabs, current }: ColumnArea): SavedArea => ({ tabs, current });
  if (wide === null || areas.every((area) => area.from === null)) return column(areas.map(tabs));
  // The areas that share the place of each area of the wide tree, from the top, by its path.
  const shares = new Map<string, SavedArea[]>();
  let over: string | null = null;
  const first: SavedArea[] = [];
  for (const area of areas) {
    if (area.from !== null) {
      const place = area.from.join();
      shares.set(place, [...(over === null ? first : []), tabs(area)]);
      over = place;
    } else if (over === null) first.push(tabs(area));
    else shares.get(over)?.push(tabs(area));
  }
  const walk = (at: SavedArea, path: number[]): SavedArea[] => {
    if ("tabs" in at) return shares.get(path.join()) ?? [];
    const children: SavedArea[] = [];
    const sizes: number[] = [];
    at.children.forEach((child, index) => {
      const parts = walk(child, [...path, index]);
      const size = at.sizes[index] ?? 1;
      // Areas that share a place are further parts of a split that has them one under another already.
      const own = at.split === "vertical" ? parts : [column(parts)].filter((each) => each !== null);
      children.push(...own);
      sizes.push(...own.map(() => size / own.length));
    });
    if (children.length <= 1) return children;
    return [{ split: at.split, children, sizes }];
  };
  return column(walk(wide, []));
}
