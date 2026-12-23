// What the shared views' component tests read of a view: its elements, its probe, and the pixels it draws.

import { expect } from "vitest";
import { commands, page } from "vitest/browser";
import type { Answers } from "../answers";
import { clipboard, press } from "../browser";
import type { Mounted } from "../mount";

export function one<T extends Element = HTMLElement>(view: Mounted, selector: string): T {
  const found = view.element.querySelector<T>(selector);
  if (found === null) throw new Error(`the view holds no ${selector}`);
  return found;
}

export const all = <T extends Element = HTMLElement>(view: Mounted, selector: string): T[] => [
  ...view.element.querySelectorAll<T>(selector),
];

/** What the view draws, as its probe gives it, of the type `T` a test reads it as. */
export const probeOf = <T = Record<string, unknown>>(view: Mounted): T => (view.handle.probe?.() ?? {}) as T;

/** A button of the view's strip, by its tool. */
export const tool = (view: Mounted, id: string): HTMLButtonElement =>
  one(view, `.np-views-strip button[data-tool='${id}']`);

/** How long a view may take on a busy computer to come to what a test waits for: `expect.poll` gives it a second. */
const WITHIN_MS = 10_000;

/** `expect.poll` with a busy computer's patience. */
export const eventually = <T>(read: () => T, interval = 20) => expect.poll(read, { interval, timeout: WITHIN_MS });

/** The topic the gallery's writes name, on which each of its scenes and its marks is read again. */
export const TOPIC = "gallery:marks";

/**
 * Answer the gallery's write `name` as its server does: the answers changed by `change`, whose value is the write's
 * answer, and then the topic named.
 */
export function answering<V = Record<string, unknown>>(
  answers: Answers,
  view: Mounted,
  name: string,
  change: (values: V) => unknown,
): void {
  answers[`write/gallery/${name}`] = (values: Record<string, unknown>) => {
    const answer = change(values as V);
    queueMicrotask(() => view.changed(TOPIC));
    return answer ?? null;
  };
}

/**
 * Move the pointer to the window's corner, off every view, in `beforeEach`: left where the test before pressed, it
 * would rest on the next view's tool and show its tooltip over what is drawn.
 */
export const pointerAway = (): Promise<void> =>
  commands.mouse([{ do: "move", x: window.innerWidth - 1, y: window.innerHeight - 1 }]);

/** Wait for `count` animation frames. */
export async function frames(count: number): Promise<void> {
  for (let each = 0; each < count; each += 1) await new Promise((done) => requestAnimationFrame(done));
}

/** Wait until `measure` gives the same for `count` frames in a row: a pointer aims at nothing that still moves. */
export async function still(measure: () => unknown, count = 5): Promise<void> {
  let last = JSON.stringify(measure());
  let held = 0;
  await eventually(async () => {
    await frames(1);
    const now = JSON.stringify(measure());
    held = now === last ? held + 1 : 0;
    last = now;
    return held;
  }, 0).toBeGreaterThanOrEqual(count);
}

/** The pixels of a picture's bytes. */
export async function pixels(picture: Blob): Promise<ImageData> {
  const image = await createImageBitmap(picture);
  const canvas = new OffscreenCanvas(image.width, image.height);
  const painter = canvas.getContext("2d");
  if (painter === null) throw new Error("the browser gave no canvas to read the picture on");
  painter.drawImage(image, 0, 0);
  return painter.getImageData(0, 0, image.width, image.height);
}

/** The pixels of an element as the browser shows it. */
export async function shot(element: Element): Promise<ImageData> {
  const taken = await page.screenshot({ element, save: false });
  return pixels(await (await fetch(`data:image/png;base64,${taken}`)).blob());
}

/** Press a copy tool of the view's strip; return the clipboard's text once the view has written it. */
export async function copied(view: Mounted, id: string): Promise<string> {
  const held = clipboard();
  await press(tool(view, id));
  await eventually(() => held.text).not.toBe("");
  return held.text;
}

/** The rows of a CSV text as RFC 4180 reads them. */
export function csvRows(text: string): string[][] {
  const rows: string[][] = [[]];
  let field = "";
  let quoted = false;
  for (let at = 0; at < text.length; at += 1) {
    const each = text[at];
    if (quoted) {
      if (each !== '"') field += each;
      else if (text[at + 1] === '"') {
        field += '"';
        at += 1;
      } else quoted = false;
    } else if (each === '"') quoted = true;
    else if (each === "," || (each === "\r" && text[at + 1] === "\n")) {
      rows.at(-1)?.push(field);
      field = "";
      if (each === "\r") {
        rows.push([]);
        at += 1;
      }
    } else field += each;
  }
  if (rows.at(-1)?.length === 0 && field === "") rows.pop();
  else rows.at(-1)?.push(field);
  return rows;
}

// LaTeX's special characters outside mathematics, as a text writes each.
const LATEX: Record<string, string> = {
  "\\": "\\textbackslash{}",
  "^": "\\textasciicircum{}",
  "~": "\\textasciitilde{}",
  ...Object.fromEntries([..."{}_&%#"].map((each) => [each, `\\${each}`])),
};
/** A sentence as a LaTeX text writes it, its mathematics between `$` signs as it is. */
export const latex = (sentence: string): string =>
  sentence
    .split("$")
    .map((part, at) => (at % 2 ? `$${part}$` : [...part].map((each) => LATEX[each] ?? each).join("")))
    .join("");
