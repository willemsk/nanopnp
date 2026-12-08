// The plugin's one store of a mark in motion: while a cut's line is dragged, a map says where it is,
// and a plot that follows the cut reads its source again there (D6; RUL-8.05-1). The release writes
// the position, whose topic redraws every view; `moving(cut, null)` says the drag is over.

type Listener = (cut: string, at_nm: number | null) => void;

const listeners = new Set<Listener>();
const positions = new Map<string, number>();

/** Say that the cut `cut` is dragged to `at_nm`, or with null that its drag ended. */
export function moving(cut: string, at_nm: number | null): void {
  if (at_nm === null) positions.delete(cut);
  else positions.set(cut, at_nm);
  for (const listener of listeners) listener(cut, at_nm);
}

/** Listen for a cut in motion; returns the function that stops listening. */
export function onMoving(listener: Listener): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

/** Where a cut is being dragged now, or undefined where it is still. */
export function movingAt(cut: string): number | undefined {
  return positions.get(cut);
}
