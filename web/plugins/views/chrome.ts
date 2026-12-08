// A view's chrome (D7; WB-65): the strip of its tools, a toolbar the arrow keys move along, and its
// readout, one polite live line of what the pointer or the keys point at.

/** One tool of a view's strip. `pressed` makes it a toggle; `keys` is the key named in its title. */
export interface StripTool {
  id: string;
  label: string;
  keys?: string;
  pressed?: boolean;
  run(): void;
}

/** The strip: a toolbar of the view's tools, the focus moved by the arrow keys, Home and End. */
export function strip(
  title: string,
  tools: StripTool[],
): { element: HTMLElement; set(id: string, pressed: boolean): void } {
  const element = document.createElement("div");
  element.className = "np-views-strip";
  element.setAttribute("role", "toolbar");
  element.setAttribute("aria-label", title);
  const buttons = tools.map((tool, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.tool = tool.id;
    button.textContent = tool.label;
    button.title = tool.keys ? `${tool.label} (${tool.keys})` : tool.label;
    if (tool.pressed !== undefined) button.setAttribute("aria-pressed", String(tool.pressed));
    button.tabIndex = index === 0 ? 0 : -1;
    button.addEventListener("click", () => tool.run());
    element.append(button);
    return button;
  });
  element.addEventListener("keydown", (event) => {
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
  };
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
