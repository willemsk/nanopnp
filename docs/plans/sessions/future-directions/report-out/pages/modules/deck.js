// The deck: mounts the figures, pages sideways with the arrow keys and the two buttons, and opens a
// slide's notes and its text alternative in a panel, by a click or by the keys N and T.

import { mount, tips, typefaces } from "./shared/figure.js";

const deck = document.getElementById("deck");
const slides = [...document.querySelectorAll(".slide")];
const [part, place] = ["part", "place"].map((id) => document.getElementById(id));
const PANELS = { n: ".notes", t: ".alternative" };
const [back, on, full] = ["back", "on", "full"].map((id) => document.getElementById(id));
let here = 0;

function mark(i) {
  here = i;
  part.textContent = slides[i].dataset.part;
  place.textContent = `${i + 1} of ${slides.length}`;
  back.disabled = i === 0;
  on.disabled = i === slides.length - 1;
  // What stands on another slide is out of the keyboard's way.
  slides.forEach((slide, k) => {
    slide.inert = k !== i;
    if (k !== i) close(slide);
  });
}

/** Close a slide's panels, all but the one named; return whether one was open. */
function close(slide, but) {
  const open = [...slide.querySelectorAll(":is(.notes, .alternative)[open]")].filter((each) => each !== but);
  for (const each of open) each.open = false;
  return open.length > 0;
}

/** Open or close a panel; one stands open at a time, and it takes the keyboard to be scrolled. */
function turn(panel) {
  if (!panel) return;
  close(panel.closest(".slide"), panel);
  panel.open = !panel.open;
  if (panel.open) panel.querySelector(".panel").focus({ preventScroll: true });
}

function show(i, behavior = "smooth") {
  const next = Math.max(0, Math.min(slides.length - 1, i));
  mark(next);
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  slides[next].scrollIntoView({ behavior: still ? "instant" : behavior, inline: "start", block: "nearest" });
  if (location.hash !== `#${slides[next].id}`) history.replaceState(null, "", `#${slides[next].id}`);
}

const named = () => slides.findIndex((slide) => `#${slide.id}` === location.hash);

back.addEventListener("click", () => show(here - 1));
on.addEventListener("click", () => show(here + 1));
full.addEventListener("click", () => {
  const asked = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.();
  asked?.catch(() => (full.hidden = true));
});
document.addEventListener("keydown", (event) => {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey) return;
  // A figure's own controls keep the arrow keys while they hold the focus.
  if (event.target.matches?.("input, select, textarea")) return;
  const key = event.key.toLowerCase();
  if (key === "escape" && close(slides[here])) return event.preventDefault();
  if (PANELS[key]) return turn(slides[here].querySelector(PANELS[key]));
  const step = { ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[event.key];
  if (!step) return;
  event.preventDefault();
  show(here + step);
});
addEventListener("hashchange", () => named() >= 0 && show(named()));

for (const panel of document.querySelectorAll(".notes, .alternative")) {
  panel.querySelector("summary").addEventListener("click", (event) => {
    event.preventDefault();
    turn(panel);
  });
}

// A swipe or a trackpad moves the deck itself; the slide that comes to rest is the one shown.
let resting = null;
deck.addEventListener("scroll", () => {
  clearTimeout(resting);
  resting = setTimeout(() => {
    const i = Math.round(deck.scrollLeft / deck.clientWidth);
    if (i !== here) show(i);
  }, 160);
});
addEventListener("resize", () => show(here, "instant"));

await typefaces();
await Promise.all([...document.querySelectorAll("[data-figure]")].map((host) => mount(host)));
tips();
show(Math.max(0, named()), "instant");
document.documentElement.dataset.ready = "";
