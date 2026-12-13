// A view's chrome (D7): the strip of its tools, a toolbar the arrow keys move along, and its
// readout, one polite live line of what the pointer or the keys point at. Each tool is an icon named
// by its label, which a tooltip shows on hover and on the keyboard's focus.

import { ICONS, type IconName } from "./icons";

/** One tool of a view's strip. `pressed` makes it a toggle; `keys` is the key named in its tooltip. */
export interface StripTool {
  id: string;
  label: string;
  /** The tool's icon; a tool with none is drawn as its label, as a switch. */
  icon?: IconName;
  keys?: string;
  /** What the tool does, beyond its label, said in its tooltip. */
  hint?: string;
  pressed?: boolean;
  run(): void;
}

// The tooltip: one for the page, shown after a rest on a tool or at once on the keyboard's focus,
// kept while the pointer is over it and hidden by Escape (WCAG 2.2 1.4.13). The tool's label is its
// accessible name, so the tooltip is hidden from assistive technology.
const SHOW_MS = 300;
const HIDE_MS = 120;
let tip: HTMLElement | null = null;
let tipOf: HTMLElement | null = null;
let showing = 0;
let hiding = 0;

function tooltip(): HTMLElement {
  if (tip?.isConnected) return tip;
  tip = document.createElement("div");
  tip.className = "np-views-tooltip";
  tip.setAttribute("aria-hidden", "true");
  tip.hidden = true;
  tip.addEventListener("pointerenter", () => window.clearTimeout(hiding));
  tip.addEventListener("pointerleave", () => hideTip());
  document.body.append(tip);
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
    Object.assign(element.style, { left: `${left}px`, top: `${box.bottom + 4}px` });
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
  // Lucide's source is laid out on lines: the spaces between its tags would join the text of a cell that holds one.
  const source = ICONS[name].replace(/>\s+</g, "><").trim();
  const parsed = new DOMParser().parseFromString(source, "image/svg+xml").documentElement;
  const svg = document.importNode(parsed, true) as unknown as SVGElement;
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  return svg;
}

/**
 * The strip: a toolbar of the view's tools, the focus moved by the arrow keys, Home and End. `enable`
 * disables every tool, as a view with nothing to act on does, and enables them again.
 */
export function strip(
  title: string,
  tools: StripTool[],
): { element: HTMLElement; set(id: string, pressed: boolean): void; enable(on: boolean): void } {
  const element = document.createElement("div");
  element.className = "np-views-strip";
  element.setAttribute("role", "toolbar");
  element.setAttribute("aria-label", title);
  const buttons = tools.map((tool, index) => {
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
    if (tool.pressed !== undefined) button.setAttribute("aria-pressed", String(tool.pressed));
    button.tabIndex = index === 0 ? 0 : -1;
    button.addEventListener("click", () => tool.run());
    button.addEventListener("pointerenter", () => showTip(button, said, SHOW_MS));
    button.addEventListener("pointerleave", () => hideTip());
    button.addEventListener("focus", () => {
      if (button.matches(":focus-visible")) showTip(button, said, 0);
    });
    button.addEventListener("blur", () => hideTip(true));
    element.append(button);
    return button;
  });
  element.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && tip !== null && !tip.hidden) {
      hideTip(true);
      event.preventDefault();
      event.stopPropagation();
      return;
    }
    const at = buttons.indexOf(document.activeElement as HTMLButtonElement);
    if (at < 0) return;
    const to =
      event.key === "ArrowRight"
        ? (at + 1) % buttons.length
        : event.key === "ArrowLeft"
          ? (at - 1 + buttons.length) % buttons.length
          : event.key === "Home"
            ? 0
            : event.key === "End"
              ? buttons.length - 1
              : -1;
    if (to < 0) return;
    event.preventDefault();
    buttons[at].tabIndex = -1;
    buttons[to].tabIndex = 0;
    buttons[to].focus();
  });
  return {
    element,
    set(id, pressed) {
      const button = buttons.find((each) => each.dataset.tool === id);
      button?.setAttribute("aria-pressed", String(pressed));
    },
    enable(on) {
      for (const button of buttons) button.disabled = !on;
    },
  };
}

/** How long a copy button says *Copied*, in milliseconds. */
const COPIED_MS = 2000;

/** What a copy button says where the browser does not let the page copy. */
const NOT_COPIED = "The browser did not let the page copy. Select the text and copy it.";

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
): { body: HTMLElement; top: HTMLElement; bottom: HTMLElement } {
  const top = document.createElement("div");
  top.className = "np-views-top";
  const body = document.createElement("div");
  body.className = "np-views-body";
  const bottom = document.createElement("div");
  bottom.className = "np-views-bottom";
  element.classList.add("np-views", `np-views-${kind}`);
  element.replaceChildren(top, body, bottom);
  return { body, top, bottom };
}
