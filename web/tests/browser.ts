// What a component test needs of the browser past Vitest's own `userEvent`: the colour scheme, and stand-ins for the
// clipboard, for a download and for a new tab, which a page of a parallel run shares or may not open; and a wide font.
// Each is undone after its test. The commands of web/vitest.config.mjs, `mouse`, `named` and `scheme`, are typed here.

import { onTestFinished } from "vitest";
import { commands } from "vitest/browser";
import { PATIENCE_MS } from "./patience";

export type Button = "left" | "middle" | "right";

/** One step of the real mouse, its points in CSS pixels of the test's own window. */
export type Step =
  | { do: "move"; x: number; y: number; steps?: number }
  | { do: "click" | "double"; x: number; y: number; button?: Button }
  | { do: "down" | "up"; button?: Button }
  | { do: "wheel"; dx?: number; dy?: number };

declare module "vitest/browser" {
  interface BrowserCommands {
    /** Move, press, release and turn the real mouse, step by step. A key held by `userEvent.keyboard` stays held. */
    mouse(steps: Step[]): Promise<void>;
    /**
     * How many elements have the role and exactly the accessible name. Vitest's own `getByRole` reads a name wrongly
     * where a style adds a glyph with a spoken text of its own, as `content: "\25b2" / ""`.
     */
    named(role: string, name: string): Promise<number>;
    /** Set the system's colour scheme, or give the browser's own back with null: `scheme` below undoes it. */
    scheme(colours: "dark" | "light" | null): Promise<void>;
  }
}

/** Set the system's colour scheme for this test, as `prefers-color-scheme` reads it. */
export async function scheme(colours: "dark" | "light"): Promise<void> {
  onTestFinished(() => commands.scheme(null));
  await commands.scheme(colours);
}

/** The middle of an element's box, in the window's pixels. */
export function middle(element: Element): { x: number; y: number } {
  const box = element.getBoundingClientRect();
  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
}

/** Wait for `count` animation frames. */
export async function frames(count: number): Promise<void> {
  for (let each = 0; each < count; each += 1) await new Promise((done) => requestAnimationFrame(done));
}

/** Link a style sheet of the built page in the head, before `first`, and wait for it. */
export function linked(href: string, first: ChildNode | null = document.head.firstChild): Promise<void> {
  const sheet = document.createElement("link");
  sheet.rel = "stylesheet";
  sheet.href = href;
  const loaded = new Promise<void>((done, failed) => {
    sheet.addEventListener("load", () => done());
    sheet.addEventListener("error", () => failed(new Error(`${href} was not served`)));
  });
  document.head.insertBefore(sheet, first);
  return loaded;
}

/** Wait for the fonts of what is drawn: the browser asks for one at its first use, and a text widens as it comes. */
export async function lettered(): Promise<void> {
  // A text drawn since the last frame asks for its font as it is laid out.
  document.body.getBoundingClientRect();
  while (document.fonts.status !== "loaded") await document.fonts.ready;
}

/** What gives the element a pointer aims at, asked anew at each try: a page that draws again may replace it. */
export type Find = () => Element | Promise<Element>;

/**
 * The middle of the element `find` gives, once it is scrolled into view, has stood still for two frames and takes the
 * press there itself, or a part of it does: a press that lands on what holds it, as on a hidden dialog's overlay, is
 * none. What the page measures itself by, as the pane's room for its footer, is right a frame after it is drawn, and a
 * menu slides in. An element that never comes to stand so fails, by what was wrong at the last try.
 */
export async function aim(find: Find): Promise<{ x: number; y: number }> {
  const until = Date.now() + PATIENCE_MS;
  for (;;) {
    try {
      const element = await find();
      element.scrollIntoView({ block: "nearest", inline: "nearest" });
      const before = middle(element);
      await frames(2);
      const at = middle(element);
      if (!element.isConnected) throw new Error("the element to press left the page");
      if (at.x !== before.x || at.y !== before.y) throw new Error("the element to press moves");
      const hit = document.elementFromPoint(at.x, at.y);
      if (!element.contains(hit))
        throw new Error(`${hit?.outerHTML.slice(0, 200) ?? "nothing"} takes the press meant for the element`);
      return at;
    } catch (error) {
      if (Date.now() >= until) throw error;
      await frames(1);
    }
  }
}

/**
 * Focus the element `find` gives, once it has kept the focus for two frames: one drawn anew leaves the focus behind, and
 * the keys pressed next would reach the page's body. One that never keeps it fails by its own text.
 */
export async function focus(find: Find): Promise<void> {
  const until = Date.now() + PATIENCE_MS;
  for (;;) {
    try {
      const element = (await find()) as HTMLElement;
      element.focus();
      await frames(2);
      if (document.activeElement === element && element.isConnected) return;
      throw new Error(`the focus did not stay on ${element.outerHTML.slice(0, 200)}`);
    } catch (error) {
      if (Date.now() >= until) throw error;
      await frames(1);
    }
  }
}

/**
 * Click with the real mouse, or double-click, the element `find` gives, once a pointer can aim at it.
 * `userEvent.click` finds the element again by its role and name, which it reads wrongly as `named` says.
 */
export async function press(find: Find, how: "click" | "double" = "click", button: Button = "left"): Promise<void> {
  await commands.mouse([{ do: how, ...(await aim(find)), button }]);
}

/** Press the real mouse at `from`, move it by `by` in two steps, and release it. */
export async function drag(
  from: { x: number; y: number },
  by: { x: number; y: number },
  button: Button = "left",
): Promise<void> {
  const steps: Step[] = [
    { do: "move", ...from },
    { do: "down", button },
    { do: "move", x: from.x + by.x / 2, y: from.y + by.y / 2 },
    { do: "move", x: from.x + by.x, y: from.y + by.y },
    { do: "up", button },
  ];
  await commands.mouse(steps);
}

/** The clipboard's one text, which the page writes and reads and the test sets. */
export interface Clipboard {
  text: string;
}

/** Stand in for `navigator.clipboard`: the real one is one for every page of a run, and asks for a permission. */
export function clipboard(): Clipboard {
  const held: Clipboard = { text: "" };
  const standIn = {
    writeText: async (text: string): Promise<void> => {
      held.text = text;
    },
    write: async (items: ClipboardItem[]): Promise<void> => {
      for (const item of items) {
        if (item.types.includes("text/plain")) held.text = await (await item.getType("text/plain")).text();
      }
    },
    readText: async (): Promise<string> => held.text,
  };
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: standIn });
  // The browser's own is the prototype's, which the stand-in hid.
  onTestFinished(() => void Reflect.deleteProperty(navigator, "clipboard"));
  return held;
}

/** A file a click saved: its name and its bytes. */
export interface Saved {
  name: string;
  blob: Blob;
}

/** List each link clicked with a `download` name, from now on, and start no download. */
export function saved(): Saved[] {
  const found: Saved[] = [];
  const blobs = new Map<string, Blob>();
  const { createObjectURL } = URL;
  const { click } = HTMLAnchorElement.prototype;
  URL.createObjectURL = (source: Blob | MediaSource): string => {
    const address = createObjectURL.call(URL, source);
    if (source instanceof Blob) blobs.set(address, source);
    return address;
  };
  HTMLAnchorElement.prototype.click = function (this: HTMLAnchorElement): void {
    if (!this.download) {
      click.call(this);
      return;
    }
    const blob = blobs.get(this.href);
    if (blob === undefined) throw new Error(`the link saves ${this.href}, an address made of no blob of this test`);
    found.push({ name: this.download, blob });
  };
  onTestFinished(() => {
    URL.createObjectURL = createObjectURL;
    HTMLAnchorElement.prototype.click = click;
  });
  return found;
}

/** A tab the page opened: the address it was sent to last, whether it was closed, and what it holds of this page. */
export interface Tab {
  address: string;
  closed: boolean;
  opener: unknown;
}

/** Stand in for `window.open` and list each tab opened, from now on; `blocked` opens none, as a browser may. */
export function tabs(blocked = false): Tab[] {
  const found: Tab[] = [];
  const { open } = window;
  window.open = (address?: string | URL): Window | null => {
    if (blocked) return null;
    const tab: Tab = { address: String(address ?? ""), closed: false, opener: window };
    found.push(tab);
    const location = {
      get href(): string {
        return tab.address;
      },
      set href(to: string) {
        tab.address = to;
      },
    };
    const standIn = {
      location,
      get closed(): boolean {
        return tab.closed;
      },
      set opener(value: unknown) {
        tab.opener = value;
      },
      close(): void {
        tab.closed = true;
      },
    };
    return standIn as unknown as Window;
  };
  onTestFinished(() => {
    window.open = open;
  });
  return found;
}

/** A font a tenth wider than the workbench's own, which a machine without that one falls back to. */
export function wideFont(): void {
  const style = document.createElement("style");
  style.textContent = ':root { --font-ui: "DejaVu Sans", Verdana, sans-serif !important; }';
  document.head.append(style);
  onTestFinished(() => style.remove());
}
