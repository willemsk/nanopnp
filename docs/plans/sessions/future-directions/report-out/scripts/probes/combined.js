// Draw every combination of a figure's controls and return its labels and its faults.
(root) => {
  const every = [...root.querySelectorAll("fieldset")].map((g) => [...g.querySelectorAll("input")]);
  // Boxes that stand together are all turned on for the combinations of the other controls.
  const boxes = every.filter((g) => g[0].type === "checkbox").flat();
  const groups = every.filter((g) => g[0].type !== "checkbox");
  const were = boxes.map((box) => box.checked);
  const fill = () => boxes.forEach((box) => !box.checked && !box.disabled && box.click());
  const [texts, faults] = [new Set(), new Set()];
  const pick = (k) => {
    if (k === groups.length) {
      fill();
      const svg = root.querySelector(".drawing svg");
      if (!svg) return;
      const edge = svg.getBoundingClientRect();
      for (const each of svg.querySelectorAll("text")) {
        texts.add(each.textContent);
        const box = each.getBoundingClientRect();
        if (box.left < edge.left - 1 || box.right > edge.right + 1.5 || box.bottom > edge.bottom + 1.5) faults.add(`${each.textContent} leaves the drawing in some setting`);
        if (/NaN|undefined|null/.test(each.textContent)) faults.add(`a label reads ${each.textContent}`);
      }
      const labels = [...svg.querySelectorAll("text")].map((t) => [t.textContent, t.getBoundingClientRect()]);
      labels.forEach(([one, a], i) => labels.slice(i + 1).forEach(([two, b]) => {
        const across = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const down = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (across > 1.5 && down > 0.35 * Math.min(a.height, b.height)) faults.add(`${one} lies on ${two}`);
      }));
      if (/NaN|undefined/.test(svg.innerHTML)) faults.add("a mark has no place in some setting");
      return;
    }
    for (const input of groups[k]) {
      // A later group left on its last option may bar this one.
      groups.slice(k + 1).forEach((later) => later[0].click());
      if (input.disabled) continue;
      input.click();
      pick(k + 1);
    }
  };
  const start = groups.map((g) => g.findIndex((i) => i.checked));
  if (groups.length) pick(0);
  start.forEach((i, k) => groups[k][i].click());
  start.forEach((i, k) => groups[k][i].click());
  boxes.forEach((box, i) => box.checked !== were[i] && !box.disabled && box.click());
  return { texts: [...texts], faults: [...faults] };
}
