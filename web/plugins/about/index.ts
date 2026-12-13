// The workbench's own plugin `about`: a view that lists the plugins the server found, each loaded or
// refused with its reason, and the command that opens it.

import { Check, Copy } from "lucide-static";
import type { Plugin, PluginEntry, WorkbenchApi } from "../../src/workbench-api";

const KIND = "about:plugins";

function cell(row: HTMLTableRowElement, text: string, header = false): HTMLTableCellElement {
  const element = document.createElement(header ? "th" : "td");
  element.textContent = text;
  element.style.cssText = "padding: var(--gap) var(--pad); text-align: left; vertical-align: top;";
  row.append(element);
  return element;
}

/** An icon's SVG, 16 px, hidden from assistive technology: its button is named by its label. */
function icon(source: string): Element {
  const tight = source.replace(/>\s+</g, "><").trim();
  const svg = document.importNode(new DOMParser().parseFromString(tight, "image/svg+xml").documentElement, true);
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  return svg;
}

/**
 * A package's cell: its name on one line, cut with an ellipsis, whole in its tooltip, and a button that copies it,
 * the name a user types to add or remove the package (WB-84).
 */
function packageCell(row: HTMLTableRowElement, name: string): void {
  const element = cell(row, "");
  element.style.maxWidth = "16em";
  const line = document.createElement("span");
  line.style.cssText = "display: flex; align-items: center; gap: 4px; min-width: 0;";
  const text = document.createElement("span");
  text.textContent = name;
  text.title = name;
  text.style.cssText = "min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis;";
  const copy = document.createElement("button");
  copy.type = "button";
  const named = `Copy the package name ${name}`;
  copy.setAttribute("aria-label", named);
  copy.title = named;
  copy.style.cssText =
    "display: inline-grid; place-items: center; flex: none; width: var(--icon-button, 24px); " +
    "height: var(--icon-button, 24px); padding: 0; border: 0; border-radius: var(--radius); " +
    "background: transparent; color: var(--muted);";
  copy.append(icon(Copy));
  let timer = 0;
  const awhile = (said: string, shown: string): void => {
    copy.replaceChildren(icon(shown));
    copy.title = said;
    copy.setAttribute("aria-label", said);
    window.clearTimeout(timer);
    timer = window.setTimeout(() => {
      copy.replaceChildren(icon(Copy));
      copy.title = named;
      copy.setAttribute("aria-label", named);
    }, 2000);
  };
  copy.addEventListener("click", () => {
    // A page served without a secure context has no clipboard: the throw is caught as a refusal.
    void Promise.resolve()
      .then(() => navigator.clipboard.writeText(name))
      .then(() => awhile("Copied", Check))
      .catch(() => awhile("The browser did not let the page copy. Select the name and copy it.", Copy));
  });
  line.append(text, copy);
  element.append(line);
}

function status(row: HTMLTableRowElement, entry: PluginEntry): void {
  const element = cell(row, "");
  const mark = document.createElement("span");
  mark.setAttribute("aria-hidden", "true");
  mark.textContent = entry.error === null ? "✓ " : "✕ ";
  mark.style.color = entry.error === null ? "var(--ok)" : "var(--err)";
  element.append(mark, entry.error === null ? "Loaded" : `Refused: ${entry.error}`);
}

function draw(element: HTMLElement, workbench: WorkbenchApi): void {
  const entries = workbench.plugins();
  const table = document.createElement("table");
  table.style.cssText = "border-collapse: collapse; width: 100%;";
  const caption = document.createElement("caption");
  const refused = entries.filter((entry) => entry.error !== null).length;
  caption.textContent = `${entries.length - refused} loaded, ${refused} refused`;
  caption.style.cssText = "text-align: left; padding: var(--gap) var(--pad); color: var(--muted);";
  table.append(caption);
  const head = table.createTHead().insertRow();
  for (const title of ["Plugin", "Package", "Version", "Status"]) cell(head, title, true).setAttribute("scope", "col");
  const body = table.createTBody();
  for (const entry of entries) {
    const row = body.insertRow();
    row.dataset.plugin = entry.name;
    row.style.borderTop = "1px solid var(--line)";
    cell(row, entry.name, true).setAttribute("scope", "row");
    packageCell(row, entry.package);
    cell(row, entry.version).style.fontFamily = "var(--font-num)";
    status(row, entry);
  }
  element.replaceChildren(table);
}

const plugin: Plugin = {
  name: "about",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: KIND,
      title: () => "Plugins",
      mount(element) {
        draw(element, workbench);
        return { dispose: () => element.replaceChildren() };
      },
    });
    workbench.commands.register({
      id: "about:open",
      label: "Show the plugins",
      group: "app",
      run: () => workbench.views.open(KIND),
    });
  },
};

export default plugin;
