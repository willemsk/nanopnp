/* The library round's shared frame: the title bar, the suite bar and the status line written into each board's
   `.screen`, so that only what a board asks about differs; each `<i data-i>` drawn as its Lucide icon
   (icons.js); and each `svg[data-outline]` drawn as 2WCD's outline (outline.js), mirrored about the axis. */
(function () {
  "use strict";

  const icon = (name, size) => {
    const body = (window.ICONS || {})[name];
    if (!body) return "";
    return `<svg class="i${size ? ` ${size}` : ""}" viewBox="0 0 24 24" aria-hidden="true">${body}</svg>`;
  };
  window.icon = icon;

  const SUITES = [
    ["molecular", "Molecular"],
    ["meso", "Meso"],
    ["continuum", "Continuum"],
    ["physics", "Physics"],
    null,
    ["study", "Study"],
    ["analysis", "Analysis"],
  ];

  function frame(screen) {
    const suite = screen.dataset.suite || "molecular";
    const label = screen.dataset.where || "";
    const extra = (screen.dataset.bar || "").split(" ").filter(Boolean);
    const title = document.createElement("div");
    title.className = "titlebar";
    title.innerHTML =
      '<b>nanopnp</b><span class="menus"><span>File</span><span>Edit</span><span>View</span><span>Go</span><span>Help</span></span>' +
      `<span class="where"><b>${screen.dataset.project || "2wcd"}</b> <span class="muted">› ${label}</span></span>` +
      `<span class="right"><span class="pill"><span class="changed">◆</span> ${screen.dataset.changed || "4"} changed</span>` +
      '<span class="pill">Commands <kbd>Ctrl K</kbd></span></span>';
    const bar = document.createElement("nav");
    bar.className = "suitebar";
    let items = "";
    for (const name of extra) {
      const named = { library: "Library", map: "Project map" }[name];
      items += `<span class="s${suite === name ? " on" : ""}${screen.dataset.fresh === name ? " new" : ""}" title="${named}">${icon(name === "map" ? "map" : "library", "l")}</span>`;
    }
    if (extra.length) items += '<span class="grp"></span>';
    for (const each of SUITES) {
      if (each === null) {
        items += '<span class="grp"></span>';
        continue;
      }
      const [id, named] = each;
      items += `<span class="s${suite === id ? " on" : ""}" title="${named}">${icon(id, "l")}</span>`;
    }
    bar.innerHTML = items;
    const body = screen.querySelector(".body");
    body.prepend(bar);
    const bottom = document.createElement("div");
    bottom.className = "bottom";
    bottom.innerHTML =
      '<span>⌃ Show the panel</span><span>Queue: <span class="ok">✓ 2 done</span></span><span>0 problems</span>';
    screen.prepend(title);
    screen.append(bottom);
  }

  // 2WCD's outline, mirrored about the axis, in a viewBox of nm; the membrane band and the domain's edge drawn
  // beneath it, and a mesh's triangles hinted where `data-mesh` is set.
  function outline(svg) {
    const segments = window.OUTLINE || [];
    const [r1, z0, z1] = (svg.dataset.view || "13 -7 15").split(" ").map(Number);
    svg.setAttribute("viewBox", `${-r1} ${-z1} ${2 * r1} ${z1 - z0}`);
    svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
    const ink = svg.dataset.ink || "var(--ink)";
    const width = Number(svg.dataset.width || 0.12);
    let parts = "";
    if (svg.dataset.mesh !== undefined) {
      parts +=
        '<defs><pattern id="tri" width="1.2" height="1.04" patternUnits="userSpaceOnUse">' +
        '<path d="M0 1.04 L0.6 0 L1.2 1.04 Z" fill="none" stroke="var(--line)" stroke-width="0.03"/></pattern></defs>' +
        `<rect x="${-r1}" y="${-z1}" width="${2 * r1}" height="${z1 - z0}" fill="url(#tri)"/>`;
    }
    if (svg.dataset.membrane !== undefined) {
      parts += `<rect x="${-r1}" y="-1.4" width="${2 * r1}" height="2.8" fill="var(--line)" opacity=".55"/>`;
    }
    let d = "";
    for (const [ra, za, rb, zb] of segments) {
      d += `M${ra} ${-za}L${rb} ${-zb}M${-ra} ${-za}L${-rb} ${-zb}`;
    }
    parts += `<path d="${d}" fill="none" stroke="${ink}" stroke-width="${width}" stroke-linecap="round"/>`;
    if (svg.dataset.axis !== undefined) {
      parts += `<line x1="0" x2="0" y1="${-z1}" y2="${-z0}" stroke="var(--muted)" stroke-width="0.05" stroke-dasharray="0.4 0.3"/>`;
    }
    svg.innerHTML = parts;
  }
  window.drawOutline = outline;

  document.addEventListener("DOMContentLoaded", () => {
    for (const screen of document.querySelectorAll(".screen[data-suite]")) frame(screen);
    for (const each of document.querySelectorAll("i[data-i]")) {
      each.outerHTML = icon(each.dataset.i, each.className);
    }
    for (const svg of document.querySelectorAll("svg[data-outline]")) outline(svg);
  });
})();
