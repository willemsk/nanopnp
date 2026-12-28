// A study's index as the figures read it, and the one state that they share. Nothing here knows a term, a correction
// or a model by name: the index says which state each combination of switches has, and which switches go off together.
import { capital, phrased, plain } from "./words.mjs";

/**
 * @typedef {{gate: string, quantity: string, value: number | null, r_nm: number | null, z_nm: number | null,
 *   text: string, said: string}} Refusal
 * @typedef {{status: "solved" | "refused" | "not converged" | "not computed", current_A: number | null,
 *   currents_A: Record<string, number>, terms_A: Record<string, Record<string, number>>, driven: boolean,
 *   refusal: Refusal | null, why: string}} Outcome
 * @typedef {Outcome & {id: string, point: number, off: number[], claim: number | null, rest: boolean,
 *   map: [number, number] | null}} State
 * @typedef {{id: string, name: string, label: string, kind: "switch" | "factor" | "held" | "fixed",
 *   path: string | null, needs: string[], within: string[], why: string, place: "above" | "below" | "title"}} Mark
 * @typedef {{title: string, clause: string, equation: string, defines: string[], notes: string[],
 *   marks: Mark[], symbols: [string, string][]}} Equation
 * @typedef {{codes: "linear" | "log" | "signed", lo: number, hi: number}} Scale
 * @typedef {{name: string, field: string, unit: string, codes: string, over_bulk: boolean,
 *   limits: [number, number]}} Quantity
 * @typedef {{z_nm: number[], half_nm: number[], departure_A: number, currents_A: Record<string, number[]>,
 *   terms_A: Record<string, Record<string, number[]>>}} Profile
 * @typedef {string | number | boolean | null | Value[] | {[key: string]: Value}} Value
 * @typedef {{study: string, schema: string, page: string[], base: string, deviations: string[],
 *   computed: {by: string, run: string | null, version: string, date: string},
 *   confirmed: {version: string, date: string} | null,
 *   pins: {mesh: {elements: number}, check: {elements: number}},
 *   band_nm: [number, number], mesh_check: {states: Record<string, Outcome>, moved: number | null},
 *   grid: {step_nm: number, r_nm: [number, number], z_nm: [number, number]}, quantities: Quantity[],
 *   switches: {key: string, marks: string[], without: Record<string, Value>}[], equations: Equation[][],
 *   factors: Record<string, string>, axes: Record<string, Value>[][], titles: Record<string, string>,
 *   points: {at: Record<string, Value>, bulk_M: Record<string, number>, equations: number}[],
 *   presets: Record<string, number>, couplings: {switch: number, takes: number[], why: string}[],
 *   claims: {when: Record<string, boolean>, depends_on: string[], why: string}[],
 *   files: {name: string, scales: Record<string, Scale>, states: string[]}[], states: State[],
 *   combinations: number[][], profiles: Record<string, Profile>}} Index
 */

export const SCHEMA = "nanopnp/explainer-index/v0.1";

/** What the label says, and what the figures cannot do without. A trial has no run and may have no mesh check. */
const NEEDED = [
  "study",
  "computed.by",
  "computed.version",
  "computed.date",
  "pins.mesh.elements",
  "pins.check.elements",
  "mesh_check.states",
  "band_nm",
  "deviations",
  "base",
  "page",
  "grid",
  "quantities",
  "switches",
  "equations",
  "factors",
  "axes",
  "titles",
  "points",
  "presets",
  "couplings",
  "claims",
  "files",
  "states",
  "combinations",
];

/** The index, refused where a field that its label or its figures need is missing. @param {any} body @returns {Index} */
export function read(body) {
  if (body?.schema !== SCHEMA) throw new Error("Its data belong to a different version of this page.");
  for (const path of NEEDED) {
    let held = body;
    for (const key of path.split(".")) held = held?.[key];
    if (held === undefined || held === null || held === "") throw new Error(`Its data lack ${path}.`);
  }
  if (body.mesh_check.moved === undefined) throw new Error("Its data lack mesh_check.moved.");
  if (body.computed.by === "workflow" && !body.computed.run) throw new Error("Its data lack computed.run.");
  return body;
}

export class Explainer {
  /** @param {Index} index @param {HTMLElement} figure */
  constructor(index, figure) {
    this.index = index;
    this.figure = figure;
    /** The number of the combination of switches: bit k is set where switch k is off. */
    this.combination = 0;
    this.point = 0;
    /** What each switch that is off took off with it, as bits: turning it back on gives them back. @type {Map<number, number>} */
    this.taken = new Map();
    /** What the figure shows where the address says nothing. */
    this.first = { combination: 0, point: 0 };
    /** @type {(() => void)[]} */
    this.watchers = [];
    /** @type {Map<string, Mark>} */
    this.marks = new Map(index.equations.flat().flatMap((line) => line.marks.map((mark) => [mark.id, mark])));
    /** Each clause's link, as the page's own Markdown gives it. @type {Map<string, string>} */
    this.links = new Map(
      Array.from(figure.querySelectorAll("a"), (each) => [each.textContent?.trim() ?? "", each.href]),
    );
  }

  /** Call `draw` once the figure starts and at every change of its state. @param {() => void} draw */
  watch(draw) {
    this.watchers.push(draw);
  }

  /** Read the state from the address, or from the figure's own `data-state`, and draw it. */
  start() {
    const read = () => {
      this.combination = 0;
      this.point = 0;
      this.taken.clear();
      this._take(new URLSearchParams(this.figure.dataset.state ?? ""), "");
      this.first = { combination: this.combination, point: this.point };
      this._take(new URLSearchParams(location.search), `${this.index.study}.`);
      this._draw();
    };
    // First, so that a figure that cannot be drawn leaves the page's links as they are.
    read();
    window.addEventListener("popstate", read);
    // A link of the page's own prose to one of its states changes the figure in place.
    document.addEventListener("click", (event) => {
      const link = event.target instanceof Element ? event.target.closest("a") : null;
      if (link === null || event.defaultPrevented || event.button !== 0 || !this.figure.isConnected) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.origin !== location.origin || link.pathname !== location.pathname) return;
      if (![...new URLSearchParams(link.search).keys()].some((key) => key.startsWith(`${this.index.study}.`))) return;
      event.preventDefault();
      history.pushState(null, "", link.href);
      window.dispatchEvent(new PopStateEvent("popstate"));
      // Such a link may stand far below: the reader is led to where the equations and the current are.
      this.figure.scrollIntoView({ block: "start" });
      // The keyboard goes with the view, or the next Tab would scroll back to the prose.
      this.figure.tabIndex = -1;
      this.figure.focus({ preventScroll: true });
    });
  }

  /** @param {URLSearchParams} from @param {string} prefix */
  _take(from, prefix) {
    const off = from.get(`${prefix}off`);
    if (off !== null) {
      const names = new Set(off.split(","));
      const keys = this.index.switches.flatMap((_, key) => (names.has(this.token(key)) ? [key] : []));
      this.combination = this.closed(keys.reduce((all, key) => all | (1 << key), 0));
    }
    const at = this.places();
    this.index.axes.forEach((axis, number) => {
      const wanted = from.get(prefix + this.axis(number).name);
      const found = axis.findIndex((_, place) => String(this.axis(number).values[place]) === wanted);
      if (found >= 0) at[number] = found;
    });
    this.point = this.pointAt(at);
  }

  _address() {
    const address = new URL(location.href);
    const prefix = `${this.index.study}.`;
    for (const key of [...address.searchParams.keys()]) if (key.startsWith(prefix)) address.searchParams.delete(key);
    const held = [...address.searchParams].map(
      ([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`,
    );
    if (this.combination !== this.first.combination)
      held.push(
        `${prefix}off=${this.off()
          .map((key) => this.token(key))
          .join(",")}`,
      );
    if (this.point !== this.first.point) {
      this.places().forEach((place, number) => {
        const axis = this.axis(number);
        held.push(`${prefix}${axis.name}=${encodeURIComponent(String(axis.values[place]))}`);
      });
    }
    return address.pathname + (held.length > 0 ? `?${held.join("&")}` : "") + address.hash;
  }

  _draw() {
    for (const draw of this.watchers) draw();
  }

  _moved() {
    // The presses of one visit are one step of the browser's history.
    history.replaceState(null, "", this._address());
    this._draw();
  }

  /** The name of a switch in the address. @param {number} key */
  token(key) {
    return this.index.switches[key].marks[0] ?? this.index.switches[key].key;
  }

  /** The name of a switch for a reader. @param {number} key */
  named(key) {
    const { marks, key: path } = this.index.switches[key];
    return plain(this.marks.get(marks[0])?.name ?? path);
  }

  /** Switches as a sentence names them, and whether they are more than one. @param {number[]} keys */
  phrase(keys) {
    return phrased(
      keys.map((key) => {
        const { marks, key: path } = this.index.switches[key];
        return this.marks.get(marks[0]) ?? { name: path, place: "" };
      }),
    );
  }

  /** The switches that are off. @param {number} combination */
  off(combination = this.combination) {
    return this.index.switches.flatMap((_, key) => ((combination >> key) & 1 ? [key] : []));
  }

  /** @param {number} key */
  isOn(key) {
    return !((this.combination >> key) & 1);
  }

  /** The combination with everything off that its couplings turn off. @param {number} combination */
  closed(combination) {
    for (let found = combination; ; ) {
      const more = this.index.couplings.reduce(
        (all, each) => ((found >> each.switch) & 1 ? each.takes.reduce((held, key) => held | (1 << key), all) : all),
        found,
      );
      if (more === found) return found;
      found = more;
    }
  }

  /**
   * The combination that a press on a switch gives: that switch, what the couplings ask beside it, and, where it comes
   * back on, what it had taken off itself and no other that is off takes too.
   * @param {number} key
   */
  pressed(key) {
    if (this.isOn(key)) return this.closed(this.combination | (1 << key));
    let found = this.combination & ~(1 << key);
    for (;;) {
      // A switch that takes off one that is on again cannot stay off itself.
      const back = this.index.couplings.filter(
        (each) => (found >> each.switch) & 1 && each.takes.some((taken) => !((found >> taken) & 1)),
      );
      if (back.length === 0) return this.closed(found & ~(this.taken.get(key) ?? 0));
      for (const each of back) found &= ~(1 << each.switch);
    }
  }

  /** @param {number} key */
  press(key) {
    const next = this.pressed(key);
    // A switch that the reader has set by hand since is theirs, and no other brings it back.
    for (const [by, held] of this.taken) this.taken.set(by, held & ~(1 << key));
    if (this.isOn(key)) this.taken.set(key, next & ~this.combination & ~(1 << key));
    else this.taken.delete(key);
    this.combination = next;
    this._moved();
  }

  /** @param {number} combination */
  choose(combination) {
    this.taken.clear();
    this.combination = combination;
    this._moved();
  }

  /** @param {number} axis @param {number} place */
  move(axis, place) {
    this.go(this.places().with(axis, place));
  }

  /** Go to the point at a place on each axis. @param {number[]} at */
  go(at) {
    this.point = this.pointAt(at);
    this._moved();
  }

  /** The state of a combination at a point of the axes. @returns {State} */
  state(combination = this.combination, point = this.point) {
    return this.index.states[this.index.combinations[point][combination]];
  }

  /** The place on each axis of a point, the present one if none is given; the last axis runs fastest. */
  places(point = this.point) {
    /** @type {number[]} */
    const found = [];
    let left = point;
    for (const axis of this.index.axes.toReversed()) {
      found.unshift(left % axis.length);
      left = Math.floor(left / axis.length);
    }
    return found;
  }

  /** @param {number[]} at */
  pointAt(at) {
    return at.reduce((point, place, axis) => point * this.index.axes[axis].length + place, 0);
  }

  /** What an axis varies: its key without the path, its name and unit for a reader, and its values. @param {number} axis */
  axis(axis) {
    const paths = Object.keys(this.index.axes[axis][0]);
    const [, name, unit] = /^(.*?)(?:_([A-Z][A-Za-z]*))?$/.exec(paths[0].split(".").at(-1) ?? "") ?? [];
    const values = this.index.axes[axis].map((each) => (paths.length === 1 ? each[paths[0]] : JSON.stringify(each)));
    const title = this.index.titles[paths[0]] ?? name.replaceAll("_", " ");
    return { name: unit ? `${name}_${unit}` : name, title, unit: unit ?? "", values };
  }

  /** The states of the present combination at every point of the longest axis, the others as they are. @returns {State[]} */
  along() {
    const { axes } = this.index;
    const longest = axes.reduce((best, axis, at) => (axis.length > axes[best].length ? at : best), 0);
    if (axes.length === 0) return [this.state()];
    return axes[longest].map((_, place) =>
      this.state(this.combination, this.pointAt(this.places().with(longest, place))),
    );
  }

  /** The equations of the present point. */
  equations() {
    return this.index.equations[this.index.points[this.point].equations];
  }

  /** The switches that a part needs and that are off. @param {Mark} mark */
  unmet(mark) {
    return this.off().filter((key) => mark.needs.includes(this.index.switches[key].key));
  }

  /** The switch of the term that a flux's part is named for, or -1. @param {string} name */
  keyOf(name) {
    return this.index.switches.findIndex((each) => each.marks.some((id) => this.marks.get(id)?.name === name));
  }

  /** What stands in place of a term's current that a solved state lacks. @param {string} name */
  absent(name) {
    const key = this.keyOf(name);
    return key >= 0 && this.isOn(key) ? "no effect" : "off";
  }

  /** Whether a switch that is on changes nothing in the present state. @param {number} key */
  idle(key) {
    return this.isOn(key) && this.state(this.pressed(key)) === this.state();
  }

  /**
   * The switches whose being off leaves another without effect: one that its part needs, or those of the parts that
   * hold a factor, where every one of them is off. None where the state as a whole is the reason, as where no ion moves.
   * @param {number} key
   */
  causes(key) {
    const holders = this.index.switches[key].marks.flatMap((id) => {
      const mark = this.marks.get(id);
      if (mark === undefined) return [];
      const needed = mark.needs.flatMap((path) =>
        this.index.switches.flatMap((each, at) => (each.key === path ? [at] : [])),
      );
      // A part without a switch is always on, and its factor acts there.
      const within = mark.within.map((part) => this.index.switches.findIndex((each) => each.marks.includes(part)));
      const lost = within.every((at) => at >= 0 && !this.isOn(at)) ? within : [];
      return [...needed.filter((at) => !this.isOn(at)), ...lost];
    });
    return [...new Set(holders)];
  }

  /** The switches that a switch leaves without effect by being off. @param {number} key */
  quiets(key) {
    if (this.isOn(key)) return [];
    return this.index.switches.flatMap((_, at) => (this.idle(at) && this.causes(at).includes(key) ? [at] : []));
  }

  /** Whether the water rests because a switch is off. @param {number} key */
  stills(key) {
    return this.state().rest && !this.state(this.pressed(key)).rest;
  }

  /** What a switch that is off leaves without effect, in a sentence, or nothing. @param {number} key */
  effect(key) {
    const keys = this.quiets(key);
    if (keys.length === 0) return "";
    const so = this.stills(key) ? "so the water is at rest, and " : "so ";
    const { text, many } = this.phrase(keys);
    return `${capital(this.phrase([key]).text)} is switched off, ${so}${text} ${many ? "have" : "has"} no effect.`;
  }

  /** Why something has no effect, in a sentence. @param {{text: string, many: boolean}} what @param {number[]} causes */
  idling({ text, many }, causes) {
    const said = `${capital(text)} ${many ? "have" : "has"} no effect`;
    if (causes.length === 0) return `${said} in this state${this.state().driven ? "" : ", in which no ion moves"}.`;
    const off = `${this.phrase(causes).text} ${causes.length > 1 ? "are" : "is"} switched off`;
    return `${said}, because ${off}${causes.some((key) => this.stills(key)) ? " and the water is at rest" : ""}.`;
  }
}
