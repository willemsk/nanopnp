// The workbench's own plugin `console`: the Python console of the bottom panel, in every suite (WB-123). Its Python
// side, the reads and writes of `suites/console.py`, serves the console's process, one per project folder; here its
// tab draws the lines the process wrote, a box for Python with *Interrupt* and *Restart* set in it as icons, and which
// prompt runs. A source is coloured by Python's syntax, in the box as typed and above it as sent, and stands with the
// lines it printed as one block whose output folds, as a notebook's cell (WB-124); what it printed stays plain text.

import { ChevronRight, RefreshCw, Square } from "lucide-static";
import type { Plugin, ViewHandle, WorkbenchApi } from "../../src/workbench-api";
import { svgOf, tipped } from "../views/chrome";
import { highlighted } from "./highlight";

const NAME = "console";
const KIND = `${NAME}:prompt`;
const TAB = `${NAME}:console`;
const CHANNEL = `${NAME}:output`;

/** The sources sent that the arrow keys recall, kept for the browser tab. */
const RECALLED = 100;
/** The lines the tab holds, as many as the server keeps. */
const LINES_KEPT = 5_000;
/** The box's most lines before it scrolls. */
const BOX_LINES = 8;

type Kind = "in" | "out" | "note";
interface Line {
  n: number;
  kind: Kind;
  text: string;
}
interface State {
  started: boolean;
  prompt: "ipython" | "python" | null;
  running: boolean;
}
interface Said {
  root: string | null;
  lines: Line[];
  state: State | null;
}

/** Why a read or a write failed, in words: a refusal's text, an error's message. */
function reasonOf(error: unknown): string {
  if (error && typeof error === "object" && "refusal" in error) {
    const refusal = (error as { refusal: unknown }).refusal;
    if (typeof refusal === "string") return refusal;
  }
  if (error instanceof Error) return error.message;
  return "The server did not answer. Try again.";
}

/** Which prompt runs, and whether a source runs, in words. */
function stateWords(state: State | null): { said: string; hint: string } {
  if (state === null) return { said: "No project is open", hint: "Open a project to run Python beside it." };
  if (!state.started) return { said: "Not started", hint: "The first source sent starts Python." };
  if (state.prompt === null) return { said: "Starting", hint: "" };
  const prompt = state.prompt === "ipython" ? "IPython" : "Python";
  const hint = state.prompt === "python" ? "A plain prompt: install the console extra for IPython." : "";
  return { said: `${prompt}, ${state.running ? "running" : "ready"}`, hint };
}

/** An icon alone as a button set in the box: named by `label`, its tooltip `label` and its keys, where it has any. */
function button(label: string, action: string, icon: string, keys?: string): HTMLButtonElement {
  const element = document.createElement("button");
  element.type = "button";
  element.className = "np-console-button";
  element.setAttribute("aria-label", label);
  if (keys !== undefined) element.setAttribute("aria-keyshortcuts", keys);
  element.dataset.action = action;
  element.append(svgOf(icon));
  tipped(element, keys === undefined ? label : `${label} (${keys})`);
  return element;
}

/** A source and the lines after it up to the next, one block: its head, the source, and its body, the output. */
interface Block {
  element: HTMLElement;
  /** The chevron that folds the body, shown where the body holds a line; null for the lines before any source. */
  fold: HTMLButtonElement | null;
  /** What a folded body holds, said after the source: "3 lines". */
  folded: HTMLElement | null;
  body: HTMLElement;
}

let blocks = 0;

/** A block for a source's line, or for the lines before any source where `source` is null. */
function blockOf(source: HTMLElement | null): Block {
  const element = document.createElement("div");
  element.className = "np-console-block";
  const body = document.createElement("div");
  body.className = "np-console-body";
  body.id = `np-console-body-${++blocks}`;
  if (source === null) {
    element.append(body);
    return { element, fold: null, folded: null, body };
  }
  const head = document.createElement("div");
  head.className = "np-console-head";
  const fold = document.createElement("button");
  fold.type = "button";
  fold.className = "np-console-fold";
  fold.setAttribute("aria-expanded", "true");
  fold.setAttribute("aria-controls", body.id);
  fold.setAttribute("aria-label", "Output");
  fold.append(svgOf(ChevronRight));
  fold.hidden = true;
  tipped(fold, "Fold or unfold the output");
  const folded = document.createElement("span");
  folded.className = "np-console-folded";
  folded.hidden = true;
  head.append(fold, source, folded);
  element.append(head, body);
  const block: Block = { element, fold, folded, body };
  fold.addEventListener("click", () => foldBlock(block, fold.getAttribute("aria-expanded") === "true"));
  return block;
}

/** Fold a block's output away, or show it again. */
function foldBlock(block: Block, folding: boolean): void {
  if (block.fold === null || block.folded === null) return;
  block.fold.setAttribute("aria-expanded", String(!folding));
  block.body.hidden = folding;
  block.element.dataset.folded = String(folding);
  drawBlock(block);
}

/** Draw a block's chevron where it has output, and, while it is folded, how many lines it holds. */
function drawBlock(block: Block): void {
  if (block.fold === null || block.folded === null) return;
  const count = block.body.childElementCount;
  block.fold.hidden = count === 0;
  block.fold.setAttribute("aria-label", `Output, ${count === 1 ? "1 line" : `${count} lines`}`);
  const folded = block.body.hidden && count > 0;
  block.folded.hidden = !folded;
  block.folded.textContent = folded ? (count === 1 ? "1 line" : `${count} lines`) : "";
}

/** The console's tab: its lines, its box with its two buttons set in it, and its state. */
class ConsoleView {
  private readonly root = document.createElement("div");
  private readonly log = document.createElement("div");
  private readonly box = document.createElement("textarea");
  /** The box's text coloured, drawn under the box, whose own text is transparent. */
  private readonly shade = document.createElement("pre");
  /** The blocks shown in order; the last takes the lines that follow. */
  private readonly blocks: Block[] = [];
  private lines = 0;
  private readonly interrupt = button("Interrupt", "interrupt", Square, "Escape");
  private readonly restart = button("Restart", "restart", RefreshCw);
  private readonly status = document.createElement("span");
  private readonly hint = document.createElement("span");
  private readonly refusal = document.createElement("p");
  private readonly stops: (() => void)[] = [];
  private project: string | null = null;
  private state: State | null = null;
  private last = 0;
  /** The stream's messages heard while a read catches up, taken in order once it has. */
  private held: Said[] | null = null;
  /** Where the arrow keys stand among the sources kept: their count, or more, is the box's own text. */
  private recalled = Number.POSITIVE_INFINITY;
  private draft = "";
  private disposed = false;
  private focusWanted = false;

  constructor(
    private readonly element: HTMLElement,
    private readonly workbench: WorkbenchApi,
  ) {
    this.root.className = "np-console";
    this.log.className = "np-console-log";
    this.log.setAttribute("role", "log");
    this.log.setAttribute("aria-label", "Console output");
    this.log.tabIndex = 0;
    this.box.className = "np-console-box";
    this.box.setAttribute("aria-label", "Python to run");
    this.box.placeholder = "Python: Enter runs it, Shift+Enter starts a new line";
    this.box.rows = 1;
    this.box.spellcheck = false;
    this.box.autocomplete = "off";
    this.box.setAttribute("autocapitalize", "off");
    this.refusal.className = "np-console-refusal";
    this.refusal.setAttribute("role", "alert");
    this.refusal.hidden = true;
    this.status.className = "np-console-state";
    this.status.setAttribute("role", "status");
    this.hint.className = "np-console-hint";
    // The box and its two buttons are one field, edged as a box is, as a chat's prompt holds its stop button.
    const bar = document.createElement("div");
    bar.className = "np-console-bar";
    const buttons = document.createElement("div");
    buttons.className = "np-console-buttons";
    buttons.append(this.interrupt, this.restart);
    // The box's text is drawn by the shade under it, coloured; the box keeps its caret, its selection and its keys.
    const edit = document.createElement("div");
    edit.className = "np-console-edit";
    this.shade.className = "np-console-shade";
    this.shade.setAttribute("aria-hidden", "true");
    edit.append(this.shade, this.box);
    bar.append(edit, buttons);
    const foot = document.createElement("div");
    foot.className = "np-console-foot";
    foot.append(this.status, this.hint);
    this.root.append(this.log, this.refusal, bar, foot);
    element.replaceChildren(this.root);

    this.box.addEventListener("keydown", (event) => this.key(event));
    this.box.addEventListener("input", () => this.fit());
    this.box.addEventListener("scroll", () => {
      this.shade.scrollTop = this.box.scrollTop;
    });
    this.interrupt.addEventListener("click", () => void this.interrupted());
    this.restart.addEventListener("click", () => void this.restarted());
    let width = 0;
    const widened = new ResizeObserver(() => {
      if (this.box.clientWidth === width) return;
      width = this.box.clientWidth;
      this.fit();
    });
    widened.observe(this.box);
    this.stops.push(
      workbench.server.stream(CHANNEL, (data) => this.heard(data as Said)),
      workbench.server.on("frame:project", () => void this.read()),
      () => widened.disconnect(),
    );
    this.drawState();
    void this.read();
  }

  dispose(): void {
    this.disposed = true;
    for (const stop of this.stops.splice(0)) stop();
    this.element.replaceChildren();
  }

  /** Put the focus in the box, as `console:show` does. */
  focus(): void {
    // Before the first read names the project the box is held: it takes the focus once it is not.
    this.focusWanted = this.box.disabled;
    this.box.focus();
  }

  // -- the lines ---------------------------------------------------------------------------------------------------

  /** Read the lines after the last shown, or every line of a project newly open; the stream's meanwhile follow. */
  private async read(): Promise<void> {
    if (this.held !== null) return;
    this.held = [];
    try {
      const said = await this.workbench.server.read<Said>("lines", { after: 0 });
      if (this.disposed) return;
      if (said.root !== this.project) {
        this.project = said.root;
        this.last = 0;
        this.blocks.length = 0;
        this.lines = 0;
        this.log.replaceChildren();
      }
      this.take(said);
    } catch (error) {
      this.refuse(reasonOf(error));
    } finally {
      const held = this.held ?? [];
      this.held = null;
      for (const said of held) this.heard(said);
    }
  }

  /** A message of the stream: the open project's lines, read again where some were missed. */
  private heard(said: Said): void {
    if (this.disposed || said.root !== this.project || said.root === null) return;
    if (this.held !== null) {
      this.held.push(said);
      return;
    }
    const first = said.lines.find((line) => line.n > this.last);
    if (first !== undefined && first.n > this.last + 1) {
      // A message the page missed, as one sent while the events were lost: the read gives every line after the last.
      void this.read();
      return;
    }
    this.take(said);
  }

  private take(said: Said): void {
    const fresh = said.lines.filter((line) => line.n > this.last);
    const atEnd = this.log.scrollTop + this.log.clientHeight >= this.log.scrollHeight - 4;
    for (const line of fresh) this.place(line);
    this.trim();
    if (fresh.length > 0) this.last = fresh[fresh.length - 1].n;
    if (atEnd) this.log.scrollTop = this.log.scrollHeight;
    this.state = said.state;
    this.drawState();
  }

  /** A source's line opens a block; any other line joins the last block's output. */
  private place(line: Line): void {
    const element = this.drawLine(line);
    this.lines += 1;
    if (line.kind === "in") {
      const block = blockOf(element);
      this.blocks.push(block);
      this.log.append(block.element);
      return;
    }
    let block = this.blocks[this.blocks.length - 1] as Block | undefined;
    if (block === undefined) {
      block = blockOf(null);
      this.blocks.push(block);
      this.log.append(block.element);
    }
    block.body.append(element);
    drawBlock(block);
  }

  /** Keep the last lines the server keeps: the first lines go, a block with them once it holds none. */
  private trim(): void {
    while (this.lines > LINES_KEPT) {
      const block = this.blocks[0];
      if (block === undefined) return;
      const head = block.element.querySelector(".np-console-head");
      if (head !== null) {
        // The source goes first: its output stays, shown, as lines before any source.
        head.remove();
        block.fold = null;
        block.folded = null;
        block.body.hidden = false;
        delete block.element.dataset.folded;
      } else block.body.firstElementChild?.remove();
      this.lines -= 1;
      if (block.body.childElementCount === 0 && block.fold === null) {
        block.element.remove();
        this.blocks.shift();
      }
    }
  }

  private drawLine(line: Line): HTMLElement {
    const element = document.createElement("div");
    element.className = "np-console-line";
    element.dataset.kind = line.kind;
    element.dataset.n = String(line.n);
    if (line.kind !== "in") {
      element.textContent = line.text;
      return element;
    }
    // A source is shown as Python's prompt shows it, coloured: its first line after `>>>`, the others after `...`.
    line.text.split("\n").forEach((text, at) => {
      const prompt = document.createElement("span");
      prompt.className = "np-console-prompt";
      prompt.textContent = `${at === 0 ? ">>>" : "\n..."} `;
      element.append(prompt, ...highlighted(text));
    });
    return element;
  }

  private drawState(): void {
    const { said, hint } = stateWords(this.state);
    this.status.textContent = said;
    this.hint.textContent = hint;
    this.root.dataset.prompt = this.state?.prompt ?? "";
    this.root.dataset.running = String(this.state?.running ?? false);
    this.box.disabled = this.project === null;
    if (this.focusWanted && !this.box.disabled) {
      this.focusWanted = false;
      this.box.focus();
    }
    this.interrupt.disabled = !(this.state?.running ?? false);
    this.restart.disabled = !(this.state?.started ?? false);
  }

  private refuse(reason: string | null): void {
    this.refusal.textContent = reason ?? "";
    this.refusal.hidden = reason === null;
  }

  // -- the box -----------------------------------------------------------------------------------------------------

  private key(event: KeyboardEvent): void {
    if (event.isComposing) return;
    const { value, selectionStart, selectionEnd } = this.box;
    const caret = selectionStart === selectionEnd;
    if (event.key === "Enter" && !event.shiftKey && !event.ctrlKey && !event.altKey && !event.metaKey) {
      event.preventDefault();
      void this.send();
    } else if (event.key === "Escape" && (this.state?.running ?? false)) {
      // Escape interrupts a source that runs, as *Interrupt* does; otherwise it is the frame's.
      event.preventDefault();
      event.stopPropagation();
      void this.interrupted();
    } else if (event.key === "ArrowUp" && caret && !value.slice(0, selectionStart).includes("\n")) {
      if (this.recall(-1)) event.preventDefault();
    } else if (event.key === "ArrowDown" && caret && !value.slice(selectionEnd).includes("\n")) {
      if (this.recall(1)) event.preventDefault();
    }
  }

  private sources(): string[] {
    const kept = this.workbench.state.get("sources");
    return Array.isArray(kept) ? kept.filter((source): source is string => typeof source === "string") : [];
  }

  /** Show the source sent before (-1) or after (1) the one shown; past the last, the text being typed. */
  private recall(step: -1 | 1): boolean {
    const sources = this.sources();
    const at = Math.min(this.recalled, sources.length);
    const to = at + step;
    if (to < 0 || to > sources.length) return false;
    if (at === sources.length) this.draft = this.box.value;
    this.recalled = to;
    this.box.value = to === sources.length ? this.draft : sources[to];
    const end = step < 0 ? this.box.value.indexOf("\n") : this.box.value.length;
    const caret = end < 0 ? this.box.value.length : end;
    this.box.setSelectionRange(caret, caret);
    this.fit();
    return true;
  }

  /** Fit the box to its lines, up to `BOX_LINES`, and colour its text in the shade under it. */
  private fit(): void {
    this.box.rows = Math.min(BOX_LINES, Math.max(1, this.box.value.split("\n").length));
    // Empty, it shows how it is used, which a narrow page wraps: the box is as high as those lines.
    const cut = (): boolean => this.box.value === "" && this.box.scrollHeight > this.box.clientHeight + 1;
    while (cut() && this.box.rows < BOX_LINES) this.box.rows += 1;
    // A last empty line is drawn by the shade too, so that its height is the box's.
    const text = this.box.value.endsWith("\n") ? `${this.box.value}\u200b` : this.box.value;
    this.shade.replaceChildren(...highlighted(text));
    this.shade.scrollTop = this.box.scrollTop;
  }

  private async send(): Promise<void> {
    const source = this.box.value;
    if (source.trim() === "" || this.project === null) return;
    // The box is emptied at once, so that what is typed while the write is in flight is not added to the source.
    this.box.value = "";
    this.fit();
    try {
      await this.workbench.server.write("run", { root: this.project, source });
    } catch (error) {
      // The source goes back into the box, before what was typed since, to be sent again once the one that runs
      // ends.
      this.box.value = this.box.value === "" ? source : `${source}\n${this.box.value}`;
      this.fit();
      this.refuse(reasonOf(error));
      return;
    }
    this.refuse(null);
    const sources = this.sources().filter((kept) => kept !== source);
    sources.push(source);
    this.workbench.state.set("sources", sources.slice(-RECALLED));
    this.recalled = Math.min(sources.length, RECALLED);
    this.draft = "";
  }

  private async interrupted(): Promise<void> {
    if (this.project === null) return;
    try {
      // The state the write answers is not taken, here or at a restart: the stream's, sent in order with the lines,
      // may already be newer.
      await this.workbench.server.write<State>("interrupt", { root: this.project });
      this.refuse(null);
    } catch (error) {
      this.refuse(reasonOf(error));
    }
    this.box.focus();
  }

  private async restarted(): Promise<void> {
    if (this.project === null) return;
    const asked = await this.workbench.commands.execute("app:ask", {
      question: "Restart the console? Every name set in it is lost, and a source that runs is stopped.",
      label: "Restart",
    });
    if (asked !== true || this.disposed || this.project === null) {
      this.restart.focus();
      return;
    }
    try {
      await this.workbench.server.write<State>("restart", { root: this.project });
      this.refuse(null);
    } catch (error) {
      this.refuse(reasonOf(error));
    }
    this.box.focus();
  }
}

/** A dialog open, as the command palette is: it holds the focus, and gives it back as it closes. */
const OPEN_DIALOG = "[role='dialog'], [role='alertdialog']";

/** The views mounted, so that `console:show` can put the focus in the box once its tab draws it. */
const shown = new Set<ConsoleView>();

const plugin: Plugin = {
  name: NAME,
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: KIND,
      keys:
        "Enter runs the source, Shift+Enter starts a new line, Up or Down on the first or last line recalls the " +
        "sources sent, and Escape interrupts the source that runs",
      title: () => "Console",
      mount(element): ViewHandle {
        const view = new ConsoleView(element, workbench);
        shown.add(view);
        return {
          dispose: () => {
            shown.delete(view);
            view.dispose();
          },
        };
      },
    });
    workbench.bottom.register({ id: TAB, title: "Console", view: { kind: KIND } });
    workbench.commands.register({
      id: `${NAME}:show`,
      label: "Show console",
      run: async () => {
        await workbench.commands.execute("app:show-bottom", { tab: TAB });
        // The tab's panel mounts its view a frame or more after the panel opens, and a palette that ran the command
        // gives the focus back where it was as it closes: the box takes it a frame after both.
        const frame = (): Promise<unknown> => new Promise((done) => requestAnimationFrame(done));
        for (let frames = 0; frames < 60; frames++) {
          const [view] = shown;
          if (view !== undefined && document.querySelector(OPEN_DIALOG) === null) {
            await frame();
            view.focus();
            return;
          }
          await frame();
        }
      },
    });
  },
};

export default plugin;
