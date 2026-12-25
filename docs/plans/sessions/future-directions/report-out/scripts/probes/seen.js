// Every text a reader sees, block by block, with where it lies and the size it is drawn at.
(root) => {
  const all = [];
  const blocks = "h1,h2,h3,p,figcaption,summary:not(:has(.name)),legend,label span,button,output,th,td,caption,.name,.value,.spike,svg text";
  for (const each of root.querySelectorAll(blocks)) {
    if (!each.checkVisibility() || each.closest(".panel")) continue;
    const box = each.getBoundingClientRect();
    if (!box.width) continue;
    let size = parseFloat(getComputedStyle(each).fontSize);
    const svg = each.closest("svg");
    if (svg) size *= svg.getScreenCTM().a;
    all.push({ text: each.textContent.replace(/\s+/g, " ").trim(), tag: each.tagName, svg: Boolean(svg),
      left: box.left, right: box.right, top: box.top, bottom: box.bottom, size, wide: each.scrollWidth > each.clientWidth + 1 && !svg && getComputedStyle(each).display !== "inline" });
  }
  return all;
}
