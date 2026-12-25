// The report's page: draws the figures that rearrange themselves, lets a reader turn the simulated
// box, and marks the section being read in the contents. Without it every figure is a still image.

import { mount, tips, typefaces } from "./shared/figure.js";
import { turnable } from "./turn.js";

const nav = document.querySelector("nav");
const menu = nav.querySelector("details");
const narrow = matchMedia("(max-width: 79.9rem)");
const fold = () => (menu.open = !narrow.matches);
narrow.addEventListener("change", fold);
fold();
nav.addEventListener("click", (event) => {
  if (narrow.matches && event.target.closest("a")) menu.open = false;
});

for (const button of nav.querySelectorAll(".more")) {
  button.setAttribute("aria-expanded", "false");
  button.addEventListener("click", () => {
    button.setAttribute("aria-expanded", String(button.parentElement.classList.toggle("shown")));
  });
}
const here = nav.querySelector(".here");

const links = new Map([...nav.querySelectorAll("a")].map((link) => [decodeURIComponent(link.hash.slice(1)), link]));
const heads = [...links.keys()].map((id) => document.getElementById(id));
const mark = () => {
  const now = heads.findLast((head) => head.getBoundingClientRect().top < innerHeight * 0.3) ?? heads[0];
  if (!now) return;
  const current = links.get(now.id);
  if (current.hasAttribute("aria-current")) return;
  for (const link of links.values()) link.removeAttribute("aria-current");
  current.setAttribute("aria-current", "true");
  for (const open of nav.querySelectorAll("li.open")) open.classList.remove("open");
  for (let item = current.closest("li"); item; item = item.parentElement.closest("li")) item.classList.add("open");
  here.textContent = current.closest("nav > details > ul > li").firstElementChild.textContent;
  if (!narrow.matches) {
    const place = current.getBoundingClientRect().top - nav.getBoundingClientRect().top;
    nav.scrollTo({ top: nav.scrollTop + place - nav.clientHeight / 2 });
  }
};
let due = false;
addEventListener("scroll", () => {
  if (due) return;
  due = true;
  requestAnimationFrame(() => {
    due = false;
    mark();
  });
}, { passive: true });

tips();
await typefaces();
for (const host of document.querySelectorAll("[data-figure]")) {
  const still = [...host.querySelector(".drawing").childNodes];
  try {
    await mount(host);
  } catch (error) {
    // The still image stays where the drawing cannot be made.
    host.querySelector(".drawing").replaceChildren(...still);
    console.warn(`${host.dataset.figure}: ${error.message}`);
  }
}
for (const host of document.querySelectorAll("[data-atoms]")) turnable(host);
// The drawings change the page's height, so the place that the address names is found again.
if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
mark();
document.documentElement.dataset.ready = "";
