// What the assistant's component tests share: the page over the recorded project `assistant/assisted`, its column, and
// the assistant's state and conversation as the server's own writes would change them.

import { onTestFinished } from "vitest";
import type { AssistantState, Entry, KeptList, Service, Talk } from "../../src/frame/assistant/held";
import type { OpenPage } from "../page";
import { all, found } from "./frame";

export const COLUMN = "[data-region='assistant']";
/** The section of the settings in which the service is set and switched on. */
export const SETUP = "[data-assistant-setup]";
export const HOST = "models.example.org";
export const ADDRESS = `https://${HOST}/v1/chat/completions`;
/** The recorded conversation that goes on, and an older one. */
export const [CURRENT, OLDER] = ["3".repeat(16), "2".repeat(16)];

export const within = <T extends HTMLElement = HTMLElement>(selector: string): T[] => all<T>(`${COLUMN} ${selector}`);
export const pageShown = (): string | undefined => all(COLUMN)[0]?.dataset.page;
const textOf = (part: string): string => (all(part)[0]?.textContent ?? "").replace(/\s+/g, " ");
/** The text of the column, each run of spaces as one. */
export const said = (): string => textOf(COLUMN);
/** The same of the section of the settings. */
export const setupSaid = (): string => textOf(SETUP);

/** The recorded state, which a test changes, and the topic that says so. */
export function stated(page: OpenPage, change: Partial<AssistantState>): void {
  page.answers["assistant/state"] = { ...(page.answers["assistant/state"] as AssistantState), ...change };
  page.changed("assistant:state");
}

/** The recorded conversation with other entries, or changed in place. */
export function talked(page: OpenPage, change: (entries: Entry[]) => Entry[], more: Partial<Talk> = {}): void {
  const talk = page.answers["assistant/conversation"] as Talk;
  page.answers["assistant/conversation"] = { ...talk, ...more, entries: change(structuredClone(talk.entries)) };
  page.changed("assistant:conversation");
}

/** The writes of the assistant that the page sent, each its name and its values without the project's folder. */
export const sent = (page: OpenPage): [string, Record<string, unknown>][] =>
  page.writes
    .filter(({ name }) => name.startsWith("assistant/"))
    .map(({ name, values: { root: _, ...values } }) => [name.slice("assistant/".length), values]);

/** Open the column, once its page is drawn. */
export async function opened(page: OpenPage): Promise<void> {
  await page.execute("app:toggle-assistant", { folded: false });
  await found(`${COLUMN}[data-page]`);
  await page.quiet();
}

/** Open the settings on the assistant's service, once they are drawn. */
export async function settingUp(page: OpenPage): Promise<void> {
  await page.execute("app:assistant-settings");
  await found(SETUP);
  await page.quiet();
}

const endpointOf = ({ address, format }: Service): string =>
  format === "openai" ? `${address}/chat/completions` : `${address.replace(/\/v1$/, "")}/v1/messages`;

/** Answer the writes of the service, its key and its switch as the server does. */
export function serving(page: OpenPage): void {
  const now = (): AssistantState => page.answers["assistant/state"] as AssistantState;
  const set = (change: Partial<AssistantState>): AssistantState => {
    page.answers["assistant/state"] = { ...now(), ...change };
    return now();
  };
  const refuse = (refusal: string): never => {
    throw { refusal };
  };
  page.answers["write/assistant/service"] = (values: unknown) => {
    const { address, format, model } = values as Service;
    if (address.startsWith("http:"))
      refuse("The service is on another computer, so its address must start with https://.");
    const service = { address: address.replace(/\/$/, ""), format, model };
    const to = endpointOf(service);
    const stays = now().on && now().address === to;
    const before = now().on && !stays ? now().address : (now().before ?? null);
    return set({
      service,
      address: to,
      on: stays,
      before: before === to ? null : before,
      key: stays ? now().key : null,
    });
  };
  page.answers["write/assistant/key"] = (values: unknown) => {
    if ((values as { address: string }).address !== now().address) refuse("The service's address has changed.");
    return set({ key: "pasted" });
  };
  page.answers["write/assistant/enable"] = () => set({ on: true, before: null });
  page.answers["write/assistant/disable"] = () => set({ on: false, before: null });
  page.answers["write/assistant/forget-key"] = () => set({ key: null });
  page.answers["write/assistant/forget"] = (values: unknown) => {
    const id = (values as { conversation: string }).conversation;
    const list = page.answers["assistant/conversations"] as KeptList;
    const conversations = list.conversations.filter((each) => each.id !== id);
    page.answers["assistant/conversations"] = { ...list, conversations };
    return page.answers["assistant/conversations"];
  };
}

/** Until the test's end, hand each run of a command of `ids` to `run`, in the place of what it does. */
export async function taking(ids: string[], run: (id: string, args: unknown) => void): Promise<void> {
  const { commands } = await import("../../src/platform/commands");
  const { execute } = commands;
  commands.execute = async (id, args = {}) => {
    if (!ids.includes(id)) return execute.call(commands, id, args);
    run(id, args);
    return undefined;
  };
  onTestFinished(() => {
    commands.execute = execute;
  });
}
