// The report's page: draws its figures, opens a figure's place on time for a link into the page,
// and marks the section being read in the contents.

import { mount, tips, typefaces } from "./shared/figure.js";

tips();
await typefaces();
for (const host of document.querySelectorAll("[data-figure]")) {
  try {
    await mount(host);
    host.querySelector(".drawing").style.aspectRatio = "";
  } catch (error) {
    host.querySelector(".drawing").textContent = `This figure could not be drawn: ${error.message}`;
  }
}

const links = new Map([...document.querySelectorAll("nav a")].map((link) => [link.hash.slice(1), link]));
const heads = [...links.keys()].map((id) => document.getElementById(id));
const mark = () => {
  const now = heads.findLast((head) => head.getBoundingClientRect().top < innerHeight * 0.3) ?? heads[0];
  for (const [id, link] of links) {
    if (id !== now.id) link.removeAttribute("aria-current");
    else if (!link.hasAttribute("aria-current")) {
      link.setAttribute("aria-current", "true");
      const nav = link.parentElement;
      nav.scrollTo({ left: link.offsetLeft - 24, top: link.offsetTop - nav.clientHeight / 2 });
    }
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
mark();
document.documentElement.dataset.ready = "";
