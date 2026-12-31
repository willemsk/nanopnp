// The frozen window: a picture of the workbench taken before anything of Comment Mode is drawn, shown over the page,
// with a panel listing the comments pinned on it. A click pins a point, a drag a region, and in the view mode a click
// pins the whole view under it. Each comment's anchor is read from the page below the picture, which is still the page
// the picture shows. Save sends the picture, the picture with the comments drawn and the payload as one multipart
// write; a failed save keeps everything open and offers to try again.

import type { WorkbenchApi } from "../../../web/src/workbench-api";
import { anchor, below, hook, viewOf } from "./anchors";
import { kept } from "./telemetry";

export type Mode = "point" | "region" | "view";
export const TAGS = ["bug", "physics", "ux", "polish"] as const;
export const STATUSES = ["pending", "acknowledged", "resolved", "dismissed"] as const;

export interface Comment {
  kind: Mode;
  tag: (typeof TAGS)[number];
  status: (typeof STATUSES)[number];
  text: string;
  /** x, y, width and height in CSS pixels of the window; a point's box is empty. */
  box: [number, number, number, number];
  anchor: Record<string, unknown>;
}

interface Saved {
  session: string;
  capture: number;
  folder: string;
}

const SESSION = "session";
const TITLE = "title";
// A drag shorter than this, in CSS pixels, is a click.
const DRAG_LEAST_PX = 4;
const PIN_RADIUS_PX = 11;
const PIN_COLOUR = "#d6336c";

const STYLE = `
.npc-root { position: fixed; inset: 0; z-index: 2147483000; font: 13px/1.4 system-ui, sans-serif; }
.npc-picture, .npc-marks, .npc-surface { position: absolute; inset: 0; width: 100vw; height: 100vh; }
.npc-surface { cursor: crosshair; }
.npc-marks { pointer-events: none; }
.npc-panel { position: absolute; top: 8px; right: 8px; width: 340px; max-height: calc(100vh - 16px); overflow: auto;
  padding: 10px; box-sizing: border-box;
  background: Canvas; color: CanvasText; border: 2px solid ${PIN_COLOUR}; border-radius: 6px;
  box-shadow: 0 4px 18px rgb(0 0 0 / 35%); display: flex; flex-direction: column; gap: 8px; }
.npc-root[data-side="left"] .npc-panel { right: auto; left: 8px; }
.npc-panel h2 { font-size: 14px; margin: 0; }
.npc-panel fieldset { border: 0; padding: 0; margin: 0; display: flex; gap: 8px; flex-wrap: wrap; }
.npc-panel ol { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; }
.npc-panel textarea { width: 100%; box-sizing: border-box; min-height: 48px; font: inherit; }
.npc-panel input[type="text"] { width: 100%; box-sizing: border-box; font: inherit; }
.npc-row { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
.npc-where { font-size: 12px; opacity: 0.8; overflow-wrap: anywhere; }
.npc-said[data-tone="error"] { color: #c92a2a; font-weight: 600; }
`;

function element<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  properties: Partial<HTMLElementTagNameMap[K]> = {},
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const made = Object.assign(document.createElement(tag), properties);
  made.append(...children);
  return made;
}

const choice = <T extends string>(label: string, values: readonly T[], value: T, set: (value: T) => void) => {
  const select = element("select", { title: label });
  select.setAttribute("aria-label", label);
  for (const each of values)
    select.append(element("option", { value: each, textContent: each, selected: each === value }));
  select.addEventListener("change", () => set(select.value as T));
  return select;
};

/** Where a comment points, in words, as the bundle's report says it. */
export function where(found: Record<string, unknown>): string {
  const parts: string[] = [];
  const view = found.view as { id: string | null; kind: string } | undefined;
  if (view) parts.push(`view \`${view.kind}\`${view.id ? ` (\`${view.id}\`)` : ""}`);
  if (typeof found.field === "string") parts.push(`field \`${found.field}\``);
  if (typeof found.toolRow === "string") parts.push(`tool row \`${found.toolRow}\``);
  const point = found.map as { r_nm: number; z_nm: number } | undefined;
  if (point) parts.push(`r = ${point.r_nm} nm, z = ${point.z_nm} nm`);
  const named = found.element as { label: string | null } | undefined;
  if (named?.label) parts.push(`on “${named.label}”`);
  return parts.join("; ") || "the window";
}

/** The comments as Markdown, for Copy Markdown. */
export function markdown(title: string, comments: Comment[]): string {
  const lines = [`## Comments: ${title}`, ""];
  comments.forEach((each, index) => {
    const text = each.text.replace(/\s+/g, " ").trim() || "(no words)";
    lines.push(`${index + 1}. **${each.tag}**, ${each.status}, a ${each.kind}: ${text}`);
    lines.push(`   Where: ${where(each.anchor)}.`);
  });
  return `${lines.join("\n")}\n`;
}

// The page's state at the freeze, the queue and the project, and what the page logged and failed before it.
async function telemetry(workbench: WorkbenchApi): Promise<Record<string, unknown>> {
  let state: Record<string, unknown> | null = null;
  try {
    state = hook()?.state() ?? null;
  } catch (error) {
    state = { unreadable: String(error) };
  }
  const read = async (name: string): Promise<unknown> => {
    try {
      return await workbench.server.read<unknown>(name);
    } catch (error) {
      return { refused: (error as { refusal?: string }).refusal ?? String(error) };
    }
  };
  const project = (await read("frame/project")) as Record<string, unknown> | null;
  return {
    ...kept(),
    state,
    queue: await read("frame/queue"),
    project:
      project && typeof project === "object"
        ? {
            name: project.name ?? null,
            folder: project.root ?? null,
            open: project.current ?? null,
            version: project.version ?? null,
          }
        : null,
    userAgent: navigator.userAgent,
  };
}

const asPng = (canvas: HTMLCanvasElement): Promise<Blob> =>
  new Promise((resolve, reject) =>
    canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error("the canvas gave no picture"))), "image/png"),
  );

/** One freeze of the window, open until it is saved or closed. */
export class Frozen {
  readonly root = element("div", { className: "npc-root" });
  private readonly picture = element("img", { className: "npc-picture", alt: "" });
  private readonly marks = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  private readonly surface = element("div", { className: "npc-surface" });
  private readonly list = element("ol");
  private readonly said = element("output", { className: "npc-said" });
  private readonly saveButton = element("button", { type: "button", textContent: "Save" });
  private readonly titleBox = element("input", { type: "text" });
  private readonly comments: Comment[] = [];
  private mode: Mode = "point";
  private pressed: [number, number] | null = null;
  private dragged: [number, number, number, number] | null = null;
  private readonly address: string;
  private readonly taken = new Date().toISOString();
  private readonly viewport: [number, number] = [window.innerWidth, window.innerHeight];
  private readonly dpr = window.devicePixelRatio || 1;
  private shut = false;

  private constructor(
    private readonly workbench: WorkbenchApi,
    private readonly frozen: Blob,
    private readonly measured: Record<string, unknown>,
    private readonly closed: () => void,
  ) {
    this.address = URL.createObjectURL(frozen);
  }

  /** Freeze the window: its picture and telemetry are taken before anything of Comment Mode is drawn. */
  static async open(workbench: WorkbenchApi, closed: () => void): Promise<Frozen> {
    const picture = await workbench.picture();
    const measured = await telemetry(workbench);
    const made = new Frozen(workbench, picture, measured, closed);
    made.draw();
    return made;
  }

  private draw(): void {
    if (!document.getElementById("npc-style")) {
      document.head.append(element("style", { id: "npc-style", textContent: STYLE }));
    }
    this.root.dataset.comments = "";
    this.root.dataset.side = "right";
    this.root.setAttribute("role", "dialog");
    // The window can be frozen with a dialog of the page open, which makes all outside it inert and keeps the focus,
    // but for a layer that says that it stands above it.
    this.root.setAttribute("data-react-aria-top-layer", "true");
    this.root.setAttribute("aria-label", "Comment Mode");
    this.root.style.colorScheme = this.workbench.state.theme();
    this.picture.src = this.address;
    this.picture.dataset.frozen = "";
    this.marks.classList.add("npc-marks");
    this.surface.dataset.surface = "";
    this.surface.addEventListener("pointerdown", (event) => this.press(event));
    this.surface.addEventListener("pointermove", (event) => this.move(event));
    this.surface.addEventListener("pointerup", (event) => this.release(event));
    const stored = this.workbench.state.shared.get(TITLE);
    this.titleBox.value = typeof stored === "string" ? stored : "";
    this.titleBox.placeholder = "What these comments are about";
    this.titleBox.setAttribute("aria-label", "Title");
    this.titleBox.dataset.title = "";
    const modes = element("fieldset");
    modes.append(element("legend", { textContent: "A click pins" }));
    for (const [mode, label] of [
      ["point", "A point"],
      ["region", "A region (drag)"],
      ["view", "A whole view"],
    ] as const) {
      const radio = element("input", { type: "radio", name: "npc-mode", value: mode, checked: mode === this.mode });
      radio.addEventListener("change", () => {
        this.mode = mode;
      });
      modes.append(element("label", {}, radio, ` ${label}`));
    }
    const copy = element("button", { type: "button", textContent: "Copy Markdown" });
    copy.addEventListener("click", () => void this.copy());
    this.saveButton.dataset.save = "";
    this.saveButton.addEventListener("click", () => void this.save());
    const close = element("button", { type: "button", textContent: "Close" });
    close.addEventListener("click", () => this.close());
    const side = element("button", { type: "button", textContent: "Move panel" });
    side.addEventListener("click", () => {
      this.root.dataset.side = this.root.dataset.side === "right" ? "left" : "right";
    });
    this.said.setAttribute("aria-live", "polite");
    const panel = element(
      "section",
      { className: "npc-panel" },
      element("h2", { textContent: "Comment Mode: the window is frozen" }),
      this.titleBox,
      modes,
      this.list,
      element("div", { className: "npc-row" }, this.saveButton, copy, side, close),
      this.said,
    );
    this.root.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        this.close();
      }
    });
    this.root.append(this.picture, this.marks, this.surface, panel);
    document.body.append(this.root);
    this.drawMarks();
    this.titleBox.focus();
  }

  private point(event: PointerEvent): [number, number] {
    return [event.clientX, event.clientY];
  }

  private press(event: PointerEvent): void {
    if (event.button !== 0) return;
    this.surface.setPointerCapture(event.pointerId);
    this.pressed = this.point(event);
  }

  private move(event: PointerEvent): void {
    if (this.pressed === null || this.mode !== "region") return;
    const [x0, y0] = this.pressed;
    const [x1, y1] = this.point(event);
    this.dragged = [Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)];
    this.drawMarks();
  }

  private release(event: PointerEvent): void {
    if (this.pressed === null) return;
    const [x0, y0] = this.pressed;
    const [x1, y1] = this.point(event);
    this.pressed = null;
    this.dragged = null;
    const dragged = Math.abs(x1 - x0) >= DRAG_LEAST_PX || Math.abs(y1 - y0) >= DRAG_LEAST_PX;
    if (this.mode === "region" && dragged) {
      const box: Comment["box"] = [Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)];
      const [cx, cy] = [box[0] + box[2] / 2, box[1] + box[3] / 2];
      this.add("region", box, anchor(below(cx, cy, this.root), cx, cy));
      return;
    }
    const found = below(x1, y1, this.root);
    if (this.mode === "view") {
      const view = viewOf(found);
      const box: Comment["box"] = view
        ? [view.box.x, view.box.y, view.box.width, view.box.height]
        : [0, 0, ...this.viewport];
      this.add("view", box, anchor(found, x1, y1));
      return;
    }
    this.add("point", [x1, y1, 0, 0], anchor(found, x1, y1));
  }

  /** Pin a comment, as a click on the picture does. */
  add(kind: Mode, box: Comment["box"], found: Record<string, unknown>): void {
    this.comments.push({ kind, tag: "bug", status: "pending", text: "", box, anchor: found });
    this.drawList();
    this.drawMarks();
    this.list.querySelector<HTMLTextAreaElement>("li:last-child textarea")?.focus();
  }

  private drawList(): void {
    this.list.replaceChildren(
      ...this.comments.map((each, index) => {
        const text = element("textarea", { value: each.text, placeholder: "What is wrong here" });
        text.setAttribute("aria-label", `Comment ${index + 1}`);
        text.addEventListener("input", () => {
          each.text = text.value;
        });
        const remove = element("button", { type: "button", textContent: "Remove" });
        remove.addEventListener("click", () => {
          this.comments.splice(index, 1);
          this.drawList();
          this.drawMarks();
        });
        const item = element(
          "li",
          {},
          element(
            "div",
            { className: "npc-row" },
            choice("Tag", TAGS, each.tag, (value) => {
              each.tag = value;
            }),
            choice("Status", STATUSES, each.status, (value) => {
              each.status = value;
            }),
            remove,
          ),
          text,
          element("div", { className: "npc-where", textContent: where(each.anchor) }),
        );
        item.dataset.comment = String(index + 1);
        return item;
      }),
    );
  }

  private drawMarks(): void {
    const svg = this.marks;
    svg.replaceChildren();
    const make = (tag: string, attributes: Record<string, string | number>): SVGElement => {
      const made = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, value] of Object.entries(attributes)) made.setAttribute(name, String(value));
      svg.append(made);
      return made;
    };
    const boxes = this.comments.map((each) => each.box);
    if (this.dragged) boxes.push(this.dragged);
    for (const [x, y, w, h] of boxes) {
      if (w > 0 && h > 0)
        make("rect", { x, y, width: w, height: h, fill: "none", stroke: PIN_COLOUR, "stroke-width": 2 });
    }
    this.comments.forEach((each, index) => {
      const [x, y] = each.box;
      make("circle", { cx: x, cy: y, r: PIN_RADIUS_PX, fill: PIN_COLOUR, stroke: "white", "stroke-width": 2 });
      const label = make("text", {
        x,
        y: y + 4,
        "text-anchor": "middle",
        fill: "white",
        "font-size": 12,
        "font-weight": 700,
        "font-family": "system-ui, sans-serif",
      });
      label.textContent = String(index + 1);
    });
  }

  // The frozen picture with the comments drawn on it, at the picture's own pixels.
  private async annotated(): Promise<Blob> {
    const image = await createImageBitmap(this.frozen);
    const canvas = element("canvas", { width: image.width, height: image.height });
    const context = canvas.getContext("2d");
    if (context === null) throw new Error("no 2D canvas");
    context.drawImage(image, 0, 0);
    const scale = image.width / this.viewport[0];
    context.scale(scale, scale);
    context.lineWidth = 2;
    context.strokeStyle = PIN_COLOUR;
    for (const [x, y, w, h] of this.comments.map((each) => each.box)) {
      if (w > 0 && h > 0) context.strokeRect(x, y, w, h);
    }
    context.font = "700 12px system-ui, sans-serif";
    context.textAlign = "center";
    context.textBaseline = "middle";
    this.comments.forEach((each, index) => {
      const [x, y] = each.box;
      context.beginPath();
      context.arc(x, y, PIN_RADIUS_PX, 0, 2 * Math.PI);
      context.fillStyle = PIN_COLOUR;
      context.fill();
      context.strokeStyle = "white";
      context.stroke();
      context.fillStyle = "white";
      context.fillText(String(index + 1), x, y);
    });
    return asPng(canvas);
  }

  private title(): string {
    return this.titleBox.value.trim() || "comments";
  }

  private tell(text: string, tone: "info" | "error" = "info"): void {
    this.said.textContent = text;
    this.said.dataset.tone = tone;
  }

  private async copy(): Promise<void> {
    try {
      await navigator.clipboard.writeText(markdown(this.title(), this.comments));
      this.tell("The comments are copied as Markdown.");
    } catch (error) {
      this.tell(`The clipboard refused: ${String(error)}`, "error");
    }
  }

  /** Save the capture into this tab's session, or a new one where the title changed; close once it is written. */
  async save(): Promise<void> {
    if (this.comments.length === 0) {
      this.tell("Pin at least one comment first: click the picture.", "error");
      return;
    }
    const title = this.title();
    const session =
      this.workbench.state.shared.get(TITLE) === title && typeof this.workbench.state.shared.get(SESSION) === "string"
        ? String(this.workbench.state.shared.get(SESSION))
        : "";
    this.saveButton.disabled = true;
    this.tell("Saving…");
    try {
      const raw = new File([this.frozen], "raw.png", { type: "image/png" });
      const drawn = new File([await this.annotated()], "annotated.png", { type: "image/png" });
      const payload = {
        title,
        session,
        capture: {
          taken: this.taken,
          viewport: this.viewport,
          dpr: this.dpr,
          annotations: this.comments,
          telemetry: this.measured,
        },
      };
      const saved = await this.workbench.server.upload<Saved>("save", { payload }, { raw, annotated: drawn });
      this.workbench.state.shared.set(SESSION, saved.session);
      this.workbench.state.shared.set(TITLE, title);
      this.root.dataset.saved = saved.session;
      this.close();
      this.workbench.notify(`Comment Mode saved capture ${saved.capture} into ${saved.folder}.`);
    } catch (error) {
      const refusal = (error as { refusal?: string }).refusal ?? String(error);
      // Closed while the save was on its way: no panel is left to say it, so the workbench does.
      if (this.shut) {
        this.workbench.notify(`Comment Mode's save failed: ${refusal}`);
        return;
      }
      this.saveButton.textContent = "Retry";
      this.saveButton.dataset.retry = "";
      this.tell(`The save failed: ${refusal}`, "error");
    } finally {
      this.saveButton.disabled = false;
    }
  }

  /** Close without saving: the page is live again. A save already sent still writes, and says so. */
  close(): void {
    // Once only: a save that ends after a Close must not close the next freeze's overlay too.
    if (this.shut) return;
    this.shut = true;
    this.root.remove();
    URL.revokeObjectURL(this.address);
    this.closed();
  }
}
