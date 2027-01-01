// The guided route (WB-08, WB-151): a layer over the workbench that lights the control of one step, dims the rest and
// says on a card beside it what to do. The server reads what is done and why *Next* waits from the project; this tab
// holds only the step its card shows. The layer takes no pointer but on its card, so that every control stays usable,
// and it stands under the menus and the dialogs.

import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "react-aria-components";
import { commands } from "../platform/commands";
import { server } from "../platform/server";
import { workspace } from "../platform/workspace";
import { leaveRoute, STARTS_A_STUDY } from "./commands";
import { folds, type RouteTarget, type RouteView, setFrame, store, useFrame } from "./store";

/** The topics on which what the route reads may have moved. */
const TOPICS = [
  "frame:project",
  "frame:queue",
  "frame:changes",
  "frame:problems",
  "frame:settings",
  "frame:store",
  "study:study",
];
/** The window's width under which the regions stand in one column, and the card at the window's foot or head. */
const NARROW_PX = 768;
/** The room between the lit control, its ring and the card, in CSS pixels. */
const RING_PX = 4;
const GAP_PX = 12;
const EDGE_PX = 8;
/** How long a step's control is looked for before the card stands alone, as it may be on a screen the user left. */
const LOOK_MS = 10_000;
/** How long a step's card waits unseen for its control, so that it takes no press at a place it is about to leave. */
const PLACE_MS = 1_000;
/**
 * At how many looks in a row, one a frame, the control of an unseen card stands at one place before the card shows. What
 * was answered last is drawn a few frames later however slow the computer: a time would pass within one slow frame.
 */
const STEADY_LOOKS = 8;
/**
 * How long a card waits at most once its control was found. It has the focus meanwhile, so that a user who types would
 * act on a card that they do not see; a view that takes longer to open moves the card after all.
 */
const UNSEEN_MS = 4_000;
/** What a user does that ends the look for the control, and the keys that scroll. */
const MOVES_ON = ["wheel", "touchmove", "pointerdown", "keydown"] as const;
const SCROLLS = new Set(["PageDown", "PageUp", "Home", "End", "ArrowDown", "ArrowUp"]);

interface Box {
  left: number;
  top: number;
  right: number;
  bottom: number;
}

const PANE = "[data-region='properties']";
/** The pane's foot, which the active view's form pushes down as it comes. */
const FOOT = ".np-Footer";
const DRAWER = ".np-DrawerOverlay";
const BOTTOM = "[data-region='bottom']";

/** The elements that a target lights, the whole first; each further entry is a part that stands where the whole has no room. */
function parts(target: RouteTarget): Element[][] {
  const all = (selector: string): Element[] => [...document.querySelectorAll(selector)];
  if (target.panel === "first-study")
    return [all("[data-first-study] > *"), all("[data-first-study] > .np-FirstDrop"), all("[data-first-choose]")];
  if (target.panel === "new-study") return [all("[data-region='rail'] [data-next]").slice(0, 1)];
  if (target.panel !== null)
    return [all(`${BOTTOM} [role='tabpanel']`), all(`${BOTTOM} [role='tab'][aria-selected='true']`)];
  const within = `${PANE} [data-tool="${CSS.escape(target.tool)}"]`;
  if (target.field === null && target.action === null) return [all(within)];
  const [hook, value] = target.field !== null ? ["data-field", target.field] : ["data-action", target.action ?? ""];
  const whole = all(`${within} [${hook}="${CSS.escape(value)}"]`).slice(0, 1);
  return [
    whole,
    whole.flatMap((each) => [...each.querySelectorAll("input, textarea, button")].filter(shows).slice(0, 1)),
  ];
}

const shows = (element: Element): boolean => {
  const { width, height } = element.getBoundingClientRect();
  return width > 0 && height > 0 && element.checkVisibility();
};

function boxOf(elements: Element[]): Box | null {
  const boxes = elements.filter(shows).map((element) => element.getBoundingClientRect());
  if (boxes.length === 0) return null;
  return {
    left: Math.min(...boxes.map((box) => box.left)),
    top: Math.min(...boxes.map((box) => box.top)),
    right: Math.max(...boxes.map((box) => box.right)),
    bottom: Math.max(...boxes.map((box) => box.bottom)),
  };
}

/** Whether a box stands in the window whole and nothing but the card lies over the middle of its element. */
function inSight(element: Element, box: Box): boolean {
  const { clientWidth: width, clientHeight: height } = document.documentElement;
  if (box.left < -1 || box.top < -1 || box.right > width + 1 || box.bottom > height + 1) return false;
  const own = element.getBoundingClientRect();
  const at = document.elementFromPoint((own.left + own.right) / 2, (own.top + own.bottom) / 2);
  return at !== null && (element.contains(at) || at.contains(element) || at.closest("[data-route-card]") !== null);
}

const apart = (a: Box, b: Box): boolean =>
  a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom;

/** Where the card stands clear of the lit box: beside it, then under and over it; in a narrow window at its foot or head. */
function placed(lit: Box, width: number, height: number): { left: number; top: number } | null {
  const { clientWidth: w, clientHeight: h } = document.documentElement;
  const within = (value: number, size: number, room: number): number =>
    Math.max(EDGE_PX, Math.min(value, room - size - EDGE_PX));
  const [left, top] = [within(lit.left, width, w), within(lit.top, height, h)];
  const ends = [
    { left: within((w - width) / 2, width, w), top: h - height - EDGE_PX },
    { left: within((w - width) / 2, width, w), top: EDGE_PX },
  ];
  const beside = [
    { left: lit.right + GAP_PX, top },
    { left: lit.left - width - GAP_PX, top },
    { left, top: lit.bottom + GAP_PX },
    { left, top: lit.top - height - GAP_PX },
  ];
  const ringed = {
    left: lit.left - RING_PX,
    top: lit.top - RING_PX,
    right: lit.right + RING_PX,
    bottom: lit.bottom + RING_PX,
  };
  const clear = (at: { left: number; top: number }): boolean =>
    at.left >= 0 &&
    at.top >= 0 &&
    at.left + width <= w &&
    at.top + height <= h &&
    apart(ringed, { left: at.left, top: at.top, right: at.left + width, bottom: at.top + height });
  return (w < NARROW_PX ? ends : [...beside, ...ends]).find(clear) ?? null;
}

/** Show the screen that holds a step's control; the control itself is found once it is drawn. */
async function showScreen(target: RouteTarget): Promise<void> {
  if (target.panel === "first-study") {
    if (!STARTS_A_STUDY.has(store.get().suite)) await commands.execute("app:suite-molecular");
  } else if (target.panel === "new-study") {
    if (folds(store.get().frame).rail) setFrame({ rail_folded: false });
    store.set({ treeFolded: false });
  } else if (target.panel !== null) {
    if (target.run !== null) await commands.execute("analysis:show-run", { run: target.run });
    setFrame({ bottom_folded: false, bottom_tab: target.panel });
  } else {
    await commands.execute("app:show-tool", { item: target.item, tool: target.tool });
    if (folds(store.get().frame).properties) setFrame({ properties_folded: false });
  }
}

/** Unfold the table that hides an element, and scroll it to where the card leaves room for it. */
function bring(element: Element): void {
  element.closest("[data-folded]")?.querySelector<HTMLElement>("[data-fold]")?.click();
  if (document.documentElement.clientWidth >= NARROW_PX) {
    element.scrollIntoView({ block: "center" });
    return;
  }
  element.scrollIntoView({ block: "start" });
  window.scrollBy(0, -(RING_PX + GAP_PX));
}

interface Drawn {
  /** The target this was measured for, as text: what was measured for the step before places no card. */
  spot: string;
  /** Whether the card still waits for its place. */
  waits: boolean;
  lit: Box | null;
  card: { left: number; top: number } | null;
  /** Whether the lit box is the button of the drawer that holds the control, closed. */
  drawer: boolean;
  /** Whether that drawer is open: the layer then stands over it and not under it. */
  over: boolean;
}
const NOWHERE: Drawn = { spot: "", waits: true, lit: null, card: null, drawer: false, over: false };

const same = (a: Drawn, b: Drawn): boolean => JSON.stringify(a) === JSON.stringify(b);

function Layer() {
  const { study, frame } = useFrame();
  const [view, setView] = useState<RouteView | null>(null);
  const [id, setId] = useState<string | null>(null);
  const [measured, setMeasured] = useState<Drawn>(NOWHERE);
  const card = useRef<HTMLElement>(null);
  const body = useRef<HTMLDivElement>(null);
  // The study whose route is read; undefined before the first answer.
  const over = useRef<string | null | undefined>(undefined);
  // Until when the control is brought into sight, and whether it then takes the focus, as *Show it* asks.
  const seeking = useRef(0);
  const focusing = useRef(false);
  // Until when the card of a new target waits for its control, and then for the requests under way.
  const placing = useRef(0);
  // Where the control stood at the last look, and at how many looks before it.
  const stood = useRef({ at: "", looks: 0 });
  // When the card of a new target shows wherever its control stands; 0 until that control was found.
  const due = useRef(0);
  // Whether the drawer that holds the control was closed at the last look.
  const closed = useRef(false);
  // The step whose card takes the focus once it is drawn.
  const entered = useRef(document.body.dataset.ready === "true");

  useEffect(() => {
    let [asked, taken, waits] = [0, 0, false];
    const read = (): void => {
      if (waits) return;
      waits = true;
      // One write names several of the topics: the route is read once for them all.
      queueMicrotask(() => {
        waits = false;
        const mine = ++asked;
        store
          .route(study)
          .then((found) => {
            if (mine < taken) return;
            taken = mine;
            setView(found);
            // The card stands at the first step not done as the route opens and as it turns to another study, the
            // first one made among them; from there only the user moves it.
            if (found.study !== over.current) setId(found.at);
            over.current = found.study;
          })
          .catch((error: unknown) => console.warn("the guided route was not read", error));
      });
    };
    read();
    const stops = TOPICS.map((topic) => server.on(topic, read));
    return () => {
      taken = Number.POSITIVE_INFINITY;
      for (const stop of stops) stop();
    };
  }, [study]);

  const index = view?.steps.findIndex((each) => each.id === id) ?? -1;
  const step = view?.steps[index] ?? null;
  const target = step?.target ?? null;
  const spot = target === null ? "" : JSON.stringify(target);
  const latest = useRef<RouteTarget | null>(null);
  latest.current = target;
  const drawn = measured.spot === spot ? measured : NOWHERE;

  const measure = useCallback((): void => {
    const now = latest.current;
    const own = card.current;
    if (now === null || own === null) return;
    // What the step says is reached by Tab only where it scrolls.
    const text = body.current;
    if (text !== null && text.scrollHeight > text.clientHeight + 1) text.tabIndex = 0;
    else text?.removeAttribute("tabindex");
    const over = document.querySelector(DRAWER) !== null;
    // The control is brought into sight in the drawer that the user has just opened for it.
    if (over && closed.current) seeking.current = performance.now() + LOOK_MS;
    closed.current = false;
    const seeks = performance.now() < seeking.current;
    const spot = JSON.stringify(now);
    const found = parts(now);
    // Shown once, the card is not hidden again where its control goes for a moment, as when a form is read again.
    const unseen = seeks && own.dataset.waits !== undefined;
    let next: Drawn = { ...NOWHERE, spot, waits: unseen && performance.now() < placing.current, over };
    for (const elements of found) {
      const [first] = elements.filter(shows);
      const lit = boxOf(elements);
      if (first === undefined || lit === null) continue;
      const at = inSight(first, lit) ? placed(lit, own.offsetWidth, own.offsetHeight) : null;
      if (at === null) continue;
      const place = JSON.stringify(lit);
      const moves = place !== stood.current.at || (first.closest(FOOT) !== null && workspace.opening());
      if (moves) placing.current = performance.now() + PLACE_MS;
      const still = !moves && (server.pending() === 0 || performance.now() >= placing.current);
      stood.current = { at: place, looks: still ? stood.current.looks + 1 : 0 };
      if (due.current === 0) due.current = performance.now() + UNSEEN_MS;
      const waits = unseen && stood.current.looks < STEADY_LOOKS && performance.now() < due.current;
      next = { spot, waits, lit, card: at, drawer: false, over };
      if (seeks && focusing.current) {
        focusing.current = false;
        const control = first.matches("button, input")
          ? first
          : first.querySelector("input:not([disabled]), button:not([disabled]), [tabindex='0']");
        if (control === null) (first as HTMLElement).tabIndex = -1;
        ((control ?? first) as HTMLElement).focus({ preventScroll: true });
      }
      if (!waits && server.pending() === 0) seeking.current = 0;
      break;
    }
    if (next.lit === null) {
      stood.current = { at: "", looks: 0 };
      const drawer = [...document.querySelectorAll("[data-drawer]")].find(shows);
      const [whole] = found.filter((elements) => elements.length > 0).at(-1) ?? [];
      const hidden = now.panel === null && drawer !== undefined && !over;
      if (hidden) {
        const lit = boxOf([drawer]);
        if (focusing.current) {
          focusing.current = false;
          (drawer as HTMLElement).focus();
        }
        const at = lit && placed(lit, own.offsetWidth, own.offsetHeight);
        next = { spot, waits: false, lit, card: at, drawer: true, over };
        closed.current = true;
      } else if (seeks && whole !== undefined) bring(whole);
    }
    setMeasured((was) => (same(was, next) ? was : next));
  }, []);

  // The control is looked for each frame while it is sought, then again as the page is drawn, scrolled or sized anew.
  useEffect(() => {
    let asked = 0;
    const again = (): void => {
      if (asked !== 0) return;
      asked = requestAnimationFrame(() => {
        asked = 0;
        measure();
        if (performance.now() < seeking.current) again();
        else if (seeking.current !== 0) {
          // Not found in its time: a control found later was not asked for.
          seeking.current = 0;
          focusing.current = false;
          // A card that still waits shows now.
          again();
        }
      });
    };
    // A user who scrolls, presses or types has moved on: the control is brought back only by *Show it*, and takes no
    // focus later. On the card only a key that scrolls does so: its buttons and Tab belong to the step.
    const stop = (event: Event): void => {
      const own = event.target instanceof Element && event.target.closest("[data-route-card]") !== null;
      if (own && (event.type === "pointerdown" || (event instanceof KeyboardEvent && !SCROLLS.has(event.key)))) return;
      seeking.current = 0;
      focusing.current = false;
    };
    const changes = new MutationObserver(again);
    changes.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ["class", "style", "hidden", "data-folded", "aria-selected"],
    });
    window.addEventListener("scroll", again, { capture: true, passive: true });
    window.addEventListener("resize", again);
    // The drawer slides in, and what slides moves with no change of the document.
    window.addEventListener("animationend", again);
    window.addEventListener("transitionend", again);
    for (const kind of MOVES_ON) window.addEventListener(kind, stop, { capture: true, passive: true });
    window.addEventListener("np-route-seek", again);
    again();
    return () => {
      cancelAnimationFrame(asked);
      changes.disconnect();
      window.removeEventListener("scroll", again, { capture: true });
      window.removeEventListener("resize", again);
      window.removeEventListener("animationend", again);
      window.removeEventListener("transitionend", again);
      for (const kind of MOVES_ON) window.removeEventListener(kind, stop, { capture: true });
      window.removeEventListener("np-route-seek", again);
    };
  }, [measure]);

  const seek = useCallback((): void => {
    seeking.current = performance.now() + LOOK_MS;
    window.dispatchEvent(new Event("np-route-seek"));
  }, []);
  const show = useCallback((): void => {
    if (latest.current === null) return;
    showScreen(latest.current)
      .catch((error: unknown) => console.warn("the step's screen was not shown", error))
      .finally(seek);
  }, [seek]);

  const screen = target === null ? "" : [target.item, target.tool, target.panel, target.run].join("\n");
  // A new screen is shown; another control of the screen shown is only lit.
  useEffect(() => {
    if (screen !== "") show();
  }, [screen, show]);
  useEffect(() => {
    if (spot === "") return;
    placing.current = performance.now() + PLACE_MS;
    due.current = 0;
    seek();
  }, [spot, seek]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a pane folded or sized moves the control
  useEffect(() => measure(), [frame, view, id, measure]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the card takes the focus as its step changes, once
  useEffect(() => {
    if (step === null || !entered.current) return;
    entered.current = false;
    card.current?.focus({ preventScroll: true });
  }, [step?.id]);

  if (view === null || step === null) return null;
  const go = (to: number): void => {
    if (to >= view.steps.length) {
      leave();
      return;
    }
    entered.current = true;
    setId(view.steps[to].id);
  };
  const leave = (): void => {
    leaveRoute();
    // Where the drawer is open, the page behind it takes no focus; an empty project's panel stands for the views.
    const next = [`${DRAWER} [role='dialog']`, "[data-region='views']:not([hidden])", "[data-first-study]"];
    next
      .map((each) => document.querySelector<HTMLElement>(each))
      .find((each) => each !== null)
      ?.focus();
  };
  const last = index === view.steps.length - 1;
  const { link } = step;
  const { lit } = drawn;
  return (
    // React Aria makes what lies outside an open modal inert but for what this attribute marks: the card is used while
    // the drawer that holds the control is open.
    <div
      className="np-Route"
      data-route={step.id}
      data-over={drawn.over || undefined}
      data-react-aria-top-layer={drawn.drawer || drawn.over || undefined}
    >
      {lit !== null && (
        <div
          className="np-RouteRing"
          data-route-ring=""
          aria-hidden="true"
          style={{
            left: lit.left - RING_PX,
            top: lit.top - RING_PX,
            width: lit.right - lit.left + 2 * RING_PX,
            height: lit.bottom - lit.top + 2 * RING_PX,
          }}
        />
      )}
      <section
        ref={card}
        role="dialog"
        aria-labelledby="np-route-title"
        aria-describedby="np-route-text"
        tabIndex={-1}
        className="np-RouteCard"
        data-route-card=""
        data-alone={drawn.card === null || undefined}
        data-waits={drawn.waits || undefined}
        style={drawn.card ?? undefined}
        onKeyDown={(event) => {
          if (event.key !== "Escape") return;
          event.stopPropagation();
          leave();
        }}
      >
        <div className="np-RouteHead">
          <p className="np-RouteCount">
            Guided route, step {index + 1} of {view.steps.length}
          </p>
          <h2 id="np-route-title" className="np-RouteTitle">
            {step.title}
          </h2>
        </div>
        <div ref={body} className="np-RouteBody">
          <div id="np-route-text" className="np-RouteText">
            {step.lines.map((line) => (
              <p key={line}>{line}</p>
            ))}
            {drawn.drawer && (
              <p>Press Project and properties first. It opens the panel with the control for this step.</p>
            )}
          </div>
          <div role="status" className="np-RouteState">
            {step.held !== null ? (
              <p className="np-Held" id="np-route-held" data-route-held="">
                {step.held}
              </p>
            ) : (
              !last && (
                <p data-route-ready="">
                  <span className="np-RouteDone" aria-hidden="true">
                    ✓
                  </span>{" "}
                  {step.done ? "Done. Press Next." : "Press Next to continue."}
                </p>
              )
            )}
          </div>
          {step.held !== null && link?.command != null && (
            <Button
              className="np-Link np-RouteLink"
              data-route-link=""
              onPress={() =>
                void commands
                  .execute(link.command as string, link.args ?? {})
                  .catch((error: unknown) => console.warn(error))
              }
            >
              {link.label}
            </Button>
          )}
        </div>
        <div className="np-RouteActions">
          <Button className="np-Button" isDisabled={index === 0} data-route-back="" onPress={() => go(index - 1)}>
            Back
          </Button>
          <Button
            className="np-Button np-Primary"
            isDisabled={step.held !== null}
            aria-describedby={step.held !== null ? "np-route-held" : undefined}
            data-route-next=""
            onPress={() => go(index + 1)}
          >
            {last ? "Finish" : "Next"}
          </Button>
          <Button
            className="np-Button"
            data-route-show=""
            onPress={() => {
              focusing.current = true;
              show();
            }}
          >
            Show it
          </Button>
          <Button className="np-Button np-Quiet" data-route-leave="" onPress={leave}>
            Leave the route
          </Button>
        </div>
      </section>
    </div>
  );
}

export function Route() {
  const { route, project } = useFrame();
  return route && project?.name != null ? <Layer /> : null;
}
