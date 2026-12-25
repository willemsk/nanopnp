// Return the labels of a drawing that leave it, or that lie on one another.
(root) => {
      const found = [];
      const svg = root.querySelector("svg");
      const boxes = [...svg.querySelectorAll("text")].map((t) => [t.textContent, t.getBoundingClientRect(), t.closest("svg").getBoundingClientRect()]);
      for (const [words, box, edge] of boxes) {
        if (box.left < edge.left - 1 || box.right > edge.right + 1.5 || box.bottom > edge.bottom + 1.5 || box.top < edge.top - 1.5) found.push(`${words} leaves the drawing`);
      }
      boxes.forEach(([one, a], i) => boxes.slice(i + 1).forEach(([two, b]) => {
        const across = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const down = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (across > 1.5 && down > 0.35 * Math.min(a.height, b.height)) found.push(`${one} lies on ${two}`);
      }));
      return found;
    }
