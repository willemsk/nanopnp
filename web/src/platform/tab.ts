// This tab's id, by which the server holds what each tab shows. It stands in the tab's session storage, which a reload
// keeps and a new tab does not share, but which a browser copies into a duplicated tab, or one the page opens. So a mark
// stands beside it while its page lives: a page that finds the mark set at its load is a copy, and takes an id of its
// own. A page that ended unheard, by a crash or the browser's discarding it, left its mark and is taken for a copy too.
// One case is not told apart: a tab duplicated while it shows another site has no page of the workbench alive to mark it,
// so where both tabs then go back to the workbench they share the id.

const ID = "nanopnp/workbench/tab";
const MARK = "nanopnp/workbench/tab-live";

/** A fresh id: `crypto.randomUUID` where the page is a secure context, as the workbench's own address is. */
const freshId = (): string =>
  typeof crypto.randomUUID === "function"
    ? crypto.randomUUID()
    : Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");

/** The id kept, or a new one, which is the page's alone where the storage is closed. */
function taken(): string {
  try {
    const storage = window.sessionStorage;
    const kept = storage.getItem(MARK) === null ? storage.getItem(ID) : null;
    const id = kept ?? freshId();
    storage.setItem(ID, id);
    storage.setItem(MARK, "1");
    return id;
  } catch {
    return freshId();
  }
}

/** This tab's id, settled as the page loads, before its first request. */
export const tabId = taken();

function mark(live: boolean): void {
  try {
    if (live) window.sessionStorage.setItem(MARK, "1");
    else window.sessionStorage.removeItem(MARK);
  } catch {
    /* with the storage closed no id is kept, and none is copied */
  }
}

// A page hidden behind another tab lives on, and may be duplicated there: only its unloading takes the mark off. One the
// browser kept whole and shows again, as *Back* does, sets it again.
window.addEventListener("pagehide", () => mark(false));
window.addEventListener("pageshow", () => mark(true));
