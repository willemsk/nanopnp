// What must not move under a pointer that is down. A press moves the focus, whose field is saved and its form read
// again; a form drawn longer between the press and the release would leave the release beside the control pressed, and
// the press would do nothing.

/** The pointers down, each with the timer that ends its press once it is released. */
const down = new Map<number, number | undefined>();
const waiting = new Set<() => void>();

/** How long after its release a finger's or a pen's click may come, in ms: React Aria waits 80, then clicks itself. */
const CLICK_MS = 100;

const free = (): void => {
  if (down.size > 0) return;
  const now = [...waiting];
  waiting.clear();
  for (const run of now) run();
};

// A press lasts until its click is heard. A mouse's click comes in the task of its `pointerup`; that of a finger or a
// pen comes in a later one.
const released = (event: PointerEvent): void => {
  if (!down.has(event.pointerId)) return;
  window.clearTimeout(down.get(event.pointerId));
  const end = (): void => {
    down.delete(event.pointerId);
    free();
  };
  const clicks = event.type === "pointerup" && event.pointerType !== "mouse";
  down.set(event.pointerId, window.setTimeout(end, clicks ? CLICK_MS : 0));
};

const letGo = (): void => {
  for (const timer of down.values()) window.clearTimeout(timer);
  down.clear();
  window.setTimeout(free);
};

window.addEventListener(
  "pointerdown",
  (event) => {
    // Another button presses no control, and the menu it opens may keep its release.
    if (event.button !== 0) return;
    window.clearTimeout(down.get(event.pointerId));
    down.set(event.pointerId, undefined);
  },
  true,
);
window.addEventListener("pointerup", released, true);
window.addEventListener("pointercancel", released, true);
// A press that opens a menu, or whose window is left, may never hear of its release.
window.addEventListener("contextmenu", letGo, true);
window.addEventListener("blur", letGo);

/** Run `change` now, or, while a pointer is down, once it is released and its click is heard; the answer drops it. */
export function onceReleased(change: () => void): () => void {
  if (down.size === 0) {
    change();
    return () => undefined;
  }
  waiting.add(change);
  return () => void waiting.delete(change);
}
