// The assistant's column opened and folded, and where the focus goes as it opens: as it folds, `App.tsx` gives it back.

import { setFrame } from "../store";

const COLUMN = "[data-region='assistant']";

/** Two frames, in which what was set is drawn. */
const drawn = async (): Promise<void> => {
  for (let count = 0; count < 2; count += 1) await new Promise((done) => requestAnimationFrame(done));
};

/** The element that takes the focus as the column opens: the box for words, else the page's first box, else itself. */
const entry = (): HTMLElement | null =>
  document.querySelector<HTMLElement>(`${COLUMN} [data-words]`) ??
  document.querySelector<HTMLElement>(`${COLUMN} .np-Input`) ??
  document.querySelector<HTMLElement>(COLUMN);

/** Open the column with the focus in it, or fold it. */
export async function showAssistant(open: boolean): Promise<void> {
  setFrame({ assistant_open: open });
  if (!open) return;
  await drawn();
  entry()?.focus();
  document.querySelector(COLUMN)?.scrollIntoView({ block: "nearest" });
}
