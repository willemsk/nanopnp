// Whether a media query matches, for a component drawn again as that changes.

import { useEffect, useState } from "react";

export function useMedia(query: string): boolean {
  const [matched, setMatched] = useState(() => window.matchMedia(query).matches);
  useEffect(() => {
    const list = window.matchMedia(query);
    const changed = (): void => setMatched(list.matches);
    changed();
    list.addEventListener("change", changed);
    return () => list.removeEventListener("change", changed);
  }, [query]);
  return matched;
}
