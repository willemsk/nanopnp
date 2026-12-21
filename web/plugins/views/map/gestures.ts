// The map's gestures (D5 to D7): a drag pans from its first move, the wheel zooms about the pointer, a
// press on a cut's line, a vertex or a handle drags it, a click places or picks. A drag by the middle button
// pans from wherever it starts, in every mode, and its press is no click. A press with Shift held may select:
// on a vertex, the run to it; on the plane, the box a drag draws. Every pointer action has a key: `keyAction`
// reads the map's keys as the actions the view takes.

/**
 * What a press landed on: a cut's line, a vertex, a handle, or the plane; with Shift held, a vertex whose run it
 * selects (`span`) or the plane where a drag draws a box of vertices to select (`box`).
 */
export type Hit =
  | { kind: "cut"; id: string }
  | { kind: "vertex"; index: number }
  | { kind: "handle"; id: string }
  | { kind: "span"; index: number }
  | { kind: "box" }
  | { kind: "plane" };

/** The view's side of the gestures; points are in CSS pixels of the plot's box. */
export interface Gestured {
  /** The plot's box on the page. */
  plot(): DOMRect;
  /** What lies under a pixel of the plot, pressed with Shift held or not. */
  hit(x: number, y: number, shift: boolean): Hit;
  pan(dx: number, dy: number): void;
  /** Zoom by `factor` about a pixel of the plot. */
  zoom(factor: number, x: number, y: number): void;
  click(x: number, y: number, shift: boolean): void;
  /**
   * A drag of a cut, a vertex, a handle or a box: started, moved to a pixel, released there, or cancelled; a press
   * released where it was pressed is cancelled.
   */
  drag(hit: Hit, x: number, y: number, phase: "start" | "move" | "end" | "cancel"): void;
  hover(x: number, y: number): void;
  leave(): void;
}

// A press that moves less than this, in CSS pixels, is a click.
const CLICK_PX = 3;
const WHEEL_PER_PX = 0.0015;
/** The middle button's `PointerEvent.button`. */
const MIDDLE = 1;

/** Listen for the map's pointer gestures on `element`; returns the function that stops. */
export function gestures(element: HTMLElement, view: Gestured): () => void {
  let pressed: {
    id: number;
    x: number;
    y: number;
    hit: Hit;
    moved: boolean;
    last: [number, number];
    middle: boolean;
  } | null = null;
  const local = (event: PointerEvent | WheelEvent): [number, number] => {
    const box = view.plot();
    return [event.clientX - box.left, event.clientY - box.top];
  };
  const inside = (x: number, y: number): boolean => {
    const box = view.plot();
    return x >= 0 && y >= 0 && x <= box.width && y <= box.height;
  };

  const down = (event: PointerEvent): void => {
    if ((event.button !== 0 && event.button !== MIDDLE) || pressed !== null) return;
    const [x, y] = local(event);
    if (!inside(x, y)) return;
    element.focus({ preventScroll: true });
    element.setPointerCapture(event.pointerId);
    // The middle button pans over a mark too, and in a mode whose click would place or move one.
    const middle = event.button === MIDDLE;
    const hit: Hit = middle ? { kind: "plane" } : view.hit(x, y, event.shiftKey);
    pressed = { id: event.pointerId, x, y, hit, moved: false, last: [x, y], middle };
    if (hit.kind !== "plane") view.drag(hit, x, y, "start");
    event.preventDefault();
  };
  const move = (event: PointerEvent): void => {
    const [x, y] = local(event);
    if (pressed === null || event.pointerId !== pressed.id) {
      if (inside(x, y)) view.hover(x, y);
      else view.leave();
      return;
    }
    if (!pressed.moved && Math.hypot(x - pressed.x, y - pressed.y) < CLICK_PX) return;
    pressed.moved = true;
    if (pressed.hit.kind === "plane") view.pan(x - pressed.last[0], y - pressed.last[1]);
    else view.drag(pressed.hit, x, y, "move");
    pressed.last = [x, y];
  };
  const up = (event: PointerEvent): void => {
    if (pressed === null || event.pointerId !== pressed.id) return;
    const [x, y] = local(event);
    const { hit, moved, middle } = pressed;
    pressed = null;
    if (element.hasPointerCapture(event.pointerId)) element.releasePointerCapture(event.pointerId);
    if (hit.kind !== "plane") view.drag(hit, x, y, moved ? "end" : "cancel");
    if (!moved && !middle && hit.kind === "plane") view.click(x, y, event.shiftKey);
  };
  const cancel = (event: PointerEvent): void => {
    if (pressed === null || event.pointerId !== pressed.id) return;
    if (pressed.hit.kind !== "plane") view.drag(pressed.hit, pressed.x, pressed.y, "cancel");
    pressed = null;
  };
  const wheel = (event: WheelEvent): void => {
    const [x, y] = local(event);
    if (!inside(x, y)) return;
    event.preventDefault();
    const pixels = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
    view.zoom(Math.exp(-pixels * WHEEL_PER_PX), x, y);
  };
  const left = (): void => {
    if (pressed === null) view.leave();
  };
  // A browser that scrolls by the middle button's press would scroll the page under a pan.
  const noScroll = (event: MouseEvent): void => {
    if (event.button === MIDDLE) event.preventDefault();
  };

  element.addEventListener("pointerdown", down);
  element.addEventListener("pointermove", move);
  element.addEventListener("pointerup", up);
  element.addEventListener("pointercancel", cancel);
  element.addEventListener("pointerleave", left);
  element.addEventListener("wheel", wheel, { passive: false });
  element.addEventListener("mousedown", noScroll);
  return () => {
    element.removeEventListener("mousedown", noScroll);
    element.removeEventListener("pointerdown", down);
    element.removeEventListener("pointermove", move);
    element.removeEventListener("pointerup", up);
    element.removeEventListener("pointercancel", cancel);
    element.removeEventListener("pointerleave", left);
    element.removeEventListener("wheel", wheel);
  };
}

/** What a key asks of the map. */
export type KeyAction =
  | { kind: "arrow"; dr: number; dz: number; fine: boolean }
  | { kind: "zoom"; factor: number }
  | { kind: "fit" }
  | { kind: "start"; mark: "probe" | "cut" }
  | { kind: "ruler" }
  | { kind: "move" }
  | { kind: "place" }
  | { kind: "leave" }
  | { kind: "choose"; step: 1 | -1 }
  | { kind: "extend"; step: 1 | -1 }
  | { kind: "insert" }
  | { kind: "remove" };

/** How much `+` and `-` zoom. */
export const ZOOM_STEP = 1.25;

const ARROWS: Record<string, [number, number]> = {
  ArrowLeft: [-1, 0],
  ArrowRight: [1, 0],
  ArrowUp: [0, 1],
  ArrowDown: [0, -1],
};

/** Read a key as the map's action, or null where the map leaves it to the page. */
export function keyAction(event: KeyboardEvent): KeyAction | null {
  if (event.ctrlKey || event.metaKey || event.altKey) return null;
  const arrow = ARROWS[event.key];
  if (arrow) return { kind: "arrow", dr: arrow[0], dz: arrow[1], fine: !event.shiftKey };
  // A bracket or the brace Shift makes of it: Shift extends the run. The key's place is not read, since on other
  // layouts it types another character, as + on German's.
  const bracket = event.key === "[" || event.key === "{" ? -1 : event.key === "]" || event.key === "}" ? 1 : 0;
  if (bracket !== 0) return { kind: event.shiftKey ? "extend" : "choose", step: bracket };
  switch (event.key) {
    case "+":
    case "=":
      return { kind: "zoom", factor: ZOOM_STEP };
    case "-":
    case "_":
      return { kind: "zoom", factor: 1 / ZOOM_STEP };
    case "0":
      return { kind: "fit" };
    case "p":
    case "P":
      return { kind: "start", mark: "probe" };
    case "c":
    case "C":
      return { kind: "start", mark: "cut" };
    case "r":
    case "R":
      return { kind: "ruler" };
    case "m":
    case "M":
      return { kind: "move" };
    case "Enter":
      return { kind: "place" };
    case "Escape":
      return { kind: "leave" };
    case "Insert":
      return { kind: "insert" };
    case "Delete":
      return { kind: "remove" };
    default:
      return null;
  }
}
