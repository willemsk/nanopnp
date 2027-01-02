// A view's chrome (D7): the strip of its tools, a toolbar the arrow keys move along, and its
// readout, one polite live line of what the pointer or the keys point at. Each tool is an icon named
// by its label, which a tooltip shows on hover and on the keyboard's focus.

import { ICONS, type IconName } from "./icons";

/**
 * One tool of a view's strip. `pressed` makes it a toggle; `keys` is the key named in its tooltip; `disabled` draws it
 * disabled until the strip's `able` enables it, as *Move* with nothing chosen. `held` says why it cannot act: it keeps
 * the focus, its tooltip and its description say the reason, and a press runs it to say so, as the strip's `hold`
 * sets it. `separator` stands a rule before it. `menu` makes it a button that opens a menu of its entries (WB-112).
 */
export interface StripTool {
  id: string;
  label: string;
  /** The tool's icon; a tool with none is drawn as its label, as a switch. */
  icon?: IconName;
  keys?: string;
  /** What the tool does, beyond its label, said in its tooltip. */
  hint?: string;
  pressed?: boolean;
  disabled?: boolean;
  held?: string | null;
  separator?: boolean;
  /** Runs the tool; `button` is the strip's button, a menu's for its entry, where a copy says *Copied* beside it. */
  run(button: HTMLButtonElement): void;
}

/** A tool that opens a menu of `menu`, as *Export* does: each entry's icon, label, hint and `run` are used. */
export interface StripMenu extends Omit<StripTool, "run" | "pressed"> {
  menu: StripTool[];
}

/** The *Export* menu of a view that has more than one copy or save (WB-112). */
export const exportMenu = (menu: StripTool[], separator = false): StripMenu => ({
  id: "export",
  icon: "export",
  label: "Export",
  separator,
  menu,
});

// The tooltip: one for the page, shown after a rest on a tool or at once on the keyboard's focus,
// kept while the pointer is over it and hidden by Escape (WCAG 2.2 1.4.13). The tool's label is its
// accessible name, so the tooltip is hidden from assistive technology.
const SHOW_MS = 300;
const HIDE_MS = 120;
let tip: HTMLElement | null = null;
let tipOf: HTMLElement | null = null;
let showing = 0;
let hiding = 0;
let escapes = false;

function tooltip(): HTMLElement {
  if (tip?.isConnected) return tip;
  tip = document.createElement("div");
  tip.className = "np-views-tooltip";
  tip.setAttribute("aria-hidden", "true");
  tip.hidden = true;
  tip.addEventListener("pointerenter", () => window.clearTimeout(hiding));
  tip.addEventListener("pointerleave", () => hideTip());
  document.body.append(tip);
  if (!escapes) {
    // A tooltip shown by the pointer's rest while the focus is elsewhere hides on Escape too; Escape still reaches
    // the focused element, since the tooltip only adds to what the page shows.
    escapes = true;
    document.addEventListener(
      "keydown",
      (event) => {
        if (event.key === "Escape" && tip !== null && !tip.hidden && tipOf !== document.activeElement) hideTip(true);
      },
      true,
    );
  }
  return tip;
}

function showTip(button: HTMLElement, text: string, delay: number): void {
  window.clearTimeout(showing);
  window.clearTimeout(hiding);
  showing = window.setTimeout(() => {
    if (!button.isConnected) return;
    const element = tooltip();
    tipOf = button;
    element.textContent = text;
    element.hidden = false;
    const box = button.getBoundingClientRect();
    const width = element.offsetWidth;
    const left = Math.max(4, Math.min(box.left + box.width / 2 - width / 2, window.innerWidth - width - 4));
    // Below the button, or above it where the window ends first and there is room.
    const height = element.offsetHeight;
    const below = box.bottom + 4;
    const above = box.top - 4 - height;
    const top = below + height > window.innerHeight && above >= 0 ? above : below;
    Object.assign(element.style, { left: `${left}px`, top: `${top}px` });
  }, delay);
}

function hideTip(now = false): void {
  window.clearTimeout(showing);
  window.clearTimeout(hiding);
  const hide = (): void => {
    if (tip !== null) tip.hidden = true;
  };
  if (now) hide();
  else hiding = window.setTimeout(hide, HIDE_MS);
}

/**
 * Give `button` the page's tooltip, `said`: after a rest of the pointer on it or at once on the keyboard's focus, and
 * hidden by Escape while it shows. The button's accessible name is its own.
 */
export function tipped(button: HTMLElement, said: string): void {
  // A strip's tool held with its reason says it in its tooltip, as `hold` sets it.
  const shown = (): string => button.dataset.held ?? said;
  button.addEventListener("pointerenter", () => showTip(button, shown(), SHOW_MS));
  button.addEventListener("pointerleave", () => hideTip());
  button.addEventListener("focus", () => {
    if (button.matches(":focus-visible")) showTip(button, shown(), 0);
  });
  button.addEventListener("blur", () => hideTip(true));
  button.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && tip !== null && !tip.hidden && tipOf === button) {
      hideTip(true);
      event.preventDefault();
      event.stopPropagation();
    }
  });
}

// A key as the tooltip writes it, and as `aria-keyshortcuts` names it.
const KEY_NAMES: Record<string, string> = {
  "←": "ArrowLeft",
  "→": "ArrowRight",
  "↑": "ArrowUp",
  "↓": "ArrowDown",
  "−": "-",
};

/** An icon's SVG, drawn in the text's colour and hidden from assistive technology. */
function iconOf(name: IconName): SVGElement {
  return svgOf(ICONS[name]);
}

/** Lucide's SVG source as an element 16 px square, drawn in the text's colour and hidden from assistive technology. */
export function svgOf(lucide: string): SVGElement {
  // Lucide's source is laid out on lines: the spaces between its tags would join the text of a cell that holds one.
  const source = lucide.replace(/>\s+</g, "><").trim();
  const parsed = new DOMParser().parseFromString(source, "image/svg+xml").documentElement;
  const svg = document.importNode(parsed, true) as unknown as SVGElement;
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  return svg;
}

/** A view's strip, as `strip` returns it. */
export interface Strip {
  element: HTMLElement;
  /** Draw the tool `id` pressed or not. */
  set(id: string, pressed: boolean): void;
  /** Disable every tool, as a view with nothing to act on does, or enable those not disabled on their own. */
  enable(on: boolean): void;
  /** Enable or disable the tool `id` on its own, as *Move* while something is chosen and while nothing is. */
  able(id: string, on: boolean): void;
  /** Hold the tool `id` with its reason, or with null let it act. */
  hold(id: string, reason: string | null): void;
  /** Draw `tools` after the strip's own, in place of those the last call drew, as the commands a scene gives. */
  tail(tools: StripTool[]): void;
}

/**
 * The strip: a toolbar of the view's tools, the focus moved by the arrow keys, Home and End, skipping a disabled
 * tool. `enable` disables every tool, as a view with nothing to act on does, and enables them again.
 */
export function strip(title: string, tools: (StripTool | StripMenu)[]): Strip {
  const element = document.createElement("div");
  element.className = "np-views-strip";
  element.setAttribute("role", "toolbar");
  element.setAttribute("aria-label", title);
  const off = new Set(tools.filter((tool) => tool.disabled).map((tool) => tool.id));
  let all = true;
  // The tail's buttons and rules, removed as the next tail is drawn.
  let tailed: HTMLElement[] = [];
  const make = (tool: StripTool | StripMenu, index: number, into: HTMLElement[]): HTMLButtonElement => {
    if (tool.separator) {
      const rule = document.createElement("span");
      rule.className = "np-views-separator";
      rule.setAttribute("role", "separator");
      rule.setAttribute("aria-orientation", "vertical");
      element.append(rule);
      into.push(rule);
    }
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.tool = tool.id;
    button.setAttribute("aria-label", tool.label);
    if (tool.keys) button.setAttribute("aria-keyshortcuts", KEY_NAMES[tool.keys] ?? tool.keys);
    if (tool.icon !== undefined) button.append(iconOf(tool.icon));
    else {
      button.textContent = tool.label;
      button.dataset.worded = "";
    }
    const said = `${tool.label}${tool.keys ? ` (${tool.keys})` : ""}${tool.hint ? `: ${tool.hint}` : ""}`;
    button.dataset.tip = said;
    holding(button, tool.label, tool.held ?? null);
    if ("pressed" in tool && tool.pressed !== undefined) button.setAttribute("aria-pressed", String(tool.pressed));
    button.disabled = off.has(tool.id);
    button.tabIndex = index === 0 ? 0 : -1;
    if ("run" in tool) button.addEventListener("click", () => tool.run(button));
    tipped(button, said);
    element.append(button);
    into.push(button);
    if ("menu" in tool) opensMenu(button, tool);
    return button;
  };
  const own = tools.map((tool, index) => make(tool, index, []));
  let buttons = own;
  element.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && tip !== null && !tip.hidden) {
      hideTip(true);
      event.preventDefault();
      event.stopPropagation();
      return;
    }
    const live = buttons.filter((each) => !each.disabled);
    const at = live.indexOf(document.activeElement as HTMLButtonElement);
    if (at < 0) return;
    const to =
      event.key === "ArrowRight"
        ? (at + 1) % live.length
        : event.key === "ArrowLeft"
          ? (at - 1 + live.length) % live.length
          : event.key === "Home"
            ? 0
            : event.key === "End"
              ? live.length - 1
              : -1;
    if (to < 0) return;
    event.preventDefault();
    for (const button of buttons) button.tabIndex = -1;
    live[to].tabIndex = 0;
    live[to].focus();
  });
  // The tab stop stays on a tool that can take the focus.
  const settle = (): void => {
    if (buttons.some((each) => each.tabIndex === 0 && !each.disabled)) return;
    for (const button of buttons) button.tabIndex = -1;
    const first = buttons.find((each) => !each.disabled) ?? buttons[0];
    if (first !== undefined) first.tabIndex = 0;
  };
  const draw = (): void => {
    for (const button of buttons) button.disabled = !all || off.has(button.dataset.tool ?? "");
    settle();
  };
  return {
    element,
    set(id, pressed) {
      const button = buttons.find((each) => each.dataset.tool === id);
      button?.setAttribute("aria-pressed", String(pressed));
    },
    enable(on) {
      all = on;
      draw();
    },
    able(id, on) {
      if (on) off.delete(id);
      else off.add(id);
      draw();
    },
    hold(id, reason) {
      const button = buttons.find((each) => each.dataset.tool === id);
      if (button !== undefined) holding(button, button.getAttribute("aria-label") ?? id, reason);
    },
    tail(more) {
      for (const each of tailed) each.remove();
      tailed = [];
      buttons = [...own, ...more.map((tool) => make(tool, -1, tailed))];
      draw();
    },
  };
}

/**
 * The menu that `button` opens under itself, as WAI-ARIA's menu button pattern says: a click, Enter, Space or Down
 * opens it on its first entry and Up on its last; Down, Up, Home and End move in it; and Escape, Tab, a press
 * elsewhere or an entry's run closes it. It stands after the button while it is open alone, in the browser's top
 * layer, so that no pane cuts it.
 */
function opensMenu(button: HTMLButtonElement, { id, label, menu: entries }: StripMenu): void {
  const menu = document.createElement("div");
  menu.className = "np-views-menu";
  menu.setAttribute("role", "menu");
  menu.setAttribute("aria-label", label);
  menu.dataset.menu = id;
  menu.popover = "manual";
  button.setAttribute("aria-haspopup", "menu");
  button.setAttribute("aria-expanded", "false");
  const opened = (): boolean => button.getAttribute("aria-expanded") === "true";

  const place = (): void => {
    const box = button.getBoundingClientRect();
    const { offsetWidth: width, offsetHeight: height } = menu;
    const left = Math.max(4, Math.min(box.left, window.innerWidth - width - 4));
    const under = box.bottom + 2;
    const top = under + height <= window.innerHeight - 4 ? under : Math.max(4, box.top - height - 2);
    Object.assign(menu.style, { left: `${left}px`, top: `${top}px` });
  };
  const elsewhere = (event: Event): void => {
    const at = event.target as Node;
    if (!menu.contains(at) && !button.contains(at)) close(false);
  };
  const open = (at: number): void => {
    hideTip(true);
    button.after(menu);
    menu.showPopover();
    button.setAttribute("aria-expanded", "true");
    place();
    document.addEventListener("pointerdown", elsewhere, true);
    document.addEventListener("scroll", place, true);
    window.addEventListener("resize", place);
    items.at(at)?.focus({ preventScroll: true });
  };
  const close = (back: boolean): void => {
    if (!opened()) return;
    button.setAttribute("aria-expanded", "false");
    // Taken before the menu goes, which would drop the focus to the page's body.
    if (back) button.focus({ preventScroll: true });
    menu.remove();
    document.removeEventListener("pointerdown", elsewhere, true);
    document.removeEventListener("scroll", place, true);
    window.removeEventListener("resize", place);
  };

  const items = entries.map((entry) => {
    const item = document.createElement("button");
    item.type = "button";
    item.tabIndex = -1;
    item.dataset.tool = entry.id;
    item.setAttribute("role", "menuitem");
    item.setAttribute("aria-label", entry.label);
    if (entry.icon !== undefined) item.append(iconOf(entry.icon));
    const name = document.createElement("span");
    name.textContent = entry.label;
    item.append(name);
    if (entry.hint) {
      // Drawn after the label by the style sheet and said as the description: the name is the label alone, as it is
      // shown (WCAG 2.2 2.5.3).
      item.dataset.tip = entry.hint;
      item.setAttribute("aria-description", entry.hint);
    }
    item.addEventListener("click", () => {
      close(true);
      entry.run(button);
    });
    return item;
  });
  menu.append(...items);

  button.addEventListener("click", () => (opened() ? close(true) : open(0)));
  button.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
    event.preventDefault();
    event.stopPropagation();
    open(event.key === "ArrowDown" ? 0 : -1);
  });
  menu.addEventListener("keydown", (event) => {
    if (event.key === "Tab") {
      // The focus goes on from the button, as if the menu were not there.
      close(true);
      return;
    }
    const at = items.indexOf(document.activeElement as HTMLButtonElement);
    const to = { ArrowDown: (at + 1) % items.length, ArrowUp: at <= 0 ? -1 : at - 1, Home: 0, End: -1 }[event.key];
    if (to === undefined && event.key !== "Escape") return;
    event.preventDefault();
    event.stopPropagation();
    if (to === undefined) close(true);
    else items.at(to)?.focus();
  });
  menu.addEventListener("focusout", (event) => {
    const to = event.relatedTarget as Node | null;
    if (to !== null && !menu.contains(to) && to !== button) close(false);
  });
}

/**
 * Draw a strip's tool held with `reason`, or acting where it is null: a held tool stays in the toolbar's focus order
 * (`aria-disabled`), its reason its description and its tooltip.
 */
function holding(button: HTMLElement, label: string, reason: string | null): void {
  if (reason === null) {
    button.removeAttribute("aria-disabled");
    button.removeAttribute("aria-description");
    delete button.dataset.held;
    return;
  }
  button.setAttribute("aria-disabled", "true");
  button.setAttribute("aria-description", reason);
  button.dataset.held = `${label}: ${reason}`;
}

/** A command a scene gives for its view's strip, as a plot group's Python: an icon alone that runs `command`. */
export interface SceneCommand {
  id: string;
  label: string;
  icon: "python" | "notebook";
  command: string;
  args?: Record<string, unknown>;
  hint?: string | null;
}

/**
 * A strip's tools for the commands a scene gives, set apart from the view's own by a rule: each runs its command with
 * its arguments, and a refusal is said by `say`.
 */
export function commandTools(
  run: (command: string, args: Record<string, unknown> | undefined) => Promise<unknown>,
  say: (text: string) => void,
  reasonOf: (error: unknown) => string,
  commands: SceneCommand[] | undefined,
): StripTool[] {
  return (commands ?? []).map((command, index) => ({
    id: command.id,
    icon: command.icon,
    label: command.label,
    ...(command.hint ? { hint: command.hint } : {}),
    separator: index === 0,
    run: () => {
      run(command.command, command.args).catch((error: unknown) => say(reasonOf(error)));
    },
  }));
}

/** The button a scene gives where nothing is drawn yet: a command that leads to what is missing. */
export interface NextAction {
  id: string;
  label: string;
  command: string;
  args?: Record<string, unknown>;
}

/**
 * The button drawn under what an empty view says, which runs its scene's `next`; null where the scene names none. A
 * refusal is said by `say`.
 */
export function nextButton(
  run: (command: string, args: Record<string, unknown> | undefined) => Promise<unknown>,
  say: (text: string) => void,
  next: NextAction | null | undefined,
): HTMLButtonElement | null {
  if (!next) return null;
  rules(
    "next",
    ".np-views-next { display: inline-flex; margin: var(--gap) var(--pad); } .np-views-next:hover { background: var(--hover); }",
  );
  const button = document.createElement("button");
  button.type = "button";
  button.className = "np-Button np-views-next";
  button.dataset.next = next.id;
  button.textContent = next.label;
  // A press on it is the button's: the canvas under it, as a map's, would take the pointer and the key.
  button.addEventListener("pointerdown", (event) => event.stopPropagation());
  button.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") event.stopPropagation();
  });
  button.addEventListener("click", () => {
    run(next.command, next.args).catch((error: unknown) => say(error instanceof Error ? error.message : String(error)));
  });
  return button;
}

/** What gives the focus back to a view's button to what is missing, where it held it before `holder` was drawn anew. */
export function nextHeld(holder: Element): () => void {
  const at = document.activeElement;
  const held = at !== null && holder.contains(at) && at.matches("[data-next]");
  return () => {
    if (held) holder.querySelector<HTMLElement>("[data-next]")?.focus({ preventScroll: true });
  };
}

/** How long a copy button says *Copied*, in milliseconds. */
const COPIED_MS = 2000;

/** What a copy button says where the browser does not let the page copy. */
const NOT_COPIED = "The browser blocked copying. Select the text and copy it yourself.";

// Each button's own tooltip, put back once it has said *Copied* for a while.
const saying = new WeakMap<HTMLElement, number>();

// Each view's polite status of what a copy did, within the view's landmark: the tooltip is hidden from assistive
// technology (WCAG 2.2 4.1.3).
const copiedIn = new WeakMap<HTMLElement, HTMLElement>();

function sayCopied(from: HTMLElement, text: string): void {
  const host = from.closest<HTMLElement>(".np-views") ?? document.body;
  let element = copiedIn.get(host);
  if (element === undefined || !element.isConnected) {
    element = document.createElement("p");
    element.className = "sr-only";
    element.setAttribute("role", "status");
    host.append(element);
    copiedIn.set(host, element);
  }
  const status = element;
  // Emptied first, so that a second copy alike is said again.
  status.textContent = "";
  window.setTimeout(() => {
    status.textContent = text;
  }, 50);
}

/**
 * Copy `text` to the clipboard. Given the button that asked, its tooltip says *Copied* for a while, or the
 * browser's refusal; the promise says whether the text was copied.
 */
export async function copyText(text: string, from?: HTMLElement): Promise<boolean> {
  let done = false;
  try {
    // A page served without a secure context has no clipboard: the throw is caught as a refusal.
    await navigator.clipboard.writeText(text);
    done = true;
  } catch {
    done = false;
  }
  if (from !== undefined) {
    const own = from.dataset.tip ?? "";
    const said = done ? "Copied" : NOT_COPIED;
    window.clearTimeout(saying.get(from));
    showTip(from, said, 0);
    sayCopied(from, done ? "Copied." : NOT_COPIED);
    saying.set(
      from,
      window.setTimeout(() => {
        if (tip !== null && !tip.hidden && tipOf === from) showTip(from, own, 0);
      }, COPIED_MS),
    );
  }
  return done;
}

/** Save `blob` as a file the browser downloads under `name`, as a link to it clicked. */
export function saveFile(blob: Blob, name: string): void {
  const address = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = address;
  link.download = name;
  link.hidden = true;
  document.body.append(link);
  link.click();
  link.remove();
  // The download has read the address once the click's task is done.
  window.setTimeout(() => URL.revokeObjectURL(address), 0);
}

/** A file's name from a view's title: its words joined by hyphens, with no character a file system refuses. */
export function fileName(title: string, extension: string): string {
  const stem = title
    .normalize("NFKD")
    .replace(/[^\w\s.-]+/g, "")
    .trim()
    .replace(/\s+/g, "-");
  return `${stem || "view"}.${extension}`;
}

const RAISED = "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079";
/**
 * A number's text as a reader parses it. The workbench writes `−2.5 × 10⁻¹`; a reader parses ASCII, so U+2212 is
 * given as U+002D and a raised power of ten as `e` notation, `-2.5e-1`.
 */
export function typedText(text: string): string {
  return text
    .replace(/\u2212/g, "-")
    .replace(
      /(?:([0-9.]+)\s*\u00d7\s*)?10(\u207b?)([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)/g,
      (_whole, mantissa: string | undefined, minus: string, digits: string) =>
        `${mantissa ?? "1"}e${minus ? "-" : ""}${[...digits].map((digit) => RAISED.indexOf(digit)).join("")}`,
    );
}

// A text that is one number as the workbench writes it, and nothing beside it.
const WRITTEN =
  /^\u2212?(?:[\d.]+(?:\s*\u00d7\s*10\u207b?[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)?|10\u207b?[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)$/;

/**
 * Rows as CSV (RFC 4180): a field that holds a comma, a quote or a line break is quoted, its quotes doubled; a
 * number is written whole, as JavaScript's shortest text of it that reads back the same, and a text that is
 * one number in ASCII, so that a spreadsheet reads it as one; null is empty. Lines end in CR LF.
 */
export function csv(rows: (string | number | null)[][]): string {
  const field = (value: string | number | null): string => {
    const said = value === null ? "" : String(value);
    const text = WRITTEN.test(said) ? typedText(said) : said;
    return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
  };
  return `${rows.map((row) => row.map(field).join(",")).join("\r\n")}\r\n`;
}

/**
 * A button that copies `text`, a name a user types elsewhere: its icon alone, `name` its accessible name and
 * its tooltip, which say *Copied* for a while once it has copied (WB-84).
 */
export function copyButton(text: string, name: string): HTMLButtonElement {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "np-views-icon-button";
  const say = (said: string, icon: IconName): void => {
    button.setAttribute("aria-label", said);
    button.dataset.tip = said;
    button.replaceChildren(iconOf(icon));
  };
  say(name, "copy");
  let timer = 0;
  // Say `said` for a while, in the tooltip too, then the button's name again, in a tooltip still shown.
  const awhile = (said: string, icon: IconName): void => {
    say(said, icon);
    showTip(button, said, 0);
    window.clearTimeout(timer);
    timer = window.setTimeout(() => {
      say(name, "copy");
      if (tip !== null && !tip.hidden && tipOf === button) showTip(button, name, 0);
    }, COPIED_MS);
  };
  button.addEventListener("click", () => {
    // A page served without a secure context has no clipboard: the throw is caught as a refusal.
    void Promise.resolve()
      .then(() => navigator.clipboard.writeText(text))
      .then(() => awhile("Copied", "copied"))
      .catch(() => awhile(NOT_COPIED, "copy"));
  });
  button.addEventListener("pointerenter", () => showTip(button, button.dataset.tip ?? name, SHOW_MS));
  button.addEventListener("pointerleave", () => hideTip());
  button.addEventListener("focus", () => {
    if (button.matches(":focus-visible")) showTip(button, button.dataset.tip ?? name, 0);
  });
  button.addEventListener("blur", () => hideTip(true));
  button.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && tip !== null && !tip.hidden) {
      hideTip(true);
      event.stopPropagation();
    }
  });
  return button;
}

/** The readout: one line, announced politely, that says what is pointed at. */
export function readout(): { element: HTMLElement; set(text: string): void } {
  const element = document.createElement("div");
  element.className = "np-views-readout";
  element.setAttribute("role", "status");
  element.setAttribute("aria-live", "polite");
  return {
    element,
    set(text) {
      if (element.textContent !== text) element.textContent = text;
    },
  };
}

/** A view's frame: the strip above, the body that fills the rest, the readout below. */
export function frame(
  element: HTMLElement,
  kind: string,
): { body: HTMLElement; top: HTMLElement; bottom: HTMLElement; stale(words: string | null | undefined): void } {
  const top = document.createElement("div");
  top.className = "np-views-top";
  const body = document.createElement("div");
  body.className = "np-views-body";
  const bottom = document.createElement("div");
  bottom.className = "np-views-bottom";
  element.classList.add("np-views", `np-views-${kind}`);
  // What makes the results drawn out of date, over them.
  const old = document.createElement("p");
  old.className = "np-views-stale";
  old.setAttribute("role", "note");
  element.replaceChildren(top, body, bottom);
  const stale = (words: string | null | undefined): void => {
    if (!words) {
      old.remove();
      return;
    }
    const glyph = document.createElement("span");
    glyph.setAttribute("aria-hidden", "true");
    glyph.textContent = "↻ ";
    old.replaceChildren(glyph, words);
    if (!old.isConnected) top.after(old);
  };
  return { body, top, bottom, stale };
}

/** A choice the strip draws, as a scene gives it: a choice made is sent to `write` as `context` with `key` set. */
export interface Choosing {
  id: string;
  label: string;
  value: string;
  choices: { value: string; label: string }[];
  write: string;
  context: Record<string, unknown>;
  key: string;
  /** Where given, the chooser is a set of checks: the values checked, each choice pressed to toggle it. */
  checked?: string[] | null;
}

/**
 * A chooser of checks: a labelled group of toggles, each choice sent as it is pressed. A group of one toggle named
 * as the group is, as Mesh's *Edges*, shows the toggle's name alone; the group keeps its name for a reader.
 */
function checks(choosing: Choosing, send: (value: string) => void): HTMLElement {
  const group = document.createElement("div");
  group.className = "np-views-chooser";
  group.setAttribute("role", "group");
  const [only] = choosing.choices;
  if (choosing.choices.length === 1 && only.label === choosing.label) {
    group.setAttribute("aria-label", choosing.label);
  } else {
    const words = document.createElement("span");
    words.id = `np-chooser-${choosing.id}-${Math.random().toString(36).slice(2, 8)}`;
    words.textContent = choosing.label;
    group.setAttribute("aria-labelledby", words.id);
    group.append(words);
  }
  for (const choice of choosing.choices) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.chooser = `${choosing.id}:${choice.value}`;
    button.textContent = choice.label;
    button.title = choice.label;
    button.setAttribute("aria-pressed", String(choosing.checked?.includes(choice.value) ?? false));
    button.addEventListener("click", () => send(choice.value));
    group.append(button);
  }
  return group;
}

/**
 * The strip's choosers (WB-114, WB-117): a labelled list per choice the scene gives, drawn again only where the
 * choices changed, the focus kept on the list it was on. A choice made is sent with `send`; a refusal is said by
 * `say`, and the list shows the scene's value again.
 */
export function choosers(
  send: (write: string, values: Record<string, unknown>) => Promise<unknown>,
  say: (text: string) => void,
  reasonOf: (error: unknown) => string,
): { element: HTMLElement; draw(list: Choosing[] | undefined): void } {
  const element = document.createElement("div");
  element.className = "np-views-choosers";
  let drawn = "";
  return {
    element,
    draw(list) {
      const given = list ?? [];
      const key = JSON.stringify(given);
      if (key === drawn) return;
      drawn = key;
      const focused = (document.activeElement as HTMLElement | null)?.dataset.chooser;
      const parts = given.map((choosing) => {
        if (choosing.checked !== undefined && choosing.checked !== null) {
          return checks(choosing, (value) => {
            send(choosing.write, { ...choosing.context, [choosing.key]: value }).catch((error: unknown) =>
              say(`Refused: ${reasonOf(error)}`),
            );
          });
        }
        const label = document.createElement("label");
        label.className = "np-views-chooser";
        const words = document.createElement("span");
        words.textContent = choosing.label;
        const select = document.createElement("select");
        select.dataset.chooser = choosing.id;
        for (const choice of choosing.choices) {
          const option = document.createElement("option");
          option.value = choice.value;
          option.textContent = choice.label;
          option.title = choice.label;
          select.append(option);
        }
        select.value = choosing.value;
        select.title = choosing.choices.find((choice) => choice.value === choosing.value)?.label ?? "";
        select.addEventListener("change", () => {
          const chosen = select.value;
          send(choosing.write, { ...choosing.context, [choosing.key]: chosen }).catch((error: unknown) => {
            say(`Refused: ${reasonOf(error)}`);
            select.value = choosing.value;
          });
        });
        label.append(words, select);
        return label;
      });
      element.replaceChildren(...parts);
      element.hidden = parts.length === 0;
      if (focused !== undefined) element.querySelector<HTMLElement>(`[data-chooser="${focused}"]`)?.focus();
    },
  };
}

/**
 * Add a view's own rules to the page once, under `name`: the rules of a view whose renderer is loaded
 * at its first mount, so that a page that opens none holds none.
 */
export function rules(name: string, css: string): void {
  if (document.head.querySelector(`style[data-np-views="${name}"]`)) return;
  const element = document.createElement("style");
  element.dataset.npViews = name;
  element.textContent = css;
  document.head.append(element);
}
