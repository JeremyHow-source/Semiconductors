# 300mm Wafer Fab CMP Equipment: Scientific Analysis, Global Supply Chain & Vibration Isolation Architecture

> Synthesized from Tavily technical research (2025–2026) and cross-referenced directly against this repository's **`Companies behind semiconductor supply chain.pdf`**, **`Handbook of Silicon Wafer Cleaning Technology (3rd Ed., Ch. 5)`**, **`Developments in Surface Contamination & Cleaning (Vol. 8)`**, and all **7 technical handbooks**.

---

## 1. CMP Process Physics & Cleanroom Integration {#sec-physics}

Chemical Mechanical Planarization (CMP) couples wet chemical surface modification (oxidation, passivation, complexation, dissolution) with nanoscale abrasive shearing to achieve global planarity across 300mm wafers for FEOL (STI, poly/HKMG), BEOL (Cu/W/Co/Ru damascene), and 3D advanced packaging (TSV Cu reveal, backside stress-relief thinning, and Cu/SiO₂ hybrid bonding) `[1][2][11][12]`.

### Governing Mechanics
- **Preston's Equation** `[11][13]`: `MRR = K_P · P · V` — where `MRR` is Material Removal Rate (`nm/min`), `K_P` bundles slurry chemistry, abrasive hardness/size, pad viscoelasticity, and temperature, `P` is multi-zone carrier downforce (`0.5–4.0 psi`, dropping below `1.0 psi` for porous ULK dielectrics and hybrid bonding), and `V` is relative pad-wafer linear velocity (`0.5–2.2 m/s`, `30–120 RPM`).
- **3-Platen Dry-In / Dry-Out (DIDO) Sequence** `[1][4][5]`:
  1. **Platen 1 (Bulk Removal)** — High-rate removal of electroplated Cu/W/oxide overburden using 5-to-7 concentric pneumatic membrane pressure zones and an active PEEK retaining ring.
  2. **Platen 2 (Barrier & Planarization)** — Selective TaN/TiN barrier & dielectric leveling guided by real-time **Eddy-Current** metal thickness sensing and **In-Situ Optical Reflectometry (ISRM)** endpoint detection `[10][13]` to hold dishing and erosion to nanometer tolerances.
  3. **Platen 3 (Soft Politex Buff)** — Low-downforce poromeric pad eliminating micro-scratches to reach `<0.5 nm Ra` oxide roughness and `1–3 nm` controlled Cu recess required for room-temperature direct Cu/SiO₂ hybrid bonding `[11][12]`.
  4. **Integrated Post-CMP Cleaner** — **Megasonic immersion** → **Double-sided PVA roller brush boxes** (alkaline NH₄OH/SC-1 or acidic/BTA Cu-inhibited chemistry governed by **Zeta-potential** repulsion and **Pourbaix** passivity windows) → **IPA Marangoni Spin-Rinse-Dry (SRD)** preventing watermarks and galvanic Cu divots `[20][21]`.

---

## 2. Global CMP Equipment Manufacturers & System Integration USPs {#sec-oems}

| Tier | Manufacturer | HQ | Flagship Platforms | System Integration USP | Repo Supply-Chain Ref |
|---|---|---|---|---|---|
| **Tier 1** | **Applied Materials (AMAT)** | USA | Reflexion GT Pro, Reflexion LK Prime, Mirra Mesa `[2][3][4]` | Global installed-base leader (~55–60% historic base). **Reflexion LK Prime** doubles stations (4 pads, 6 heads, 8 cleaners, 2 dryers = 14 modules) for up to 2× throughput; Titan/Contour multi-zone heads, optical + eddy-current + motor-current endpoint, tight fab APC fleet matching. | Listed (*Companies PDF*) `[19]` |
| **Tier 1** | **Ebara Corporation** | Japan | F-REX300XA, F-REX300X, F-REX200M2 `[2][5][6]` | #2 global OEM (>3,600 cumulative systems; FY25 CMP revenue ¥212.6B, +35.1% YoY `[7]`). **Pioneer of sealed Dry-In/Dry-Out (DIDO)** architecture; dual-module independent tables, compact fab footprint, low slurry CoO; dominant across SK hynix, Samsung Memory, Kioxia, Sony. | Core JP WFE leader `[1][2]` |
| **Tier 2** | **Hwatsing Technology (华海清科)** | China | Universal-300 / Dual / X, Master-P510APEX (panel), Versatile-GH300 `[1][7]` | >1,000 CMP tools shipped by mid-2026 (>90% China domestic share; RMB 4.65B FY25 revenue `[1]`). Turnkey 300mm DIDO multi-zone integration across logic, DRAM/3D NAND, HBM/TSV, panel-level packaging, and wafer thinning. | China domestic leader `[1][7]` |
| **Tier 2** | **KC Tech (케이씨텍)** | South Korea | Ventus CMP (SEMICON Korea 2026), 300mm Oxide/Metal CMP `[1][7]` | Vertically integrated **CMP tool + proprietary ceria/silica slurry** co-optimization deeply embedded in Samsung and SK hynix Korean memory fabs. | KR memory chain `[1][7]` |
| **Tier 2** | **ACM Research** | USA / China | Ultra SFP (Stress-Free Polishing), Post-CMP Cleaners `[8]` | Near-zero-downforce electropolishing eliminating mechanical shear chatter and dielectric delamination on ultra-porous low-k (ULK) and fragile TSV stacks. | Advanced BEOL / WLP `[8]` |
| **Tier 3** | **ACCRETECH (Tokyo Seimitsu)** | Japan | CHA-300, A-FP-300A `[2][7]` | Cross-platform integration linking **back-grinding, stress-relief CMP, dicing, and probing** for ultra-thin 3D-IC/HBM wafers and compound substrates (FY group sales ¥150.5B `[7]`). | Listed (*Companies PDF*) `[19]` |
| **Tier 3** | **DISCO Corporation** | Japan | DGP / DAG + Inline Polisher (TAIKO / DBG) `[2]` | *"Kiru-Kezuru-Migaku"* (Cut-Grind-Polish) integration removing backside grinding subsurface damage & warpage for stacked HBM/3D packaging. | Listed (*Companies PDF*) `[19]` |
| **Tier 3** | **Okamoto Semiconductor** | Japan | SPP800S, PNX Series | Ultra-rigid monolithic grinding + CMP finishing for SiC, sapphire, SOI, and prime silicon wafers. | Listed (*Companies PDF*) `[19]` |
| **Tier 3** | **Axus Technology** | USA | Capstone CS200, Cappa, Refurbished Mirra `[2][9]` | First new 150/200mm dual-wafer-size simultaneous CMP platform in 30 years; high-pressure/velocity **SiC & microLED/MEMS** CMP with integrated cleaner cutting process steps in half. | Specialty / SiC `[9]` |
| **Tier 3** | **Lapmaster Wolters / Revasum / Entrepix (Amtech)** | DE / USA | AC microLine, 6EZ/7AF, Remanufactured Mirra | Double-sided prime silicon wafer flatness, SiC compound substrates, and refurbished 200mm process-foundry CMP fleets. | Prime Si & SiC `[2]` |

### CMP Consumables & Sub-System Supply Chain (`Companies behind semiconductor supply chain.pdf` `[19]`) {#sec-supply}
- **Slurries**: **Entegris (CMC Materials / Cabot)** (~23% #1 global share `[14][15]`), **Fujimi** *(repo PDF)*, **DuPont / Qnity** *(repo PDF)*, **Merck EMD / Versum Materials** *(repo PDF)*, **Resonac (Hitachi Chemical)** *(repo PDF)*, **Anji Microelectronics** *(repo PDF — China #1 `[16]`)*, **Fujifilm Electronic Materials** *(repo PDF)*, **BASF** *(repo PDF)*, **JSR** *(repo PDF)*, **Dongjin Semichem** *(repo PDF)*, **Saint-Gobain** *(repo PDF)*, **Soulbrain**, **AGC**, **KC Tech** `[14][15]`.
- **Polishing Pads**: **DuPont** (IC1000 / Politex global leader), **Entegris / CMC**, **Fujibo**, **Hubei Dinglong** *(repo PDF — China domestic pad leader `[17]`)*, **SK Enpulse**.
- **Diamond Pad Conditioners**: **3M** (Trizact), **Entegris / Saesol**, **Kinik** — near-100% global oligopoly in precision brazed & CVD diamond disks `[17]`.
- **Post-CMP & Wet Cleaning Tools**: **Screen** *(repo PDF — SU-3200)*, **Tokyo Electron** *(repo PDF)*, **SEMES** *(repo PDF)*, **Ebara**, **Applied Materials** `[19][20]`.

---

## 3. Key Architectural Distinction: 4-Layer CMP Vibration Isolation {#sec-vibration}

In a leading-edge 300mm wafer fab, **CMP vibration isolation is uniquely two-sided** `[18][22][23][24]`:

### A. CMP as a Heavy Vibration *Source* (Protecting Neighboring VC-E / VC-G Bays)
While CMP tools themselves tolerate **VC-B to VC-C** (`25–12.5 µm/s` RMS), neighboring **EUV Lithography** (`<0.78 µm/s`, stricter than VC-G) and **CD-SEM / Overlay / TEM Metrology** (`VC-E` to `VC-F`, `3.12–1.56 µm/s`) suffer immediate overlay error or image blur if `5–80 Hz` floor vibrations propagate through the cleanroom slab `[18][22][23]`.
- **Internal CMP disturbance sources**: Three rotating `600–860 mm` platens (`30–120 RPM`, drive/bearing harmonics `15–60 Hz`), stick-slip pad-wafer tribology (`20–180 Hz` chatter), conditioner sweep reversals, and diaphragm slurry pumps (`5–40 Hz`).
- **Four-Layer Fab & Tool Source-Isolation Stack** `[18][22][24]`:
  1. **Sub-Fab Concrete Waffle-Slab & Pedestal Decoupling**: Deep-rib concrete waffle slab with circular laminar air-return holes carries an **isolated reinforced concrete tool pedestal**, physically separated by a perimeter trench (`60 mm` elastomeric/air gap) from the raised cleanroom operator walkway `[22]`.
  2. **Monolithic Mineral-Granite Inertia Frame**: High-mass epoxy-granite machine base lowers the center of gravity and provides `6–10×` greater internal structural damping than welded steel.
  3. **6× Active Pneumatic + Piezo Isolation Mounts** (*TMC/AMETEK STACIS, Integrated Dynamics Engineering (IDE), Newport/MKS, Fabreeka, Minus K, Mason Industries / LORD Parker Hannifin, Kurashiki Kako* `[18]`): `1.2–2.5 Hz` active air-springs with triaxial geophones & voice-coil cancellation attenuate `5–60 Hz` chatter by `>95%` (`-26 to -30 dB`), eliminating passive resonance peaks.
  4. **Flexible Corrugated Utility Bellows**: Braided stainless/PTFE flexible conduits on slurry, drain, UPW, and scrubber exhaust lines prevent rigid plumbing from short-circuiting the isolators.

### B. Internal Precision Isolation (Protecting Wafer Quality & Endpoint Sensors)
- **Hydrostatic / Air-Bearing Platen Spindles** hold axial runout `<2 µm TIR` for uniform 5-zone carrier contact pressure.
- **Unisolated Chatter Defect Chain**: Degraded/rigid mounts amplify stick-slip oscillations → pad bounce → **micro-scratches**, **ULK dielectric delamination**, **Cu dishing (>10 nm)**, and noisy eddy-current/optical endpoint traces `[10][11][13]`.

---

## 4. Innovating Across the 7 Repository Technical Sources {#sec-sources}

1. **`3D Microelectronic Packaging` (18 Ch.)** → *Hybrid Bonding & TSV Reveal*: Ultra-low downforce (`0.8 psi`) + soft Politex buff + active isolation holds `<0.5 nm Ra` oxide flatness, `1–3 nm` Cu recess, and controls TSV Micro-Raman silicon lattice stress / Cu protrusion.
2. **`Hitachi Semiconductor Analysis Handbook`** → *Defect SEM/FIB/EBSD Verification*: Links pad-chatter scratches and embedded slurry abrasives to low-vacuum SEM, STEM Z-contrast, EBSD Cu grain maps, and FIB cross-sections.
3. **`Failure Analysis of Integrated Circuits`** → *BEOL Damascene & ULK Fault Isolation*: Connects unisolated shear vibration to Metal-2 residual Cu stringer shorts and fragile low-k delamination.
4. **`Failure Analysis — Bâzu (2011)`** → *Reliability & EM Lifetime*: Excessive CMP Cu dishing thins interconnect cross-sections, increasing current density `J` and slashing Black's equation electromigration MTTF (plus holographic interferometry for vibration diagnostics).
5. **`Reliability Technology for IC Packaging`** → *Thin-Wafer Mechanical Integrity*: Couples Accretech/DISCO backside stress-relief CMP to die-crack and thermal-cycling delamination prevention.
6. **`Bruker QUANTAX EDS Advanced Training`** → *Slurry Residue Fingerprinting*: Low-kV SDD-EDS surface analysis chemically identifies nanoscale `CeO₂`, `SiO₂`, `Al₂O₃`, and organic BTA residues post-CMP.
7. **`Oxford AZtec EDS (TEM)` + Post-CMP Cleaning Handbooks** `[20][21]` → *Barrier Integrity & Zeta-Potential Clean*: Couples Megasonic + Dual PVA Brush + IPA Marangoni drying (Zeta-potential repulsion + Pourbaix Cu passivity) with atomic-resolution TEM QuantMap barrier checks.

---

## 4B. Chemical Slurry Variations: Active vs. Passive Etching Mechanics {#sec-slurry}

True planarization requires an intentional balance between **active chemical-mechanical removal on protruding peaks** and **passive etch inhibition inside recessed trenches** (high dynamic-to-static planarization ratio):

- **Copper Bulk Acidic (`H₂O₂ + Glycine + BTA + Colloidal SiO₂`, pH 3.5):** `H₂O₂` oxidizes Cu peaks; pad asperities + SiO₂ strip the **passive Cu-BTA monolayer** on high spots so glycine rapidly chelates soluble `Cu(Gly)₂` (~620 nm/min), while valleys remain sealed (`<0.8 nm/min` static etch) to prevent dishing and electromigration (EM) failure.
- **TaN / TiN Barrier Alkaline (`H₂O₂ + KOH/NH₄OH + Colloidal SiO₂`, pH 9.8):** Alkaline peroxide softens refractory TaN/TiN into `Ta₂O₅` for controlled 1:1 Cu:barrier clearing while high negative Zeta potential (`-42 mV`) repels silica particles and azole inhibitors passivate copper against galvanic attack.
- **STI / Hybrid-Bonding Ceria (`CeO₂ + Polyacrylic Acid Dispersant`, pH 6.2):** **Chemical Tooth** active etching (`Ce³⁺/Ce⁴⁺–O–Si` direct bonding) strips protruding SiO₂ at `>480 nm/min` (`<0.5 nm Ra`), while anionic PAA selectively adsorbs onto `Si₃N₄` stop layers as a thick passive cushion (`>40:1` selectivity).
- **Tungsten (W) Contact Acidic Ferric (`Fe(NO₃)₃ / H₂O₂ + Fumed SiO₂`, pH 2.2):** Forms a dense, self-limiting **passive `WO₃` crust** that protects vertical W contact plugs from acidic keyholing/recess while high-shear fumed silica mechanically fractures `WO₃` on elevated peaks (`~390 nm/min`).
- **Alkaline Colloidal Silica Buff (`0.05 µm SiO₂ + KOH/TMAH`, pH 10.8):** Hydroxide ions soften strained silicon/metal surfaces into a nanometer hydrated silanol (`Si–OH`) skin wiped away stress-free by `0.05 µm` colloidal silica — identical to the final benchtop chemo-mechanical polish in the repository's Failure Analysis Video Lab.
- **SiC High-Pressure Oxidizer (`KMnO₄ / H₂O₂ + Al₂O₃ / Nanodiamond`, pH 3.0):** Strong oxidizers slowly convert Mohs 9.5 SiC into a thin `1–2 nm` passive `SiO₂` skin that `6+ psi` high-torque shear actively strips on Axus Capstone CS200, leaving recessed valleys virtually untouched (`<0.02 nm/min`).

---

## 4C. Bridge to Manual Hand Cross-Section & Polishing Video Lab {#sec-video-bridge}

Automated 300mm cleanroom CMP and benchtop **Manual Hand Cross-Sectioning & Polishing** ([Failure Analysis Video Lab — Part 1](../Failure/video_lab/index.html?part=part1)) share identical Preston tribology (`MRR = K_P · P · V`) and form a closed-loop Failure Analysis verification chain:

- **Pad Glazing & Conditioning:** Fab diamond conditioners fight the same abrasive dulling demonstrated in [Part 1 Stage 3f — SiC Pad Active Life (Sanabria)](../Failure/video_lab/index.html?part=part1&ch=xs_ref_sic_decay), where 600-grit SiC drops to ~15% removal after 60 s and smears metal instead of cutting.
- **Hard-to-Soft Pad Progression:** Fab progression from rigid grooved **IC1000** to soft porous **Politex** mirrors [Part 1 Stage 4a — 4 Metallographic Pad Categories](../Failure/video_lab/index.html?part=part1&ch=xs_pads_overview) (hard napless Nylon → medium-nap → soft velour → porous ChemoMet foam).
- **Abrasive Embedding Failure Mode:** Over-pressurizing soft Cu/ULK or ductile solder embeds hard particles — directly linked to [Part 1 Stage 4f — Soft Solder Diamond Embedding (SAC305) & Silica Recovery](../Failure/video_lab/index.html?part=part1&ch=xs_ref_solder_embed).
- **Mechanical Grinding → Chemo-Mechanical Final Polish:** Mechanical diamond lapping leaves a nanometer strained Beilby layer; switching to [Part 1 Stage 4g — 0.05 µm Alkaline Colloidal Silica on ChemoMet](../Failure/video_lab/index.html?part=part1&ch=xs_interact_silica) applies true active/passive CMP chemistry to wipe away strain stress-free for [Stage 7b SEM / EBSD](../Failure/video_lab/index.html?part=part1&ch=xs_inspect_hi).
- **Wet-to-Dry Post-Polish Cleaning:** Fab DIDO Megasonic + PVA brush scrubbing mirrors [Part 1 Stage 6a–6b — Immediate DI Water Silica Flush & 4× Ultrasonic Cavitation](../Failure/video_lab/index.html?part=part1&ch=xs_rinse) so alkaline silica never crystallizes prior to [Part 2 DualBeam SEM/FIB](../Failure/video_lab/index.html?part=part2&ch=sf_09_fib_milling) and [Oxford AZtec EDS (TEM)](../AZtec_EDS_TEM/real_time_aid/index.html).

---

## 5. Full Cited References {#sec-references}

### Verified Web & Scientific Literature (Tavily Research, 2025–2026)
1. `[1]` SemiconductorX — *CMP Equipment: Applied, Ebara and Hwatsing* — https://semiconductorx.com/wfe-cmp.php
2. `[2]` JEEZ Semiconductor — *Top CMP Machine Manufacturers: Applied Materials, Ebara & the Global Equipment Landscape (2026)* — https://jeez-semicon.com/blog/top-cmp-machine-manufacturers-applied-materials-ebara-the-global-equipment-landscape
3. `[3]` Applied Materials — *Reflexion LK Prime CMP Product Specifications* — https://www.appliedmaterials.com/us/en/product-library/reflexion-lk-prime-cmp.html
4. `[4]` Applied Materials — *Reflexion LK Low-Downforce Copper/Low-k CMP Press Release* — https://ir.appliedmaterials.com/node/8881/pdf
5. `[5]` EBARA Technologies Inc. — *Advanced Chemical Mechanical Planarization Systems (F-REX300XA / F-REX300X)* — https://www.ebaratech.com/products/brochure/chemical-mechanical-planarization-systems
6. `[6]` EBARA Precision Machinery Europe — *CMP Tools Portfolio* — https://www.ebara-pm.eu/systems/cmp-tools
7. `[7]` Dataintelo — *12-Inch (300mm) CMP Equipment Market Report 2025–2034 (Ebara FY25, Hwatsing 1,000th Tool, KC Tech Ventus 2026)* — https://dataintelo.com/report/global-12-inch-300mm-chemical-mechanical-polishing-cmp-equipment-market
8. `[8]` EEfocus — *Global CMP Equipment Market & Localization Breakthroughs (AMAT, Ebara, Hwatsing, ACM Research)* — https://global.eefocus.com/article/global-cmp-equipment-market-localization-breakthroughs-for-semiconductor-advanced-nodes.html
9. `[9]` Axus Technology — *Capstone 150/200mm Single-Wafer SiC CMP Performance & CoO* — https://axustech.com/2024/09/24/axus-technology-delivers-industrys-lowest-cost-of-ownership-for-cmp-processes-on-200mm-sic-wafers
10. `[10]` SURAGUS — *Eddy-Current CMP Process Monitoring & In-Situ Endpoint Detection* — https://suragus.com/thickness-measurement-before-etching-processes
11. `[11]` PatSnap Eureka — *Chemical Mechanical Polished Hybrid Bonding Copper: Planarization Strategies & Integration Challenges* — https://eureka.patsnap.com/materials/cmp-hybrid-bonding-copper
12. `[12]` PMC / NIH (`PMC12806195`) — *Chemical Mechanical Polishing of Plasma-Modified Cu/Polymer Interfaces for Advanced Hybrid Bonding* — https://pmc.ncbi.nlm.nih.gov/articles/PMC12806195
13. `[13]` Bohrium Sciencepedia — *Dishing, Erosion, and Topography Evolution in CMP* — https://www.bohrium.com/en/sciencepedia/feynman/semiconductor_manufacturing_process_modeling_graduate-dishing_erosion_and_topography_evolution_in_CMP
14. `[14]` SemiconductorX — *CMP Slurries and Pads: Suppliers and Abrasives* — https://semiconductorx.com/semiconductor-cmp-slurries.html
15. `[15]` JEEZ Semiconductor — *CMP Slurry Suppliers Compared: Entegris, DuPont, Merck EMD & Alternatives* — https://jeez-semicon.com/blog/tungsten-cmp-slurry-suppliers-compared-entegris-dupont-merck-emd-and-when-to-consider-alternatives
16. `[16]` China Chip Stack (TechBuzzChina) — *Anji Microelectronics CMP Slurry & Post-CMP Cleaner Profile* — https://chips.techbuzzchina.com/companies/anji-microelectronics
17. `[17]` Tianxia Gongchang Research (2026) — *China CMP Pads, Slurries & Diamond Conditioners (3M, Saesol, Kinik, Hubei Dinglong)* — https://faxiangongchang.com/en/reports/china-cmp-pad-slurry-2026
18. `[18]` SemiconductorX — *Seismic Risk and Vibration Isolation for Semiconductor Fabs (VC-Curves & 4 Isolation Layers)* — https://semiconductorx.com/fab-seismic.html
22. `[22]` Colin Gordon Associates — *Case Study: Vibration Source Investigation in Large Semiconductor Fab Facility (Concrete Waffle Slab Architecture)* — https://colingordon.com/research/case-study-vibration-source-investigation-in-large-semiconductor-fab-facility
23. `[23]` DAEIL Systems — *Cleanroom & Semiconductor Metrology Vibration Isolation (VC-A through VC-G)* — https://www.daeilsys.com/support/technical-notes/vibration-isolation-for-semiconductor-metrology
24. `[24]` Google Patents (`US10060501B1`) — *Method for Improved Semiconductor Processing Equipment Tool Pedestal/Pad Vibration Isolation and Reduction* — https://patents.google.com/patent/US10060501B1/en
25. `[25]` Tata Consulting Engineers — *Why Vibration Isolation Matters in Semiconductor Fabs and OSAT Facilities* — https://www.tataconsultingengineers.com/blogs/why-vibration-isolation-matters-in-semiconductor-fabs-and-osat-facilities

### Repository Primary Sources (`JeremyHow-source/Semiconductors` — Direct Links)
19. `[19]` [*The Companies Behind the Semiconductor Supply Chain* (PDF)](https://github.com/JeremyHow-source/Semiconductors/blob/main/Companies%20behind%20semiconductor%20supply%20chain.pdf)
20. `[20]` [*Handbook of Silicon Wafer Cleaning Technology (3rd Ed.), Ch. 5: Post-CMP Cleaning* (PDF)](https://github.com/JeremyHow-source/Semiconductors/blob/main/Handbook%20of%20Silicon%20Wafer%20Cleaning%20Technology%20%283rd%20Edition%29/post-cmp-cleaning.pdf)
21. `[21]` [*Developments in Surface Contamination & Cleaning, Vol. 8: Post-CMP Cleaning* (PDF)](https://github.com/JeremyHow-source/Semiconductors/blob/main/Developments%20in%20surface%20contamination%20and%20cleaning.%20volume%208%20Cleaning%20techniques/post-cmp-cleaning.pdf)
26. `[26]` Interactive Reading Books & Labs: [3D Microelectronic Packaging](../index.html?book=3d) · [Failure Analysis of ICs](../index.html?book=fa-ic) · [Failure Analysis — Bâzu (2011)](../index.html?book=bazu) · [IC Packaging Reliability](../index.html?book=packaging) · [Hitachi SEM Handbook](../index.html?book=hitachi) · [Bruker QUANTAX EDS](../index.html?book=bruker-eds) · [Oxford AZtec EDS (TEM) Guide](../index.html?book=aztec-eds-tem) · [AZtec Real-Time Video Aid](../AZtec_EDS_TEM/real_time_aid/index.html) · [Manual Cross-Section & Polishing Video Lab](../Failure/video_lab/index.html?part=part1)
