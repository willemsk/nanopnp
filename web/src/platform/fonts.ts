// The faces that the page draws its text in: the families that fonts.css declares and that the design's font tokens
// name first. A page loads them before it draws, as a canvas measures its text once and no later face moves it.

const FAMILIES = ["Inter", "JetBrains Mono", "Newsreader"];

/** Load each family. One that fails to load leaves its text in the next face of its token's list. */
export function loadFonts(): Promise<unknown> {
  return Promise.all(FAMILIES.map((family) => document.fonts.load(`1em "${family}"`).catch(() => undefined)));
}
