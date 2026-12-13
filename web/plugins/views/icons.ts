// The strip's icons: Lucide's (ISC; lucide-static, pinned in web/), each an SVG string drawn in the
// text's colour. Only the icons named here are bundled.

import {
  Check,
  Copy,
  Crosshair,
  Hand,
  Maximize,
  RotateCcw,
  RotateCw,
  SeparatorVertical,
  Table,
  ZoomIn,
  ZoomOut,
} from "lucide-static";

/** The icons a view's strip draws, by the name a tool gives. */
export const ICONS = {
  pan: Hand,
  probe: Crosshair,
  cut: SeparatorVertical,
  fit: Maximize,
  "zoom-in": ZoomIn,
  "zoom-out": ZoomOut,
  "turn-left": RotateCcw,
  "turn-right": RotateCw,
  "turn-up": RotateCcw,
  "turn-down": RotateCw,
  table: Table,
  copy: Copy,
  copied: Check,
} as const;

export type IconName = keyof typeof ICONS;
