// What the frame's component tests share: the page's own elements waited for, pressed and read, and the fixture plugin
// `panes`'s recorded form as its writes would change it.

import { expect, vi } from "vitest";
import { type Find, focus, frames, press } from "../browser";
import { type OpenPage, pending } from "../page";
import { PATIENCE_MS } from "../patience";
import { still } from "../views/helpers";

export const STUDY = "study/charged-tube";
export const FORM = `panes/form?item=${STUDY}&tool=panes:served`;
export const FILE_FORM = `panes/form?item=${STUDY}&tool=panes:file`;

const WITHIN = { timeout: PATIENCE_MS, interval: 20 };

/** `expect.poll`, read again every 20 ms. */
export const eventually = <T>(read: () => T | Promise<T>, message?: string) =>
  expect.poll(read, { ...WITHIN, message });

export const all = <T extends HTMLElement = HTMLElement>(selector: string, within: ParentNode = document): T[] => [
  ...within.querySelectorAll<T>(selector),
];

/** The first element of `selector` now, for a wait that asks again where there is none. */
export function first<T extends HTMLElement = HTMLElement>(selector: string, within: ParentNode = document): T {
  const [each] = all<T>(selector, within);
  if (each === undefined) throw new Error(`nothing stands at ${selector}`);
  return each;
}

/** The one element of `selector`, once it stands. */
export const found = <T extends HTMLElement = HTMLElement>(selector: string, within: ParentNode = document) =>
  vi.waitFor(() => first<T>(selector, within), WITHIN);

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
export const drawn = (): Promise<void> => frames(2);

/**
 * What gives the element of a selector, or the one `find` gives, once the page has no request in flight: an answer drawn
 * between a press and its release, or between the focus and the key, puts another element there, and nothing is heard.
 */
const settledAt =
  (find: string | Find): Find =>
  async () => {
    const element = await (typeof find === "string" ? found(find) : find());
    const waiting = pending();
    if (waiting !== 0) throw new Error(`the page still waits on ${waiting} requests`);
    return element;
  };

/** Press the element of a selector, or the one `find` gives, once it stands and a pointer can aim at it. */
export const pressed = (find: string | Find, how: "click" | "double" = "click"): Promise<void> =>
  press(settledAt(find), how);

/** Focus the element of a selector, or the one `find` gives, once it stands and keeps the focus. */
export const focused = (find: string | Find): Promise<void> => focus(settledAt(find));

/**
 * Wait until a dialog holds the focus. It takes it a frame after it is drawn, while the page behind it has lost it: a
 * key pressed between the two reaches the page's body, and the dialog never hears it.
 */
export const dialogFocused = () =>
  eventually(() => document.activeElement?.closest("[role='dialog']") ?? null, "a dialog's focus").not.toBeNull();

/** Press the button named exactly `name`, within `within` where it is given. */
export const button = (name: string, within = "") => pressed(() => named(`${within} button`, name));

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

/** The areas of the views, once their boxes stand still, each view's id as it reads. */
export async function areas(page: OpenPage): Promise<Area[]> {
  await page.quiet();
  return (await still(() => page.state().boxes as Area[])).map((box) => ({
    ...box,
    views: box.views.map(decodeURIComponent),
  }));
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

/** Answer each read of a model that a test makes, renames or adds with the charged tube's own of its kind. */
export function anyModel(page: OpenPage): void {
  for (const key of Object.keys(page.answers)) {
    const [read, query] = key.split("?");
    if (query?.includes("charged-tube") && /^(physics|continuum)\//.test(read))
      page.answers[read] ??= () => page.answers[key];
  }
}

/** The items of a kind the project's recorded answer holds, to which a test adds. */
export interface Item {
  name: string;
  changed: boolean;
  refused: boolean;
}
export const items = (page: OpenPage): Record<string, Item[]> =>
  (page.answers["frame/project"] as { items: Record<string, Item[]> }).items;
