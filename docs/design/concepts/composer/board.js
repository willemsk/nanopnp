/* The composer round's boards: every `[data-tex]` set by the workbench's own KaTeX, and the project tree, the same
   on both boards, written into `[data-tree]`. */
(function () {
  "use strict";
  const node = (depth, icon, label, extra) =>
    `<div class="node${extra || ""}" style="--d:${depth}"><span class="tw"></span>` +
    `${icon ? `<span class="ic"><i data-i="${icon}"></i></span>` : ""}<span class="lab">${label}</span></div>`;
  const TREE =
    '<div class="node head"><span class="tw"><i data-i="open"></i></span><span class="ic"><i data-i="study"></i></span><span class="lab">charged-tube</span></div>' +
    node(1, "molecular", "charged-tube") +
    node(1, "continuum", "charged-tube") +
    node(1, "physics", 'charged-tube <span style="color:var(--changed)">◆</span>') +
    ["Equations", "Electrolyte", "Conditions", "Variable names", "Exposed values"]
      .map((tool, k) => node(2, "", tool, k === 0 ? " tool sel" : " tool"))
      .join("") +
    ["Charge map", "Study setup", "Sweep", "Runs"].map((tool) => node(1, "", tool, " tool")).join("");
  for (const each of document.querySelectorAll("[data-tree]")) each.innerHTML = TREE;
  for (const each of document.querySelectorAll("[data-tex]")) {
    window.katex.render(each.dataset.tex, each, { displayMode: each.dataset.display !== undefined, throwOnError: true });
  }
})();
