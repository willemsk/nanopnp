// What the shared views' component tests read of a view: its elements, its probe, and the pixels it draws.

import vtkLookupTable from "@kitware/vtk.js/Common/Core/LookupTable";
import vtkPolyData from "@kitware/vtk.js/Common/DataModel/PolyData";
import vtkActor from "@kitware/vtk.js/Rendering/Core/Actor";
import vtkMapper from "@kitware/vtk.js/Rendering/Core/Mapper";
import vtkTexture from "@kitware/vtk.js/Rendering/Core/Texture";
import { expect, onTestFinished, vi } from "vitest";
import { commands, page, userEvent } from "vitest/browser";
import type { Answers } from "../answers";
import { clipboard, frames, press } from "../browser";
import type { Mounted } from "../mount";
import { PATIENCE_MS } from "../patience";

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

/** `expect.poll`, read again every 20 ms. */
export const eventually = <T>(read: () => T) => expect.poll(read, { interval: 20 });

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

/**
 * The frames in which whatever comes to rest has done so: a molecule draws some six times. They are counted, not timed,
 * as each draw of a molecule may take over 1 s where other pages keep the software renderer busy.
 */
const RESTLESS = 600;

/** Whether a measure found nothing to measure: no value, an empty list, or a list with a part missing. */
const absent = (value: unknown): boolean =>
  value === undefined ||
  value === null ||
  (Array.isArray(value) && (value.length === 0 || value.some((each) => each === undefined)));

/**
 * What `measure` gives, once it has given the same for `count` frames in a row: a pointer aims at nothing that still
 * moves. A measure that throws or finds nothing, as while the page draws, is asked again; one that still does at the
 * limit fails by its own error.
 */
export async function still<T>(measure: () => T, count = 5): Promise<T> {
  const until = Date.now() + PATIENCE_MS;
  let last: string | null = null;
  let held = 0;
  for (let each = 0; ; each += 1) {
    let now: string | null = null;
    try {
      const value = measure();
      now = JSON.stringify(value) ?? null;
      if (absent(value)) throw new Error(`nothing stands to be measured: the measure gives ${now}`);
      held = now === last ? held + 1 : 0;
      if (held === count) return value;
    } catch (error) {
      if (Date.now() >= until) throw error;
      now = null;
    }
    if (each === RESTLESS && now !== null)
      throw new Error(`nothing stood still for ${count} of ${RESTLESS} frames: ${now}`);
    last = now;
    await frames(1);
  }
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

/** Press the strip's tool `id`, its *Export* menu opened first where the tool stands in it. */
export async function pressTool(view: Mounted, id: string): Promise<void> {
  if (all(view, `[data-tool='${id}']`).length === 0) await press(() => tool(view, "export"));
  await press(() => tool(view, id));
}

/** Press a copy tool of the view's strip; return the clipboard's text once the view has written it. */
export async function copied(view: Mounted, id: string): Promise<string> {
  const held = clipboard();
  await pressTool(view, id);
  await eventually(() => held.text).not.toBe("");
  return held.text;
}

/** An object of vtk.js that a drawing made. */
export interface Made {
  isDeleted(): boolean;
  delete(): void;
}

/**
 * Every object of vtk.js made from here to the test's end, in its order, by its class: what a drawing says it kept or
 * deleted is held against the objects themselves.
 */
export function makes(): { actors: vtkActor[]; all: Made[] } {
  const made = { actors: [] as vtkActor[], all: [] as Made[] };
  const watch = (kind: { newInstance: (given?: never) => Made }, heard?: (each: Made) => void): void => {
    const real = kind.newInstance;
    const spy = vi.spyOn(kind, "newInstance").mockImplementation((given) => {
      const each = real(given);
      made.all.push(each);
      heard?.(each);
      return each;
    });
    onTestFinished(() => void spy.mockRestore());
  };
  watch(vtkActor, (each) => void made.actors.push(each as vtkActor));
  watch(vtkMapper);
  watch(vtkPolyData);
  watch(vtkLookupTable);
  watch(vtkTexture);
  return made;
}

/** The context the view's canvas draws by. */
export function contextOf(view: Mounted): WebGL2RenderingContext {
  const found = one<HTMLCanvasElement>(view, "canvas").getContext("webgl2");
  if (found === null) throw new Error("the view's canvas draws by no WebGL 2 context");
  return found;
}

/** Take the context of the view's canvas away, as a browser that holds too many does. */
export function takeContext(view: Mounted): WEBGL_lose_context {
  const extension = contextOf(view).getExtension("WEBGL_lose_context");
  if (extension === null) throw new Error("the browser lets no context be taken away");
  extension.loseContext();
  return extension;
}

/** Have the browser give no canvas made from here on a WebGL context, until what is returned is called or the test ends. */
export function refuseContexts(): () => void {
  const real = HTMLCanvasElement.prototype.getContext;
  const before = new Set(document.querySelectorAll("canvas"));
  const spy = vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockImplementation(function (
    this: HTMLCanvasElement,
    ...given: unknown[]
  ) {
    return String(given[0]).includes("webgl") && !before.has(this) ? null : Reflect.apply(real, this, given);
  } as typeof real);
  const again = (): void => void spy.mockRestore();
  // Mol* leaves the refusal of its own context unhandled, beside the view's.
  const unhandled = (event: PromiseRejectionEvent): void => {
    if (String(event.reason).includes("Could not create a WebGL rendering context")) event.stopImmediatePropagation();
  };
  window.addEventListener("unhandledrejection", unhandled, true);
  onTestFinished(() => {
    again();
    window.removeEventListener("unhandledrejection", unhandled, true);
  });
  return again;
}

/** How many of the view's pixels are drawn: they differ from the commonest colour of its canvas. */
export async function inked(view: Mounted): Promise<number> {
  const { data } = await shot(one(view, "canvas"));
  const counts = new Map<number, number>();
  for (let at = 0; at < data.length; at += 4) {
    const colour = (data[at] << 16) | (data[at + 1] << 8) | data[at + 2];
    counts.set(colour, (counts.get(colour) ?? 0) + 1);
  }
  return data.length / 4 - Math.max(...counts.values());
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
  // The signs that the recorded tables hold beyond ASCII: a minus sign, a narrow and a thin space, and a few symbols.
  "\u2212": "$-$",
  "\u202f": "\\,",
  "\u2009": "\\,",
  "×": "$\\times$",
  φ: "$\\varphi$",
};
// The raised digits and signs of the server's texts, each as mathematics writes it.
const RAISED = new Map([..."⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"].map((each, at) => [each, "0123456789+-"[at]]));
const raised = (text: string): string =>
  text.replace(/[⁰¹²³⁴-⁹⁺⁻]+/g, (run) => `$^{${[...run].map((each) => RAISED.get(each)).join("")}}$`);
/** A sentence as a LaTeX text writes it, its mathematics between `$` signs as it is. */
export const latex = (sentence: string): string =>
  sentence
    .split("$")
    .map((part, at) => (at % 2 ? `$${part}$` : raised([...part].map((each) => LATEX[each] ?? each).join(""))))
    .join("");

/** The *Export* menu's entries by name, as the open menu shows them, or null while it is closed (VER-125 (i)). */
export function exportsOf(view: Mounted): (string | null)[] | null {
  const open = tool(view, "export").getAttribute("aria-expanded") === "true";
  const menus = all(view, "[role='menu']");
  expect(menus.map((each) => each.checkVisibility())).toEqual(open ? [true] : []);
  return open ? all(view, "[role='menuitem']").map((each) => each.getAttribute("aria-label")) : null;
}

/**
 * Walk the *Export* menu by the keys alone: Enter opens it on its first entry, the arrow keys go round it and Escape
 * closes it with the focus back on its button (VER-125 (i)).
 */
export async function walkExports(view: Mounted, names: string[]): Promise<void> {
  const strip = all(view, ".np-views-strip > button");
  expect(strip.at(-1)).toBe(tool(view, "export"));
  expect(tool(view, "export").getAttribute("aria-label")).toBe("Export");
  expect(exportsOf(view)).toBeNull();
  const at = (): string | null | undefined => document.activeElement?.getAttribute("aria-label");
  tool(view, "export").focus();
  await userEvent.keyboard("{Enter}");
  expect(exportsOf(view)).toEqual(names);
  expect(at()).toBe(names[0]);
  await userEvent.keyboard("{ArrowDown}");
  expect(at()).toBe(names[1]);
  await userEvent.keyboard("{ArrowUp}{ArrowUp}");
  expect(at()).toBe(names.at(-1));
  await userEvent.keyboard("{Escape}");
  expect(exportsOf(view)).toBeNull();
  expect(document.activeElement).toBe(tool(view, "export"));
}

/** What a scene with nothing drawn holds: a button that names a command of the workbench and what it is given. */
export const NEXT = {
  id: "to-tool",
  label: "Go to Protonation",
  command: "app:show-tool",
  args: { item: "molecular/pore", tool: "molecular:protonation", focus: "action" },
};

/** Expect the view to show `said` and one button that runs what `NEXT` names, and press it. */
export async function leadsOn(view: Mounted, said: string): Promise<void> {
  await eventually(() => one(view, "[data-next]").checkVisibility()).toBe(true);
  expect(view.element.textContent).toContain(said);
  const buttons = all<HTMLButtonElement>(view, "[data-next]");
  expect(buttons.map((each) => each.textContent)).toEqual([NEXT.label]);
  // The scene read again draws the button anew: a user who stands on it by the keyboard stays on it.
  const [stood] = buttons;
  stood.focus();
  view.changed(TOPIC);
  await eventually(() => one(view, "[data-next]") !== stood).toBe(true);
  expect(document.activeElement).toBe(one(view, "[data-next]"));
  await press(() => one(view, "[data-next]"));
  expect(view.executed).toEqual([{ id: NEXT.command, args: NEXT.args }]);
}
