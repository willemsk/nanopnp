// The frame (WB-65, WB-103): the title bar, the suites' bar, then the project tree, the properties and the view
// area side by side, and the bottom panel, with their separators; then the palette, the settings, the help and the
// dialogs. A folded pane takes no width, its separator gone, and the panes are drawn narrower where the window
// would leave the views under their least width. It draws no view of its own.

import { type CSSProperties, useEffect, useRef, useState } from "react";
import { ActivityBar } from "./ActivityBar";
import { BottomPanel } from "./BottomPanel";
import { Dialogs } from "./Dialogs";
import { Help } from "./Help";
import { Notices } from "./Notices";
import { Palette } from "./Palette";
import { LIMITS } from "./PaneHead";
import { Properties } from "./Properties";
import { Rail } from "./Rail";
import { Settings } from "./Settings";
import { type FrameSizes, folds, store, useFrame } from "./store";
import { TitleBar } from "./TitleBar";
import { ViewArea } from "./ViewArea";

const STEP = 16;

/** The suites' bar's width, a separator's, and the view area's least width, in CSS pixels (WB-103). */
const BAR_PX = 52;
const SEPARATOR_PX = 4;
export const VIEWS_MIN_PX = 420;

/**
 * The widths the tree and the properties are drawn at in a window `width` wide: the properties narrowed to their
 * least, then the tree to its, until the view area keeps its least width. The sizes kept are not changed.
 */
export function drawnWidths(width: number, rail: number | null, properties: number | null): [number, number] {
  const room =
    width - BAR_PX - VIEWS_MIN_PX - (rail === null ? 0 : SEPARATOR_PX) - (properties === null ? 0 : SEPARATOR_PX);
  let [r, p] = [rail ?? 0, properties ?? 0];
  const over = (): number => r + p - room;
  if (properties !== null && over() > 0) p = Math.max(LIMITS.properties_px[0], p - over());
  if (rail !== null && over() > 0) r = Math.max(LIMITS.rail_px[0], r - over());
  return [r, p];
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
  const folded = folds(frame);
  const [rail, properties] = drawnWidths(
    width,
    folded.rail ? null : frame.rail_px,
    folded.properties ? null : frame.properties_px,
  );
  const style = {
    "--np-rail": `${rail}px`,
    "--np-rsep": folded.rail ? "0px" : `${SEPARATOR_PX}px`,
    "--np-properties": `${properties}px`,
    "--np-psep": folded.properties ? "0px" : `${SEPARATOR_PX}px`,
    "--np-bottom": folded.bottom ? "auto" : `${frame.bottom_px}px`,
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
      <ActivityBar />
      <Rail hidden={folded.rail} />
      {!folded.rail && <Separator size="rail_px" label="Resize the project tree" vertical sign={1} />}
      <Properties hidden={folded.properties} />
      {!folded.properties && <Separator size="properties_px" label="Resize the properties" vertical sign={1} />}
      <ViewArea onWorkspace={onWorkspace} />
      {!folded.bottom && <Separator size="bottom_px" label="Resize the bottom panel" vertical={false} sign={-1} />}
      <BottomPanel />
      <Notices />
      <Palette />
      <Settings />
      <Help />
      <Dialogs />
    </div>
  );
}
