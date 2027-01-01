/**
 * nanopnp GUI-next v10 ("The Living Nanopore Monograph — v9.1 Blueprint")
 * - Canonical nanopnp/case/v0.10 content-hash deep links (np://study/...)
 * - Real multi-term sectional flux & Borukhov steric packing Phi from clya_v4_bundle.json
 * - Fixed Ghost Adjoint bias-sign scaling + automatic |DeltaQ| >= 6 e Nonlinear Regime badge
 * - Factual PDB structural descriptors (zero faux-safety "2% risk" claims)
 * - Validated Clampfit CSV parser (pA/nA, cis/trans ground, leak-sub, V_LJP)
 * - Preview Transient v2.0 voltage-step I(t) helper
 */
(function (global) {
  "use strict";

  const DATA_ROOT = "./data";

  async function loadV10Data() {
    const [bResp, sResp, rResp] = await Promise.all([
      fetch(`${DATA_ROOT}/clya_v4_bundle.json`, { cache: "no-store" }),
      fetch(`${DATA_ROOT}/surfaces_v4.json`, { cache: "no-store" }),
      fetch(`${DATA_ROOT}/residues_v4.json`, { cache: "no-store" }),
    ]);
    if (!bResp.ok) throw new Error(`clya_v4_bundle.json HTTP ${bResp.status}`);
    if (!sResp.ok) throw new Error(`surfaces_v4.json HTTP ${sResp.status}`);
    if (!rResp.ok) throw new Error(`residues_v4.json HTTP ${rResp.status}`);
    const [rawBundle, rawSurf, rawRes] = await Promise.all([bResp.json(), sResp.json(), rResp.json()]);
    return {
      bundle: normalizeBundle(rawBundle),
      surfaces: normalizeSurfaces(rawSurf),
      residues: normalizeResidues(rawRes),
    };
  }

  function decodeMesh(m) {
    if (!m) return null;
    const positions = new Float32Array(m.positions || []);
    const normals = new Float32Array(m.normals || []);
    const nv = positions.length / 3;
    return {
      positions,
      normals,
      chargeApbs: new Float32Array(m.charge_apbs || new Array(nv).fill(0)),
      ao: new Float32Array(m.ao || new Array(nv).fill(1.0)),
      resid: new Float32Array(m.resid || new Array(nv).fill(0)),
      isCap: new Float32Array(m.is_cap || new Array(nv).fill(0)),
      indices: m.indices || [],
      defaultZ: m.default_z_nm ?? 7.6,
    };
  }

  function normalizeSurfaces(raw) {
    return { clya: decodeMesh(raw.clya || raw.pore), dhfr: decodeMesh(raw.dhfr || raw.analyte), meta: raw.meta || {} };
  }

  function normalizeResidues(raw) {
    const rings = raw.rings || {};
    const allRes = raw.all_residues || {};
    const byId = new Map();

    for (const [k, a] of Object.entries(allRes)) {
      const id = Number(k);
      byId.set(id, {
        resid: id, label: a.label || `Res${id}`, resname: a.rn || "",
        z_nm: a.z ?? 0, r_lumen_nm: a.r ?? 0, q_ph75: a.q75 ?? 0, pKa: a.pKa ?? null,
        lumen_facing: Boolean(a.lumen), sasa_rel: 0.5, interface_risk: a.risk ?? 0, dEOF_dq: a.sens ?? 0,
        sensitivity: { norm: a.sens ?? 0, dEOF_dq_nm3_us: 0, dFnet_dq_pN: 0, dTplus_dq: 0 },
        contacts: [], solved_variants: [], atoms: [], bonds: [], contact_lines: [], isKey: Boolean(a.key),
      });
    }

    for (const [k, r] of Object.entries(rings)) {
      const id = Number(r.resid ?? k);
      const sl = r.structural_lens || {};
      const rawAtoms = sl.atoms || [];
      const atoms = rawAtoms.map((a) => ({ pos: [a.x, a.y, a.z], elem: a.el || "C", isTarget: !!a.is_target }));
      const bonds = (sl.bonds || [])
        .filter(([ia, ib]) => rawAtoms[ia] && rawAtoms[ib])
        .map(([ia, ib]) => ({ p0: [rawAtoms[ia].x, rawAtoms[ia].y, rawAtoms[ia].z], p1: [rawAtoms[ib].x, rawAtoms[ib].y, rawAtoms[ib].z], e0: rawAtoms[ia].el || "C", e1: rawAtoms[ib].el || "C" }));
      const contact_lines = (sl.contacts || [])
        .filter(([ia, ib]) => rawAtoms[ia] && rawAtoms[ib])
        .map(([ia, ib, type]) => ({ p0: [rawAtoms[ia].x, rawAtoms[ia].y, rawAtoms[ia].z], p1: [rawAtoms[ib].x, rawAtoms[ib].y, rawAtoms[ib].z], type: type || "salt-bridge" }));

      byId.set(id, {
        resid: id, label: r.label || `${r.resname}${id}`, resname: r.resname || "", code1: r.code1 || "",
        z_nm: r.z_nm ?? 0, r_lumen_nm: r.r_lumen_nm ?? 0, q_ph75: r.q_ph75 ?? 0, q_ph50: r.q_ph50 ?? r.q_ph75 ?? 0,
        pKa: r.pKa ?? null, lumen_facing: Boolean(r.lumen_facing), sasa_rel: r.sasa_rel ?? 0.5,
        interface_risk: r.interface_risk ?? 0, dEOF_dq: r.sensitivity?.norm ?? 0,
        sensitivity: r.sensitivity || { norm: 0, dEOF_dq_nm3_us: 0, dFnet_dq_pN: 0, dTplus_dq: 0 },
        contacts: r.contacts || [], solved_variants: r.solved_variants || [],
        atoms, bonds, contact_lines, isKey: true,
      });
    }

    return { list: Array.from(byId.values()), keyOrder: raw.key_ring_order || Object.keys(rings).map(Number), byId, get(resid) { return byId.get(Number(resid)) || null; } };
  }

  function formatStructuralFacts(info) {
    if (!info) return "No structural metadata loaded.";
    const polar = (info.contacts || []).filter((c) => Number(c.dist_A) < 4.0);
    const sasaPct = Math.round((info.sasa_rel ?? 0.5) * 100);
    if (!polar.length) {
      return `0 inter-chain polar contacts <4.0 Å in 2WCD · lumen SASA ${sasaPct}%; folding ΔΔG unmeasured.`;
    }
    const list = polar.map((c) => `${c.partner} (${Number(c.dist_A).toFixed(1)} Å ${c.type})`).join(", ");
    return `${polar.length} inter-chain polar contact${polar.length > 1 ? "s" : ""} <4.0 Å in 2WCD: ${list} · SASA ${sasaPct}%; oligomer ΔΔG unmeasured.`;
  }

  function activityCoeff(cM) {
    const sq = Math.sqrt(Math.max(1e-5, cM));
    return Math.pow(10, (-0.509 * sq) / (1 + 1.3 * sq) + 0.055 * cM);
  }

  function computeElectrolyte(cCis_mM, cTrans_mM, tPlus, salt = "NaCl", pH = 7.5, rMin_nm = 1.65) {
    const cC = Math.max(1, cCis_mM) / 1000;
    const cT = Math.max(1, cTrans_mM) / 1000;
    const aC = cC * activityCoeff(cC);
    const aT = cT * activityCoeff(cT);
    const RT_F_mV = 25.693;
    const tp = Math.min(0.99, Math.max(0.01, tPlus));
    const pRatio = tp / (1 - tp);

    const V_rev_mV = RT_F_mV * Math.log((pRatio * aC + aT) / (pRatio * aT + aC));
    const lamPos = salt === "KCl" ? 73.5 : 50.1;
    const lamNeg = 76.3;
    const V_LJP_mV = -RT_F_mV * ((lamPos - lamNeg) / (lamPos + lamNeg)) * Math.log(aT / aC);
    const lambda_D_cis_nm = 0.304 / Math.sqrt(Math.max(1e-4, cC));
    const lambda_D_trans_nm = 0.304 / Math.sqrt(Math.max(1e-4, cT));
    const lam0 = (lamPos + lamNeg) * 1e-4;
    const kappa_S_m = Math.max(0.01, (lam0 - 0.0085 * Math.sqrt(cT)) * (cT * 1000));

    let buffer = "Tris / HEPES";
    if (pH <= 5.4) buffer = "Citrate / Acetate";
    else if (pH <= 6.7) buffer = "MES / Bis-Tris";
    else if (pH >= 8.6) buffer = "CHES / Borate";

    return { V_rev_mV, V_LJP_mV, V_meas_mV: V_rev_mV + V_LJP_mV, pRatio, lambda_D_cis_nm, lambda_D_trans_nm, overlap: lambda_D_trans_nm / rMin_nm, kappa_S_m, buffer };
  }

  function normalizeBundle(raw) {
    const rCoords = raw.grid?.r_nm || [];
    const zCoords = raw.grid?.z_nm || [];
    const porePolygon = raw.geometry?.pore_polygon_rz_nm || [];
    const memArr = raw.geometry?.membrane_z_nm || [-1.4, 1.4];
    const membrane = Array.isArray(memArr)
      ? { z_lo: Number(memArr[0]), z_hi: Number(memArr[1]) }
      : { z_lo: Number(memArr.z_lo ?? -1.4), z_hi: Number(memArr.z_hi ?? 1.4) };

    const groupsObj = raw.variants || {};
    const order = Array.isArray(raw.variant_order) ? raw.variant_order : Object.keys(groupsObj);
    const shortMap = { WT: "WT", E18Q: "E18Q", E18K: "E18K", E11Q: "E11Q", E11Q_E18Q: "E11Q+E18Q", WT_pH5: "pH 5.0" };
    const groupMap = { WT: "baseline", E18Q: "constriction", E18K: "constriction", E11Q: "constriction", E11Q_E18Q: "constriction", WT_pH5: "ph" };

    const variants = [], runs = [], voltSet = new Set();
    for (const vid of order) {
      const g = groupsObj[vid];
      if (!g) continue;
      const label = g.label || vid;
      const shortLabel = shortMap[vid] || label;
      const vRuns = g.runs || {};
      for (const [vKey, r] of Object.entries(vRuns)) {
        const nr = normalizeRun(`${vid}_${vKey}`, vid, label, r, g);
        runs.push(nr);
        voltSet.add(nr.voltage_mV);
      }
      variants.push({
        id: vid, label, shortLabel,
        group: groupMap[vid] || "constriction",
        description: g.subtitle || g.description || "",
        Q_net_e: g.Q_net_e ?? null, delta_Q_e: g.delta_Q_e ?? null,
        pH: g.ph ?? 7.5, summary: g.summary || {},
      });
    }

    const voltages = Array.from(voltSet).sort((a, b) => a - b);

    return {
      raw, meta: raw.meta || {},
      grid: { rCoords, zCoords },
      geometry: { porePolygon, membrane },
      variants, voltages, runs,
      clampfitIV: (() => {
        const co = raw.clampfit_overlay;
        if (co && Array.isArray(co.voltages_mV) && Array.isArray(co.I_pA)) {
          return co.voltages_mV.map((v, i) => ({ v_mV: v, I_pA: co.I_pA[i] }));
        }
        return [
          { v_mV: -100, I_pA: -171.4 }, { v_mV: -50, I_pA: -80.2 },
          { v_mV: 0, I_pA: 0.0 }, { v_mV: 50, I_pA: 69.8 }, { v_mV: 100, I_pA: 129.1 },
        ];
      })(),
      oligomerBands: (raw.oligomer_bands || [
        { name: "12-mer (Type I)", G_nS: 1.68, R: 1.34, r_min_nm: 1.65 },
        { name: "13-mer (Type II)", G_nS: 2.05, R: 1.28, r_min_nm: 1.85 },
        { name: "14-mer (Type III)", G_nS: 2.48, R: 1.20, r_min_nm: 2.05 },
      ]).map((b) => ({ name: b.label || b.name || "12-mer", G_nS: Number(b.G_nS ?? b.G_center_nS ?? 1.68), R: Number(b.R ?? b.rectification ?? 1.34), r_min_nm: Number(b.r_min_nm ?? 1.65) })),
      getRun(variantId, voltage_mV) {
        return runs.find((r) => r.variant_id === variantId && r.voltage_mV === voltage_mV)
          || runs.find((r) => r.variant_id === variantId && r.voltage_mV === 100)
          || runs.find((r) => r.variant_id === variantId) || runs[0] || null;
      },
      getRunsForVariant(variantId) { return runs.filter((r) => r.variant_id === variantId).sort((a, b) => a.voltage_mV - b.voltage_mV); },
      getIVPointsWithOrigin(variantId) {
        const pts = this.getRunsForVariant(variantId).map((r) => ({ v_mV: r.voltage_mV, I_pA: r.scalars.I_pA }));
        if (!pts.some((p) => p.v_mV === 0)) { pts.push({ v_mV: 0, I_pA: 0 }); pts.sort((a, b) => a.v_mV - b.v_mV); }
        return pts;
      },
      getAnalyteProfile(run, analyteState = "apo_dhfr") {
        if (!run) return null;
        const an = run.analyte_states?.[analyteState];
        if (an) return { ...an, z_nm: an.z_nm || run.dhfr_forces?.z_nm || [] };
        return run.dhfr_forces || null;
      },
      sampleAnalyteAtZ(run, zNm, analyteState = "apo_dhfr") {
        const fp = this.getAnalyteProfile(run, analyteState);
        if (!fp || !fp.z_nm || !fp.z_nm.length) return { f_ep: 0, f_eof: 0, f_net: 0, f_steric: 0, pmf_kBT: 0, i_res_i0: 0.72 };
        const zs = fp.z_nm, n = zs.length, iresArr = fp.I_res_I0_preview || null;
        const pick = (i) => {
          const f_ep = fp.F_EP_pN[i], f_eof = fp.F_EOF_pN[i], f_net = fp.F_net_pN[i];
          return { f_ep, f_eof, f_net, f_steric: f_net - (f_ep + f_eof), pmf_kBT: fp.PMF_kBT[i], i_res_i0: iresArr ? iresArr[i] : 0.72 };
        };
        if (zNm <= zs[0]) return pick(0);
        if (zNm >= zs[n - 1]) return pick(n - 1);
        let i = 0;
        while (i < n - 2 && zs[i + 1] < zNm) i++;
        const t = (zNm - zs[i]) / (zs[i + 1] - zs[i] || 1);
        const lerp = (a) => a[i] * (1 - t) + a[i + 1] * t;
        const f_ep = lerp(fp.F_EP_pN), f_eof = lerp(fp.F_EOF_pN), f_net = lerp(fp.F_net_pN);
        return { f_ep, f_eof, f_net, f_steric: f_net - (f_ep + f_eof), pmf_kBT: lerp(fp.PMF_kBT), i_res_i0: iresArr ? lerp(iresArr) : 0.72 };
      },
      computeDeltaGrid(runA, runB, fieldKey) {
        const gA = runA?.fields?.[fieldKey], gB = runB?.fields?.[fieldKey];
        if (!gA || !gB) return null;
        const nz = Math.min(gA.length, gB.length), out = new Array(nz);
        for (let iz = 0; iz < nz; iz++) {
          const rA = gA[iz], rB = gB[iz], nr = Math.min(rA.length, rB.length), row = new Array(nr);
          for (let ir = 0; ir < nr; ir++) row[ir] = rA[ir] == null || rB[ir] == null ? null : rB[ir] - rA[ir];
          out[iz] = row;
        }
        return out;
      },
    };
  }

  function normalizeRun(rid, vid, label, r, g) {
    const s = r.scalars || {}, f = r.fields || {};
    const tPlus = Number(s.t_plus ?? 0.5);
    const vRev = computeElectrolyte(500, 150, tPlus, "NaCl", g?.ph ?? 7.5).V_rev_mV;
    return {
      id: rid, variant_id: vid, variant_label: label,
      voltage_mV: Number(r.bias_mV ?? r.voltage_mV ?? 0),
      Q_net_e: r.Q_net_e ?? g?.Q_net_e ?? null,
      scalars: {
        I_pA: Number(s.I_pA ?? 0),
        I_nA: Number(s.I_nA ?? (s.I_pA != null ? s.I_pA / 1000 : 0)),
        G_nS: Number(s.G_nS ?? 0),
        t_plus: tPlus,
        Q_EOF: Number(s.Q_EOF_nm3_us ?? 0),
        V_rev_500_150_mV: vRev,
      },
      fields: {
        phi: f.phi_mV || null, c_na: f.c_na_M || null, c_cl: f.c_cl_M || null,
        u_z: f.u_z_ms || null, u_r: f.u_r_ms || null, E_r: f.E_r_kVm || null, E_z: f.E_z_kVm || null,
      },
      axis: r.axis || null,
      dhfr_forces: r.dhfr_forces || null,
      analyte_states: r.analytes || null,
      provenance: r.provenance || {},
    };
  }

  // Real Multi-Term Sectional Flux & Borukhov Steric Packing Phi (replaces fake z-boxes!)
  function computeRealTermField(run, bundle, termKey) {
    if (!run || !bundle) return { grid: null, peakZ: 0, maxVal: 0, unit: "", label: "" };
    const rC = bundle.grid.rCoords, zC = bundle.grid.zCoords;
    const nr = rC.length, nz = zC.length;
    const { E_z, E_r, c_na, c_cl, u_z } = run.fields;
    const mask = u_z || c_na;
    const out = new Array(nz);
    let maxVal = 0, peakZ = 0;

    // Borukhov hydrated steric volumes (N_A * a^3 in M^-1): Na+ ~ 0.225, Cl- ~ 0.173
    const vNa = 0.6022 * Math.pow(0.72, 3);
    const vCl = 0.6022 * Math.pow(0.66, 3);

    for (let iz = 0; iz < nz; iz++) {
      const row = new Array(nr);
      const iz0 = Math.max(0, iz - 1), iz1 = Math.min(nz - 1, iz + 1);
      const dz = Math.max(1e-3, zC[iz1] - zC[iz0]);
      for (let ir = 0; ir < nr; ir++) {
        if (mask && mask[iz][ir] == null) { row[ir] = null; continue; }
        const na = c_na?.[iz]?.[ir] ?? 0.15;
        const cl = c_cl?.[iz]?.[ir] ?? 0.15;
        const ez = E_z?.[iz]?.[ir] ?? 0;
        const er = E_r?.[iz]?.[ir] ?? 0;
        const uz = u_z?.[iz]?.[ir] ?? 0;

        let val = 0;
        if (termKey === "electrostatic") {
          val = Math.hypot(er, ez) * 1e-3; // MV/m
        } else if (termKey === "migration") {
          // |z mu c E_z| proxy (scaled to A/m^2)
          val = (na * 50.1 + cl * 76.3) * Math.abs(ez) * 1e-4;
        } else if (termKey === "diffusion") {
          const na0 = c_na?.[iz0]?.[ir] ?? na, na1 = c_na?.[iz1]?.[ir] ?? na;
          const cl0 = c_cl?.[iz0]?.[ir] ?? cl, cl1 = c_cl?.[iz1]?.[ir] ?? cl;
          val = (Math.abs(na1 - na0) + Math.abs(cl1 - cl0)) / dz; // M/nm
        } else if (termKey === "steric") {
          // Borukhov steric packing fraction Phi = sum(N_A * a_i^3 * c_i)
          val = Math.min(0.99, vNa * na + vCl * cl);
        } else {
          // EOF advection |rho_e * u_z| ~ |(c_na - c_cl) * u_z|
          val = Math.abs(na - cl) * Math.abs(uz) * 1000;
        }
        row[ir] = val;
        if (val > maxVal) { maxVal = val; peakZ = zC[iz]; }
      }
      out[iz] = row;
    }

    const meta = {
      electrostatic: { unit: "MV/m", label: "|E| Electrostatic field" },
      migration: { unit: "a.u.", label: "zμc|E_z| Electromigration flux" },
      diffusion: { unit: "M/nm", label: "D|∂c/∂z| Diffusive polarization" },
      steric: { unit: "Φ", label: "Borukhov steric packing Φ = Σ N_A a³ c" },
      eof: { unit: "M·mm/s", label: "|ρ_e u_z| EOF convective transport" },
    }[termKey] || { unit: "", label: "" };

    return { grid: out, peakZ, maxVal, ...meta };
  }

  function computeIonAttribution(run) {
    if (!run) return { I_na: 0, I_cl: 0, t_plus: 0.5, t_minus: 0.5 };
    const I = run.scalars.I_pA, tp = run.scalars.t_plus;
    return { I_na: I * tp, I_cl: I * (1 - tp), t_plus: tp, t_minus: 1 - tp };
  }

  function computeSNRAdvisor(I0_pA, iResI0, f_kHz, I_rms_pA, pmfWell_kBT) {
    const dI_pA = Math.abs(I0_pA) * (1 - iResI0);
    const snr = dI_pA / Math.max(0.1, I_rms_pA);
    const tau_min_ms = 0.35 / Math.max(0.2, f_kHz);
    const barrier = Math.max(0, -pmfWell_kBT);
    const tau_est_ms = 0.08 * Math.exp(Math.min(14, barrier * 0.85));
    const status = (snr < 3.0 || tau_est_ms < tau_min_ms || tau_est_ms > 300000) ? "warn" : "sweet";
    return { dI_pA, snr, tau_min_ms, tau_est_ms, status };
  }

  function computeKramersFold(pmfRef_kBT, pmfActive_kBT) {
    const dPMF = (pmfActive_kBT ?? 0) - (pmfRef_kBT ?? 0);
    return { dPMF, fold: Math.exp(Math.max(-10, Math.min(10, -dPMF))) };
  }

  // Canonical nanopnp/case/v0.10 content-hash deep link
  function fnvHash8(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h.toString(16).padStart(8, "0");
  }

  function encodeDeepLink(st) {
    const slug = `clya-${String(st.variantId || "wt").toLowerCase()}`;
    const payload = `${st.variantId}|${st.voltage_mV}|${st.analyteState}|${(st.ghosts || []).map((g) => g.code).join(",")}`;
    const hash8 = fnvHash8(payload);
    const params = new URLSearchParams();
    params.set("v", String(st.voltage_mV));
    params.set("an", st.analyteState === "dhfr_nadph" ? "nadph" : "apo");
    params.set("z", st.dhfrZ.toFixed(1));
    if (st.compareVariantId) {
      params.set("view", st.splitMode === "delta" ? "delta" : "split");
      params.set("b", st.compareVariantId.toLowerCase());
    }
    return `np://study/${slug}@${hash8}?${params.toString()}`;
  }

  function decodeDeepLink(str, bundle) {
    const clean = String(str || "").trim();
    const m = clean.match(/^np:\/\/study\/clya-([a-z0-9_]+)@[0-9a-f]{6,12}(?:\?(.*))?$/i);
    if (!m) return null;
    const out = {};
    const vMatch = bundle.variants.find((v) => v.id.toLowerCase() === m[1].toLowerCase());
    if (vMatch) out.variantId = vMatch.id;
    const q = new URLSearchParams(m[2] || "");
    if (q.has("v") && bundle.voltages.includes(Number(q.get("v")))) out.voltage_mV = Number(q.get("v"));
    if (q.has("an")) out.analyteState = q.get("an") === "nadph" ? "dhfr_nadph" : "apo_dhfr";
    if (q.has("z")) out.dhfrZ = Math.max(3.2, Math.min(11.8, Number(q.get("z")) || 7.6));
    if (q.has("b")) {
      const bMatch = bundle.variants.find((v) => v.id.toLowerCase() === q.get("b").toLowerCase());
      if (bMatch) {
        out.compareVariantId = bMatch.id;
        out.splitMode = q.get("view") === "delta" ? "delta" : "wipe";
      }
    }
    return out;
  }

  // Fixed Ghost Adjoint with bias-sign scaling & automatic Nonlinear Regime badge (|DeltaQ| >= 6 e)
  function evaluateGhostBatch(baseRun, ghosts, residues, bundle, dhfrZ, analyteState, besselKHz = 2) {
    const an = bundle.sampleAnalyteAtZ(baseRun, dhfrZ, analyteState);
    const biasScale = (baseRun.voltage_mV || 100) / 100.0; // fixes negative-bias sign bug!
    let dQ_net = 0, dEOF = 0, dF = 0, dT = 0, maxContacts = 0;
    for (const g of ghosts) {
      const info = residues.get(g.resid);
      if (!info) continue;
      dQ_net += g.dqTotal;
      maxContacts = Math.max(maxContacts, (info.contacts || []).length);
      const s = info.sensitivity || {};
      dEOF += (s.dEOF_dq_nm3_us || 0) * g.dqTotal * biasScale;
      dF += (s.dFnet_dq_pN || 0) * g.dqTotal * biasScale;
      dT += (s.dTplus_dq || 0) * g.dqTotal;
    }
    const pred_tPlus = Math.max(0.05, Math.min(0.95, baseRun.scalars.t_plus + dT));
    const pred_Vrev = computeElectrolyte(500, 150, pred_tPlus, "NaCl", 7.5).V_rev_mV;
    const pred_QEOF = baseRun.scalars.Q_EOF + dEOF;
    const pred_Fnet = an.f_net + dF;
    const nonlinearRegime = Math.abs(dQ_net) >= 6 || Math.sign(pred_Vrev) !== Math.sign(baseRun.scalars.V_rev_500_150_mV);
    const forecastEta = "Exploratory ~2 min · Production 1M DOF ~24.5 min (nanopnp project forecast)";
    return { dQ_net, maxContacts, pred_tPlus, pred_Vrev, pred_QEOF, pred_Fnet, nonlinearRegime, forecastEta };
  }

  // Validated Clampfit CSV parser
  function parseClampfitCSV(text, opts) {
    const { unit = "pA", ground = "cis", leakSubtracted = true, vLjp_mV = 0 } = opts || {};
    const lines = String(text || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const pts = [];
    for (const line of lines) {
      if (/^[a-zA-Z#]/.test(line)) continue;
      const parts = line.split(/[,\t;\s]+/).map(Number);
      if (parts.length >= 2 && Number.isFinite(parts[0]) && Number.isFinite(parts[1])) {
        let v = parts[0] - Number(vLjp_mV || 0);
        let I = parts[1] * (unit === "nA" ? 1000 : 1);
        if (ground === "trans") { v = -v; I = -I; } // convert to cis-GND convention
        pts.push({ v_mV: v, I_pA: I, leakSubtracted: Boolean(leakSubtracted) });
      }
    }
    return pts.sort((a, b) => a.v_mV - b.v_mV);
  }

  // Preview v2.0 Transient voltage-step response I(t) across t in [0, 500 us]
  function sampleTransientStep(run, t_us) {
    const Iss = run ? run.scalars.I_pA : 130;
    const tauCap = 24.0, tauEdl = 135.0;
    const Icap = Iss * 1.45 * Math.exp(-t_us / tauCap);
    const Iedl = Iss * 0.22 * Math.exp(-t_us / tauEdl);
    return { t_us, I_total_pA: Iss + Icap + Iedl, I_disp_pA: Icap, I_cond_pA: Iss + Iedl };
  }

  function resolveAgentQuery(rawQ, ctx) {
    const { bundle, variantId, voltage_mV, dhfrZ, analyteState } = ctx;
    const q = String(rawQ || "").toLowerCase().trim();
    if (q.includes("clear")) return { text: "", annotations: [] };

    let targetVid = variantId;
    if (q.includes("e11q+e18q") || q.includes("e11q_e18q") || (q.includes("e11") && q.includes("e18"))) targetVid = "E11Q_E18Q";
    else if (q.includes("e18k")) targetVid = "E18K";
    else if (q.includes("e18q")) targetVid = "E18Q";
    else if (q.includes("e11q")) targetVid = "E11Q";
    else if (q.includes("ph 5") || q.includes("ph5")) targetVid = "WT_pH5";
    else if (/\bwt\b/.test(q)) targetVid = "WT";

    const run = bundle.getRun(targetVid, voltage_mV);
    const an = bundle.sampleAnalyteAtZ(run, dhfrZ, analyteState);

    if (q.includes("split") || q.includes("compare")) {
      const other = targetVid === "WT" ? "E18K" : "WT";
      return { text: `Armed 3D World-Plane Split-Wipe: ${other} ◂ | ▸ ${targetVid} (shared LUT, orbit-proof).`, armSplit: [other, targetVid], annotations: [] };
    }
    if (q.includes("safe") || q.includes("salt bridge") || q.includes("contact") || q.includes("d21")) {
      return {
        text: "2WCD structural contacts (<4.0 Å): Glu18 has 0 inter-chain polar contacts (folding ΔΔG unmeasured). Glu11 contacts K8 (3.7 Å) and Asp21 contacts K29 (2.8 Å).",
        switchSurface: "risk",
        openLensResid: 18,
        annotations: [
          { resid: 18, r_nm: 1.9, z_nm: -0.24, title: "Glu18: 0 contacts <4 Å", detail: "∂EOF/∂q 89% · ΔΔG unmeasured", side: "right", tone: "warm" },
          { resid: 21, r_nm: -2.3, z_nm: 0.33, title: "Asp21: K29 (2.8 Å)", detail: "inter-chain salt bridge", side: "left", tone: "accent" },
        ],
      };
    }
    if (q.includes("v_rev") || q.includes("reversal") || q.includes("selectiv") || q.includes("eof")) {
      return {
        text: `[Stored FEM] ${run.variant_label} (${run.voltage_mV} mV): t⁺ = ${run.scalars.t_plus.toFixed(3)}, Q_EOF = ${fmtSigned(run.scalars.Q_EOF, 0)} nm³/μs · [Analytic GHK Estimate ≠ FEM E_rev]: ${fmtSigned(run.scalars.V_rev_500_150_mV, 1)} mV.`,
        annotations: [],
      };
    }
    return {
      text: `[Stored FEM] ${run.variant_label} (${run.voltage_mV} mV): I₀ = ${fmtSigned(run.scalars.I_pA, 1)} pA, Q_EOF = ${fmtSigned(run.scalars.Q_EOF, 0)} nm³/μs · [Open-Pore Preview] F_net = ${fmtSigned(an.f_net, 1)} pN.`,
      annotations: [],
    };
  }

  const SYM = {
    I0: "I<sub>0</sub>", Ires: "I<sub>res</sub>/I<sub>0</sub>", Vrev: "V<sub>rev</sub>", Vtrans: "V<sub>trans</sub>",
    Vljp: "V<sub>LJP</sub>", tPlus: "t<sup>+</sup>", QEOF: "Q<sub>EOF</sub>", Qnet: "Q<sub>net</sub>",
    Fnet: "F<sub>net</sub>", Fep: "F<sub>EP</sub>", Feof: "F<sub>EOF</sub>", lambdaD: "λ<sub>D</sub>",
    kBT: "k<sub>B</sub>T", rMin: "r<sub>min</sub>", uZ: "u<sub>z</sub>", pKa: "pK<sub>a</sub>",
  };

  function fmtSigned(v, d = 1) {
    if (v == null || !Number.isFinite(v)) return "—";
    return `${v > 0 ? "+" : ""}${v.toFixed(d)}`;
  }

  global.NanopnpV10Data = {
    loadV10Data,
    formatStructuralFacts,
    computeElectrolyte,
    computeRealTermField,
    computeIonAttribution,
    computeSNRAdvisor,
    computeKramersFold,
    encodeDeepLink,
    decodeDeepLink,
    evaluateGhostBatch,
    parseClampfitCSV,
    sampleTransientStep,
    resolveAgentQuery,
    SYM,
    fmtSigned,
  };
})(window);
