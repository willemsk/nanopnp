// Study setup's view `study:graph` (D5): the study as four columns of boxes, its models, the charge map, the solve
// and its outputs, joined by lines drawn in SVG behind them in the text's colour, in the workbench's own face. Each box
// is a button, reached by Tab and pressed by Enter or Space: it asks first where the box holds a question, then writes
// `open` and shows the tool or the field the answer names (D11). The scene is read again on its topics; the lines are
// drawn again when the view's box or the theme changes.

import type { ViewContext, ViewHandle, WorkbenchApi } from "../../src/workbench-api";

/** One box as the read `graph` gives it. */
interface Box {
  id: string;
  column: number;
  label: string;
  holds: string;
  question: string;
}

/** The read `graph`'s scene. */
interface GraphScene {
  title: string;
  boxes: Box[];
  lines: [string, string][];
  topics: string[];
  context: Record<string, string>;
  write: string;
}

/** What the write `open` answers: the item and tool to show, or the study and its field. */
interface Opening {
  select?: string;
  tool?: string;
  field?: string;
}

const COLUMNS = ["Models", "Charge", "Solve", "Outputs"];
const SVG = "http://www.w3.org/2000/svg";
let described = 0;

/** Labels in words: one, two joined by "and", more by commas and a last "and". */
function inWords(labels: string[]): string {
  return labels.length < 2 ? (labels[0] ?? "") : `${labels.slice(0, -1).join(", ")} and ${labels.at(-1)}`;
}

/** What the lines say of a box, for a reader that does not see them: the boxes that feed it and those it feeds. */
function joins(box: Box, read: GraphScene): string {
  const labelOf = new Map(read.boxes.map((each) => [each.id, each.label]));
  const named = (ids: string[]): string[] => ids.flatMap((id) => labelOf.get(id) ?? []);
  const from = named(read.lines.filter(([, end]) => end === box.id).map(([start]) => start));
  const to = named(read.lines.filter(([start]) => start === box.id).map(([, end]) => end));
  return [from.length ? `From ${inWords(from)}.` : "", to.length ? `Feeds ${inWords(to)}.` : ""]
    .filter(Boolean)
    .join(" ");
}

/** Why a read or a write failed, in words: a refusal's text, else an error's message. */
function reasonOf(error: unknown): string {
  if (typeof error === "string") return error;
  if (error && typeof error === "object" && "refusal" in error) {
    const refusal = (error as { refusal: unknown }).refusal;
    if (typeof refusal === "string") return refusal;
  }
  return error instanceof Error ? error.message : "The study's part did not open.";
}

/** The read and its parameters the subject names: its keys but `source`, `item` and `title`. */
function sourceOf(subject: Record<string, string>): { source: string; parameters: Record<string, string> } {
  const { source, item: _item, title: _title, ...parameters } = subject;
  if (!source) throw new Error("The graph's subject names no source: open it with source=study/graph.");
  return { source, parameters };
}

export function mountGraph(element: HTMLElement, context: ViewContext, workbench: WorkbenchApi): ViewHandle {
  const { source, parameters } = sourceOf(context.subject);
  const root = document.createElement("div");
  root.className = "np-study-graph";
  const hint = document.createElement("p");
  hint.className = "np-study-hint";
  hint.textContent = "Each model feeds the charge map or the solve. Press a box to open its part.";
  const stage = document.createElement("div");
  stage.className = "np-study-stage";
  const lines = document.createElementNS(SVG, "svg");
  lines.setAttribute("class", "np-study-lines");
  lines.setAttribute("aria-hidden", "true");
  const grid = document.createElement("div");
  grid.className = "np-study-columns";
  stage.append(lines, grid);
  root.append(hint, stage);
  element.replaceChildren(root);

  let scene: GraphScene | null = null;
  let disposed = false;
  let reading = false;
  let again = false;
  let stops: (() => void)[] = [];
  let listened = "";

  const drawLines = (): void => {
    const box = stage.getBoundingClientRect();
    lines.setAttribute("width", String(box.width));
    lines.setAttribute("height", String(box.height));
    lines.setAttribute("viewBox", `0 0 ${box.width} ${box.height}`);
    const paths: SVGPathElement[] = [];
    const columnOf = new Map((scene?.boxes ?? []).map((each) => [each.id, each.column]));
    for (const [start, end] of scene?.lines ?? []) {
      const first = grid.querySelector<HTMLElement>(`[data-box="${CSS.escape(start)}"]`);
      const last = grid.querySelector<HTMLElement>(`[data-box="${CSS.escape(end)}"]`);
      if (first === null || last === null) continue;
      const a = first.getBoundingClientRect();
      const b = last.getBoundingClientRect();
      const x1 = a.right - box.left;
      const y1 = a.top + a.height / 2 - box.top;
      const x2 = b.left - box.left;
      const y2 = b.top + b.height / 2 - box.top;
      // A line over a column between runs level under that column's boxes, and bends in the last gap alone.
      const spans = (columnOf.get(end) ?? 0) - (columnOf.get(start) ?? 0) > 1;
      const gap = Math.min(48, Math.max(12, x2 - x1));
      const from = spans ? x2 - gap : x1;
      const bend = (x2 - from) / 2;
      const level = spans ? ` H ${from}` : "";
      const path = document.createElementNS(SVG, "path");
      path.setAttribute("d", `M ${x1} ${y1}${level} C ${from + bend} ${y1}, ${x2 - bend} ${y2}, ${x2} ${y2}`);
      path.dataset.line = `${start} ${end}`;
      paths.push(path);
    }
    lines.replaceChildren(...paths);
  };

  const press = async (box: Box): Promise<void> => {
    if (scene === null) return;
    try {
      if (box.question !== "") {
        const asked = await workbench.commands.execute("app:ask", { question: box.question, label: "Pair the models" });
        if (asked !== true) return;
      }
      const answer = await workbench.server.write<Opening>(scene.write, { ...scene.context, box: box.id });
      if (answer?.select && answer.tool) {
        await workbench.commands.execute("app:show-tool", { item: answer.select, tool: answer.tool });
      } else if (answer?.select && answer.field) {
        await workbench.commands.execute("app:show-field", { item: answer.select, path: answer.field });
      }
    } catch (error) {
      workbench.notify(reasonOf(error));
    }
  };

  const draw = (read: GraphScene): void => {
    scene = read;
    grid.setAttribute("aria-label", read.title);
    const focused = (document.activeElement as HTMLElement | null)?.dataset?.box;
    const columns = COLUMNS.map((title, index) => {
      const column = document.createElement("div");
      column.className = "np-study-column";
      column.setAttribute("role", "group");
      column.setAttribute("aria-label", title);
      const head = document.createElement("span");
      head.className = "np-study-head";
      head.setAttribute("aria-hidden", "true");
      head.textContent = title;
      column.append(head);
      for (const box of read.boxes.filter((each) => each.column === index)) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "np-study-box";
        button.dataset.box = box.id;
        if (box.question !== "") button.dataset.asks = "";
        const label = document.createElement("span");
        label.className = "np-study-label";
        label.textContent = box.label;
        const holds = document.createElement("span");
        holds.className = "np-study-holds";
        holds.textContent = box.holds;
        button.append(label, holds);
        button.addEventListener("click", () => void press(box));
        column.append(button);
        const said = joins(box, read);
        if (said !== "") {
          const description = document.createElement("span");
          description.className = "sr-only";
          description.id = `np-study-joins-${++described}`;
          description.textContent = said;
          button.setAttribute("aria-describedby", description.id);
          column.append(description);
        }
      }
      return column;
    });
    grid.replaceChildren(...columns);
    if (focused) grid.querySelector<HTMLElement>(`[data-box="${CSS.escape(focused)}"]`)?.focus();
    drawLines();
    workbench.drawn(context.id);
  };

  const listen = (topics: string[]): void => {
    const key = [...topics].sort().join("\n");
    if (key === listened) return;
    for (const stop of stops) stop();
    listened = key;
    stops = topics.map((topic) => workbench.server.on(topic, () => void read()));
  };

  const read = async (): Promise<void> => {
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      const found = await workbench.server.read<GraphScene>(source, parameters);
      if (disposed) return;
      workbench.views.refused(context.id, null);
      listen(found.topics);
      draw(found);
    } catch (error) {
      if (!disposed) workbench.views.refused(context.id, reasonOf(error));
    } finally {
      reading = false;
      if (again && !disposed) {
        again = false;
        void read();
      }
    }
  };

  const observer = new ResizeObserver(() => drawLines());
  observer.observe(stage);
  const offTheme = workbench.state.on("theme", () => drawLines());
  void read();
  return {
    resize: drawLines,
    probe: () => ({ boxes: scene?.boxes.length ?? 0, lines: lines.childElementCount }),
    dispose() {
      disposed = true;
      observer.disconnect();
      offTheme();
      for (const stop of stops) stop();
      element.replaceChildren();
    },
  };
}
