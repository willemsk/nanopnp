/**
 * nanopnp GUI-next v10 — Lockable Depth-2 Physics Tooltips
 */
(function (global) {
  "use strict";

  const GLOSSARY = {
    vrev: {
      title: "Analytic GHK Estimate ≠ FEM E<sub>rev</sub>",
      body: "Activity-corrected <span data-tip='ghk'>GHK estimate</span> (500 mM cis GND / 150 mM trans NaCl) from open-pore t<sup>+</sup>. Differs from full unequal-reservoir FEM E<sub>rev</sub> (FR-48). Account for <span data-tip='ljp'>Ag/AgCl V<sub>LJP</sub></span>.",
    },
    tplus: {
      title: "Cation Transference t<sup>+</sup>",
      body: "Fraction of ionic current carried by Na<sup>+</sup> (I<sub>Na</sub> / I<sub>total</sub>) from axisymmetric <span data-tip='epnp'>ePNP-NS</span>.",
    },
    qeof: {
      title: "Electro-Osmotic Flux Q<sub>EOF</sub>",
      body: "Net axial water volume flow (nm<sup>3</sup>/μs) driven by electrical body force on counter-ions in the <span data-tip='debye'>Debye layer λ<sub>D</sub></span>.",
    },
    tier_fem: {
      title: "Epistemic Tier: FEM · Open-Pore",
      body: "Axisymmetric NGSolve <span data-tip='epnp'>ePNP-NS</span> solve with zero model deviations (<span data-tip='hash'>nanopnp/case/v0.10</span>). Analyte forces are open-pore estimates (FR-55) until blocked-pore FEM runs.",
    },
    debye: {
      title: "Debye Screening Length λ<sub>D</sub>",
      body: "Electrostatic decay length λ<sub>D</sub> = 0.304 / √I (nm) at 298 K. At 150 mM NaCl, λ<sub>D</sub> = 0.78 nm (~47% of ClyA r<sub>min</sub> = 1.65 nm).",
    },
    ghk: {
      title: "Activity-Corrected GHK Equation",
      body: "V<sub>rev</sub> = (RT/F) ln[(P<sub>+</sub>a<sub>cis</sub> + P<sub>−</sub>a<sub>trans</sub>) / (P<sub>+</sub>a<sub>trans</sub> + P<sub>−</sub>a<sub>cis</sub>)], with P<sub>+</sub>/P<sub>−</sub> = t<sup>+</sup>/(1−t<sup>+</sup>) and extended Debye–Hückel γ<sub>±</sub>.",
    },
    ljp: {
      title: "Ag/AgCl Liquid Junction V<sub>LJP</sub>",
      body: "Henderson junction offset from unequal Na<sup>+</sup> (50.1) vs Cl<sup>−</sup> (76.3 S·cm<sup>2</sup>/mol) mobilities in asymmetric salt.",
    },
    epnp: {
      title: "Extended PNP–Navier–Stokes",
      body: "Coupled Poisson–Nernst–Planck + Stokes equations with Borukhov steric packing Φ = Σ N<sub>A</sub> a<sub>i</sub><sup>3</sup> c<sub>i</sub> (PHY-05).",
    },
    hash: {
      title: "Canonical Deep Link (nanopnp/case/v0.10)",
      body: "Content-addressed np://study/clya-... URI referencing exact geometry, PROPKA3 charge map, mesh, and solver manifest.",
    },
  };

  class NestedTooltipManagerV10 {
    constructor() {
      this.card1 = null;
      this.card2 = null;
      this.locked1 = false;
      this.lockTimer = null;
      this._bindGlobal();
    }

    _makeCard(key, depth, x, y) {
      const entry = GLOSSARY[key];
      if (!entry) return null;
      const el = document.createElement("div");
      el.className = "tt-card" + (depth === 2 ? " depth2 locked" : "");
      el.innerHTML = `
        <div class="tt-head">
          <span class="tt-title">${entry.title}</span>
          <span class="tt-state">${depth === 2 ? "Depth 2 · Esc" : "Hold 0.45s / Click"}</span>
        </div>
        <div class="tt-body">${entry.body}</div>
        ${depth === 1 ? '<div class="tt-lock-bar"></div>' : ""}
      `;
      document.body.appendChild(el);
      const w = 296, h = el.offsetHeight || 112;
      const left = Math.max(12, Math.min(window.innerWidth - w - 12, x + 14));
      const top = Math.max(12, Math.min(window.innerHeight - h - 12, y + 12));
      el.style.left = `${left}px`;
      el.style.top = `${top}px`;
      return el;
    }

    closeAll() {
      clearTimeout(this.lockTimer);
      if (this.card1) { this.card1.remove(); this.card1 = null; }
      if (this.card2) { this.card2.remove(); this.card2 = null; }
      this.locked1 = false;
    }

    _lock1() {
      if (!this.card1) return;
      this.locked1 = true;
      this.card1.classList.remove("locking");
      this.card1.classList.add("locked");
      const st = this.card1.querySelector(".tt-state");
      if (st) st.textContent = "Locked · hover links";
    }

    _bindGlobal() {
      document.addEventListener("mouseover", (e) => {
        const tgt = e.target.closest ? e.target.closest("[data-tip]") : null;
        if (!tgt) return;
        const key = tgt.dataset.tip;
        if (!GLOSSARY[key]) return;
        if (this.card1 && this.card1.contains(tgt)) {
          if (!this.locked1) return;
          if (this.card2) { this.card2.remove(); this.card2 = null; }
          const rect = this.card1.getBoundingClientRect();
          this.card2 = this._makeCard(key, 2, rect.left - 308 > 12 ? rect.left - 308 : rect.right + 4, rect.top);
          return;
        }
        if (this.card2 && this.card2.contains(tgt)) return;
        if (this.locked1) return;
        this.closeAll();
        this.card1 = this._makeCard(key, 1, e.clientX, e.clientY);
        requestAnimationFrame(() => { if (this.card1) this.card1.classList.add("locking"); });
        this.lockTimer = setTimeout(() => this._lock1(), 450);
      });

      document.addEventListener("mouseout", (e) => {
        const tgt = e.target.closest ? e.target.closest("[data-tip]") : null;
        if (!tgt) return;
        if (!this.locked1 && this.card1 && !this.card1.contains(e.relatedTarget)) this.closeAll();
      });

      document.addEventListener("mousedown", (e) => {
        const tgt = e.target.closest ? e.target.closest("[data-tip]") : null;
        if (tgt && this.card1 && !this.card1.contains(tgt)) { this._lock1(); return; }
        if (this.locked1) {
          const in1 = this.card1 && this.card1.contains(e.target);
          const in2 = this.card2 && this.card2.contains(e.target);
          if (!in1 && !in2) this.closeAll();
        }
      });

      window.addEventListener("keydown", (e) => { if (e.key === "Escape") this.closeAll(); });
    }
  }

  global.NanopnpV10Tooltips = NestedTooltipManagerV10;
})(window);
