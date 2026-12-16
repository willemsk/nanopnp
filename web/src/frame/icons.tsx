// The frame's icons: Lucide's (ISC; lucide-static, pinned in web/), one per suite, each the icon of its items'
// kind too, and the controls' icons: a form's reset, remove and delete, a branch's add, a row's small actions, a
// tree's chevron, a pane's and an area's menu and the drawer's button, drawn in the text's colour and hidden from
// assistive technology: the button that holds one is named by its label. Only the icons named here are bundled.

import {
  Atom,
  ChartLine,
  ChartScatter,
  Check,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  Copy,
  Crosshair,
  Database,
  Ellipsis,
  FlaskConical,
  GitCompare,
  Hash,
  Keyboard,
  Layers,
  PanelLeftOpen,
  Play,
  Plus,
  Repeat,
  Rotate3d,
  RotateCcw,
  Ruler,
  Sigma,
  Spline,
  Square,
  Trash2,
  Triangle,
  TriangleAlert,
  Unlink,
  Variable,
  X,
} from "lucide-static";
import { useLayoutEffect, useRef } from "react";

// A map plot group's icon: Lucide's `square` (ISC, lucide-static 1.89.0) with its inside shaded in
// three bands of the text's colour, light at the top and dark at the bottom, COMSOL's heat-map square drawn in one
// colour. The bands lie inside the 2 px stroke, which is drawn over them.
const BANDED_SQUARE = `
<svg
  class="lucide lucide-square np-banded-square"
  xmlns="http://www.w3.org/2000/svg"
  width="24"
  height="24"
  viewBox="0 0 24 24"
  fill="none"
  stroke="currentColor"
  stroke-width="2"
  stroke-linecap="round"
  stroke-linejoin="round"
>
  <rect width="16" height="5.333" x="4" y="4" fill="currentColor" fill-opacity="0.2" stroke="none" />
  <rect width="16" height="5.334" x="4" y="9.333" fill="currentColor" fill-opacity="0.5" stroke="none" />
  <rect width="16" height="5.333" x="4" y="14.667" fill="currentColor" fill-opacity="0.85" stroke="none" />
  <rect width="18" height="18" x="3" y="3" rx="2" />
</svg>
`;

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

/** The icons a suite's tree may name for its nodes, by name (WB-54): a node names none of the others. */
export const TREE_ICONS: Record<string, string> = {
  data: Database,
  run: Play,
  sweep: Repeat,
  comparison: GitCompare,
  revolution: Rotate3d,
  definition: Variable,
  probe: Crosshair,
  cut: Ruler,
  quantity: Hash,
  map: BANDED_SQUARE,
  line: Spline,
  point: ChartScatter,
  global: ChartLine,
  warning: TriangleAlert,
};

/** A suite's, a kind's or a control's icon as an element, `size` pixels square; null for a name not listed. */
export function iconNode(name: string, size: number): Element | null {
  const source = SUITE_ICONS[name] ?? CONTROL_ICONS[name] ?? TREE_ICONS[name];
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
