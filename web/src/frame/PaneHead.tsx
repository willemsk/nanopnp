// A side pane's head, its one line (WB-103): its title, then a menu that sizes or folds the pane, the single-pointer
// way to do what dragging its separator does (WCAG 2.2, 2.5.7).

import type { ReactNode } from "react";
import { Button, Menu, MenuItem, MenuTrigger, Popover, Tooltip, TooltipTrigger } from "react-aria-components";
import { chordOf } from "./commands";
import { Icon } from "./icons";
import { FRAME_DEFAULTS, type FrameSizes, setFrame, store } from "./store";

type Sized = "rail_px" | "properties_px";

export const LIMITS: Record<"rail_px" | "properties_px" | "bottom_px", [number, number]> = {
  rail_px: [160, 480],
  properties_px: [200, 560],
  bottom_px: [120, 560],
};

/** How far *Narrower* and *Wider* move a pane, in pixels. */
const STEP = 64;

function resize(size: Sized, to: number): void {
  const [low, high] = LIMITS[size];
  const frame = store.get().frame;
  store.set({ frame: { ...frame, [size]: Math.min(high, Math.max(low, to)) } as FrameSizes });
}

export function PaneHead({ size, title, children }: { size: Sized; title: ReactNode; children?: ReactNode }) {
  const name = size === "rail_px" ? "project tree" : "properties";
  const toggle = size === "rail_px" ? "app:toggle-rail" : "app:toggle-properties";
  const chord = chordOf(toggle);
  return (
    <div className="np-PaneHeadRow">
      <h2 className="np-PaneHead">{title}</h2>
      {children}
      <MenuTrigger>
        <TooltipTrigger delay={300}>
          <Button className="np-Button np-Quiet np-IconButton" aria-label={`Size or hide the ${name}`}>
            <Icon name="more" size={16} />
          </Button>
          <Tooltip className="np-Tooltip" offset={4}>
            {`Size or hide the ${name}`}
          </Tooltip>
        </TooltipTrigger>
        <Popover className="np-Popover" placement="bottom end">
          <Menu
            className="np-Menu"
            onAction={(key) => {
              const now = store.get().frame[size];
              if (key === "narrower") resize(size, now - STEP);
              else if (key === "wider") resize(size, now + STEP);
              else if (key === "default") resize(size, FRAME_DEFAULTS[size]);
              else if (key === "hide")
                setFrame(size === "rail_px" ? { rail_folded: true } : { properties_folded: true });
            }}
          >
            <MenuItem id="narrower" className="np-MenuItem">
              Narrower
            </MenuItem>
            <MenuItem id="wider" className="np-MenuItem">
              Wider
            </MenuItem>
            <MenuItem id="default" className="np-MenuItem">
              Default width
            </MenuItem>
            <MenuItem id="hide" className="np-MenuItem">
              {`Hide the ${name}`}
              {chord && <kbd>{chord}</kbd>}
            </MenuItem>
          </Menu>
        </Popover>
      </MenuTrigger>
    </div>
  );
}
