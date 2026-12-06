// The frame: the title bar, the suites' bar, the project rail, the properties, the view area and the
// bottom panel, with their separators; then the palette, the settings, the help and the dialogs. It draws
// no view of its own.

import { type CSSProperties, useRef } from "react";
import { ActivityBar } from "./ActivityBar";
import { BottomPanel } from "./BottomPanel";
import { Dialogs } from "./Dialogs";
import { Help } from "./Help";
import { Palette } from "./Palette";
import { Properties } from "./Properties";
import { Rail } from "./Rail";
import { Settings } from "./Settings";
import { type FrameSizes, store, useFrame } from "./store";
import { TitleBar } from "./TitleBar";

const LIMITS: Record<"rail_px" | "properties_px" | "bottom_px", [number, number]> = {
  rail_px: [160, 480],
  properties_px: [200, 560],
  bottom_px: [120, 560],
};

const STEP = 16;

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
  const style = {
    "--np-rail": frame.rail_folded ? "0px" : `${frame.rail_px}px`,
    "--np-properties": `${frame.properties_px}px`,
    "--np-bottom": frame.bottom_folded ? "auto" : `${frame.bottom_px}px`,
  } as CSSProperties;
  return (
    <div className="np-Frame" style={style} data-rail-folded={frame.rail_folded || undefined}>
      <TitleBar />
      <ActivityBar />
      {!frame.rail_folded && <Rail />}
      {!frame.rail_folded && <Separator size="rail_px" label="Resize the project tree" vertical sign={1} />}
      <main
        className="np-Views"
        data-region="views"
        aria-label="Views"
        ref={(element) => void (element && onWorkspace(element))}
      />
      <Separator size="properties_px" label="Resize the properties" vertical sign={-1} />
      <Properties />
      {!frame.bottom_folded && (
        <Separator size="bottom_px" label="Resize the bottom panel" vertical={false} sign={-1} />
      )}
      <BottomPanel />
      <Palette />
      <Settings />
      <Help />
      <Dialogs />
    </div>
  );
}
