// The frame's icons: Lucide's (ISC; lucide-static, pinned in web/), one per suite, each the icon of its items'
// kind too, and a form's reset, remove and delete, drawn in the text's colour and hidden from assistive
// technology: the button that holds one is named by its label. Only the icons named here are bundled.

import { Atom, ChartLine, FlaskConical, Layers, RotateCcw, Sigma, Trash2, Triangle, X } from "lucide-static";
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

/** A form's control icons, by name: a field's reset, and an action's `icon`. */
export const CONTROL_ICONS: Record<string, string> = {
  reset: RotateCcw,
  remove: X,
  delete: Trash2,
};

/** A suite's, a kind's or a control's icon, `size` pixels square. */
export function Icon({ name, size, className }: { name: string; size: number; className?: string }) {
  const at = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const source = SUITE_ICONS[name] ?? CONTROL_ICONS[name];
    if (!at.current || source === undefined) return;
    const parsed = new DOMParser().parseFromString(source, "image/svg+xml").documentElement;
    const svg = document.importNode(parsed, true);
    svg.setAttribute("width", String(size));
    svg.setAttribute("height", String(size));
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    at.current.replaceChildren(svg);
  }, [name, size]);
  return <span ref={at} className={className ?? "np-Icon"} aria-hidden="true" data-icon={name} />;
}
