/* The import graph of the Modularity measurements page: an arc diagram of the subpackage relation
   in the layer order, a matrix of it, and the selected layer's edges, drawn from the data that
   nanopnp.validation.modularity.render_measurements writes into the page. */
(function () {
  "use strict";
  const KINDS = [["top", "Top-level"], ["deferred", "Deferred"], ["typing", "Type-only"], ["string", "String"]];
  const DASH = {top: "", deferred: "6 4", typing: "1.5 4", string: "8 3 2 3"};
  const SVG = "http://www.w3.org/2000/svg";
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const fmt = (n) => n.toLocaleString("en-GB");
  const word = (k) => KINDS.find((x) => x[0] === k)[1].toLowerCase();
  const key = (k) => `<svg class="np-ig-key" width="28" height="8" aria-hidden="true"><line class="k-${k}" x1="2" y1="4" x2="26" y2="4" stroke-dasharray="${DASH[k]}"/></svg>`;

  function mount(root) {
    if (root.dataset.mounted) return;
    root.dataset.mounted = "1";
    const D = JSON.parse(root.dataset.graph);
    const ORDER = D.order.slice().reverse();
    const rank = Object.fromEntries(D.order.map((n, i) => [n, i]));
    const pos = Object.fromEntries(ORDER.map((n, i) => [n, i]));
    const isUp = (p) => rank[p.s] < rank[p.t];
    const on = {top: true, deferred: true, typing: true, string: false};
    let reduce = false;
    let sel = ORDER.includes("pipeline") ? "pipeline" : ORDER[Math.floor(ORDER.length / 2)];
    let cell = null;

    const runtime = D.pairs.filter((p) => p.k.top || p.k.deferred);
    root.innerHTML =
      `<p class="np-ig-summary">${runtime.length} subpackage edges run (top-level or deferred), and ${runtime.filter(isUp).length} of them point up the order.</p>` +
      `<div class="np-ig-ctl" role="group" aria-label="Which imports to draw">` +
      KINDS.map(([k, l]) => `<label><input type="checkbox" data-kind="${k}"${on[k] ? " checked" : ""}> ${l} <span class="np-ig-muted">(${D.pairs.filter((p) => p.k[k]).length})</span></label>`).join("") +
      `<label><input type="checkbox" data-reduce> Hide edges a longer downward path implies</label>` +
      `<label>Layer <select>${ORDER.map((n) => `<option>${esc(n)}</option>`).join("")}</select></label></div>` +
      `<div class="np-ig-main"><div class="np-ig-fig" role="figure" aria-label="Arc diagram of the subpackage imports in the layer order">` +
      `<div class="np-ig-arcbox"><svg class="np-ig-arc" xmlns="${SVG}"></svg></div>` +
      `<p class="np-ig-legend"><span>${key("top")} top-level</span><span>${key("deferred")} deferred (inside a function)</span>` +
      `<span>${key("typing")} type-only</span><span>${key("string")} string reference</span>` +
      `<span class="np-ig-up">✕ red: points up the order</span><span class="np-ig-barkey">Bar: lines of code</span></p></div>` +
      `<div class="np-ig-panel" aria-live="polite"></div></div>` +
      `<div class="np-ig-matfig" role="figure" aria-label="Matrix of the subpackage imports; a row imports the columns it marks">` +
      `<div class="np-ig-scroll"><div class="np-ig-matbox"><svg class="np-ig-mat" xmlns="${SVG}"></svg></div></div>` +
      `<p class="np-ig-readout"></p></div>`;
    const arc = root.querySelector(".np-ig-arc");
    const arcbox = root.querySelector(".np-ig-arcbox");
    const mat = root.querySelector(".np-ig-mat");
    const matbox = root.querySelector(".np-ig-matbox");
    const panel = root.querySelector(".np-ig-panel");
    const pick = root.querySelector("select");
    pick.value = sel;

    const parts = (p) => p.ks.map((k) => `${word(k)} ${p.k[k].n}`).join(", ");
    const where = (p) => p.ks.map((k) => `${esc(word(k))} ${p.k[k].n}, first at <code>${esc(p.k[k].at)}</code>`).join("; ");
    function implied(p, ps) {
      const adj = {};
      ps.forEach((q) => { if (q !== p && !isUp(q)) (adj[q.s] = adj[q.s] || []).push(q.t); });
      const seen = new Set();
      const stack = (adj[p.s] || []).slice();
      while (stack.length) {
        const x = stack.pop();
        if (x === p.t) return true;
        if (seen.has(x)) continue;
        seen.add(x);
        (adj[x] || []).forEach((y) => stack.push(y));
      }
      return false;
    }
    function live() {
      const ps = D.pairs.map((p) => {
        const ks = KINDS.map((k) => k[0]).filter((k) => on[k] && p.k[k]);
        return ks.length ? Object.assign({}, p, {ks, n: ks.reduce((a, k) => a + p.k[k].n, 0)}) : null;
      }).filter(Boolean);
      return reduce ? ps.filter((p) => isUp(p) || !implied(p, ps)) : ps;
    }

    const maxLines = Math.max(...ORDER.map((n) => D.size[n][1]));
    const nameW = 8 * Math.max(...ORDER.map((n) => n.length)) + 12;
    function drawArc() {
      const W = arcbox.clientWidth, H = arcbox.clientHeight, narrow = W < 460;
      if (!W || !H) return;
      const lab = Math.max(narrow ? 0 : 96, nameW), bw = narrow ? 0 : 48, ax = lab + bw + 14, pad = 14;
      root.querySelector(".np-ig-barkey").hidden = !bw;
      const rowH = (H - 2 * pad) / (ORDER.length - 1), y = (n) => pad + pos[n] * rowH;
      const R = W - ax - 10, maxSpan = ORDER.length - 1;
      const state = (p) => (p.s === sel ? "out" : p.t === sel ? "in" : "dim");
      const marker = (c) => `<marker id="np-ig-m-${c}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto"><path class="np-ig-m ${c}" d="M0 0L8 4L0 8z"/></marker>`;
      let s = `<defs>${["out", "in", "dim", "up"].map(marker).join("")}</defs>`;
      s += `<rect class="np-ig-selrow" x="0" y="${y(sel) - rowH / 2}" width="${ax + 6}" height="${rowH}"/>`;
      const z = {dim: 0, in: 1, out: 2};
      live().sort((a, b) => z[state(a)] - z[state(b)]).forEach((p) => {
        const y1 = y(p.s), y2 = y(p.t), span = Math.abs(pos[p.t] - pos[p.s]);
        const rx = Math.max(10, (R * span) / maxSpan), ry = Math.abs(y2 - y1) / 2;
        const st = state(p), up = isUp(p);
        const cls = up ? (st === "dim" ? "up dim" : "up") : st;
        const kind = p.ks.includes("top") ? "top" : p.ks[0];
        const w = Math.min(4.5, 0.8 + Math.log2(p.n) * 0.55);
        s += `<path class="np-ig-a k-${kind} ${cls}" d="M${ax} ${y1}A${rx} ${ry} 0 0 ${y2 > y1 ? 1 : 0} ${ax} ${y2}" stroke-width="${w.toFixed(2)}" stroke-dasharray="${DASH[kind]}" marker-end="url(#np-ig-m-${up && st !== "dim" ? "up" : st})"><title>${esc(`${p.s} → ${p.t}: ${parts(p)}`)}</title></path>`;
      });
      ORDER.forEach((n) => {
        const yy = y(n), me = n === sel;
        s += `<g class="np-ig-node${me ? " sel" : ""}" data-n="${esc(n)}"><rect class="np-ig-hit" x="0" y="${yy - rowH / 2}" width="${ax + 6}" height="${rowH}"/>`;
        s += `<text class="np-ig-name" x="${lab - 8}" y="${yy + 4.5}" text-anchor="end">${esc(n)}</text>`;
        if (bw) s += `<rect class="np-ig-bar" x="${lab}" y="${yy - 3}" width="${Math.max(1, (bw * D.size[n][1]) / maxLines).toFixed(1)}" height="6" rx="1"><title>${esc(`${fmt(D.size[n][1])} lines in ${D.size[n][0]} modules`)}</title></rect>`;
        s += `<circle class="np-ig-dot" cx="${ax}" cy="${yy}" r="${me ? 5 : 3.5}"/></g>`;
      });
      arc.innerHTML = s;
      arc.querySelectorAll("g[data-n]").forEach((g) => g.addEventListener("click", () => select(g.dataset.n)));
    }

    function drawPanel() {
      const ps = live(), d = D.size[sel];
      const row = (p, other) => `<li><button type="button" data-n="${esc(other)}">${isUp(p) ? '<span class="np-ig-up">✕ </span>' : ""}${esc(other)}</button><span>${p.n}</span><small>${where(p)}</small></li>`;
      const out = ps.filter((p) => p.s === sel).sort((a, b) => pos[a.t] - pos[b.t]);
      const inn = ps.filter((p) => p.t === sel).sort((a, b) => pos[a.s] - pos[b.s]);
      const many = (n) => `${n} ${n === 1 ? "layer" : "layers"}`;
      panel.innerHTML =
        `<p class="np-ig-head"><code>${esc(sel)}</code></p><p class="np-ig-muted">Layer ${rank[sel] + 1} of ${ORDER.length} from the bottom; ${fmt(d[1])} lines in ${d[0]} modules.</p>` +
        `<div class="np-ig-lists"><div><p class="np-ig-sub">Imports ${many(out.length)}</p><ul>${out.map((p) => row(p, p.t)).join("") || "<li><small>No layer.</small></li>"}</ul></div>` +
        `<div><p class="np-ig-sub">Imported by ${many(inn.length)}</p><ul>${inn.map((p) => row(p, p.s)).join("") || "<li><small>No layer.</small></li>"}</ul></div></div>`;
      panel.querySelectorAll("button[data-n]").forEach((b) => b.addEventListener("click", () => select(b.dataset.n)));
    }

    function drawMat() {
      const W = matbox.parentElement.clientWidth, n = ORDER.length, lab = Math.max(92, nameW), top = 84;
      if (!W) return;
      const cs = Math.max(15, Math.min(28, Math.floor((W - lab - 44) / n)));
      const w = lab + cs * n + 44, h = top + cs * n + 4;
      matbox.style.width = `${w}px`;
      matbox.style.height = `${h}px`;
      mat.setAttribute("width", w);
      mat.setAttribute("height", h);
      const ps = live(), max = Math.max(2, ...ps.map((p) => p.n));
      let s = `<rect class="np-ig-selrow" x="${lab}" y="${top + pos[sel] * cs}" width="${cs * n}" height="${cs}"/><rect class="np-ig-selrow" x="${lab + pos[sel] * cs}" y="${top}" width="${cs}" height="${cs * n}"/>`;
      ORDER.forEach((name, i) => {
        s += `<rect class="np-ig-diag" x="${lab + i * cs + 1}" y="${top + i * cs + 1}" width="${cs - 2}" height="${cs - 2}"/>`;
        s += `<text class="np-ig-name" x="${lab - 6}" y="${top + i * cs + cs / 2 + 4.5}" text-anchor="end">${esc(name)}</text>`;
        s += `<text class="np-ig-name" transform="translate(${lab + i * cs + cs / 2 + 4},${top - 6}) rotate(-60)">${esc(name)}</text>`;
      });
      ps.forEach((p) => {
        const i = pos[p.s], j = pos[p.t], a = 0.22 + (0.78 * Math.log(p.n)) / Math.log(max);
        const picked = cell && cell.s === p.s && cell.t === p.t;
        s += `<rect class="np-ig-cell${isUp(p) ? " up" : ""}${picked ? " picked" : ""}" data-s="${esc(p.s)}" data-t="${esc(p.t)}" x="${lab + j * cs + 1}" y="${top + i * cs + 1}" width="${cs - 2}" height="${cs - 2}" rx="2" fill-opacity="${a.toFixed(2)}"><title>${esc(`${p.s} → ${p.t}: ${parts(p)}`)}</title></rect>`;
      });
      mat.innerHTML = s;
      mat.querySelectorAll("rect[data-s]").forEach((r) => r.addEventListener("click", () => {
        sel = r.dataset.s;
        pick.value = sel;
        cell = {s: r.dataset.s, t: r.dataset.t};
        render();
      }));
      const p = cell && ps.find((q) => q.s === cell.s && q.t === cell.t);
      root.querySelector(".np-ig-readout").innerHTML = p
        ? `<code>${esc(p.s)}</code> → <code>${esc(p.t)}</code>: ${where(p)}.`
        : `A row refers to the columns it marks, so a mark above the diagonal points down the order. Darker means more import statements and string references. ${ps.length} edges are drawn, ${ps.filter(isUp).length} of them upward; select a cell, or a layer above, to see where they are.`;
    }

    function select(n) {
      sel = n;
      pick.value = n;
      cell = null;
      render();
    }
    function render() {
      drawArc();
      drawPanel();
      drawMat();
    }
    root.querySelectorAll("input[data-kind]").forEach((box) => box.addEventListener("change", () => {
      on[box.dataset.kind] = box.checked;
      render();
    }));
    root.querySelector("input[data-reduce]").addEventListener("change", (e) => {
      reduce = e.target.checked;
      render();
    });
    pick.addEventListener("change", () => select(pick.value));
    const resized = new ResizeObserver(() => {
      drawArc();
      drawMat();
    });
    resized.observe(arcbox);
    resized.observe(matbox.parentElement);
    render();
  }

  function init() {
    document.querySelectorAll(".np-import-graph[data-graph]").forEach(mount);
  }
  if (typeof document$ !== "undefined") document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
