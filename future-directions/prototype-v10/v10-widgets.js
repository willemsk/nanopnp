/**
 * nanopnp GUI-next v10 — Detachable Frosted-Glass Mini-Widget Manager
 * Supports Compare Mini-Lens & Solver Outliner: drag, 16px magnetic edge-snap,
 * collapse-to-pill, and localStorage persistence (nanopnp_v10_widgets).
 */
(function (global) {
  "use strict";

  const STORAGE_KEY = "nanopnp_v10_widgets";
  const SNAP = 16;

  class WidgetManagerV10 {
    constructor(defs) {
      this.defs = defs || {};
      this.state = this._load();
      this._initAll();
    }

    _load() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) return JSON.parse(raw);
      } catch (_) {}
      const init = {};
      for (const [id, d] of Object.entries(this.defs)) {
        init[id] = { x: d.x, y: d.y, open: Boolean(d.open), collapsed: false };
      }
      return init;
    }

    _save() {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state)); } catch (_) {}
    }

    _clamp(el, x, y) {
      const w = el.offsetWidth || 240, h = el.offsetHeight || 120;
      const vw = window.innerWidth, vh = window.innerHeight;
      let cx = Math.max(12, Math.min(vw - w - 12, x));
      let cy = Math.max(48, Math.min(vh - h - 80, y));
      if (Math.abs(cx - 14) < SNAP) cx = 14;
      if (Math.abs(vw - (cx + w) - 14) < SNAP) cx = vw - w - 14;
      if (Math.abs(cy - 52) < SNAP) cy = 52;
      return { x: Math.round(cx), y: Math.round(cy) };
    }

    _apply(id) {
      const el = document.getElementById(id);
      const st = this.state[id];
      if (!el || !st) return;
      el.classList.toggle("open", Boolean(st.open));
      el.classList.toggle("collapsed", Boolean(st.collapsed));
      el.style.left = `${st.x}px`;
      el.style.top = `${st.y}px`;
      const btn = el.querySelector("[data-w-collapse]");
      if (btn) btn.textContent = st.collapsed ? "+" : "−";
    }

    toggle(id, forceOpen) {
      const st = this.state[id];
      if (!st) return false;
      st.open = forceOpen != null ? Boolean(forceOpen) : !st.open;
      this._apply(id);
      this._save();
      return st.open;
    }

    isOpen(id) { return Boolean(this.state[id]?.open); }

    _initAll() {
      for (const id of Object.keys(this.defs)) {
        const el = document.getElementById(id);
        if (!el) continue;
        this._apply(id);
        const grip = el.querySelector("[data-w-grip]");
        if (grip) {
          let drag = false, ox = 0, oy = 0;
          grip.addEventListener("mousedown", (e) => {
            if (e.target.closest("button")) return;
            drag = true;
            const r = el.getBoundingClientRect();
            ox = e.clientX - r.left; oy = e.clientY - r.top;
            e.preventDefault();
          });
          window.addEventListener("mousemove", (e) => {
            if (!drag) return;
            const pos = this._clamp(el, e.clientX - ox, e.clientY - oy);
            this.state[id].x = pos.x;
            this.state[id].y = pos.y;
            el.style.left = `${pos.x}px`;
            el.style.top = `${pos.y}px`;
          });
          window.addEventListener("mouseup", () => {
            if (!drag) return;
            drag = false;
            this._save();
          });
        }
        const colBtn = el.querySelector("[data-w-collapse]");
        if (colBtn) {
          colBtn.addEventListener("click", () => {
            this.state[id].collapsed = !this.state[id].collapsed;
            this._apply(id);
            this._save();
          });
        }
        const closeBtn = el.querySelector("[data-w-close]");
        if (closeBtn) {
          closeBtn.addEventListener("click", () => {
            this.state[id].open = false;
            this._apply(id);
            this._save();
            window.dispatchEvent(new CustomEvent("v10-widget-changed", { detail: { id, open: false } }));
          });
        }
      }
    }
  }

  global.NanopnpV10Widgets = WidgetManagerV10;
})(window);
