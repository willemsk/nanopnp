// What the frame's component tests share: the page's own elements waited for, pressed and read, and the fixture plugin
// `panes`'s recorded form as its writes would change it.

import { expect, vi } from "vitest";
import { press } from "../browser";
import type { OpenPage } from "../page";

export const STUDY = "study/charged-tube";
export const FORM = `panes/form?item=${STUDY}&tool=panes:served`;
export const FILE_FORM = `panes/form?item=${STUDY}&tool=panes:file`;

const WITHIN = { timeout: 10_000, interval: 20 };

/** `expect.poll` with this suite's own patience, which a loaded machine needs. */
export const eventually = <T>(read: () => T | Promise<T>) => expect.poll(read, WITHIN);

export const all = <T extends HTMLElement = HTMLElement>(selector: string, within: ParentNode = document): T[] => [
  ...within.querySelectorAll<T>(selector),
];

/** The one element of `selector`, once it stands. */
export const found = <T extends HTMLElement = HTMLElement>(selector: string, within: ParentNode = document) =>
  vi.waitFor((): T => {
    const [first] = all<T>(selector, within);
    if (first === undefined) throw new Error(`nothing stands at ${selector}`);
    return first;
  }, WITHIN);

/** The name an element is given: its label's, or its own text. */
export const nameOf = (element: Element): string =>
  (element.getAttribute("aria-label") ?? element.textContent ?? "").trim();

/** The element of `selector` named exactly `name`, once it stands. */
export const named = <T extends HTMLElement = HTMLElement>(
  selector: string,
  name: string,
  within: ParentNode = document,
) =>
  vi.waitFor((): T => {
    const each = all<T>(selector, within).find((one) => nameOf(one) === name);
    if (each === undefined) throw new Error(`no ${selector} is named ${name}`);
    return each;
  }, WITHIN);

/** Press the element `find` gives, once it stands under the pointer: a dialog closing may lie over it. */
export async function pressed(find: string | (() => Promise<Element>), how: "click" | "double" = "click") {
  const element = await (typeof find === "string" ? found(find) : find());
  await vi.waitFor(() => {
    element.scrollIntoView({ block: "nearest", inline: "nearest" });
    const box = element.getBoundingClientRect();
    const hit = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
    if (hit === null || !(element.contains(hit) || hit.contains(element)))
      throw new Error("the element to press is covered");
  }, WITHIN);
  await press(element, how);
}

/** Press the button named exactly `name`, within `within` where it is given. */
export const button = (name: string, within?: string) =>
  pressed(async () => named("button", name, within === undefined ? document : await found(within)));

/** Wait for two animation frames, in which what a handler set is drawn. */
export const drawn = (): Promise<void> =>
  new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done())));

/** Wait until what a key or a command set is drawn, with the reads it started. */
export async function settled(page: OpenPage): Promise<void> {
  await drawn();
  await page.quiet();
  await drawn();
}

export const focusedField = (): string | null =>
  document.activeElement?.closest<HTMLElement>("[data-field]")?.dataset.field ?? null;

/** Each view's id as it reads, its subject no longer percent-encoded. */
export const viewIds = (): string[] =>
  all("[data-view-id]").map((each) => decodeURIComponent(each.dataset.viewId ?? ""));

interface Area {
  views: string[];
  left: number;
  top: number;
  width: number;
  height: number;
}

/** The areas of the views, once their boxes stand the same over two frames, each view's id as it reads. */
export async function areas(page: OpenPage): Promise<Area[]> {
  const boxes = (): string => JSON.stringify(page.state().boxes);
  await vi.waitFor(async () => {
    const before = boxes();
    await drawn();
    if (boxes() !== before) throw new Error("the areas still move");
  }, WITHIN);
  return (page.state().boxes as Area[]).map((box) => ({ ...box, views: box.views.map(decodeURIComponent) }));
}
