// The glossary's markers, which the tests of two recorded states read alike.

import { expect } from "vitest";
import type { OpenPage } from "../page";
import { all, eventually, first, pressed } from "./frame";

/** Check that the page marks a term, and each term it marks is one the glossary lists. */
export function markersNamed(page: OpenPage, screen: string): void {
  const listed = new Set((page.answers["frame/glossary"] as { id: string }[]).map((each) => each.id));
  const terms = all("[data-term]").map((each) => each.dataset.term ?? "");
  expect(terms.length, `${screen} marks no term`).toBeGreaterThan(0);
  expect(
    terms.filter((each) => !listed.has(each)),
    screen,
  ).toEqual([]);
}

/** Press the first marker shown, and check that the glossary opens at its own entry. */
export async function openedByItsMarker(): Promise<void> {
  let term: string | undefined;
  await pressed(() => {
    const [marker] = all("[data-term]").filter((each) => each.offsetParent !== null);
    if (marker === undefined) throw new Error("the page shows no marker of a term");
    term = marker.dataset.term;
    return marker;
  });
  expect(term).toBeTruthy();
  await eventually(() => first("[data-glossary].np-At").dataset.glossary).toBe(term);
}
