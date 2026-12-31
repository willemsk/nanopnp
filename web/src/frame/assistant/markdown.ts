// The assistant's text read as blocks (FR-57): paragraphs, headings, lists, tables, fenced code and quotes, and within
// a line bold, italic and code. It is a reader of the project's own, which knows no link, no image and no HTML: these,
// and whatever else it does not know, stay as they were typed, so that nothing of a text reaches another host.
//
// The server cuts a text at its numbers and not at its marks, so that one table may lie in many parts. Each number is
// therefore read as one character that no text holds, and put back where that character stands.

import type { Part } from "./held";

/** A piece of a line: a text as it is, a number, or pieces with a mark around them. */
export type Inline = string | Part | { mark: "strong" | "em" | "code"; of: Inline[] };

export interface Item {
  of: Inline[];
  /** The list under it, null for none. */
  under: Item[] | null;
}

type Align = "left" | "right" | "center" | null;

export type Block =
  | { kind: "paragraph" | "heading"; of: Inline[] }
  | { kind: "code"; of: Inline[] }
  | { kind: "list"; items: Item[] }
  | { kind: "table"; align: Align[]; head: Inline[][]; rows: Inline[][][] }
  | { kind: "quote"; of: Block[] };

/** The characters that Unicode leaves to private use, of which none may come from the model: they stand for numbers. */
const PRIVATE = /[\u{E000}-\u{F8FF}\u{F0000}-\u{FFFFD}\u{100000}-\u{10FFFD}]/gu;
const FIRST = 0xf0000;
const LAST = 0xffffd;
const NUMBER = /[\u{F0000}-\u{FFFFD}]/u;

/** How deep quotes, and marks, may stand in one another: a model that repeats itself may open thousands. */
const NESTED_MOST = 8;

const FENCE = /^ {0,3}(`{3,}|~{3,})[^`]*$/;
const HEADING = /^ {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*$/;
const QUOTE = /^ {0,3}> ?(.*)$/;
const ITEM = /^(\s*)[-*]\s+(.*)$/;
const RULE = /^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$/;

/** A line's cells, cut at each `|` that no `\` stands before. */
function cells(line: string): string[] {
  const inner = line
    .trim()
    .replace(/^\|/, "")
    .replace(/(?<!\\)\|$/, "");
  return inner.split(/(?<!\\)\|/).map((cell) => cell.trim().replaceAll("\\|", "|"));
}

const aligned = (cell: string): Align => {
  const [left, right] = [cell.startsWith(":"), cell.endsWith(":")];
  return left && right ? "center" : right ? "right" : left ? "left" : null;
};

/** Whether a table's head stands on `line` with its rule on the next. */
const heads = (line: string, next: string | undefined): boolean =>
  next !== undefined && line.includes("|") && RULE.test(next) && cells(line).length === cells(next).length;

const starts = (line: string, next: string | undefined): boolean =>
  FENCE.test(line) || HEADING.test(line) || QUOTE.test(line) || ITEM.test(line) || heads(line, next);

const MARKS = [
  ["***", ["strong", "em"]],
  ["___", ["strong", "em"]],
  ["**", ["strong"]],
  ["__", ["strong"]],
  ["*", ["em"]],
  ["_", ["em"]],
] as const;

const wordly = (character: string | undefined): boolean => character !== undefined && /[\p{L}\p{N}_]/u.test(character);

/** Read the pieces of a text, each number put back by its character. */
class Reader {
  constructor(private readonly numbers: readonly Part[]) {}

  /** A text with no mark in it, cut at its numbers. */
  plain(text: string): Inline[] {
    const found: Inline[] = [];
    let held = "";
    for (const character of text) {
      const number = NUMBER.test(character) ? this.numbers[(character.codePointAt(0) ?? 0) - FIRST] : undefined;
      if (number === undefined) {
        held += character;
        continue;
      }
      if (held !== "") found.push(held);
      found.push(number);
      held = "";
    }
    if (held !== "") found.push(held);
    return found;
  }

  /**
   * A line's pieces. A mark opens before a character that is no space and ends after one, with no letter or digit on
   * its outer side, so that `2*3*4` and `current_A_max` stay as they are; one that never ends stays as it was typed.
   */
  line(text: string, depth = 0): Inline[] {
    if (depth >= NESTED_MOST) return this.plain(text);
    const pieces: Inline[][] = [];
    let rest = text;
    let from = 0;
    while (from < rest.length) {
      const at = rest.slice(from).search(/[`*_]/);
      if (at < 0) break;
      const start = from + at;
      const found = rest[start] === "`" ? this.code(rest, start) : this.marked(rest, start, depth);
      if (found !== null) {
        pieces.push(this.plain(rest.slice(0, start)), [found.of]);
        rest = rest.slice(found.end);
        from = 0;
        continue;
      }
      // No mark opens here: go on after the whole run of this character.
      const run = /^(`+|\*+|_+)/.exec(rest.slice(start));
      from = start + (run?.[0].length ?? 1);
    }
    pieces.push(this.plain(rest));
    return pieces.flat();
  }

  private code(text: string, start: number): { of: Inline; end: number } | null {
    const ticks = /^`+/.exec(text.slice(start))?.[0] ?? "`";
    for (let at = start + ticks.length; at < text.length; ) {
      const end = text.indexOf(ticks, at);
      if (end < 0) return null;
      if (text[end + ticks.length] !== "`" && text[end - 1] !== "`")
        return {
          of: { mark: "code", of: this.plain(text.slice(start + ticks.length, end)) },
          end: end + ticks.length,
        };
      at = end + (/^`+/.exec(text.slice(end))?.[0].length ?? 1);
    }
    return null;
  }

  private marked(text: string, start: number, depth: number): { of: Inline; end: number } | null {
    if (wordly(text[start - 1])) return null;
    for (const [mark, tags] of MARKS) {
      const next = text[start + mark.length] ?? " ";
      if (!text.startsWith(mark, start) || /\s/.test(next) || (mark.length === 1 && next === mark)) continue;
      for (let end = text.indexOf(mark, start + mark.length + 1); end >= 0; end = text.indexOf(mark, end + 1)) {
        // The last of a run of marks ends it, so that `**a *b***` closes both.
        if (/\s/.test(text[end - 1]) || text[end + mark.length] === mark[0] || wordly(text[end + mark.length]))
          continue;
        const of = this.line(text.slice(start + mark.length, end), depth + 1);
        const made = [...tags].reverse().reduce<Inline[]>((inner, tag) => [{ mark: tag, of: inner }], of);
        return { of: made[0], end: end + mark.length };
      }
    }
    return null;
  }

  blocks(lines: string[], depth = 0): Block[] {
    const found: Block[] = [];
    let at = 0;
    while (at < lines.length) {
      const line = lines[at];
      if (line.trim() === "") {
        at += 1;
        continue;
      }
      const fence = FENCE.exec(line)?.[1];
      if (fence !== undefined) {
        const inside: string[] = [];
        for (at += 1; at < lines.length && !lines[at].trim().startsWith(fence); at += 1) inside.push(lines[at]);
        at += 1;
        found.push({ kind: "code", of: this.plain(inside.join("\n")) });
        continue;
      }
      const heading = HEADING.exec(line);
      if (heading !== null) {
        found.push({ kind: "heading", of: this.line(heading[1]) });
        at += 1;
        continue;
      }
      if (depth < NESTED_MOST && QUOTE.test(line)) {
        const inside: string[] = [];
        for (let held = QUOTE.exec(lines[at]); held !== null; held = QUOTE.exec(lines[at] ?? "")) {
          inside.push(held[1]);
          at += 1;
        }
        found.push({ kind: "quote", of: this.blocks(inside, depth + 1) });
        continue;
      }
      if (ITEM.test(line)) {
        const [items, end] = this.list(lines, at);
        found.push({ kind: "list", items });
        at = end;
        continue;
      }
      if (heads(line, lines[at + 1])) {
        const rows: string[][] = [];
        const [head, rule] = [cells(line), cells(lines[at + 1])];
        for (at += 2; at < lines.length && lines[at].includes("|"); at += 1) rows.push(cells(lines[at]));
        // A row longer than the head keeps its cells: a number that falls out would be read by nobody.
        const wide = rows.reduce((most, row) => Math.max(most, row.length), head.length);
        const whole = (row: string[]): Inline[][] =>
          Array.from({ length: wide }, (_, place) => this.line(row[place] ?? ""));
        found.push({
          kind: "table",
          align: Array.from({ length: wide }, (_, place) => aligned(rule[place] ?? "")),
          head: whole(head),
          rows: rows.map(whole),
        });
        continue;
      }
      const inside = [line.trim()];
      for (at += 1; at < lines.length; at += 1) {
        if (lines[at].trim() === "" || starts(lines[at], lines[at + 1])) break;
        inside.push(lines[at].trim());
      }
      found.push({ kind: "paragraph", of: this.line(inside.join("\n")) });
    }
    return found;
  }

  /** The list that begins at a line, and the line after it: an item set further in goes under the one before it. */
  private list(lines: string[], from: number): [Item[], number] {
    const top: { depth: number; items: Item[] }[] = [{ depth: ITEM.exec(lines[from])?.[1].length ?? 0, items: [] }];
    const texts: { item: Item; lines: string[] }[] = [];
    let at = from;
    for (; at < lines.length; at += 1) {
      const held = ITEM.exec(lines[at]);
      if (held === null) {
        // An empty line between two items parts nothing, and a line set in goes on with its item.
        if (lines[at].trim() === "") {
          if (ITEM.test(lines[at + 1] ?? "")) continue;
          break;
        }
        if (!/^\s+/.test(lines[at]) || texts.length === 0) break;
        texts[texts.length - 1].lines.push(lines[at].trim());
        continue;
      }
      const depth = held[1].length;
      while (top.length > 1 && depth < top[top.length - 1].depth) top.pop();
      const over = top[top.length - 1];
      const item: Item = { of: [], under: null };
      const parent = over.items[over.items.length - 1];
      if (depth > over.depth + 1 && parent !== undefined) {
        parent.under ??= [];
        parent.under.push(item);
        top.push({ depth, items: parent.under });
      } else over.items.push(item);
      texts.push({ item, lines: [held[2]] });
    }
    for (const { item, lines: held } of texts) item.of = this.line(held.join("\n"));
    return [top[0].items, at];
  }
}

/** Read the parts of the assistant's text, each number in its place. */
export function blocks(parts: readonly Part[]): Block[] {
  const numbers: Part[] = [];
  const text = parts
    .map((part) => {
      // Text past the last private character is shown with its number as typed.
      if (part.kind === "text" || FIRST + numbers.length > LAST) return part.text.replace(PRIVATE, "");
      numbers.push(part);
      return String.fromCodePoint(FIRST + numbers.length - 1);
    })
    .join("");
  return new Reader(numbers).blocks(text.replace(/\r\n?/g, "\n").split("\n"));
}
