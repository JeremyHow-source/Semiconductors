# Zone 1 Dossier — EUV Photolithography, High-NA Optics & TSMC In-House CNT Pellicle

> **Studio Module:** `Zone 1 · Photolithography (Yellow Room)` · **3D Fab Prim Paths:** `/World/Equipment/Litho_EUV_L1`, `Litho_EUV_L2`, `Litho_EUV_R1`, `Litho_EUV_R2`
> **Covered Variants:** ASML Twinscan NXE:3800E (0.33 NA) + TEL CLEAN TRACK LITHIUS Pro Z · ASML Twinscan EXE:5000 (0.55 NA High-NA) · TSMC Proprietary Fab 3 CNT EUV Pellicle Vault + Lasertec ACTIS A150

---

## 1. Internal Operating Physics & Signal Chain

Extreme Ultraviolet (EUV) lithography operates at **$\lambda = 13.5\text{ nm}$** inside a deep-vacuum optical column (~$10^{-6}\text{ mbar}$ with $\text{H}_2$ purge gas) because air and conventional fused-silica lenses absorb 13.5 nm photons completely.

1. **LPP Tin-Droplet Plasma Source (Sub-Fab / Source Vessel):** A high-power pulsed $\text{CO}_2$ drive laser fires at **50 kHz** onto microscopic molten tin ($\text{Sn}$) droplets (~25 µm diameter). A low-energy pre-pulse flattens each droplet into a pancake; a main pulse vaporizes it into an ionized $\text{Sn}^{11+}$–$\text{Sn}^{14+}$ plasma emitting 13.5 nm radiation.
2. **Normal-Incidence Collector & Mo/Si Bragg Mirrors:** A grazing/normal-incidence multilayer collector focuses EUV photons through the intermediate focus (IF) into **Carl Zeiss** reflective mirrors coated with ~40–50 alternating bilayers of **molybdenum and silicon (Mo/Si)**, each reflecting ~70% of 13.5 nm light per bounce.
3. **Reflective Reticle + TSMC In-House CNT Pellicle:** Unlike DUV transmission masks, EUV reticles are reflective ($\text{TaBN}$ absorber over Mo/Si multilayers on ultra-low-expansion quartz). Because >300 W EUV exposure heats pellicles toward **~1,000 °C**, TSMC retrofitted legacy 8-inch **Fab 3 (Hsinchu)** to fabricate proprietary **carbon nanotube (CNT) EUV pellicles** in-house (>90% single-pass EUV transmission, low thermal sag), paired inline with **Lasertec ACTIS A150** actinic dark-field mask inspection and **Gudeng Precision** vacuum-purged EUV Dual-Pods.
4. **0.33 NA (`NXE:3800E`) vs. 0.55 NA High-NA (`EXE:5000`):**
   - `NXE:3800E` uses symmetric 4× demagnification (13 nm resolution, 220+ WPH) for high-volume **N3P / N2 / A16** layers.
   - `EXE:5000` introduces **anamorphic Zeiss optics** (4× in X, 8× in Y) to reach **8 nm resolution** in a single exposure for **A14** pathfinding, halving the printed field size (requiring stitching for giant multi-reticle AI dies).
5. **Dual-Stage Wafer Metrology + Inline TEL Track:** Twin magnetically levitated wafer stages run in parallel (one measures nanoscale topography & alignment while the other exposes), physically bridged inline to **Tokyo Electron (TEL) CLEAN TRACK LITHIUS Pro Z** for spin-coat, post-exposure bake (PEB), and chemical development so chemically amplified resists never suffer airborne amine contamination.

---

## 2. Internal Parts Breakdown

| Part ID | Internal Sub-Assembly | Material / Vendor | Critical Role & Failure Mode |
| --- | --- | --- | --- |
| `p1` | **CO₂ Drive Laser & Sn Droplet LPP Source** | Cymer / ASML + Trumpf CO₂ | Generates 300–600 W 13.5 nm EUV; tin debris degrades collector mirror reflectivity if $\text{H}_2$ flow falters. |
| `p2` | **Carl Zeiss Mo/Si Reflective Optics Column** | Carl Zeiss SMT (DE) | 10–12 sub-angstrom mirrors focusing 13.5 nm rays; carbon/tin contamination causes transmission loss & flare. |
| `p3` | **Reflective Reticle Stage & TSMC CNT Pellicle** | TSMC In-House (Fab 3) + Gudeng | Shields $300k+ masks from killer particles at ~1,000 °C; pellicle rupture halts bay & ruins wafer lots. |
| `p4` | **Dual-Stage Magnetic-Levitation Wafer Chuck** | ASML Twinscan | Sub-nanometer overlay (<1.1 nm) at >220 WPH; floor micro-vibration destroys overlay (requires decoupled waffle slab). |
| `p5` | **Inline TEL CLEAN TRACK LITHIUS Pro Z Bridge** | Tokyo Electron (JP) | Spin-coats EUV photoresist, PEB within ±0.05 °C, develops; track-to-scanner delay causes CD drift. |
| `p6` | **Lasertec ACTIS A150 Actinic Mask Inspector** | Lasertec (JP) | Inspects mask defects *at actual 13.5 nm EUV wavelength* (catching phase defects invisible to DUV tools). |
| `p7` | **Gudeng EUV Dual-Pod Load Port & SMP Link** | Gudeng (TW Co-Dev) + TSMC SMP | Maintains clean vacuum/N₂ microenvironment around reticles; SMP matches overlay across Fab 18/20/22 fleets. |

---

## 3. TSMC Foundry Benchmark Context

- **Why TSMC Wins on EUV Economics:** Every leading foundry buys ASML NXE/EXE scanners, but TSMC extracts superior cost-per-wafer through **proprietary in-house CNT pellicles**, custom optical proximity correction (OPC), and **Super Manufacturing Platform (SMP)** fleet matching so a single N2/A16 wafer lot can dynamically cross-route between scanners without overlay re-qualification.
- **Related Repository Handbooks:** [TSMC GigaFab Benchmark](../TSMC_GigaFab_Benchmark.md) · [Failure Analysis of ICs](../../index.html?book=fa-ic) · [Hitachi SEM & Metrology Handbook](../../index.html?book=hitachi)
