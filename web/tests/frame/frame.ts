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

/** Wait for two animation frames, in which what a handler set is drawn. */
export const drawn = (): Promise<void> =>
  new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done())));

/** Press the element `find` gives, once it stands still under the pointer: a menu slides in, a dialog may lie over. */
export async function pressed(find: string | (() => Promise<Element>), how: "click" | "double" = "click") {
  const element = await (typeof find === "string" ? found(find) : find());
  await vi.waitFor(async () => {
    element.scrollIntoView({ block: "nearest", inline: "nearest" });
    const before = element.getBoundingClientRect();
    await drawn();
    const box = element.getBoundingClientRect();
    if (box.x !== before.x || box.y !== before.y) throw new Error("the element to press moves");
    const hit = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
    if (hit === null || !(element.contains(hit) || hit.contains(element)))
      throw new Error("the element to press is covered");
  }, WITHIN);
  await press(element, how);
}

/** Press the button named exactly `name`, within `within` where it is given. */
export const button = (name: string, within?: string) =>
  pressed(async () => named("button", name, within === undefined ? document : await found(within)));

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

/** A field of a served form's answer. */
export interface Field {
  id: string;
  value: unknown;
  changed: string | null;
}

/** The first section of the fixture's form `read`, which a test changes as the fixture's write would. */
export const section = (page: OpenPage, read = FORM) =>
  (page.answers[read] as { sections: { notes: Record<string, unknown>[]; fields: Field[] }[] }).sections[0];

const NOTE = { tone: "info", list: null, terms: null, actions: [], detail: null, verdict: false, quiet: false };

/** A note of a served form's answer. */
export const note = (id: string, title: string, lines: string[], more: Record<string, unknown> = {}) => ({
  ...NOTE,
  id,
  title,
  lines,
  ...more,
});

/** The id of the fixture's pane `n`, of `item` where it names one. */
export function pane(n: string, item?: string): string {
  const query = Object.entries({ n, ...(item && { item }) }).sort(([a], [b]) => (a < b ? -1 : 1));
  return `panes:pane?${query.map(([key, value]) => `${key}=${encodeURIComponent(value)}`).join("&")}`;
}

/** Show the fixture's served form under the study, and wait until it is drawn, shown or not. */
export async function servedForm(page: OpenPage): Promise<void> {
  // Study's own tools stand before the fixture's under the study: its row is chosen by its tool.
  await page.execute("app:show-tool", { item: STUDY, tool: "panes:served" });
  await found("[data-tool='panes:served'] [data-field='panes.count']");
}

/** The items of a kind the project's recorded answer holds, to which a test adds. */
export interface Item {
  name: string;
  changed: boolean;
  refused: boolean;
}
export const items = (page: OpenPage): Record<string, Item[]> =>
  (page.answers["frame/project"] as { items: Record<string, Item[]> }).items;
