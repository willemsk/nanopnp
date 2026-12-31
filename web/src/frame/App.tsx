// The frame (WB-65, WB-103): the title bar, the suites' bar, then the project tree, the properties and the view
// area side by side, the assistant's column at their right, and the bottom panel, with their separators; then the
// palette, the settings, the help and the dialogs. A folded pane takes no width, its separator gone; the panes are drawn wider in a wide window, and
// narrower where the window would leave the views under their least width. From 768 to 960 px the tree and the
// properties are drawn in a drawer over the views instead (WB-104). It draws no view of its own.

import { type CSSProperties, useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from "react";
import { Button, Dialog, DialogTrigger, Modal, ModalOverlay, Tooltip, TooltipTrigger } from "react-aria-components";
import { workspace } from "../platform/workspace";
import { ActivityBar } from "./ActivityBar";
import { AssistantColumn } from "./assistant/Column";
import { BottomPanel } from "./BottomPanel";
import { Dialogs } from "./Dialogs";
import { Help } from "./Help";
import { Icon } from "./icons";
import { useMedia } from "./media";
import { Notices } from "./Notices";
import { Palette } from "./Palette";
import { LIMITS } from "./PaneHead";
import { Properties } from "./Properties";
import { Rail } from "./Rail";
import { Route } from "./Route";
import { Settings } from "./Settings";
import { FRAME_DEFAULTS, type FrameSizes, folds, store, useFrame } from "./store";
import { TitleBar } from "./TitleBar";
import { ViewArea } from "./ViewArea";

const STEP = 16;

/** The suites' bar's width, a separator's, and the view area's least width, in CSS pixels (WB-103). */
const BAR_PX = 52;
const SEPARATOR_PX = 4;
const VIEWS_MIN_PX = 420;

/** The window's width above which the tree and the properties grow with it (WB-103). */
const GROW_FROM_PX = 1440;

/**
 * A pane's size kept, grown in a window wider than {@link GROW_FROM_PX} by the share of each further pixel that its
 * default takes of that width, and no wider than its greatest size. The growth is added, so that a drag moves the
 * pane's edge with the pointer.
 */
function grown(size: number, width: number, pane: "rail_px" | "properties_px" | "assistant_px"): number {
  const more = Math.round((Math.max(0, width - GROW_FROM_PX) * FRAME_DEFAULTS[pane]) / GROW_FROM_PX);
  return Math.min(LIMITS[pane][1], size + more);
}

/** The panes beside the views, in the order in which they give way in a narrow window. */
const SIDES = ["properties_px", "rail_px", "assistant_px"] as const;
type Widths = Record<(typeof SIDES)[number], number>;

/**
 * The widths that the panes `shown` beside the views are drawn at in a window `width` wide, 0 for one that is not:
 * grown in a wide window, else each in turn narrowed to its least until the view area keeps its least width. The
 * sizes kept are not changed.
 */
function drawnWidths(width: number, frame: FrameSizes, shown: readonly (typeof SIDES)[number][]): Widths {
  const widths: Widths = { properties_px: 0, rail_px: 0, assistant_px: 0 };
  for (const side of shown) widths[side] = grown(frame[side], width, side);
  const taken = (): number => shown.reduce((sum, side) => sum + widths[side] + SEPARATOR_PX, 0);
  for (const side of SIDES) {
    const over = taken() - (width - BAR_PX - VIEWS_MIN_PX);
    if (shown.includes(side) && over > 0) widths[side] = Math.max(LIMITS[side][0], widths[side] - over);
  }
  return widths;
}

/** The widths at which the tree and the properties are drawn in the drawer (WB-104). */
const DRAWER_WIDTHS = "(768px <= width < 960px)";

/**
 * Where the drawer starts: under the title bar and beside the suites' bar, both of which stay in sight. Measured while
 * the drawer is open, since the title bar's height follows the density and what it holds.
 */
function useDrawerPlace(open: boolean): { top: number; left: number } {
  const [place, setPlace] = useState({ top: 0, left: BAR_PX });
  useLayoutEffect(() => {
    const [title, suites] = ["title", "suites"].map((name) => document.querySelector(`[data-region="${name}"]`));
    if (!open || !title || !suites) return;
    const measure = (): void => {
      const [top, left] = [title.getBoundingClientRect().bottom, suites.getBoundingClientRect().right];
      setPlace((now) => (now.top === top && now.left === left ? now : { top, left }));
    };
    measure();
    const sized = new ResizeObserver(measure);
    for (const each of [title, suites]) sized.observe(each);
    return () => sized.disconnect();
  }, [open]);
  return place;
}

/**
 * The drawer's button at the suites' bar's head and the drawer it opens over the views: the tree and the properties,
 * at the widths the frame would draw them, under a head that closes it. Focus stays among them while it is open and
 * goes back to the button.
 */
function Drawer({
  open,
  onOpenChange,
  widths,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  widths: Widths;
}) {
  const name = "Project and properties";
  const place = useDrawerPlace(open);
  const style = { "--np-rail": `${widths.rail_px}px`, "--np-properties": `${widths.properties_px}px` } as CSSProperties;
  return (
    <DialogTrigger isOpen={open} onOpenChange={onOpenChange}>
      <TooltipTrigger delay={300}>
        <Button className="np-Suite np-DrawerButton" data-drawer="" aria-label={name}>
          <Icon name="drawer" size={20} />
        </Button>
        <Tooltip className="np-Tooltip" placement="end" offset={6}>
          {name}
        </Tooltip>
      </TooltipTrigger>
      <ModalOverlay className="np-DrawerOverlay" style={place} isDismissable>
        <Modal className="np-Drawer" style={style}>
          <Dialog className="np-DrawerDialog" aria-label={name}>
            <div className="np-DrawerHead">
              <Button className="np-Button np-Quiet" data-drawer-close="" onPress={() => onOpenChange(false)}>
                <Icon name="close" size={14} />
                Close
              </Button>
            </div>
            <Rail />
            <Properties />
          </Dialog>
        </Modal>
      </ModalOverlay>
    </DialogTrigger>
  );
}

function useWindowWidth(): number {
  const [width, setWidth] = useState(window.innerWidth);
  useEffect(() => {
    const resized = (): void => setWidth(window.innerWidth);
    window.addEventListener("resize", resized);
    return () => window.removeEventListener("resize", resized);
  }, []);
  return width;
}

/** A separator between two regions: focusable, named, with its value; the arrows and a drag move it. */
function Separator({
  size,
  label,
  vertical,
  sign,
}: {
  size: keyof typeof LIMITS;
  label: string;
  vertical: boolean;
  sign: 1 | -1;
}) {
  const { frame } = useFrame();
  const [low, high] = LIMITS[size];
  const start = useRef<{ at: number; value: number } | null>(null);
  const set = (value: number): void => {
    const clamped = Math.round(Math.min(high, Math.max(low, value)));
    if (clamped !== store.get().frame[size])
      store.set({ frame: { ...store.get().frame, [size]: clamped } as FrameSizes });
  };
  const value = frame[size];
  return (
    // biome-ignore lint/a11y/useSemanticElements: a focusable separator has no element of its own; hr takes no focus
    <div
      role="separator"
      tabIndex={0}
      aria-label={label}
      aria-orientation={vertical ? "vertical" : "horizontal"}
      aria-valuemin={low}
      aria-valuemax={high}
      aria-valuenow={value}
      className={`np-Separator ${vertical ? "np-Separator-v" : "np-Separator-h"}`}
      data-separator={size}
      onKeyDown={(event) => {
        const forward = vertical ? "ArrowRight" : "ArrowDown";
        const back = vertical ? "ArrowLeft" : "ArrowUp";
        const step = event.shiftKey ? STEP * 4 : STEP;
        if (event.key === forward) set(value + sign * step);
        else if (event.key === back) set(value - sign * step);
        else if (event.key === "Home") set(low);
        else if (event.key === "End") set(high);
        else return;
        event.preventDefault();
      }}
      onPointerDown={(event) => {
        (event.target as HTMLElement).setPointerCapture(event.pointerId);
        start.current = { at: vertical ? event.clientX : event.clientY, value };
      }}
      onPointerMove={(event) => {
        if (!start.current) return;
        const moved = (vertical ? event.clientX : event.clientY) - start.current.at;
        set(start.current.value + sign * moved);
      }}
      onPointerUp={() => {
        start.current = null;
      }}
    />
  );
}

export function App({ onWorkspace }: { onWorkspace: (element: HTMLElement) => void }) {
  const { frame } = useFrame();
  const width = useWindowWidth();
  const drawer = useMedia(DRAWER_WIDTHS);
  const rows = useSyncExternalStore(workspace.onLayout, workspace.rows);
  const [opened, setOpened] = useState(false);
  // A window grown or narrowed past the drawer's widths closes it, so that it never comes back open.
  useEffect(() => {
    if (!drawer) setOpened(false);
  }, [drawer]);
  const folded = folds(frame);
  // A pane folded over the focus gives it to the views, so that it is never left on the page's body (WCAG 2.2
  // 2.4.3): the views' tab shown, else the area itself. The assistant's column gives it back to its button.
  const hides = useRef(folded);
  useEffect(() => {
    const was = hides.current;
    hides.current = folded;
    const more = (Object.keys(folded) as (keyof typeof folded)[]).some((pane) => folded[pane] && !was[pane]);
    const at = document.activeElement;
    if (!more || (at instanceof HTMLElement && at !== document.body && at.checkVisibility())) return;
    if (folded.assistant && !was.assistant && !frame.focus) {
      document.querySelector<HTMLElement>("[data-assistant-button]")?.focus();
      return;
    }
    const views = document.querySelector<HTMLElement>("[data-region='views']");
    (views?.querySelector<HTMLElement>(".lm-TabBar-tab.lm-mod-current") ?? views)?.focus();
  }, [folded, frame.focus]);
  // In the drawer's widths the tree and the properties stand over the views, and the assistant alone beside them.
  const widths = drawnWidths(
    width,
    frame,
    SIDES.filter((side) =>
      side === "assistant_px" ? !folded.assistant : !drawer && !(side === "rail_px" ? folded.rail : folded.properties),
    ),
  );
  const style = {
    "--np-rail": `${widths.rail_px}px`,
    "--np-rsep": folded.rail ? "0px" : `${SEPARATOR_PX}px`,
    "--np-properties": `${widths.properties_px}px`,
    "--np-psep": folded.properties ? "0px" : `${SEPARATOR_PX}px`,
    "--np-assistant": `${widths.assistant_px}px`,
    "--np-asep": folded.assistant ? "0px" : `${SEPARATOR_PX}px`,
    "--np-bottom": folded.bottom ? "auto" : `${frame.bottom_px}px`,
    // The notices stand above the panel, open or folded, so that one that stays covers none of its controls.
    "--np-notices": folded.bottom ? "48px" : `${frame.bottom_px + 16}px`,
    "--np-view-rows": rows,
  } as CSSProperties;
  return (
    <div
      className="np-Frame"
      style={style}
      data-rail-folded={folded.rail || undefined}
      data-properties-folded={folded.properties || undefined}
      data-focus={frame.focus || undefined}
    >
      <TitleBar />
      <ActivityBar
        head={
          drawer && (
            <Drawer
              open={opened}
              onOpenChange={setOpened}
              widths={drawnWidths(width, frame, ["properties_px", "rail_px"])}
            />
          )
        }
      />
      {/* Hidden, a pane is still drawn so that its reads go on; open, the drawer draws it alone. */}
      {!(drawer && opened) && <Rail hidden={drawer || folded.rail} />}
      {!drawer && !folded.rail && <Separator size="rail_px" label="Resize the project tree" vertical sign={1} />}
      {!(drawer && opened) && <Properties hidden={drawer || folded.properties} />}
      {!drawer && !folded.properties && (
        <Separator size="properties_px" label="Resize the properties" vertical sign={1} />
      )}
      <ViewArea onWorkspace={onWorkspace} />
      {!folded.assistant && (
        <>
          <Separator size="assistant_px" label="Resize the assistant" vertical sign={-1} />
          <AssistantColumn />
        </>
      )}
      {!folded.bottom && <Separator size="bottom_px" label="Resize the bottom panel" vertical={false} sign={-1} />}
      <BottomPanel />
      <Notices />
      <Route />
      <Palette />
      <Settings />
      <Help />
      <Dialogs />
    </div>
  );
}
