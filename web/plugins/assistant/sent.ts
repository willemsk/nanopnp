// The view `assistant:sent`, *Sent data* (FR-57): each request of one conversation that went to its service, and the
// pieces that the chosen one was made of, whole and in their order. *Copy* gives the exact text that left the computer.
// A request that was sent never changes, so the list grows as the conversation goes on and what is open stays. A
// conversation that is deleted takes what the view shows with it.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";
import { copyText, tipped } from "../views/chrome";

/** One request, as the read `sent` lists it. */
interface Request {
  at: string;
  messages: number;
  bytes: number;
  key: boolean;
  tokens_read: number | null;
  /** Why it had no answer; null where it had one. */
  failed: string | null;
}

interface Sent {
  address: string | null;
  model: string | null;
  /** The user's first words. */
  words: string;
  requests: Request[];
}

interface Piece {
  who: "instructions" | "actions" | "user" | "model" | "answer";
  /** The actions of the piece by their own names, and each one's plain name. */
  actions: string[];
  names: string[];
  characters: number;
  text: string;
}

/** The read `sent-body`: the exact text, its pieces, and the words that stand in the place of what was left out. */
interface Body {
  text: string;
  pieces: Piece[];
  instead: string[];
}

const TOPIC = "assistant:conversation";
const NARROW = "\u202f";
const DAY = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", year: "numeric" });
const TIME = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
const whole = (value: number): string => value.toLocaleString("en-GB");
const size = (bytes: number): string => `${whole(Math.max(1, Math.round(bytes / 1000)))}${NARROW}kB`;
const many = (count: number, one: string): string => `${whole(count)} ${one}${count === 1 ? "" : "s"}`;

function made<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className = "",
  ...inside: (string | Node)[]
): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  if (className !== "") element.className = className;
  element.append(...inside);
  return element;
}

/** A refusal of the server's in words; null for a connection that was lost. */
function refusalOf(error: unknown): string | null {
  const refusal = (error as { refusal?: unknown } | null)?.refusal;
  return typeof refusal === "string" ? refusal : null;
}

/** How many of the requests took a key along. */
function withKeys(requests: Request[]): string {
  const keyed = requests.filter(({ key }) => key).length;
  if (keyed === 0) return "without a key";
  if (keyed === requests.length) return requests.length === 1 ? "with the key" : "each with the key";
  return `${keyed} of them with the key`;
}

/** What a piece is called, and the raw name of the action that answered. */
function named({ who, actions, names }: Piece, model: string | null): [string, string?] {
  if (who === "instructions") return ["Instructions"];
  if (who === "actions") return [`Actions (${actions.length})`];
  if (who === "user") return ["You"];
  if (who === "answer") return [names[0] ?? actions[0] ?? "Answer", actions[0]];
  return [`${model ?? "The model"}${actions.length === 0 ? "" : `: ${many(actions.length, "action")}`}`];
}

/** A text with each phrase that stands in the place of something left out underlined. */
function underlined(text: string, instead: string[]): (string | Node)[] {
  const phrases = [...instead]
    .sort((a, b) => b.length - a.length)
    .map((each) => each.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  if (phrases.length === 0) return [text];
  return text
    .split(new RegExp(`(${phrases.join("|")})`))
    .map((each, at) => (at % 2 === 1 ? made("u", "", each) : each));
}

export function mountSent(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const id = context.subject.conversation;
  const root = made("div", "np-sent");
  const list = made("div", "np-sent-list");
  const body = made("div", "np-sent-body");
  body.setAttribute("role", "region");
  body.setAttribute("aria-label", "Parts of the request");
  element.replaceChildren(made("div", "np-sent-view", root));
  let disposed = false;
  let sent: Sent | null = null;
  /** The request that is open, counted from 0; the first opens. */
  let open = 0;
  /** The request that `body` shows, null for none. */
  let shown: number | null = null;

  const empty = (): void => {
    root.replaceChildren();
    list.replaceChildren();
    body.replaceChildren();
    sent = null;
    shown = null;
  };

  const failed = (error: unknown): void => {
    if (disposed) return;
    const refusal = refusalOf(error);
    // A lost connection empties nothing: what was sent stands, and the view reads again once it is back.
    if (refusal === null) return;
    empty();
    workbench.views.refused(context.id, refusal);
  };

  const drawBody = ({ text, pieces, instead }: Body): void => {
    const copy = made("button", "np-Button", "Copy");
    copy.type = "button";
    copy.setAttribute("aria-label", "Copy the exact text of this request");
    tipped(copy, "Copy the exact text that left this computer");
    copy.addEventListener("click", () => void copyText(text, copy));
    const leftOut = pieces.some(({ text: held }) => instead.some((phrase) => held.includes(phrase)));
    const note = made("p", "", made("u", "", "Underlined"), " text replaces what was left out.");
    body.replaceChildren(
      made("div", "np-sent-exact", ...(leftOut ? [note] : []), copy),
      ...pieces.map((piece) => {
        const [name, raw] = named(piece, sent?.model ?? null);
        const head = made("summary", "", made("span", "np-sent-name", name));
        if (raw !== undefined) head.append(made("code", "", raw));
        head.append(made("span", "np-sent-size", many(piece.characters, "character")));
        const held = made("details", "np-sent-piece", head, made("pre", "", ...underlined(piece.text, instead)));
        held.dataset.who = piece.who;
        // The user's own words stand open, and the longer rest a press away.
        held.open = piece.who === "user";
        return held;
      }),
    );
  };

  const readBody = async (): Promise<void> => {
    const place = open;
    try {
      const found = await workbench.server.read<Body>("sent-body", { id, request: place });
      if (disposed || place !== open || sent === null) return;
      shown = place;
      drawBody(found);
      body.scrollTop = 0;
    } catch (error) {
      if (disposed || place !== open) return;
      failed(error);
      // What a lost connection leaves is of the request before, which is then the open one again.
      if (sent === null || shown === null) return;
      open = shown;
      drawList(sent);
    }
  };

  const drawList = ({ words, address, requests }: Sent): void => {
    const held = list.contains(document.activeElement);
    const head = made("tr");
    for (const [title, number] of [["Time"], ["Messages", true], ["Size", true], ["Tokens", true]] as [
      string,
      true?,
    ][]) {
      const cell = made("th", number ? "np-sent-number" : "", title);
      cell.scope = "col";
      head.append(cell);
    }
    const rows = requests.map((request, place) => {
      const at = new Date(request.at);
      const press = made("button", "np-Link", made("time", "", TIME.format(at)));
      press.type = "button";
      press.setAttribute("aria-label", `Request ${place + 1}, at ${TIME.format(at)}`);
      press.addEventListener("click", () => {
        open = place;
        if (sent !== null) drawList(sent);
        if (shown !== place) void readBody();
      });
      const tokens =
        request.failed !== null
          ? "no answer"
          : request.tokens_read === null
            ? "not reported"
            : whole(request.tokens_read);
      const row = made(
        "tr",
        "",
        made("td", "", press),
        ...[whole(request.messages), size(request.bytes), tokens].map((each) => made("td", "np-sent-number", each)),
      );
      row.dataset.request = String(place);
      if (place === open) press.setAttribute("aria-current", "true");
      return row;
    });
    const first = made("strong", "", words);
    first.title = words;
    const summary = made("div", "np-sent-summary", first);
    if (requests.length > 0) {
      const day = DAY.format(new Date(requests[0].at));
      const said = `${day}. ${many(requests.length, "request")} to `;
      summary.append(
        made(
          "p",
          "",
          said,
          ...(address ?? "").split(/(?<=[^/:]\/)/).flatMap((part) => [part, made("wbr")]),
          `, ${withKeys(requests)}.`,
        ),
      );
    } else summary.append(made("p", "", "Nothing was sent."));
    list.replaceChildren(
      summary,
      ...(rows.length > 0 ? [made("table", "", made("thead", "", head), made("tbody", "", ...rows))] : []),
    );
    if (held) list.querySelector<HTMLElement>("[aria-current]")?.focus();
  };

  let reading = false;
  let again = false;
  const read = async (): Promise<void> => {
    // One read at a time: a topic heard meanwhile reads once more after it.
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      const found = await workbench.server.read<Sent>("sent", { id });
      if (disposed) return;
      workbench.views.refused(context.id, null);
      const first = sent === null;
      sent = found;
      if (first) root.replaceChildren(list, body);
      drawList(found);
      if (shown === null && found.requests.length > 0) void readBody();
    } catch (error) {
      failed(error);
    } finally {
      reading = false;
      if (again && !disposed) {
        again = false;
        void read();
      }
    }
  };
  const stop = workbench.server.on(TOPIC, () => void read());
  void read();

  return {
    probe: () => ({ requests: sent?.requests.length ?? 0, open, pieces: body.querySelectorAll("details").length }),
    dispose() {
      disposed = true;
      stop();
    },
  };
}
