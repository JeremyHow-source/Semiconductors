/**
 * Real-Time Semiconductor CMP State-Space Physics Engine & Multi-Canvas Renderer
 * Models: Preston MRR, Stribeck Lubrication (Hersey H = mu*V/P), Kaufman H2O2/BTA Cu Chemistry,
 * Pattern-Density Dishing & Oxide Erosion, Pad Asperity Glazing, LPC Micro-Scratching & Vibration Chatter,
 * and 300mm 5-Zone Carrier + PEEK Retaining-Ring WIWNU%.
 */
(function (global) {
  "use strict";

  const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const smoothstep = (e0, e1, x) => {
    const t = clamp((x - e0) / (e1 - e0 || 1), 0, 1);
    return t * t * (3 - 2 * t);
  };

  const STACKS = {
    cu_damascene: {
      name: "BEOL Cu Damascene (M1/M2 · ULK)",
      metalColor: "#cf7e4c",
      metalLabel: "Cu Pad (50 µm)",
      arrayLabel: "Dense Cu Array (75%)",
      dielColor: "#3b6594",
      dielLabel: "Porous ULK Oxide",
      barrierColor: "#94a3b8",
      dishLimit: 35,
      erosLimit: 25,
      baseKp: 175
    },
    sti: {
      name: "FEOL Shallow Trench Isolation (STI)",
      metalColor: "#5c92c9",
      metalLabel: "Wide SiO₂ Trench",
      arrayLabel: "Dense Active / Si₃N₄",
      dielColor: "#59688a",
      dielLabel: "Si₃N₄ Polish Stop",
      barrierColor: "#64748b",
      dishLimit: 30,
      erosLimit: 20,
      baseKp: 140
    },
    hybrid_bond: {
      name: "3D-IC Cu/SiO₂ Hybrid Bonding",
      metalColor: "#d98957",
      metalLabel: "Hybrid Bond Cu Pad",
      arrayLabel: "Fine Pitch Interconnect",
      dielColor: "#42709e",
      dielLabel: "Bonding SiO₂ (<0.5 nm Ra)",
      barrierColor: "#9aa8be",
      dishLimit: 6,
      erosLimit: 5,
      baseKp: 120
    }
  };

  const PRESETS = {
    golden: {
      label: "✅ Golden 300mm Cu Process",
      desc: "Balanced Mixed lubrication, fresh diamond conditioning, tuned BTA & 1.16× retaining ring.",
      params: {
        stack: "cu_damascene", pressure: 2.1, velocity: 1.35, ringRatio: 1.16,
        h2o2: 2.5, bta: 0.85, ph: 5.2, abrasive: 3.5, lpc: 8,
        padHardness: 60, conditioning: 92, overpolish: 12, vibration: 6
      }
    },
    dishing: {
      label: "⚠️ Severe Cu Dishing",
      desc: "High overpolish (48%) + soft pad (46 Shore D) + low BTA scoops out wide Cu bond pads.",
      params: {
        stack: "cu_damascene", pressure: 3.6, velocity: 1.45, ringRatio: 1.15,
        h2o2: 4.5, bta: 0.15, ph: 4.0, abrasive: 4.5, lpc: 12,
        padHardness: 46, conditioning: 85, overpolish: 48, vibration: 10
      }
    },
    erosion: {
      label: "⚠️ Dense-Array Oxide Erosion",
      desc: "Excess downforce & 52% overpolish wear down dense dielectric walls between narrow Cu lines.",
      params: {
        stack: "cu_damascene", pressure: 4.6, velocity: 1.65, ringRatio: 1.18,
        h2o2: 3.0, bta: 0.70, ph: 5.5, abrasive: 7.2, lpc: 16,
        padHardness: 65, conditioning: 90, overpolish: 52, vibration: 14
      }
    },
    scratches: {
      label: "⚠️ Micro-Scratches & Chatter",
      desc: "Agglomerated slurry LPC (84%) + unisolated stick-slip vibration + glazed stiff pad.",
      params: {
        stack: "cu_damascene", pressure: 4.2, velocity: 0.72, ringRatio: 1.14,
        h2o2: 2.0, bta: 0.80, ph: 7.4, abrasive: 6.5, lpc: 84,
        padHardness: 68, conditioning: 28, overpolish: 18, vibration: 82
      }
    },
    corrosion: {
      label: "⚠️ Galvanic Corrosion Pitting",
      desc: "Overdosed H₂O₂ (7.2 wt%) + zero BTA + acidic pH 2.9 dissolves Cu at the TaN barrier edge.",
      params: {
        stack: "cu_damascene", pressure: 1.8, velocity: 1.15, ringRatio: 1.16,
        h2o2: 7.2, bta: 0.02, ph: 2.9, abrasive: 2.5, lpc: 10,
        padHardness: 58, conditioning: 88, overpolish: 25, vibration: 8
      }
    },
    glazing: {
      label: "⚠️ Pad Glazing & MRR Collapse",
      desc: "Conditioner off (8%) flattens IC1000 asperities -> MRR collapses & trapped debris scratches.",
      params: {
        stack: "cu_damascene", pressure: 2.5, velocity: 1.30, ringRatio: 1.16,
        h2o2: 2.5, bta: 0.80, ph: 5.2, abrasive: 4.0, lpc: 42,
        padHardness: 63, conditioning: 8, overpolish: 20, vibration: 28
      }
    },
    edge_rolloff: {
      label: "⚠️ 300mm Edge Roll-Off (WIWNU)",
      desc: "PEEK retaining ring too low (0.86×) lets elastic pad rebound spike pressure at wafer edge.",
      params: {
        stack: "cu_damascene", pressure: 2.4, velocity: 1.45, ringRatio: 0.86,
        h2o2: 2.5, bta: 0.85, ph: 5.2, abrasive: 3.5, lpc: 10,
        padHardness: 58, conditioning: 90, overpolish: 14, vibration: 8
      }
    },
    aquaplane: {
      label: "⚠️ Hydrodynamic Aquaplaning",
      desc: "Ultra-low pressure (0.55 psi) + high velocity (2.3 m/s) lifts wafer onto thick slurry cushion.",
      params: {
        stack: "cu_damascene", pressure: 0.55, velocity: 2.30, ringRatio: 1.16,
        h2o2: 2.5, bta: 0.85, ph: 5.2, abrasive: 2.5, lpc: 6,
        padHardness: 58, conditioning: 90, overpolish: 10, vibration: 5
      }
    },
    hybrid: {
      label: "🔬 3D Hybrid Bonding (1–3 nm Recess)",
      desc: "Ultra-low 0.85 psi soft Politex buff holding <0.5 nm Ra oxide & 2 nm controlled Cu recess.",
      params: {
        stack: "hybrid_bond", pressure: 0.85, velocity: 1.05, ringRatio: 1.17,
        h2o2: 1.4, bta: 1.10, ph: 5.6, abrasive: 1.8, lpc: 4,
        padHardness: 48, conditioning: 95, overpolish: 8, vibration: 4
      }
    }
  };

  const VAR_META = [
    { key: "pressure",     label: "Downforce Pressure (P)",    unit: "psi",   min: 0.4, max: 6.0, step: 0.05, group: "Mechanical" },
    { key: "velocity",     label: "Platen Velocity (V)",       unit: "m/s",   min: 0.4, max: 2.4, step: 0.05, group: "Mechanical" },
    { key: "ringRatio",    label: "Retaining Ring Ratio",      unit: "×",     min: 0.80, max: 1.50, step: 0.01, group: "Mechanical" },
    { key: "overpolish",   label: "Overpolish Past Endpoint",  unit: "%",     min: 0, max: 60, step: 1, group: "Mechanical" },
    { key: "h2o2",         label: "Oxidizer (H₂O₂)",           unit: "wt%",   min: 0.0, max: 8.0, step: 0.1, group: "Slurry Chemistry" },
    { key: "bta",          label: "Inhibitor (BTA)",           unit: "mM",    min: 0.0, max: 2.0, step: 0.05, group: "Slurry Chemistry" },
    { key: "ph",           label: "Slurry pH",                 unit: "pH",    min: 2.5, max: 11.5, step: 0.1, group: "Slurry Chemistry" },
    { key: "abrasive",     label: "Abrasive Solids",           unit: "wt%",   min: 0.5, max: 10.0, step: 0.1, group: "Slurry Chemistry" },
    { key: "lpc",          label: "LPC Agglomeration Tail",    unit: "%",     min: 0, max: 100, step: 1, group: "Pad & Stability" },
    { key: "padHardness",  label: "Pad Hardness (Shore D)",    unit: "ShD",   min: 42, max: 70, step: 1, group: "Pad & Stability" },
    { key: "conditioning", label: "Diamond Conditioning",      unit: "%",     min: 0, max: 100, step: 1, group: "Pad & Stability" },
    { key: "vibration",    label: "Unisolated Chatter / Vib",  unit: "%",     min: 0, max: 100, step: 1, group: "Pad & Stability" }
  ];

  function evaluateState(p) {
    const st = STACKS[p.stack] || STACKS.cu_damascene;

    // 1. Slurry viscosity & Hersey number H = (mu * V) / P (with optional thermal Andrade muScale)
    const muScale = p.muScale != null ? p.muScale : 1.0;
    const mu = (1.0 + 0.085 * p.abrasive) * muScale;
    const herseyRaw = (mu * p.velocity) / Math.max(0.35, p.pressure);
    // Normalize H into [0.04, 0.96] for Stribeck plot (Mixed centered around 0.45..0.60)
    const H = clamp(herseyRaw / 2.2, 0.04, 0.96);

    // Stribeck COF
    const cof = 0.46 * Math.exp(-Math.pow(H / 0.42, 2.3)) + 0.045 + 0.14 * Math.pow(Math.max(0, H - 0.58), 1.3);
    let regime = "Mixed (Optimal)";
    let regimeKey = "mixed";
    if (H < 0.28) { regime = "Boundary (Scratch Risk)"; regimeKey = "boundary"; }
    else if (H > 0.65) { regime = "Hydrodynamic (Aquaplane)"; regimeKey = "hydro"; }

    // 2. Chemical activity factor (Kaufman CuO / BTA balance)
    const oxFactor = 0.25 + 1.15 * (p.h2o2 / (p.h2o2 + 1.4));
    const btaThrottle = 1.0 / (1.0 + 0.42 * Math.pow(p.bta, 1.3));
    const phActivity = p.stack === "sti"
      ? (0.55 + 0.75 * smoothstep(7.0, 10.5, p.ph))
      : (0.70 + 0.55 * Math.exp(-Math.pow((p.ph - 4.8) / 2.6, 2)) + 0.28 * smoothstep(8.0, 11.0, p.ph));

    // 3. Pad conditioning & abrasive mechanical factor
    const condFactor = 0.28 + 0.72 * Math.pow(p.conditioning / 100, 0.65);
    const abrFactor = 0.45 + 0.80 * (p.abrasive / (p.abrasive + 2.8));
    const hydroDrop = 1.0 - 0.80 * smoothstep(0.62, 0.92, H);

    // 4. Modified Preston MRR (nm/min) — with optional Arrhenius chemical kinetics multiplier
    const mrrTempScale = p.mrrTempScale != null ? p.mrrTempScale : 1.0;
    const mrr = Math.max(12, st.baseKp * p.pressure * p.velocity * oxFactor * btaThrottle * phActivity * condFactor * abrFactor * hydroDrop * mrrTempScale);

    // 5. Static chemical etch & galvanic corrosion index (0..100)
    const etchTempScale = p.etchTempScale != null ? p.etchTempScale : 1.0;
    const phAggressiveness = p.stack === "sti"
      ? Math.max(0, (p.ph - 10.2) * 18)
      : (Math.max(0, (4.3 - p.ph) * 28) + Math.max(0, (p.ph - 8.5) * 14));
    const staticEtch = Math.max(0, ((p.h2o2 * 7.5 + phAggressiveness) / (0.18 + 2.4 * p.bta)) * etchTempScale);
    const corrosionIndex = clamp(staticEtch * 2.1 + (p.h2o2 > 5.0 && p.bta < 0.25 ? 25 : 0), 0, 100);

    // 6. Wide-Pad Dishing (nm) — soft pad + high P + overpolish + low BTA!
    const padSoftness = (72 - p.padHardness) / 26; // 0.08 (stiff IC1000) .. 1.15 (soft Politex)
    const overFrac = p.overpolish / 100;
    const stackScale = p.stack === "hybrid_bond" ? 0.24 : 1.0;
    const dishingNm = Math.max(
      0.5,
      stackScale * (
        (2.5 + 48 * overFrac * (0.45 + 0.85 * padSoftness) * Math.pow(p.pressure / 2.2, 0.75))
        + (0.42 * staticEtch * (0.3 + overFrac))
      ) * (0.35 + 0.65 * condFactor) * hydroDrop
    );

    // 7. Dense-Array Oxide Erosion (nm) — overpolish + high P + abrasive + high pad stiffness/selectivity load
    const erosionNm = Math.max(
      0.5,
      stackScale * (
        1.5 + 34 * overFrac * Math.pow(p.pressure / 2.2, 0.85) * (0.55 + 0.55 * (p.abrasive / 6.0)) * (0.7 + 0.45 * ((p.padHardness - 42) / 28))
      ) * hydroDrop
    );

    // 8. Micro-Scratch & Chatter Index (0..100)
    const boundaryPenalty = smoothstep(0.32, 0.08, H) * 44;
    const lpcPenalty = Math.pow(p.lpc / 100, 1.15) * 58 * (0.55 + 0.45 * (p.padHardness - 42) / 28);
    const glazePenalty = smoothstep(45, 0, p.conditioning) * 32;
    const vibPenalty = (p.vibration / 100) * 42 * (0.45 + 0.55 * (p.pressure / 3.5));
    const scratchIndex = clamp(boundaryPenalty + lpcPenalty + glazePenalty + vibPenalty + (p.abrasive > 7.5 ? 10 : 0), 0, 100);

    // 9. 300mm WIWNU (%) — Retaining Ring deviation from optimal ~1.16x + high V/glaze drift
    const ringErr = Math.abs(p.ringRatio - 1.16);
    const wiwnuPct = clamp(1.3 + ringErr * 28.0 + (1 - condFactor) * 4.5 + (p.vibration / 100) * 1.8 + (H > 0.7 ? (H - 0.7) * 12 : 0), 0.9, 18.0);

    // 10. Surface Roughness Ra (nm)
    const raNm = clamp(0.28 + scratchIndex * 0.022 + corrosionIndex * 0.015 + (p.padHardness - 42) * 0.012, 0.25, 4.5);

    // 11. Overall Die Yield Score (0..100%)
    const penDish = Math.max(0, (dishingNm - st.dishLimit) / Math.max(6, st.dishLimit)) * 34;
    const penEros = Math.max(0, (erosionNm - st.erosLimit) / Math.max(5, st.erosLimit)) * 28;
    const penScr = Math.max(0, scratchIndex - 15) * 0.65;
    const penCor = Math.max(0, corrosionIndex - 15) * 0.55;
    const penWiw = Math.max(0, wiwnuPct - 3.0) * 4.5;
    const penLowMrr = mrr < 140 ? (140 - mrr) * 0.2 : 0;
    const yieldPct = clamp(100 - penDish - penEros - penScr - penCor - penWiw - penLowMrr, 5, 100);

    // 12. Live Root-Cause Diagnostic Advisor
    const alerts = [];
    if (regimeKey === "boundary") alerts.push({ sev: "red", msg: "Boundary Friction (Low H): Reduce Downforce P or raise Platen Velocity V to prevent micro-scratches & ULK delamination." });
    if (regimeKey === "hydro") alerts.push({ sev: "amber", msg: "Hydrodynamic Aquaplaning (High H): Increase Pressure P or reduce Velocity V so wafer regains pad contact." });
    if (dishingNm > st.dishLimit) alerts.push({ sev: "red", msg: `Excessive Wide-Pad Dishing (${dishingNm.toFixed(1)} nm > ${st.dishLimit} nm): Cut Overpolish %, stiffen Pad Shore D, or raise BTA inhibitor.` });
    if (erosionNm > st.erosLimit) alerts.push({ sev: "amber", msg: `Dense-Array Erosion (${erosionNm.toFixed(1)} nm > ${st.erosLimit} nm): Lower Overpolish % & Pressure P; use Platen-2 soft-landing.` });
    if (scratchIndex > 28) alerts.push({ sev: "red", msg: `High Micro-Scratch / Chatter Risk (${Math.round(scratchIndex)}/100): Filter LPC tail (<0.3 µm POU), condition pad, and damp floor vibration.` });
    if (corrosionIndex > 25) alerts.push({ sev: "red", msg: `Galvanic Corrosion Pitting (${Math.round(corrosionIndex)}/100): Raise BTA inhibitor (>0.5 mM), reduce excess H₂O₂, and check Pourbaix pH.` });
    if (p.conditioning < 40) alerts.push({ sev: "amber", msg: `Pad Glazing Active (${p.conditioning}%): Restore in-situ diamond disk conditioning to recover stable MRR & slurry pores.` });
    if (wiwnuPct > 3.2) {
      const dir = p.ringRatio < 1.16 ? "too low (Edge Roll-Off)" : "too high (Edge Under-Polish)";
      alerts.push({ sev: "amber", msg: `High 300mm WIWNU (${wiwnuPct.toFixed(1)}%): Retaining ring ratio ${p.ringRatio.toFixed(2)}× is ${dir} — tune near 1.16×.` });
    }
    if (alerts.length === 0) {
      alerts.push({ sev: "green", msg: `Process In Control! Mixed lubrication locked, WIWNU ${wiwnuPct.toFixed(1)}%, Dishing ${dishingNm.toFixed(1)} nm, Ra ${raNm.toFixed(2)} nm.` });
    }

    return {
      H, cof, regime, regimeKey, mrr, dishingNm, erosionNm,
      scratchIndex, corrosionIndex, wiwnuPct, raNm, yieldPct,
      condFactor, hydroDrop, staticEtch, alerts, stackMeta: st
    };
  }

  // ===== CANVAS 1: LIVE NANOSCALE CROSS-SECTION WAFER-PAD-SLURRY RENDERER =====
  function drawCrossSection(ctx, W, H, p, out, animT, cycleP, calm) {
    const bg = calm ? "#171b20" : "#0b111e";
    const gridCol = calm ? "#242a32" : "#172236";
    const textCol = calm ? "#dde2e8" : "#e6eef8";
    const mutedCol = calm ? "#9aa4ae" : "#94a3b8";
    const accentC = calm ? "#8ab4a8" : "#22d3ee";
    const warnR = calm ? "#c98585" : "#f87171";
    const warnA = calm ? "#c9b282" : "#fbbf24";
    const goodG = calm ? "#8eb897" : "#34d399";
    const st = out.stackMeta;

    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle lab grid
    ctx.strokeStyle = gridCol;
    ctx.lineWidth = 1;
    for (let x = 32; x < W; x += 36) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 32; y < H; y += 36) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

    // Polish cycle progress: 0..0.48 = Bulk overburden clear, 0.48..1.0 = Endpoint + Overpolish
    const bulkClear = smoothstep(0.0, 0.48, cycleP);
    const activeOver = smoothstep(0.48, 1.0, cycleP) * (p.overpolish / 60);
    const vibOffset = calm ? 0 : Math.sin(animT * 28) * (p.vibration / 100) * 5.5;

    // Slurry gap height responds live to Hersey number H!
    const gapPx = lerp(6, 42, clamp((out.H - 0.1) / 0.82, 0, 1));
    const yBarrier = Math.round(H * 0.57);
    const overburdenPx = Math.round((1 - bulkClear) * 56);
    const yTopWafer = yBarrier - overburdenPx;
    const yPadBot = yTopWafer - gapPx + vibOffset;

    // 1. Slurry film band
    ctx.fillStyle = out.corrosionIndex > 35
      ? (calm ? "rgba(180,115,115,0.22)" : "rgba(248,113,113,0.20)")
      : (calm ? "rgba(138,180,168,0.20)" : "rgba(56,189,248,0.20)");
    ctx.fillRect(16, Math.max(46, yPadBot - 6), W - 32, (yTopWafer + 24) - Math.max(46, yPadBot - 6));

    // 2. Rotating Polyurethane Pad & Asperities (height scales with diamond conditioning!)
    const padTop = Math.max(30, yPadBot - 52);
    ctx.fillStyle = calm ? "#2c333c" : "#253146";
    ctx.fillRect(16, padTop, W - 32, Math.max(18, yPadBot - padTop));
    ctx.strokeStyle = out.condFactor < 0.55 ? warnR : accentC;
    ctx.lineWidth = 1.5;
    ctx.strokeRect(16, padTop, W - 32, Math.max(18, yPadBot - padTop));

    // Pad pores inside polyurethane body
    const poreCols = Math.floor((W - 60) / 48);
    const spd = calm ? p.velocity * 18 : p.velocity * 62;
    for (let i = 0; i < poreCols; i++) {
      const px = 34 + ((i * 48 + animT * spd) % (W - 68));
      const py = padTop + (yPadBot - padTop) * 0.52;
      ctx.beginPath();
      ctx.arc(px, py, 7, 0, Math.PI * 2);
      ctx.fillStyle = p.conditioning < 40 ? "#7a6a66" : (calm ? "#1e2730" : "#11243a");
      ctx.fill();
    }

    // Pad asperities (sharp when conditioned, flat glazed crust when conditioning -> 0!)
    const aspH = lerp(2, 18, p.conditioning / 100);
    const nAsp = Math.floor((W - 44) / 22);
    ctx.fillStyle = p.conditioning < 35 ? "#9c756d" : (calm ? "#4a5868" : "#4b6285");
    for (let i = 0; i < nAsp; i++) {
      const ax = 24 + ((i * 22 + animT * spd) % (W - 48));
      ctx.beginPath();
      ctx.moveTo(ax - 7, yPadBot);
      ctx.lineTo(ax + 7, yPadBot);
      ctx.lineTo(ax + (1 - p.conditioning / 100) * 4, yPadBot + aspH);
      ctx.lineTo(ax - (1 - p.conditioning / 100) * 4, yPadBot + aspH);
      ctx.closePath();
      ctx.fill();
    }
    if (p.conditioning < 45) {
      ctx.fillStyle = warnR;
      ctx.fillRect(16, yPadBot + aspH - 2, W - 32, 3);
    }

    // Downforce arrows along top
    const arrCount = 6;
    const arrThick = clamp(1.5 + p.pressure * 0.65, 1.5, 5);
    ctx.strokeStyle = out.regimeKey === "boundary" ? warnR : accentC;
    ctx.fillStyle = ctx.strokeStyle;
    ctx.lineWidth = arrThick;
    for (let i = 0; i < arrCount; i++) {
      const ax = 76 + i * ((W - 152) / (arrCount - 1));
      ctx.beginPath(); ctx.moveTo(ax, 8); ctx.lineTo(ax, Math.max(18, padTop - 4)); ctx.stroke();
      const tip = Math.max(20, padTop - 2);
      ctx.beginPath(); ctx.moveTo(ax, tip); ctx.lineTo(ax - 5, tip - 8); ctx.lineTo(ax + 5, tip - 8); ctx.closePath(); ctx.fill();
    }

    // 3. Wafer Substrate, Dielectric, Barrier, Wide Pad (Left) & Dense Array (Center) & Field/Scratch Zone (Right)
    const ySubBot = H - 34;
    const wideX0 = 36, wideX1 = Math.round(W * 0.34);
    const arrX0 = Math.round(W * 0.40), arrX1 = Math.round(W * 0.74);
    const fldX0 = Math.round(W * 0.77), fldX1 = W - 26;

    // Dielectric base
    ctx.fillStyle = st.dielColor;
    ctx.fillRect(24, yBarrier, W - 48, ySubBot - yBarrier);

    // Barrier thin film
    ctx.fillStyle = st.barrierColor;
    ctx.fillRect(24, yBarrier - 4, W - 48, 4);

    // Wide isolated Cu pad (left) + live concave dishing!
    const dishPx = clamp((out.dishingNm / 75) * 46 * (0.25 + 0.75 * smoothstep(0.42, 1.0, cycleP)), 0, 52);
    ctx.fillStyle = st.metalColor;
    ctx.fillRect(wideX0, yBarrier, wideX1 - wideX0, ySubBot - yBarrier - 18);
    ctx.strokeStyle = st.barrierColor;
    ctx.lineWidth = 2;
    ctx.strokeRect(wideX0, yBarrier, wideX1 - wideX0, ySubBot - yBarrier - 18);

    // Concave dishing cutout on wide pad
    if (dishPx > 1.2 && bulkClear > 0.85) {
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.moveTo(wideX0, yBarrier - 5);
      const steps = 28;
      for (let s = 0; s <= steps; s++) {
        const u = s / steps;
        ctx.lineTo(lerp(wideX0, wideX1, u), yBarrier + dishPx * Math.sin(Math.PI * u));
      }
      ctx.lineTo(wideX1, yBarrier - 5);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = out.dishingNm > st.dishLimit ? warnR : goodG;
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    // Green Cu-BTA protective passivation monolayer inside wide pad!
    if (p.bta > 0.25 && bulkClear > 0.6) {
      ctx.strokeStyle = goodG;
      ctx.lineWidth = clamp(p.bta * 2.2, 1.2, 4);
      ctx.beginPath();
      for (let s = 0; s <= 20; s++) {
        const u = s / 20;
        const px = lerp(wideX0 + 2, wideX1 - 2, u);
        const py = yBarrier + (bulkClear > 0.85 ? dishPx * Math.sin(Math.PI * u) : 0);
        if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    }

    // Galvanic corrosion pits eating into wide pad & barrier boundaries when corrosionIndex > 22!
    if (out.corrosionIndex > 22 && bulkClear > 0.5) {
      const pitDepth = clamp(((out.corrosionIndex - 20) / 80) * 44 * smoothstep(0.35, 1.0, cycleP), 4, 48);
      ctx.fillStyle = bg;
      ctx.strokeStyle = warnR;
      ctx.lineWidth = 1.6;
      const pitXs = [wideX0 + 12, (wideX0 + wideX1) * 0.45, (wideX0 + wideX1) * 0.72, wideX1 - 12];
      for (const px of pitXs) {
        ctx.beginPath();
        ctx.moveTo(px - 8, yBarrier + dishPx * 0.4);
        ctx.lineTo(px + 8, yBarrier + dishPx * 0.4);
        ctx.lineTo(px + 2, yBarrier + dishPx * 0.4 + pitDepth);
        ctx.lineTo(px - 2, yBarrier + dishPx * 0.4 + pitDepth);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
    }

    // Dense Fine Cu Array (center) + live Oxide Erosion!
    const erosPx = clamp((out.erosionNm / 55) * 38 * smoothstep(0.45, 1.0, cycleP), 0, 42);
    if (erosPx > 1.2 && bulkClear > 0.85) {
      ctx.fillStyle = bg;
      ctx.fillRect(arrX0 - 4, yBarrier - 5, (arrX1 - arrX0) + 8, erosPx + 5);
      ctx.strokeStyle = out.erosionNm > st.erosLimit ? warnA : goodG;
      ctx.lineWidth = 1.5;
      ctx.strokeRect(arrX0 - 4, yBarrier + erosPx - 1, (arrX1 - arrX0) + 8, 2);
    }
    const pitch = 20;
    for (let ax = arrX0; ax < arrX1 - 10; ax += pitch) {
      ctx.fillStyle = st.metalColor;
      ctx.fillRect(ax, yBarrier + (bulkClear > 0.85 ? erosPx : 0), 13, (ySubBot - 18) - (yBarrier + (bulkClear > 0.85 ? erosPx : 0)));
    }

    // Bulk overburden Cu layer still clearing during early cycle!
    if (overburdenPx > 1) {
      ctx.fillStyle = st.metalColor;
      ctx.fillRect(24, yTopWafer, W - 48, overburdenPx);
      ctx.strokeStyle = "#f2b88b";
      ctx.lineWidth = 1;
      ctx.strokeRect(24, yTopWafer, W - 48, overburdenPx);
    }

    // Micro-scratches & chatter craters in field dielectric + active LPC agglomerates!
    if (out.scratchIndex > 20) {
      const nScr = Math.min(8, Math.floor((out.scratchIndex - 14) / 10));
      ctx.fillStyle = bg;
      ctx.strokeStyle = warnR;
      ctx.lineWidth = 1.5;
      for (let i = 0; i < nScr; i++) {
        const sx = fldX0 + 10 + ((i * 22) % Math.max(24, fldX1 - fldX0 - 20));
        const sd = 8 + (out.scratchIndex / 100) * 20;
        ctx.beginPath();
        ctx.moveTo(sx - 6, yTopWafer);
        ctx.lineTo(sx + 6, yTopWafer);
        ctx.lineTo(sx, yTopWafer + sd);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
    }

    // Flowing slurry abrasives + red oversized LPC agglomerates!
    const nPart = Math.round(8 + p.abrasive * 2.5);
    ctx.fillStyle = calm ? "#b8d0d6" : "#bae6fd";
    for (let i = 0; i < nPart; i++) {
      const px = 28 + ((i * 31 + animT * spd * 0.85) % (W - 56));
      const py = lerp(yPadBot + aspH + 2, Math.max(yPadBot + aspH + 4, yTopWafer - 3), ((i * 37) % 100) / 100);
      ctx.beginPath();
      ctx.arc(px, py, 2.3, 0, Math.PI * 2);
      ctx.fill();
    }
    const nLpc = Math.floor(p.lpc / 16);
    for (let i = 0; i < nLpc; i++) {
      const lx = 36 + ((i * 115 + animT * spd * 1.1) % (W - 72));
      const ly = yTopWafer - 6 + (calm ? 0 : Math.abs(Math.sin(animT * 14 + i)) * 4);
      ctx.fillStyle = warnR;
      ctx.beginPath();
      ctx.arc(lx, ly, 7.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = warnA;
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Bottom zone captions
    ctx.font = "bold 11px system-ui, sans-serif";
    ctx.fillStyle = out.dishingNm > st.dishLimit ? warnR : textCol;
    ctx.fillText(`${st.metalLabel} · Dish: ${out.dishingNm.toFixed(1)} nm`, wideX0, H - 12);
    ctx.fillStyle = out.erosionNm > st.erosLimit ? warnA : textCol;
    ctx.fillText(`${st.arrayLabel} · Eros: ${out.erosionNm.toFixed(1)} nm`, arrX0, H - 12);
    ctx.fillStyle = out.scratchIndex > 25 ? warnR : mutedCol;
    ctx.fillText(`Scratch: ${Math.round(out.scratchIndex)}`, fldX0, H - 12);

    // Top-left live phase pill
    const phaseTxt = cycleP < 0.48
      ? `BULK CLEAR (${Math.round((cycleP / 0.48) * 100)}%)`
      : `OVERPOLISH +${Math.round(activeOver * 60)}% · ${out.regime.toUpperCase()}`;
    ctx.fillStyle = "rgba(10,15,25,0.82)";
    ctx.fillRect(22, 10, Math.min(W - 44, 340), 22);
    ctx.fillStyle = out.regimeKey === "mixed" ? goodG : (out.regimeKey === "boundary" ? warnR : warnA);
    ctx.font = "bold 11px ui-monospace, monospace";
    ctx.fillText(phaseTxt, 30, 25);
  }

  // ===== CANVAS 2: LIVE 300mm WAFER UNIFORMITY HEAT-MAP (WIWNU%) =====
  function drawWaferMap(ctx, W, H, p, out, calm) {
    ctx.fillStyle = calm ? "#171b20" : "#0b111e";
    ctx.fillRect(0, 0, W, H);

    const cx = W * 0.5, cy = H * 0.47, rad = Math.min(W, H) * 0.37;
    const rings = 24;
    for (let r = rings; r >= 1; r--) {
      const rn = r / rings;
      // Deviation: low ring ratio -> fast edge (+err, red); high ring -> slow edge (-err, blue)
      const err = (1.16 - p.ringRatio) * 2.5 * Math.pow(rn, 3.0) + (1 - out.condFactor) * 0.25 * Math.sin(rn * 5);
      const e = clamp(err, -0.75, 0.75);
      let cr, cg, cb;
      if (e >= 0) {
        cr = lerp(calm ? 120 : 52, calm ? 200 : 248, e / 0.75);
        cg = lerp(calm ? 168 : 211, calm ? 125 : 108, e / 0.75);
        cb = lerp(calm ? 136 : 153, calm ? 120 : 108, e / 0.75);
      } else {
        const ne = -e / 0.75;
        cr = lerp(calm ? 120 : 52, calm ? 105 : 56, ne);
        cg = lerp(calm ? 168 : 211, calm ? 135 : 130, ne);
        cb = lerp(calm ? 136 : 153, calm ? 180 : 246, ne);
      }
      ctx.beginPath();
      ctx.arc(cx, cy, rad * rn, 0, Math.PI * 2);
      ctx.fillStyle = `rgb(${Math.round(cr)},${Math.round(cg)},${Math.round(cb)})`;
      ctx.fill();
    }
    // Wafer notch & perimeter ring
    ctx.strokeStyle = "#cbd5e1";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.stroke();

    // 5 pneumatic carrier zone dashed circles
    ctx.strokeStyle = "rgba(10,16,28,0.45)";
    ctx.lineWidth = 1;
    for (const zf of [0.22, 0.44, 0.66, 0.86]) {
      ctx.beginPath(); ctx.arc(cx, cy, rad * zf, 0, Math.PI * 2); ctx.stroke();
    }

    ctx.fillStyle = calm ? "#dde2e8" : "#e6eef8";
    ctx.font = "bold 12px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(`300mm WIWNU: ${out.wiwnuPct.toFixed(1)}% (Ring ${p.ringRatio.toFixed(2)}×)`, cx, H - 22);
    ctx.fillStyle = calm ? "#9aa4ae" : "#94a3b8";
    ctx.font = "10px system-ui, sans-serif";
    ctx.fillText("Red: Edge Roll-Off  ·  Green: Flat  ·  Blue: Edge Slow", cx, H - 7);
    ctx.textAlign = "left";
  }

  // ===== CANVAS 3: LIVE STRIBECK CURVE (COF vs HERSEY H) =====
  function drawStribeck(ctx, W, H, p, out, calm) {
    ctx.fillStyle = calm ? "#171b20" : "#0b111e";
    ctx.fillRect(0, 0, W, H);
    const padL = 34, padR = 14, padT = 22, padB = 28;
    const pw = W - padL - padR, ph = H - padT - padB;

    // 3 Regime shaded zones
    const x1 = padL + 0.28 * pw, x2 = padL + 0.65 * pw;
    ctx.fillStyle = calm ? "rgba(180,120,120,0.16)" : "rgba(248,113,113,0.14)";
    ctx.fillRect(padL, padT, x1 - padL, ph);
    ctx.fillStyle = calm ? "rgba(130,175,140,0.18)" : "rgba(52,211,153,0.16)";
    ctx.fillRect(x1, padT, x2 - x1, ph);
    ctx.fillStyle = calm ? "rgba(195,175,125,0.16)" : "rgba(251,191,36,0.14)";
    ctx.fillRect(x2, padT, padL + pw - x2, ph);

    ctx.strokeStyle = calm ? "#3a424d" : "#25395a";
    ctx.lineWidth = 1;
    ctx.strokeRect(padL, padT, pw, ph);

    // Stribeck curve
    ctx.strokeStyle = calm ? "#8ab4a8" : "#22d3ee";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    for (let i = 0; i <= 100; i++) {
      const h = 0.04 + (i / 100) * 0.92;
      const cof = 0.46 * Math.exp(-Math.pow(h / 0.42, 2.3)) + 0.045 + 0.14 * Math.pow(Math.max(0, h - 0.58), 1.3);
      const x = padL + h * pw;
      const y = padT + ph - (cof / 0.56) * ph;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Live operating dot
    const ox = padL + out.H * pw;
    const oy = padT + ph - (out.cof / 0.56) * ph;
    ctx.beginPath();
    ctx.arc(ox, oy, 6.5, 0, Math.PI * 2);
    ctx.fillStyle = out.regimeKey === "mixed" ? (calm ? "#8eb897" : "#34d399") : (out.regimeKey === "boundary" ? (calm ? "#c98585" : "#f87171") : (calm ? "#c9b282" : "#fbbf24"));
    ctx.fill();
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.fillStyle = calm ? "#c98585" : "#f87171"; ctx.fillText("Boundary", padL + 4, padT + 12);
    ctx.fillStyle = calm ? "#8eb897" : "#34d399"; ctx.fillText("Mixed", x1 + 6, padT + 12);
    ctx.fillStyle = calm ? "#c9b282" : "#fbbf24"; ctx.fillText("Hydro", x2 + 6, padT + 12);
    ctx.fillStyle = calm ? "#9aa4ae" : "#94a3b8";
    ctx.fillText("COF", 4, padT + 12);
    ctx.fillText(`Hersey H = μV/P = ${out.H.toFixed(2)}  |  COF = ${out.cof.toFixed(2)}`, padL, H - 8);
  }

  // ===== CANVAS 4: LIVE 1D STATE-SPACE SENSITIVITY SWEEP PLOT =====
  function drawSensitivitySweep(ctx, W, H, p, sweepKey, calm) {
    ctx.fillStyle = calm ? "#171b20" : "#0b111e";
    ctx.fillRect(0, 0, W, H);
    const meta = VAR_META.find(m => m.key === sweepKey) || VAR_META[0];
    const padL = 38, padR = 14, padT = 26, padB = 28;
    const pw = W - padL - padR, ph = H - padT - padB;

    ctx.strokeStyle = calm ? "#3a424d" : "#25395a";
    ctx.lineWidth = 1;
    ctx.strokeRect(padL, padT, pw, ph);

    const N = 60;
    const ptsMrr = [], ptsDish = [], ptsScr = [], ptsYield = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      const val = lerp(meta.min, meta.max, u);
      const testP = Object.assign({}, p, { [sweepKey]: val });
      const r = evaluateState(testP);
      const x = padL + u * pw;
      ptsMrr.push([x, padT + ph - clamp(r.mrr / 950, 0, 1) * ph]);
      ptsDish.push([x, padT + ph - clamp(r.dishingNm / 80, 0, 1) * ph]);
      ptsScr.push([x, padT + ph - clamp(r.scratchIndex / 100, 0, 1) * ph]);
      ptsYield.push([x, padT + ph - clamp(r.yieldPct / 100, 0, 1) * ph]);
    }

    const drawLine = (pts, col, w) => {
      ctx.strokeStyle = col; ctx.lineWidth = w;
      ctx.beginPath();
      pts.forEach(([x, y], i) => i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y));
      ctx.stroke();
    };
    drawLine(ptsMrr, calm ? "#8faec4" : "#38bdf8", 2);
    drawLine(ptsDish, calm ? "#c9b282" : "#fbbf24", 2);
    drawLine(ptsScr, calm ? "#c98585" : "#f87171", 2);
    drawLine(ptsYield, calm ? "#8eb897" : "#34d399", 2.6);

    // Current slider vertical crosshair!
    const curU = clamp((p[sweepKey] - meta.min) / (meta.max - meta.min || 1), 0, 1);
    const cx = padL + curU * pw;
    ctx.strokeStyle = "#e2e8f0";
    ctx.setLineDash([4, 3]);
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, padT + ph); ctx.stroke();
    ctx.setLineDash([]);

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.fillStyle = calm ? "#8eb897" : "#34d399"; ctx.fillText("Yield%", padL + 4, 15);
    ctx.fillStyle = calm ? "#8faec4" : "#38bdf8"; ctx.fillText("MRR", padL + 54, 15);
    ctx.fillStyle = calm ? "#c9b282" : "#fbbf24"; ctx.fillText("Dishing", padL + 92, 15);
    ctx.fillStyle = calm ? "#c98585" : "#f87171"; ctx.fillText("Scratch", padL + 144, 15);

    ctx.fillStyle = calm ? "#9aa4ae" : "#94a3b8";
    ctx.fillText(`${meta.min}`, padL, H - 8);
    ctx.textAlign = "center";
    ctx.fillText(`Sweep: ${meta.label} (${p[sweepKey]} ${meta.unit})`, padL + pw / 2, H - 8);
    ctx.textAlign = "right";
    ctx.fillText(`${meta.max} ${meta.unit}`, padL + pw, H - 8);
    ctx.textAlign = "left";
  }

  global.CMP_ENGINE = {
    STACKS,
    PRESETS,
    VAR_META,
    evaluateState,
    drawCrossSection,
    drawWaferMap,
    drawStribeck,
    drawSensitivitySweep
  };
})(window);
