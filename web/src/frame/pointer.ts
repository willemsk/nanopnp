// What must not move under a pointer that is down. A press moves the focus, whose field is saved and its form read
// again; a form drawn longer between the press and the release would leave the release beside the control pressed, and
// the press would do nothing.

const down = new Set<number>();
const waiting = new Set<() => void>();

const free = (): void => {
  if (down.size > 0) return;
  const now = [...waiting];
  waiting.clear();
  for (const run of now) run();
};

// The browser sends the release's click after its `pointerup`: what waited runs in a task after both.
const released = (event: PointerEvent): void => {
  if (down.delete(event.pointerId)) window.setTimeout(free);
};

window.addEventListener("pointerdown", (event) => down.add(event.pointerId), true);
window.addEventListener("pointerup", released, true);
window.addEventListener("pointercancel", released, true);
// A window left with a button down may never hear of the release.
window.addEventListener("blur", () => {
  down.clear();
  window.setTimeout(free);
});

/** Run `change` now, or, while a pointer is down, once it is released and its click is heard; the answer drops it. */
export function onceReleased(change: () => void): () => void {
  if (down.size === 0) {
    change();
    return () => undefined;
  }
  waiting.add(change);
  return () => void waiting.delete(change);
}
