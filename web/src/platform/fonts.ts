// The faces that the page draws its text in: each that fonts.css declares, of the families that the design's font
// tokens name first. A page loads them before it draws, as a canvas measures its text once and no later face moves it.

const FACES = ['1em "Inter"', '1em "JetBrains Mono"', '500 1em "JetBrains Mono"', '1em "Newsreader"'];

/** Load each face. One that fails to load leaves its text in the next face of its token's list. */
export function loadFonts(): Promise<unknown> {
  return Promise.all(FACES.map((face) => document.fonts.load(face).catch(() => undefined)));
}
