// The frame's icons: Lucide's (ISC; lucide-static, pinned in web/), one per suite, each the icon of its items'
// kind too, and the controls' icons: a form's reset, remove and delete, a branch's add, a row's small actions, a
// tree's chevron, a pane's and an area's menu and the drawer's button, drawn in the text's colour and hidden from
// assistive technology: the button that holds one is named by its label. Only the icons named here are bundled.

import {
  Atom,
  ChartLine,
  Check,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  Copy,
  Ellipsis,
  FlaskConical,
  Keyboard,
  Layers,
  PanelLeftOpen,
  Plus,
  RotateCcw,
  Sigma,
  Square,
  Trash2,
  Triangle,
  Unlink,
  X,
} from "lucide-static";
import { useLayoutEffect, useRef } from "react";

/** Each suite's icon, by its id; an item's kind shows its own suite's. */
export const SUITE_ICONS: Record<string, string> = {
  molecular: Atom,
  meso: Layers,
  continuum: Triangle,
  physics: Sigma,
  study: FlaskConical,
  analysis: ChartLine,
};

/** The controls' icons, by name: a field's reset, an action's `icon`, and the frame's small actions. */
export const CONTROL_ICONS: Record<string, string> = {
  reset: RotateCcw,
  add: Plus,
  remove: X,
  delete: Trash2,
  close: X,
  copy: Copy,
  copied: Check,
  keys: Keyboard,
  unbind: Unlink,
  stop: Square,
  more: Ellipsis,
  drawer: PanelLeftOpen,
  chevron: ChevronRight,
  up: ChevronUp,
  down: ChevronDown,
};

/** A suite's, a kind's or a control's icon as an element, `size` pixels square; null for a name not listed. */
export function iconNode(name: string, size: number): Element | null {
  const source = SUITE_ICONS[name] ?? CONTROL_ICONS[name];
  if (source === undefined) return null;
  // Lucide's source is laid out on lines: the spaces between its tags would join the text around the icon.
  const parsed = new DOMParser().parseFromString(
    source.replace(/>\s+</g, "><").trim(),
    "image/svg+xml",
  ).documentElement;
  const svg = document.importNode(parsed, true);
  svg.setAttribute("width", String(size));
  svg.setAttribute("height", String(size));
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  return svg;
}

/** A suite's, a kind's or a control's icon, `size` pixels square. */
export function Icon({ name, size, className }: { name: string; size: number; className?: string }) {
  const at = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const svg = iconNode(name, size);
    if (at.current && svg) at.current.replaceChildren(svg);
  }, [name, size]);
  return <span ref={at} className={className ?? "np-Icon"} aria-hidden="true" data-icon={name} />;
}
