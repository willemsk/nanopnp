// The deck: mounts the figures, pages sideways with the arrow keys and the buttons, and opens a
// slide's notes and its text alternative in a panel, by a click or by the keys N and T.

import { mount, typefaces } from "./shared/figure.js";

const deck = document.getElementById("deck");
const slides = [...document.querySelectorAll(".slide")];
const [place, back, on, full] = ["place", "back", "on", "full"].map((id) => document.getElementById(id));
const openers = [...document.querySelectorAll("[data-opens]")];
const parts = [...document.querySelectorAll(".parts a")];
let here = 0;

const panel = (slide, name) => slide.querySelector(`.panel.${name}`);

function mark(i) {
  here = i;
  place.textContent = `${i + 1} / ${slides.length}`;
  back.disabled = i === 0;
  on.disabled = i === slides.length - 1;
  // What stands on another slide is out of the keyboard's way.
  slides.forEach((slide, k) => (slide.inert = k !== i));
  close();
  for (const each of openers) each.disabled = !panel(slides[i], each.dataset.opens);
  const chapter = slides[i].dataset.chapter;
  for (const each of parts) {
    if (each.dataset.chapter === chapter) each.setAttribute("aria-current", "true");
    else each.removeAttribute("aria-current");
  }
}

/** Close every open panel, and return whether one was open. */
function close() {
  const open = [...document.querySelectorAll(".panel:not([hidden])")];
  for (const each of open) each.hidden = true;
  for (const each of openers) each.setAttribute("aria-expanded", "false");
  return open.length > 0;
}

/** Open a panel of this slide, or close it; it takes the keyboard, so that it can be scrolled. */
function turn(name) {
  const wanted = panel(slides[here], name);
  if (!wanted) return;
  const opening = wanted.hidden;
  close();
  if (!opening) return;
  wanted.hidden = false;
  openers.find((each) => each.dataset.opens === name).setAttribute("aria-expanded", "true");
  wanted.focus({ preventScroll: true });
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
for (const each of openers) each.addEventListener("click", () => turn(each.dataset.opens));
for (const each of parts) {
  each.addEventListener("click", (event) => {
    event.preventDefault();
    show(slides.findIndex((slide) => slide.dataset.chapter === each.dataset.chapter), "instant");
  });
}
document.addEventListener("keydown", (event) => {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey) return;
  // A figure's own controls keep the arrow keys while they hold the focus.
  if (event.target.matches?.("input, select, textarea, canvas")) return;
  if (event.key === "Escape" && close()) return event.preventDefault();
  const name = { n: "notes", t: "alternative" }[event.key.toLowerCase()];
  if (name) return turn(name);
  const goal = { ArrowRight: here + 1, PageDown: here + 1, ArrowLeft: here - 1, PageUp: here - 1, Home: 0, End: slides.length - 1 }[event.key];
  if (goal === undefined) return;
  event.preventDefault();
  show(goal);
});
addEventListener("hashchange", () => named() >= 0 && show(named(), "instant"));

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
show(Math.max(0, named()), "instant");
// A figure that cannot be drawn says so in its place, and the others still are.
await Promise.all(
  [...document.querySelectorAll("[data-figure]")].map((host) =>
    mount(host).catch((error) => {
      console.error(error);
      host.querySelector(".drawing").textContent = `This figure could not be drawn: ${error.message}`;
    }),
  ),
);
document.documentElement.dataset.ready = "";
