// The page's own fonts (VER-159 (e)): each family that the tokens name first is a font that the page serves itself,
// loaded before its first view is drawn. The file has the page to itself, because it holds the page's start.
import { expect, test, vi } from "vitest";
import { frames } from "../browser";
import { openPage } from "../page";
import { PATIENCE_MS } from "../patience";

const FAMILIES = ["Inter", "JetBrains Mono", "Newsreader"];

interface Hook {
  state(): { project: string | null; pending: number };
}

test("VER-159 (e): the page's fonts are its own, and it draws no view before it has them", {
  tags: ["ci"],
}, async () => {
  // The browser's own loading, made to wait until the test has looked at the page.
  const load = document.fonts.load.bind(document.fonts);
  const asked: string[] = [];
  const given: FontFace[] = [];
  let letGo: () => void = () => {};
  const held = new Promise<void>((done) => {
    letGo = done;
  });
  const replaced = vi.spyOn(document.fonts, "load").mockImplementation(async (font, text) => {
    asked.push(font);
    await held;
    const faces = await load(font, text);
    given.push(...faces);
    return faces;
  });

  const opening = openPage("panes/charged-tube");
  const hook = (): Hook | undefined => (window as unknown as { __nanopnp?: Hook }).__nanopnp;
  const patience = { timeout: PATIENCE_MS, interval: 20 };
  await vi.waitFor(() => {
    for (const family of FAMILIES) expect(asked.some((font) => font.includes(family))).toBe(true);
    expect(hook()?.state().project ?? null).not.toBeNull();
  }, patience);
  // The state's reads are all answered, so only the fonts hold the page back.
  await vi.waitFor(async () => {
    expect(hook()?.state().pending).toBe(0);
    await frames(2);
    expect(hook()?.state().pending).toBe(0);
  }, patience);
  expect(document.querySelectorAll(".np-Suite")).toHaveLength(0);
  expect(document.querySelectorAll(".lm-DockPanel-widget")).toHaveLength(0);
  expect(document.body.dataset.ready).toBeUndefined();

  letGo();
  await opening;
  replaced.mockRestore();
  // Each face declared was loaded before the page went on, a weight beside another among them, and not at its first use.
  const ours = [...document.fonts].filter((face) => FAMILIES.includes(face.family.replaceAll('"', "")));
  expect(new Set(ours.map((face) => face.family)).size).toBe(FAMILIES.length);
  expect(ours.filter((face) => face.status !== "loaded" || !given.includes(face))).toEqual([]);
  const fetched = performance
    .getEntriesByType("resource")
    .map((entry) => new URL(entry.name))
    .filter((address) => address.pathname.endsWith(".woff2"));
  expect(fetched.length).toBeGreaterThanOrEqual(FAMILIES.length);
  expect(fetched.filter((address) => address.origin !== window.location.origin)).toEqual([]);
  // The page that went on is a whole one.
  expect(document.querySelectorAll(".np-Suite").length).toBeGreaterThan(0);
  expect(document.querySelectorAll(".lm-DockPanel-widget").length).toBeGreaterThan(0);
});
