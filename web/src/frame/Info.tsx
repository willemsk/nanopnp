// An (i) symbol after a control's name: its explanation in a box that opens on hover, on focus and on a press. The
// box stays while the pointer is on it or the focus in it, so that the glossary's terms in it can be pressed, and
// closes as both leave or on Escape (WCAG 2.2's 1.4.13). A press on its own text gives it the focus, so that the text
// can be selected. Shut, it stays in the page, where its control's `aria-describedby` reads it.

import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Icon } from "./icons";

/** How long the box waits, in ms, before it opens under a passing pointer, and before it shuts behind one. */
const HOVER_MS = 200;
/** The box's least distance, in px, from its symbol and from the window's edges. */
const GAP_PX = 4;

/** Stand `box` under `symbol`, or over it where the window ends first, inside the window. */
function place(box: HTMLElement, symbol: HTMLElement): void {
  const at = symbol.getBoundingClientRect();
  const left = Math.max(GAP_PX, Math.min(at.left, window.innerWidth - box.offsetWidth - GAP_PX));
  const under = at.bottom + GAP_PX;
  const over = at.top - GAP_PX - box.offsetHeight;
  const top = under + box.offsetHeight > window.innerHeight - GAP_PX && over >= GAP_PX ? over : under;
  box.style.left = `${left}px`;
  box.style.top = `${top}px`;
}

/** The symbol that explains the control `name`; `id` is the box's, for the control's description. */
export function Info({ name, id, children }: { name: string; id: string; children: ReactNode }) {
  const host = useRef<HTMLSpanElement>(null);
  const symbol = useRef<HTMLButtonElement>(null);
  const box = useRef<HTMLSpanElement>(null);
  const timer = useRef(0);
  const [open, setOpen] = useState(false);
  const after = (shown: boolean): void => {
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setOpen(shown), HOVER_MS);
  };
  const now = (shown: boolean): void => {
    window.clearTimeout(timer.current);
    setOpen(shown);
  };
  useEffect(() => () => window.clearTimeout(timer.current), []);
  useLayoutEffect(() => {
    const [shown, by] = [box.current, symbol.current];
    if (!open || shown === null || by === null) return;
    shown.showPopover();
    const follow = (): void => place(shown, by);
    follow();
    const keyed = (event: KeyboardEvent): void => {
      if (event.key !== "Escape") return;
      // The key shuts the box alone, not a dialog or a drawer that holds it.
      event.preventDefault();
      event.stopPropagation();
      window.clearTimeout(timer.current);
      if (shown.contains(document.activeElement)) by.focus();
      setOpen(false);
    };
    document.addEventListener("keydown", keyed, true);
    document.addEventListener("scroll", follow, true);
    window.addEventListener("resize", follow);
    return () => {
      document.removeEventListener("keydown", keyed, true);
      document.removeEventListener("scroll", follow, true);
      window.removeEventListener("resize", follow);
      if (shown.isConnected) shown.hidePopover();
    };
  }, [open]);
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: the wrapper only follows the pointer and the focus
    <span
      className="np-Info"
      data-info
      ref={host}
      onPointerEnter={(event) => event.pointerType === "mouse" && after(true)}
      onPointerLeave={(event) =>
        event.pointerType === "mouse" && !host.current?.contains(document.activeElement) && after(false)
      }
      onFocus={() => now(true)}
      onBlur={(event) => !host.current?.contains(event.relatedTarget) && now(false)}
      // A group of radio buttons that holds the symbol would take a plain arrow key on it as its own, and move the
      // choice. One with a modifier goes on, as Alt+Left, which the page keeps from the browser's own Back.
      onKeyDown={(event) =>
        event.key.startsWith("Arrow") &&
        !(event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) &&
        event.stopPropagation()
      }
    >
      <button
        type="button"
        className="np-InfoSymbol"
        ref={symbol}
        aria-label={`About ${name}`}
        aria-expanded={open}
        aria-controls={id}
        onClick={() => now(true)}
      >
        <Icon name="info" size={14} />
      </button>
      <span
        className="np-InfoBox"
        id={id}
        ref={box}
        popover="manual"
        tabIndex={-1}
        // A term opens the glossary, which shuts this box: closed again, it gives the focus back to the symbol.
        onClickCapture={(event) => (event.target as Element).closest("[data-term]") && symbol.current?.focus()}
      >
        {children}
      </span>
    </span>
  );
}
