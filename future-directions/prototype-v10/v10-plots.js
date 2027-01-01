/**
 * nanopnp GUI-next v10 — 2D Plots & Tactical Maps (v9.1 Blueprint)
 * - Strict >= 10px font floor across ALL Canvas drawings
 * - Real multi-term sectional flux & Borukhov steric packing Phi on (r, z) cross-section (zero fake boxes!)
 * - Greedy non-overlapping Landscape labels (prevents E11Q / pH 5.0 collision)
 * - Compact Mini-Lens I-V & Preview Transient Timeline I(t) sparklines
 */
(function (global) {
  "use strict";

  function palette(theme) {
    const light = theme === "light";
    return {
      light,
      ink: light ? "#1a1917" : "#eceae4",
      ink2: light ? "#3d3b36" : "#c5c2b9",
      muted: light ? "#646159" : "#9a9890",
      grid: light ? "rgba(26, 25, 23, 0.09)" : "rgba(236, 234, 228, 0.08)",
      axis: light ? "rgba(26, 25, 23, 0.24)" : "rgba(236, 234, 228, 0.22)",
      amber: light ? "#b45309" : "#e2a04f",
      cobalt: light ? "#2563eb" : "#4a8fe7",
      terra: light ? "#c24138" : "#d45b52",
      sage: light ? "#1e7a56" : "#5ea98b",
      cardBg: light ? "rgba(250, 248, 243, 0.92)" : "rgba(18, 19, 24, 0.92)",
    };
  }

  function setupCanvas(canvas) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(40, canvas.clientWidth || 140);
    const h = Math.max(40, canvas.clientHeight || 140);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ctx = canvas.getContext("2d");
    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, w, h);
    return { ctx, w, h };
  }

  // 1. Right Linear Metric Axial Spine: PMF(z) + F_net(z)
  function drawAxialSpine(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const profA = opts.profA;
    const profB = opts.profB || null;
    const dhfrZ = opts.dhfrZ ?? 7.6;
    const padT = 18, padB = 18, padL = 28, padR = 10;
    const pw = w - padL - padR, ph = h - padT - padB;
    const zMin = 2.6, zMax = 12.2;
    const zToY = (z) => padT + ((zMax - z) / (zMax - zMin)) * ph;
    const yToZ = (y) => Math.max(3.2, Math.min(11.8, zMax - ((y - padT) / ph) * (zMax - zMin)));

    if (!profA || !profA.z_nm || !profA.z_nm.length) { ctx.restore(); return { zToY, yToZ, beadX: padL, beadY: padT }; }

    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (const zt of [4, 6, 8, 10, 12]) {
      const y = zToY(zt);
      ctx.strokeStyle = pal.grid; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w - padR, y); ctx.stroke();
      ctx.fillStyle = pal.muted; ctx.textAlign = "right"; ctx.textBaseline = "middle";
      ctx.fillText(`${zt}`, padL - 5, y);
    }

    const pmfVals = [...profA.PMF_kBT, ...(profB ? profB.PMF_kBT : [])].filter(Number.isFinite);
    const fVals = [...profA.F_net_pN, ...(profB ? profB.F_net_pN : [])].filter(Number.isFinite);
    const pmfMin = Math.min(-1, ...pmfVals), pmfMax = Math.max(2, ...pmfVals);
    const fMaxAbs = Math.max(2, ...fVals.map(Math.abs));

    const pmfToX = (v) => padL + ((v - pmfMin) / (pmfMax - pmfMin || 1)) * pw;
    const fToX = (v) => padL + ((v + fMaxAbs) / (2 * fMaxAbs)) * pw;

    const x0 = fToX(0);
    ctx.strokeStyle = pal.axis; ctx.setLineDash([2, 3]);
    ctx.beginPath(); ctx.moveTo(x0, padT); ctx.lineTo(x0, h - padB); ctx.stroke();
    ctx.setLineDash([]);

    const traceCurve = (zs, arr, mapX, color, width, dashed) => {
      ctx.save();
      ctx.strokeStyle = color; ctx.lineWidth = width;
      if (dashed) ctx.setLineDash([4, 3]);
      ctx.beginPath();
      let started = false;
      for (let i = 0; i < zs.length; i++) {
        const z = zs[i], v = arr[i];
        if (!Number.isFinite(v) || z < zMin || z > zMax) continue;
        const x = mapX(v), y = zToY(z);
        if (!started) { ctx.moveTo(x, y); started = true; } else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();
    };

    if (profB) {
      traceCurve(profB.z_nm, profB.F_net_pN, fToX, pal.cobalt, 1.3, true);
      traceCurve(profB.z_nm, profB.PMF_kBT, pmfToX, pal.amber, 1.5, true);
    }
    traceCurve(profA.z_nm, profA.F_net_pN, fToX, pal.cobalt, 1.4, false);
    traceCurve(profA.z_nm, profA.PMF_kBT, pmfToX, pal.amber, 2.0, false);

    const cy = zToY(dhfrZ);
    ctx.strokeStyle = pal.amber; ctx.lineWidth = 1; ctx.setLineDash([2, 2]);
    ctx.beginPath(); ctx.moveTo(padL, cy); ctx.lineTo(w - padR, cy); ctx.stroke();
    ctx.setLineDash([]);

    let curPmf = 0;
    const zs = profA.z_nm;
    for (let i = 0; i < zs.length - 1; i++) {
      if (dhfrZ >= zs[i] && dhfrZ <= zs[i + 1]) {
        const t = (dhfrZ - zs[i]) / (zs[i + 1] - zs[i] || 1);
        curPmf = profA.PMF_kBT[i] * (1 - t) + profA.PMF_kBT[i + 1] * t;
        break;
      }
    }
    const bx = pmfToX(curPmf);
    ctx.beginPath(); ctx.arc(bx, cy, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = pal.amber; ctx.fill();
    ctx.strokeStyle = pal.light ? "#f3f1ec" : "#101114"; ctx.lineWidth = 1.5; ctx.stroke();

    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillStyle = pal.amber; ctx.fillText("PMF", padL, 2);
    ctx.fillStyle = pal.cobalt; ctx.fillText("F_net", padL + 32, 2);
    if (profB) {
      ctx.fillStyle = pal.muted; ctx.textAlign = "right";
      ctx.fillText(opts.bLabel || "B ---", w - padR, 2);
    }

    ctx.restore();
    return { zToY, yToZ, beadX: bx, beadY: cy };
  }

  // 2. Compact clickable I-V sparkline (used in Axial Spine & Compare Mini-Lens)
  function drawMiniIV(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const ptsA = opts.ptsA || [];
    const ptsB = opts.ptsB || null;
    const activeV = opts.activeV ?? 100;
    const pad = { l: 10, r: 10, t: 8, b: 16 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;

    const allI = [...ptsA.map((p) => p.I_pA), ...(ptsB ? ptsB.map((p) => p.I_pA) : []), 180, -180];
    const maxI = Math.max(150, ...allI.map(Math.abs));
    const vx = (v) => pad.l + ((v + 110) / 220) * pw;
    const iy = (I) => pad.t + ((maxI - I) / (2 * maxI)) * ph;

    ctx.strokeStyle = pal.axis; ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, iy(0)); ctx.lineTo(w - pad.r, iy(0));
    ctx.moveTo(vx(0), pad.t); ctx.lineTo(vx(0), h - pad.b);
    ctx.stroke();

    const drawPts = (pts, color, dashed) => {
      ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = 1.5;
      if (dashed) ctx.setLineDash([3, 2]);
      ctx.beginPath();
      pts.forEach((p, i) => (i === 0 ? ctx.moveTo(vx(p.v_mV), iy(p.I_pA)) : ctx.lineTo(vx(p.v_mV), iy(p.I_pA))));
      ctx.stroke(); ctx.restore();
    };
    if (ptsB) drawPts(ptsB, pal.amber, true);
    drawPts(ptsA, pal.cobalt, false);

    const hitNodes = [];
    for (const p of ptsA) {
      if (p.v_mV === 0) continue;
      const x = vx(p.v_mV), y = iy(p.I_pA);
      const isAct = p.v_mV === activeV;
      ctx.beginPath(); ctx.arc(x, y, isAct ? 3.8 : 2.3, 0, Math.PI * 2);
      ctx.fillStyle = isAct ? pal.amber : pal.cobalt; ctx.fill();
      hitNodes.push({ v_mV: p.v_mV, x, y, r: 9 });
    }

    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.muted; ctx.textAlign = "left"; ctx.textBaseline = "bottom";
    ctx.fillText("−100", pad.l, h - 1);
    ctx.textAlign = "right";
    ctx.fillText("+100 mV", w - pad.r, h - 1);
    ctx.restore();
    return hitNodes;
  }

  // 3. Causality Card 1: REAL Computed Multi-Term & Borukhov Steric Field Plate (zero fake z-boxes!)
  function drawCausalityRealTermPlate(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { bundle, termData, termKey } = opts;
    if (!bundle || !termData || !termData.grid) { ctx.restore(); return; }

    const grid = termData.grid;
    const rC = bundle.grid.rCoords, zC = bundle.grid.zCoords;
    const pad = { l: 36, r: 14, t: 10, b: 22 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    const rLim = 5.5, zMin = -4.0, zMax = 14.0;
    const rx = (r) => pad.l + ((r + rLim) / (2 * rLim)) * pw;
    const zy = (z) => pad.t + ((zMax - z) / (zMax - zMin)) * ph;

    // 98th percentile normalization
    const vals = [];
    for (let iz = 0; iz < zC.length; iz++) {
      if (zC[iz] < zMin || zC[iz] > zMax) continue;
      for (let ir = 0; ir < rC.length; ir++) {
        if (rC[ir] > rLim) continue;
        const v = grid[iz][ir];
        if (v != null && Number.isFinite(v)) vals.push(v);
      }
    }
    vals.sort((a, b) => a - b);
    const vmax = Math.max(vals[Math.floor(0.98 * (vals.length - 1))] || 1e-4, 1e-4);

    const nr = rC.length, nz = zC.length;
    const cellW = Math.max(1.5, pw / (nr * 1.4));
    const cellH = Math.max(1.5, ph / (nz * 0.72));
    const rgb = {
      electrostatic: [74, 143, 231],
      migration: [94, 169, 139],
      diffusion: [226, 160, 79],
      steric: [212, 91, 82],
      eof: [62, 162, 164],
    }[termKey] || [226, 160, 79];

    for (let iz = 0; iz < nz; iz++) {
      const z = zC[iz];
      if (z < zMin || z > zMax) continue;
      const y = zy(z);
      for (let ir = 0; ir < nr; ir++) {
        const r = rC[ir];
        if (r > rLim) continue;
        const v = grid[iz][ir];
        if (v == null || !Number.isFinite(v)) continue;
        const t = Math.min(1, Math.max(0, v / vmax));
        ctx.fillStyle = `rgba(${rgb[0]}, ${rgb[1]}, ${rgb[2]}, ${0.06 + Math.pow(t, 0.72) * 0.88})`;
        ctx.fillRect(rx(r) - cellW * 0.5, y - cellH * 0.5, cellW + 0.8, cellH + 0.8);
        if (ir > 0) ctx.fillRect(rx(-r) - cellW * 0.5, y - cellH * 0.5, cellW + 0.8, cellH + 0.8);
      }
    }

    // Pore outline
    const poly = bundle.geometry.porePolygon || [];
    if (poly.length > 2) {
      ctx.strokeStyle = pal.ink2; ctx.lineWidth = 1.2;
      for (const sgn of [1, -1]) {
        ctx.beginPath();
        poly.forEach((pt, i) => { const x = rx(sgn * pt[0]), y = zy(pt[1]); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); });
        ctx.stroke();
      }
    }

    // Live peak caption pill computed from the real field!
    const cap = `${termData.label} · peak ${termData.maxVal.toFixed(termData.maxVal < 1 ? 3 : 1)} ${termData.unit} @ z=${termData.peakZ.toFixed(1)} nm`;
    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    const tw = Math.min(pw - 8, ctx.measureText(cap).width + 12);
    ctx.fillStyle = pal.cardBg;
    ctx.fillRect(pad.l + 4, pad.t + 4, tw, 18);
    ctx.fillStyle = pal.ink; ctx.textAlign = "left"; ctx.textBaseline = "middle";
    ctx.fillText(cap, pad.l + 10, pad.t + 13, pw - 16);

    ctx.fillStyle = pal.muted; ctx.textAlign = "right"; ctx.textBaseline = "middle";
    for (const zt of [-2, 0, 4, 8, 12]) ctx.fillText(`${zt}`, pad.l - 5, zy(zt));
    ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillText("r (nm) — real FEM field magnitude", pad.l + pw * 0.5, h - 2);
    ctx.restore();
  }

  // 4. Causality Card 2: Rig Validation I-V + Oligomer Bands + User Clampfit CSV
  function drawCausalityIVRig(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { bundle, variantId, compareVariantId, activeV, clampfitPts } = opts;
    if (!bundle) { ctx.restore(); return; }

    const pad = { l: 42, r: 12, t: 14, b: 24 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    const vx = (v) => pad.l + ((v + 110) / 220) * pw;
    const maxI = 280;
    const iy = (I) => pad.t + ((maxI - I) / (2 * maxI)) * ph;

    const bandColors = [
      pal.light ? "rgba(37, 99, 235, 0.08)" : "rgba(74, 143, 231, 0.09)",
      pal.light ? "rgba(30, 122, 86, 0.07)" : "rgba(94, 169, 139, 0.08)",
      pal.light ? "rgba(180, 83, 9, 0.07)" : "rgba(226, 160, 79, 0.08)",
    ];
    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    bundle.oligomerBands.forEach((b, idx) => {
      const g = b.G_nS, gLo = g * 0.94, gHi = g * 1.06;
      ctx.fillStyle = bandColors[idx % bandColors.length];
      ctx.beginPath();
      ctx.moveTo(vx(-100), iy(-100 * gLo)); ctx.lineTo(vx(100), iy(100 * gLo / b.R));
      ctx.lineTo(vx(100), iy(100 * gHi / b.R)); ctx.lineTo(vx(-100), iy(-100 * gHi));
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = pal.muted; ctx.textAlign = "right"; ctx.textBaseline = "middle";
      ctx.fillText(b.name.split(" ")[0], vx(102), iy(100 * g / b.R));
    });

    ctx.strokeStyle = pal.axis; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(pad.l, iy(0)); ctx.lineTo(w - pad.r, iy(0)); ctx.moveTo(vx(0), pad.t); ctx.lineTo(vx(0), h - pad.b); ctx.stroke();

    const expPts = clampfitPts && clampfitPts.length ? clampfitPts : bundle.clampfitIV;
    ctx.fillStyle = pal.sage;
    for (const pt of expPts) {
      ctx.beginPath(); ctx.arc(vx(pt.v_mV), iy(pt.I_pA), 3.4, 0, Math.PI * 2); ctx.fill();
    }

    const ptsA = bundle.getIVPointsWithOrigin(variantId);
    ctx.strokeStyle = pal.cobalt; ctx.lineWidth = 2;
    ctx.beginPath();
    ptsA.forEach((p, i) => (i === 0 ? ctx.moveTo(vx(p.v_mV), iy(p.I_pA)) : ctx.lineTo(vx(p.v_mV), iy(p.I_pA))));
    ctx.stroke();
    for (const p of ptsA) {
      ctx.beginPath(); ctx.arc(vx(p.v_mV), iy(p.I_pA), p.v_mV === activeV ? 4.5 : 2.8, 0, Math.PI * 2);
      ctx.fillStyle = p.v_mV === activeV ? pal.amber : pal.cobalt; ctx.fill();
    }

    if (compareVariantId) {
      const ptsB = bundle.getIVPointsWithOrigin(compareVariantId);
      ctx.save(); ctx.strokeStyle = pal.amber; ctx.lineWidth = 1.6; ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ptsB.forEach((p, i) => (i === 0 ? ctx.moveTo(vx(p.v_mV), iy(p.I_pA)) : ctx.lineTo(vx(p.v_mV), iy(p.I_pA))));
      ctx.stroke(); ctx.restore();
    }

    ctx.fillStyle = pal.muted; ctx.textAlign = "right"; ctx.textBaseline = "middle";
    for (const it of [-200, -100, 0, 100, 200]) ctx.fillText(`${it}`, pad.l - 5, iy(it));
    ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    for (const vt of [-100, -50, 0, 50, 100]) ctx.fillText(`${vt}`, vx(vt), h - 3);
    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillStyle = pal.sage; ctx.fillText(clampfitPts?.length ? "● User CSV" : "● Clampfit WT", pad.l + 4, pad.t + 2);
    ctx.fillStyle = pal.cobalt; ctx.fillText(`— FEM ${variantId}`, pad.l + 96, pad.t + 2);
    ctx.restore();
  }

  // 5. Causality Card 3: Forces + PMF(z)
  function drawCausalityForces(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { prof, dhfrZ } = opts;
    if (!prof || !prof.z_nm || !prof.z_nm.length) { ctx.restore(); return; }

    const pad = { l: 38, r: 34, t: 14, b: 22 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    const zs = prof.z_nm, zMin = zs[0], zMax = zs[zs.length - 1];
    const zx = (z) => pad.l + ((z - zMin) / (zMax - zMin || 1)) * pw;
    const fMax = Math.max(4, ...prof.F_EP_pN.map(Math.abs), ...prof.F_EOF_pN.map(Math.abs), ...prof.F_net_pN.map(Math.abs));
    const fy = (f) => pad.t + ((fMax - f) / (2 * fMax)) * ph;
    const pmfMin = Math.min(-2, ...prof.PMF_kBT), pmfMax = Math.max(2, ...prof.PMF_kBT);
    const py = (p) => pad.t + ((pmfMax - p) / (pmfMax - pmfMin || 1)) * ph;

    ctx.strokeStyle = pal.axis; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(pad.l, fy(0)); ctx.lineTo(w - pad.r, fy(0)); ctx.stroke();

    const line = (arr, mapY, col, lw, dash) => {
      ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      zs.forEach((z, i) => (i === 0 ? ctx.moveTo(zx(z), mapY(arr[i])) : ctx.lineTo(zx(z), mapY(arr[i]))));
      ctx.stroke(); ctx.restore();
    };
    line(prof.F_EP_pN, fy, pal.cobalt, 1.3, [3, 2]);
    line(prof.F_EOF_pN, fy, pal.sage, 1.3, [3, 2]);
    line(prof.F_net_pN, fy, pal.ink, 1.9, null);
    line(prof.PMF_kBT, py, pal.amber, 2.0, null);

    const cx = zx(dhfrZ);
    ctx.strokeStyle = pal.amber; ctx.lineWidth = 1; ctx.setLineDash([2, 2]);
    ctx.beginPath(); ctx.moveTo(cx, pad.t); ctx.lineTo(cx, h - pad.b); ctx.stroke(); ctx.setLineDash([]);

    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.muted; ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText(`+${fMax.toFixed(0)}`, pad.l - 4, pad.t + 4);
    ctx.fillText("0 pN", pad.l - 4, fy(0));
    ctx.fillText(`-${fMax.toFixed(0)}`, pad.l - 4, h - pad.b - 2);
    ctx.fillStyle = pal.amber; ctx.textAlign = "left";
    ctx.fillText(`${pmfMax.toFixed(0)}`, w - pad.r + 4, pad.t + 4);
    ctx.fillText(`${pmfMin.toFixed(0)}`, w - pad.r + 4, h - pad.b - 2);
    ctx.fillStyle = pal.muted; ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillText("z (nm) — F_net (ink) · F_EP · F_EOF · PMF (amber)", pad.l + pw * 0.5, h - 2);
    ctx.restore();
  }

  // 6. Causality Card 4: Charge Leverage vs Factual <4.0 A Inter-Chain Contacts
  function drawResidueSafetyMatrix(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { residues, hoverResid } = opts;
    if (!residues) { ctx.restore(); return []; }

    const pad = { l: 44, r: 16, t: 16, b: 28 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    const rx = (risk) => pad.l + risk * pw;
    const sy = (sens) => pad.t + (1 - sens) * ph;

    ctx.fillStyle = pal.light ? "rgba(30, 122, 86, 0.10)" : "rgba(94, 169, 139, 0.11)";
    ctx.fillRect(pad.l, pad.t, pw * 0.25, ph * 0.50);
    ctx.strokeStyle = pal.sage; ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
    ctx.strokeRect(pad.l, pad.t, pw * 0.25, ph * 0.50); ctx.setLineDash([]);

    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.sage; ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText("0 CONTACTS <4Å · HIGH ∂EOF/∂q", pad.l + 5, pad.t + 4);

    ctx.strokeStyle = pal.grid; ctx.lineWidth = 1;
    for (const v of [0.25, 0.5, 0.75]) {
      ctx.beginPath(); ctx.moveTo(rx(v), pad.t); ctx.lineTo(rx(v), h - pad.b); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(pad.l, sy(v)); ctx.lineTo(w - pad.r, sy(v)); ctx.stroke();
    }
    ctx.strokeStyle = pal.axis; ctx.strokeRect(pad.l, pad.t, pw, ph);

    const keyList = residues.keyOrder.map((id) => residues.get(id)).filter(Boolean);
    const hits = [], labeled = new Set([18, 11, 21, 32, 64, 292]);

    for (const r of keyList) {
      const x = rx(Math.min(1, Math.max(0, r.interface_risk || 0)));
      const y = sy(Math.min(1, Math.max(0, r.dEOF_dq || 0)));
      const isHov = r.resid === hoverResid, isSweet = r.resid === 18;
      const col = r.interface_risk >= 0.4 ? pal.terra : r.dEOF_dq >= 0.5 ? pal.sage : pal.cobalt;
      ctx.beginPath(); ctx.arc(x, y, isHov || isSweet ? 5.5 : 3.8, 0, Math.PI * 2);
      ctx.fillStyle = col; ctx.fill();
      if (isSweet || isHov) { ctx.strokeStyle = pal.ink; ctx.lineWidth = 1.4; ctx.stroke(); }
      if (labeled.has(r.resid) || isHov) {
        ctx.fillStyle = isSweet ? pal.sage : pal.ink;
        ctx.textAlign = x > w - 74 ? "right" : "left"; ctx.textBaseline = "middle";
        ctx.fillText(r.label, x > w - 74 ? x - 8 : x + 8, y);
      }
      hits.push({ resid: r.resid, label: r.label, x, y, r: 10 });
    }

    ctx.fillStyle = pal.muted; ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillText("2WCD Inter-Chain Contact Density (ΔΔG unmeasured) — Click ring → Lens", pad.l + pw * 0.5, h - 3);
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText("100%", pad.l - 5, pad.t + 4); ctx.fillText("50%", pad.l - 5, sy(0.5)); ctx.fillText("0%", pad.l - 5, h - pad.b);
    ctx.restore();
    return hits;
  }

  // 7. Landscape Map with greedy collision-free labels (prevents E11Q / pH 5.0 touch!)
  function drawLandscapeMap(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { bundle, voltage_mV, activeId, compareId, hoverId, ghosts, ghostEval, dragState } = opts;
    if (!bundle) { ctx.restore(); return []; }

    const pad = { l: 64, r: 34, t: 28, b: 42 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;

    const nodes = bundle.variants.map((v) => {
      const run = bundle.getRun(v.id, voltage_mV);
      return { id: v.id, label: v.shortLabel, vRev: run.scalars.V_rev_500_150_mV, qEof: run.scalars.Q_EOF, isGhost: false };
    });
    if (ghosts && ghosts.length && ghostEval) {
      nodes.push({ id: "GHOST", label: `Ghost (${ghosts.map((g) => g.code).join("+")})`, vRev: ghostEval.pred_Vrev, qEof: ghostEval.pred_QEOF, isGhost: true });
    }

    const vMin = -14, vMax = 18;
    const qAbs = Math.max(40, ...nodes.map((n) => Math.abs(n.qEof))) * 1.28;
    const vx = (v) => pad.l + ((v - vMin) / (vMax - vMin)) * pw;
    const qy = (q) => pad.t + ((qAbs - q) / (2 * qAbs)) * ph;

    const x0 = vx(0), y0 = qy(0);
    ctx.strokeStyle = pal.axis; ctx.lineWidth = 1.2; ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(x0, pad.t); ctx.lineTo(x0, h - pad.b); ctx.moveTo(pad.l, y0); ctx.lineTo(w - pad.r, y0); ctx.stroke(); ctx.setLineDash([]);

    ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.muted;
    ctx.textAlign = "left"; ctx.textBaseline = "top"; ctx.fillText("ANION-SELECTIVE · ↑ cis EOF", pad.l + 8, pad.t + 6);
    ctx.textAlign = "right"; ctx.fillText("CATION-SELECTIVE · ↑ cis EOF", w - pad.r - 8, pad.t + 6);
    ctx.textAlign = "left"; ctx.textBaseline = "bottom"; ctx.fillText("ANION-SELECTIVE · ↓ trans EOF (Capture)", pad.l + 8, h - pad.b - 6);
    ctx.textAlign = "right"; ctx.fillText("CATION-SELECTIVE · ↓ trans EOF", w - pad.r - 8, h - pad.b - 6);

    const byId = new Map(nodes.map((n) => [n.id, n]));
    const drawTraj = (ids, col, dash) => {
      const pts = ids.map((id) => byId.get(id)).filter(Boolean);
      if (pts.length < 2) return;
      ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 1.8;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      pts.forEach((n, i) => (i === 0 ? ctx.moveTo(vx(n.vRev), qy(n.qEof)) : ctx.lineTo(vx(n.vRev), qy(n.qEof))));
      ctx.stroke(); ctx.restore();
    };
    drawTraj(["WT", "E18Q", "E18K"], pal.amber, null);
    drawTraj(["WT", "E11Q", "E11Q_E18Q"], pal.cobalt, [4, 3]);
    if (byId.has("GHOST")) drawTraj(["WT", "GHOST"], pal.amber, [5, 4]);

    if (dragState && dragState.fromId) {
      const fn = byId.get(dragState.fromId);
      if (fn) {
        ctx.save(); ctx.strokeStyle = pal.amber; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
        ctx.beginPath(); ctx.moveTo(vx(fn.vRev), qy(fn.qEof)); ctx.lineTo(dragState.x, dragState.y); ctx.stroke(); ctx.restore();
      }
    }

    // Greedy bounding-box collision solver for node labels
    const hits = [], placedRects = [];
    const overlaps = (r) => placedRects.some((p) => !(r.x + r.w < p.x - 4 || r.x > p.x + p.w + 4 || r.y + r.h < p.y - 4 || r.y > p.y + p.h + 4));

    ctx.font = "600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (const n of nodes) {
      const x = vx(n.vRev), y = qy(n.qEof);
      const isAct = n.id === activeId, isCmp = n.id === compareId, isHov = n.id === hoverId;
      const rad = isAct || isCmp || isHov ? 8.5 : 6.5;

      if (isAct || isCmp) {
        ctx.beginPath(); ctx.arc(x, y, rad + 5, 0, Math.PI * 2);
        ctx.strokeStyle = isCmp ? pal.amber : pal.cobalt; ctx.lineWidth = 1.6; ctx.stroke();
      }
      ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2);
      ctx.fillStyle = n.isGhost ? pal.amber : (n.vRev >= 0 ? pal.cobalt : pal.terra);
      ctx.fill(); ctx.strokeStyle = pal.ink; ctx.lineWidth = 1.4; ctx.stroke();

      const txt = `${n.label} (${n.vRev >= 0 ? "+" : ""}${n.vRev.toFixed(1)} mV)`;
      const tw = ctx.measureText(txt).width + 10, th = 19;
      const candidates = [
        { x: x - tw * 0.5, y: y - 28 },
        { x: x - tw * 0.5, y: y + 12 },
        { x: x + 14, y: y - th * 0.5 },
        { x: x - tw - 14, y: y - th * 0.5 },
        { x: x + 14, y: y - 26 },
        { x: x - tw - 14, y: y + 12 },
      ];
      let best = candidates[0];
      for (const c of candidates) {
        const clamped = { x: Math.max(pad.l + 4, Math.min(w - pad.r - tw - 4, c.x)), y: Math.max(pad.t + 4, Math.min(h - pad.b - th - 4, c.y)), w: tw, h: th };
        if (!overlaps(clamped)) { best = clamped; break; }
      }
      placedRects.push(best);

      ctx.fillStyle = pal.cardBg; ctx.fillRect(best.x, best.y, tw, th);
      ctx.strokeStyle = pal.grid; ctx.lineWidth = 1; ctx.strokeRect(best.x, best.y, tw, th);
      ctx.fillStyle = pal.ink; ctx.textAlign = "left"; ctx.textBaseline = "middle";
      ctx.fillText(txt, best.x + 5, best.y + th * 0.5);

      hits.push({ id: n.id, x, y, r: 16, isGhost: n.isGhost });
    }

    ctx.fillStyle = pal.ink2; ctx.font = "500 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillText("Analytic GHK Estimate V_rev (mV, 500/150 mM NaCl · ≠ FEM E_rev)", pad.l + pw * 0.5, h - 8);
    ctx.save(); ctx.translate(16, pad.t + ph * 0.5); ctx.rotate(-Math.PI / 2);
    ctx.textAlign = "center"; ctx.textBaseline = "top";
    ctx.fillText("Electro-Osmotic Flux Q_EOF (nm³/μs)", 0, 0); ctx.restore();
    ctx.restore();
    return hits;
  }

  // 8. Preview v2.0 Transient Timeline I(t) Sparkline
  function drawTransientSparkline(canvas, opts) {
    const { ctx, w, h } = setupCanvas(canvas);
    const pal = palette(opts.theme);
    const { run, t_us, sampleFn } = opts;
    const pad = { l: 8, r: 8, t: 6, b: 6 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    const pts = [];
    for (let t = 0; t <= 500; t += 10) pts.push(sampleFn(run, t));
    const vals = pts.map((p) => p.I_total_pA);
    const vmin = Math.min(0, ...vals), vmax = Math.max(10, ...vals);
    const tx = (t) => pad.l + (t / 500) * pw;
    const iy = (v) => pad.t + ((vmax - v) / (vmax - vmin || 1)) * ph;

    ctx.strokeStyle = pal.amber; ctx.lineWidth = 1.6;
    ctx.beginPath();
    pts.forEach((p, i) => (i === 0 ? ctx.moveTo(tx(p.t_us), iy(p.I_total_pA)) : ctx.lineTo(tx(p.t_us), iy(p.I_total_pA))));
    ctx.stroke();

    const cur = sampleFn(run, t_us);
    const cx = tx(t_us), cy = iy(cur.I_total_pA);
    ctx.strokeStyle = pal.ink2; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(cx, pad.t); ctx.lineTo(cx, h - pad.b); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, 3.5, 0, Math.PI * 2); ctx.fillStyle = pal.amber; ctx.fill();
    ctx.restore();
  }

  global.NanopnpV10Plots = {
    drawAxialSpine,
    drawMiniIV,
    drawCausalityRealTermPlate,
    drawCausalityIVRig,
    drawCausalityForces,
    drawResidueSafetyMatrix,
    drawLandscapeMap,
    drawTransientSparkline,
  };
})(window);
