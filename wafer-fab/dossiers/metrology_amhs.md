# Zone 4 Dossier — Inline CD-SEM, Broadband Optical Inspection, TSMC AI ADC & Multi-Level OHT

> **Studio Module:** `Zone 4 · Metrology, Yield Inspection & AMHS` · **3D Fab Prim Paths:** `/World/Equipment/Metrology_SEM_L1`, `Metrology_SEM_L2`, `FOUP_Stocker_R1`, `/World/OHTSystem/ExpressVehicles/OHTExp_*`
> **Covered Variants:** Hitachi High-Tech CG7300 CD-SEM + TSMC In-House AI ADC · KLA 3935 Broadband Plasma Optical + eSL10 e-Beam · TSMC Multi-Level Express OHT + Murata/Daifuku Stocker + Gudeng EUV Dual-Pods

---

## 1. Internal Operating Physics & Yield Control Loop

In a 100k+ WSPM GigaFab, you cannot wait until final electrical wafer sort (weeks later) to catch a 1 nm nanosheet CD drift or a 12 nm Cu bridge. Zone 4 closes the **sub-minute inline metrology & automated logistics loop**.

1. **Ultra-Low-Damage CD-SEM Electron Column (`Hitachi High-Tech CG7300`):**
   - A **Schottky Field Emission Gun (FEG)** emits a high-brightness electron beam accelerated down the column, focused by electromagnetic condenser lenses and electrostatic/magnetic retarding objective optics so electrons land gently at **300–800 eV** (minimizing resist shrinkage on EUV patterns while achieving sub-nanometer edge precision).
   - High-voltage **tilt/stereo SE + BSE detectors** resolve 3D sidewall angles of deep HAR trenches and buried nanosheet channels.
2. **TSMC In-House AI Automatic Defect Classification (`ADC` Edge Compute Rack):**
   - Raw SEM and optical patch images stream directly into TSMC's proprietary on-tool deep-learning inference rack, classifying **millions of defect images in milliseconds** into exact physical root causes (CMP micro-scratch, EUV stochastic bridge, SiGe under-etch, slurry agglomeration) and issuing automated Advanced Process Control (**APC**) offsets back to Zones 1–3 via **SMP**.
3. **Broadband Plasma Optical + e-Beam Inspection (`KLA 3935` + `eSL10`):**
   - Laser-sustained xenon plasma emits continuous **190–450 nm DUV/UV broadband light** tuned in real time to maximize signal-to-noise on buried pattern defects across whole 300 mm wafers at high speed; `eSL10` then performs high-resolution voltage-contrast e-beam verification on electrical shorts/opens.
4. **TSMC Patented Multi-Level Express OHT + Gudeng EUV Dual-Pods (`Z = 4.22m` vs `Z = 3.55m`):**
   - Standard fab monorails suffer FOUP traffic jams when local hoist pickups block through-traffic. TSMC's **Multi-Level Express OHT** adds an upper bypass tier (`Z = 4.22 m`, 4.2 m/s) directly above the **Murata / Daifuku** local bay delivery loop (`Z = 3.55 m`, 2.4 m/s), keeping high-priority "Hot Lots" and **Gudeng Precision** vacuum-purged EUV reticles moving nonstop into $\text{N}_2$-purged high-bay stockers.

---

## 2. Internal Parts Breakdown

| Part ID | Internal Sub-Assembly | Material / Vendor | Critical Role & Failure Mode |
| --- | --- | --- | --- |
| `p1` | **Schottky FEG Gun & Electron Optics Column** | Hitachi High-Tech (JP) | Generates sub-nm low-kV probe; column vibration or contamination causes astigmatism & CD bias. |
| `p2` | **Retarding Objective Lens & Dual SE/BSE Detectors** | Hitachi CG7300 | Decelerates beam right above wafer for zero resist damage; captures 3D HAR bottom signals. |
| `p3` | **TSMC In-House AI ADC & APC Edge Server Rack** | TSMC Proprietary | Classifies nanoscale defects in <10 ms and closes real-time feed-forward/feed-back recipes across SMP. |
| `p4` | **Laser-Sustained Broadband Plasma DUV Lamp** | KLA 3935 (USA) | Tunes 190–450 nm illumination spectrum per layer to catch sub-10 nm killer defects at HVM speed. |
| `p5` | **Piezo Laser-Interferometer Vacuum Wafer Stage** | Air/Mag-Lev Vacuum Stage | Steps across 300 mm wafer with sub-nanometer positioning repeatability on active vibration isolators. |
| `p6` | **TSMC Multi-Level Express OHT Hoist (`Z = 4.22m`)** | TSMC Patent + Murata/Daifuku | Upper-tier linear-motor express shuttle bypasses congested bay pick/drop queues at 4.2 m/s. |
| `p7` | **High-Bay $\text{N}_2$-Purge Stocker & Gudeng EUV Pods** | Murata + Gudeng (TW Co-Dev) | Continuously flushes 300 mm FOUPs & EUV reticles with ultra-dry $\text{N}_2$ (<1% RH) to prevent haze/copper oxidation. |

---

## 3. TSMC Foundry Benchmark Context

- **Yield Ramp Moat (65–70%+ Early N2 HVM):** KLA & Hitachi tools are industry standards, but **TSMC's proprietary AI ADC + SMP data lake**—trained on decades of cross-fab defect signatures—is what lets TSMC turn raw inspection counts into instant tool-level corrections faster than Intel or Samsung.
- **Related Repository Handbooks & Video Labs:** [Hitachi SEM & Characterization Handbook](../../index.html?book=hitachi) · [SEM & FIB Physics Video Lab (Part 2)](../../Failure/video_lab/index.html?part=part2) · [Oxford AZtec TEM Real-Time Console](../../AZtec_EDS_TEM/real_time_aid/index.html)
