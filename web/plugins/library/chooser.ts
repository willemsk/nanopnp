// The view `library:chooser`, shown in the host's dialog: another model for a study, in three columns, the sources
// with their counts, their models under *Find*, and only the values in which the model picked differs from the one in
// use. One button writes the choice, a model of another source copied in first, and closes the dialog.

import { FolderOpen, Lock, Package, User } from "lucide-static";
import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";
import { svgOf } from "../views/chrome";
import { follow, made, reasonOf } from "./reading";

/** One candidate as the read `choices` gives it. */
interface Candidate {
  key: string;
  source: string;
  name: string;
  what: string;
  users: string;
  state: string;
  from: string;
  current: boolean;
}

/** The read `choices`. */
interface Choices {
  topics: string[];
  root: string;
  study: string;
  kind: string;
  one: string;
  current: { name: string; key: string | null; outside: boolean } | null;
  sources: { id: string; title: string; count: number; refusal: string | null }[];
  models: Candidate[];
}

/** The read `differences`: each value the candidate holds apart, in words. */
interface Differences {
  rows: { path: string; label: string; values: [string, string] }[];
  note: string | null;
  ladder_off: string | null;
}

const EVERY = "all";
const OWN = "project";
const SHIPPED = "presets";
/** Each source's icon, before its name; every source together has none, as on the round's board E. */
const SOURCE_ICONS: Record<string, string> = { [OWN]: FolderOpen, user: User, [SHIPPED]: Package };
let grouped = 0;

/** One of Lucide's icons beside its text, hidden from assistive technology. */
function icon(source: string): HTMLElement {
  const drawn = made("span", "np-library-icon");
  drawn.setAttribute("aria-hidden", "true");
  drawn.append(svgOf(source));
  return drawn;
}

export function mountChooser(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const { study = "", kind = "" } = context.subject;
  const root = made("div", "np-library-chooser");
  const sources = made("div", "np-library-sources");
  sources.setAttribute("role", "group");
  sources.setAttribute("aria-label", "Sources");
  const middle = made("div", "np-library-candidates");
  const find = made("input", "np-Input np-library-find");
  find.type = "search";
  find.placeholder = "Find a model";
  find.setAttribute("aria-label", "Find a model");
  const list = made("div", "np-library-list");
  list.setAttribute("role", "radiogroup");
  middle.append(find, list);
  const apart = made("div", "np-library-differences");
  apart.setAttribute("role", "region");
  apart.setAttribute("aria-label", "Differences");
  apart.setAttribute("aria-live", "polite");
  apart.tabIndex = 0;
  const foot = made("div", "np-DialogActions np-library-foot");
  const refusal = made("p", "np-Refusal");
  refusal.setAttribute("role", "alert");
  refusal.hidden = true;
  const cancel = made("button", "np-Button", "Cancel");
  cancel.type = "button";
  const use = made("button", "np-Button np-Primary", "Use");
  use.type = "button";
  use.disabled = true;
  foot.append(refusal, cancel, use);
  root.append(sources, middle, apart, foot);
  element.replaceChildren(root);

  const group = `np-library-pick-${++grouped}`;
  let scene: Choices | null = null;
  let source = EVERY;
  let picked: string | null = null;
  let disposed = false;
  let writing = false;

  const close = (): void => void workbench.commands.execute("app:dialog-close");
  const candidate = (): Candidate | undefined => scene?.models.find((each) => each.key === picked);
  const refuse = (reason: string | null): void => {
    refusal.hidden = reason === null;
    refusal.textContent = reason ?? "";
  };

  const say = (words: string): void => apart.replaceChildren(made("p", "np-library-hint", words));

  // The differences of the candidate picked now: an answer for one picked before it is dropped.
  const compare = async (): Promise<void> => {
    const chosen = candidate();
    if (chosen === undefined || scene === null) {
      say("Pick a model to see what it would change.");
      return;
    }
    const current = scene.current;
    try {
      const found = await workbench.server.read<Differences>("differences", {
        study,
        kind,
        source: chosen.source,
        name: chosen.name,
      });
      if (disposed || chosen.key !== picked) return;
      const parts: HTMLElement[] = [made("h3", "np-library-title", `Differences from ${current?.name ?? "no model"}`)];
      if (found.note !== null) parts.push(made("p", "np-library-hint", found.note));
      else if (found.rows.length === 0) parts.push(made("p", "np-library-hint", "The model holds the same values."));
      else {
        const table = made("table", "np-library-values");
        const head = made("tr", "");
        for (const words of ["Value", "In use", "Picked"]) {
          const cell = made("th", "", words);
          cell.scope = "col";
          head.append(cell);
        }
        const top = made("thead", "");
        top.append(head);
        const body = made("tbody", "");
        for (const row of found.rows) {
          const line = made("tr", "");
          line.dataset.path = row.path;
          const label = made("th", "", row.label);
          label.scope = "row";
          line.append(label, ...row.values.map((value) => made("td", "", value)));
          body.append(line);
        }
        table.append(top, body);
        parts.push(table);
      }
      if (found.ladder_off !== null) {
        const note = made("p", "np-library-note", found.ladder_off);
        note.dataset.note = "ladder-off";
        parts.push(note);
      }
      apart.replaceChildren(...parts);
    } catch (error) {
      if (!disposed && chosen.key === picked) say(reasonOf(error));
    }
  };

  const ready = (): void => {
    const chosen = candidate();
    use.disabled = chosen === undefined || chosen.current || writing;
    use.textContent = chosen === undefined || chosen.source === OWN ? "Use" : "Copy in and use";
  };

  const drawList = (): void => {
    if (scene === null) return;
    const words = find.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const kept = scene.models.filter(
      (each) =>
        (source === EVERY || each.source === source) &&
        words.every((word) => `${each.name} ${each.what} ${each.users}`.toLowerCase().includes(word)),
    );
    const parts: HTMLElement[] = [];
    for (const { id, title, refusal: reason } of scene.sources) {
      if (id === EVERY || (source !== EVERY && source !== id)) continue;
      const models = kept.filter((each) => each.source === id);
      if (models.length === 0 && reason === null) continue;
      parts.push(made("p", "np-library-from", title));
      if (reason !== null) parts.push(made("p", "np-Refusal", reason));
      for (const each of models) {
        const row = made("label", "np-library-candidate");
        row.dataset.key = each.key;
        const radio = made("input", "");
        radio.type = "radio";
        radio.name = group;
        radio.checked = each.key === picked;
        // The model in use is shown and not offered.
        radio.disabled = each.current;
        const name = made("span", "np-library-name np-library-strong", each.name);
        name.title = each.name;
        const place = made("span", "np-library-where", each.current ? "in use here" : each.users || each.state);
        // A shipped model is read alone: what a study uses is a copy of it.
        if (each.source === SHIPPED) place.append(icon(Lock));
        const what = made("span", "np-library-what", each.what);
        radio.addEventListener("change", () => {
          picked = each.key;
          refuse(null);
          ready();
          void compare();
        });
        row.append(radio, name, place, what);
        parts.push(row);
      }
    }
    if (parts.length === 0) parts.push(made("p", "np-library-hint", "No model matches."));
    const focused = list.contains(document.activeElement);
    list.replaceChildren(...parts);
    if (focused) list.querySelector<HTMLInputElement>("input:checked")?.focus();
  };

  const drawSources = (read: Choices): void => {
    const focused = sources.contains(document.activeElement);
    sources.replaceChildren(
      ...read.sources.map((each) => {
        const button = made("button", "np-library-source");
        button.type = "button";
        button.dataset.source = each.id;
        button.setAttribute("aria-pressed", String(each.id === source));
        const drawn = SOURCE_ICONS[each.id];
        if (drawn !== undefined) button.append(icon(drawn));
        button.append(made("span", "np-library-name", each.title), made("span", "np-Count", String(each.count)));
        button.addEventListener("click", () => {
          source = each.id;
          drawSources(read);
          drawList();
        });
        return button;
      }),
    );
    if (focused) sources.querySelector<HTMLElement>('[aria-pressed="true"]')?.focus();
  };

  const draw = (read: Choices): void => {
    const first = scene === null;
    scene = read;
    list.setAttribute("aria-label", `${read.one} for ${read.study}`);
    if (picked !== null && candidate() === undefined) picked = null;
    drawSources(read);
    drawList();
    ready();
    void compare();
    if (first) find.focus();
    workbench.drawn(context.id);
  };

  find.addEventListener("input", drawList);
  cancel.addEventListener("click", close);
  use.addEventListener("click", () => {
    const chosen = candidate();
    if (chosen === undefined || scene === null || writing) return;
    writing = true;
    ready();
    refuse(null);
    void workbench.server
      .write("use", { root: scene.root, study, kind, source: chosen.source, name: chosen.name })
      .then(close, (error: unknown) => refuse(reasonOf(error)))
      .finally(() => {
        writing = false;
        if (!disposed) ready();
      });
  });
  const stop = follow<Choices>(workbench, context.id, "choices", { study, kind }, draw);
  return {
    probe: () => ({ models: scene?.models.length ?? 0, picked }),
    dispose() {
      disposed = true;
      stop();
      element.replaceChildren();
    },
  };
}
