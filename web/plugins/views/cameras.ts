// The plugin's one store of the cameras pinned views share (D9): a map's or a molecule's *Link* pins
// the view, and a camera moved in one pinned view of a kind is applied to every other pinned view of
// that kind. A view pinned after a move takes the kind's last camera at once.

type Apply = (camera: unknown) => void;

const pinned = new Map<string, { kind: string; apply: Apply }>();
const last = new Map<string, unknown>();
// While a camera is applied, the views it moves say so too: their moves are not passed on again.
let applying = false;

/** Pin the view `id` of a kind, `apply` setting its camera; it takes the kind's last camera, where one moved. */
export function pin(kind: string, id: string, apply: Apply): void {
  pinned.set(id, { kind, apply });
  if (last.has(kind)) run(apply, last.get(kind));
}

/** Say the view `id` of a kind moved its camera: every other pinned view of the kind takes it, where `id` is pinned. */
export function moved(kind: string, id: string, camera: unknown): void {
  const own = pinned.get(id);
  if (applying || own === undefined || own.kind !== kind) return;
  last.set(kind, camera);
  for (const [other, view] of pinned) {
    if (other !== id && view.kind === kind) run(view.apply, camera);
  }
}

/** Unpin the view `id`, as its *Link* pressed again or its closing does. */
export function unpin(id: string): void {
  pinned.delete(id);
}

/** Whether the view `id` is pinned. */
export function isPinned(id: string): boolean {
  return pinned.has(id);
}

function run(apply: Apply, camera: unknown): void {
  applying = true;
  try {
    apply(camera);
  } finally {
    applying = false;
  }
}
