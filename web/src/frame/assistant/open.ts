// The assistant's column opened and folded, the way to its settings, and where the focus goes as either opens: as the
// column folds, `App.tsx` gives it back. A press often takes its own button away, such as *Switch off*, *Undo* or
// *Stop*: the focus then stays where the button was.

import { setFrame, store } from "../store";

const COLUMN = "[data-region='assistant']";

/** Two frames, in which what was set is drawn. */
const drawn = async (): Promise<void> => {
  for (let count = 0; count < 2; count += 1) await new Promise((done) => requestAnimationFrame(done));
};

/** The element that takes the focus as the column opens: the box for words, else the way to the settings, else itself. */
const entry = (): HTMLElement | null =>
  document.querySelector<HTMLElement>(`${COLUMN} [data-words]`) ??
  document.querySelector<HTMLElement>(`${COLUMN} [data-setup]`) ??
  document.querySelector<HTMLElement>(COLUMN);

/** Open the column with the focus in it, or fold it. */
export async function showAssistant(open: boolean): Promise<void> {
  setFrame({ assistant_open: open });
  if (!open) return;
  await drawn();
  entry()?.focus();
  document.querySelector(COLUMN)?.scrollIntoView({ block: "nearest" });
}

/** The search that finds the assistant's section, and none of the commands of its name among the keys. */
const SETUP_SEARCH = "Assistant service";

/**
 * Open the settings on the assistant's section alone, with the focus in it; with `key`, on the box of its key, as the
 * service refused the one that it was given.
 */
export const setUp = (key = false): void =>
  store.set({ dialog: "settings", opening: SETUP_SEARCH, setup: key ? "key" : "service" });

/**
 * Keep the focus in the column, or in another part of the page, as the control that has it goes: its card takes it, else
 * what `other` gives, for the column what takes it as it opens. Returns what ends this.
 */
export function keepFocus(column: HTMLElement, other: () => HTMLElement | null = entry): () => void {
  let held: Element | null = null;
  let card: HTMLElement | null = null;
  const taken = ({ target }: FocusEvent): void => {
    held = target as Element;
    card = held.closest<HTMLElement>(".np-Card");
  };
  // A control that goes loses the focus before it is gone, so what it was is asked for once the page is drawn.
  const lost = (): void =>
    queueMicrotask(() => {
      if (held?.isConnected && document.activeElement !== held) held = null;
    });
  const gone = new MutationObserver(() => {
    if (held === null || held.isConnected) return;
    held = null;
    if (document.activeElement !== document.body) return;
    (card?.isConnected ? card : other())?.focus({ preventScroll: true });
  });
  column.addEventListener("focusin", taken);
  column.addEventListener("focusout", lost);
  gone.observe(column, { childList: true, subtree: true });
  return () => {
    column.removeEventListener("focusin", taken);
    column.removeEventListener("focusout", lost);
    gone.disconnect();
  };
}
