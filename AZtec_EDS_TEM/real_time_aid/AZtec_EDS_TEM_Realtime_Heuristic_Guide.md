# [WIP] AZtec EDS (TEM) Real-Time Engineering Heuristic Guide

> **Status:** **Work in Progress (Draft)** — Initial real-time heuristic guide and narrated video walkthrough generated from the AZtec EDS (TEM) User Guide; saved for further review and refinement on a future occasion.
> **Source Basis:** [`AZtec_EDS_TEM_User_Guide_EN.md`](../AZtec_EDS_TEM_User_Guide_EN.md) (Oxford Instruments AZtec EDS for TEM)
> **Purpose:** Fast, decision-first console reference for TEM/STEM engineers performing live EDS acquisition, verification, mapping, phase analysis, and quantification in real time.

---

## 1. Pre-Flight Hardware & Geometry Gate (Before Clicking Start)

| Gate | Target / Heuristic Rule | Why / Failure Mode Avoided |
| :--- | :--- | :--- |
| **Specimen Mounting** | Orient FIB lift-out lamella with **clear line of sight** to detector (**Config A**; avoid Cu-pillar/grid shadowing in B & C). | Eliminates spurious Cu grid fluorescence and X-ray shadowing (`Sec 2.2`). |
| **Specimen Tilt** | Tilt **20–30°** toward EDS detector when possible (minimum **≥ 7°** for Si₃N₄ mass-thickness standard). | Prevents holder & grid shadowing (`Sec 2.2`, `Sec 9.1`). |
| **Detector Insertion** | Status Bar → **EDS Detector Control → Insertion**: verify **`Fully In`** (`Activity: Stopped`). | Indeterminate or retracted position kills counts or triggers faults (`Sec 2.4.1`). |
| **Detector Cooling** | **Thermal Control**: click **Operate** and wait until status = **`Cold`** (right LED solid). | **Start** button stays disabled until cooled; warm SDD raises leakage noise (`Sec 2.4.2`). |
| **Detector Protection** | Enable **Flux Protection** (Protection tab) + confirm Low-Mag interlock. *Note:* Custom thresholds restore when AZtec opens, revert to defaults on close. | Auto-retracts SDD on extreme X-ray flux or low-mag mode (`Sec 2.4.3`). |
| **Describe Specimen** | Set **Pre-defined Elements** (green = forced include even if AutoID misses) and leave **Perform AutoID during acquisition** ON unless manually locking elements. | Guarantees expected dopants/layers are tracked from frame 1 (`Sec 3.3`). |

---

## 2. Mode Selection Heuristic (Pick the Right Navigator First)

| Real-Time Goal | Choose Navigator | Key Tip |
| :--- | :--- | :--- |
| **Find unseen phases / regions of interest fast** | **AZtecLive** (`Sec 4`) | Acquires live EDS + electron image *while moving stage*—solves similar-Z contrast blindness. |
| **Bulk / single-area spectrum check** | **Analyser** (`Sec 7–8`) | Fastest path to live **MiniQuant**, **Compare**, and **Confirm Elements**. |
| **Targeted multi-spot / particle chemistry** | **Point & ID** (`Sec 10–11`) | Image-centric (must acquire electron image first); also reconstructs spectra from SmartMaps. |
| **Interface / diffusion / layer gradients** | **Linescan** (`Sec 12–13`) | Use wide linescans + smoothing comparison when interface counts are noisy. |
| **2D spatial distribution & phase separation** | **Map** (`Sec 14–15`) | Prefer **QuantMap** (green icon) for overlapping peaks; survives mode switching (Standard/TruMap do not). |
| **Calibration, k-factors, sum-peak tuning** | **Optimise** (`Sec 16`) | Energy Cal (`K–Zn`), Beam Measurement (`Si₃N₄`), k-factors, Sum Peak Factor. |

*Tip:* Use **Guided Mode** for structured step-by-step assurance; switch **Mode Selector → Custom Mode** when you want Electron Image + Element Maps + Spectrum Viewer + Element Details docked in one 4-quadrant screen (`Sec 1.3.1`, `Sec 15.1`).

---

## 3. Pulse Processing, Energy Range & Count-Rate Rules

### Process Time (`1`–`6`) Trade-Off (`Sec 1.2.2`, `Sec 7.1.1`)
- **Process Time `1` (Shortest):** Maximum throughput / output count rate; wider peaks + higher risk of **ballistic deficit** (low-energy peak tailing) and **sum peaks**. Use for **fast qualitative mapping**.
- **Process Time `4`–`6` (Longest):** Minimum voltage noise and sharpest FWHM peak separation; lower max throughput / higher dead time. Use for **quantitative analysis**, **severe peak overlaps**, **low-energy light elements**, and **mass-thickness calibration** (guide example: ~2 kcps @ Process Time 6).
- **Golden Rule:** Watch **Acquisition Rate (Output)**, not just Input Count Rate—if input rises too high, event rejection causes output count rate to *drop*. Adjust TEM spot size / beam current to keep output near the knee of the curve for your chosen Process Time.

### Energy Range × Channels Lookup (`Sec 7.1.1`)
| Energy Range | `4096` ch | `2048` ch | `1024` ch | When to Use |
| :--- | :---: | :---: | :---: | :--- |
| **0–10 keV** | `2.5 eV/ch` | `5 eV/ch` | `10 eV/ch` | Accelerating voltage `≤ 10 kV` or low-energy detail |
| **0–20 keV** | **`5 eV/ch`** *(sweet spot)* | **`10 eV/ch`** | `20 eV/ch` | Standard TEM/STEM EDS (`> 10 kV`) |
| **0–40 keV** | `10 eV/ch` | `20 eV/ch` | `40 eV/ch` | Heavy-element high-energy K-lines in TEM |

> **Calibration Reuse Rule:** Energy calibration covers **all** process times, energy ranges, and channel counts—changing them does **not** require re-calibrating (`Sec 7.1.1`).

### Stop Condition & Pulse Pile-Up (`Sec 7.1.1`, `Sec 16.3`)
- **Auto Stop** = **300,000 counts** (default quantitative floor). Use **Live Time** (runs slower than real time to compensate dead time) for uniform dose comparisons.
- Keep **Pulse Pile-Up (Sum Peak) Correction ON** for uniform points/areas.
  - *Caveat:* Correction assumes constant count rate per energy; it is less accurate on heterogeneous areas or SmartMap-reconstructed multi-phase spectra (`Sec 7.1.1`).
  - **Classic Phantom Sum Peaks to Watch:** `Al K + Al K = 2.97 keV` (mis-ID'd as **Ag** or **Ar Kα**), `O K + Al K = 2.01 keV` (mis-ID'd as **P**), `Fe Kα + Fe Kα ≈ 12.8 keV`.
  - **Experimental Proof Test:** Lower beam current / count rate and re-acquire—a true sum peak shrinks/disappears disproportionately (`Sec 16.3`).

---

## 4. Real-Time Drift Control (`AutoLock`) Heuristic (`Sec 6`)

1. **Fix physics first** if possible: thermal soak, conductive path/carbon coat, lower probe current/voltage, faster pixel dwell.
2. **Site Precondition Rule:** Configure AutoLock on a **fresh Site** with recognizable contrast features (cannot configure on a Site that already has data or >1 image set; if images exist, re-acquire after enabling). AutoLock stays **ON across Sites and restarts** until explicitly switched Off (`Sec 6.1`).
3. **Choose AutoLock Mode:**
   - **Auto:** Default fast start for mild drift.
   - **In-Field:** Lets ROI reach the full FOV edge, *but* small drift causes immediate edge-out abort.
   - **Extended Field (+ `Maintain Object Size`):** Best for moderate/high drift. Higher **Maximum Drift %** shrinks tracking box inside FOV (e.g., `150% Max Drift` → `25%` initial Drift Extent).
   - **Frame-by-Frame:** Best for fast multi-frame EDS maps in Extended Field mode.
   - **Predictive Drift Correction:** Enable ONLY when **AutoLock Progress** yellow trace shows **smooth, consistent unidirectional drift** (not random vibration).
4. **Live Mini View Traffic Light (`Sec 6.2`):**
   - **AutoLock History (Histogram):** Peak clustered on the **LEFT** = stable. Peak shifting **RIGHT** = **STOP acquisition**, stabilize specimen, or shorten **Measurement Interval** (`5 s – 30 min`).
   - **AutoLock Info (`Drift Extent %`):** **Green** (safe) → **Yellow** (approaching FOV edge) → **Red** (imminent abort).

---

## 5. Live Spectrum Verification & MiniQuant Rules (`Sec 7.1.3`, `Sec 7.2`)

Run this 5-step audit before trusting any quantitative number:
1. **Start with the largest peak:** Click **`?` (Show Possible Elements)** → double-click peak → inspect stacked candidate list on the right (`Sec 7.2.1`).
2. **Check all family lines (`Show Markers`):** **K = Red**, **L = Green**, **M = Purple**. A true element must show consistent secondary lines (e.g., Kβ/Lβ) where excited.
3. **Overlay `Show Fitted Spectrum` (FLS):** Any residual gap between measured and fitted curves signals a **missed trace element** or **misidentified peak overlap** (`Sec 7.2.2`).
4. **Toggle `Show Without Pulse Pile-Up Correction`:** Visually confirms which peaks were removed as sum-peak artifacts (`Sec 7.2.2`).
5. **Apply the MiniQuant Statistical Significance Rule (`Sec 7.1.3`):**
   - **Red Element Symbol** = peak area **`< 10σ`** (low statistical reliability—do not report high-confidence wt% without longer counts).
   - **Extend vs. Stop Heuristic:**
     - `wt% > σ` (e.g., `0.20 ± 0.12 wt%`): **Extend acquisition time** to improve precision.
     - `wt% < σ` (e.g., `0.20 ± 0.40 wt%`): **Stop extending**—element is at/below detection limit.

---

## 6. Quantification, Mass-Thickness & Mapping Heuristics

### Standard Cliff-Lorimer Quantification (`Sec 7.3`, `Sec 14.1.1`, `Sec 16.2`)
- **Equation:** $C_A / C_B = K_{AB} \cdot (I_A / I_B)$ (thin-film ratio; no thick-SEM ZAF matrix correction).
- **Processing Option:** Use **All Elements** for alloys/semiconductors where all elements are X-ray detectable; use **Oxide Stoichiometry** (set oxygen ion count + valency) for oxides/minerals where O is constrained.
- **Grid / Coating Cleanup:** Add TEM Cu grid or protective oxide/carbon coating elements to **Strip Element Peaks** / **Deconvolve Elements**—their peaks are stripped for accurate overlap math without being quantified (except O when calculated by stoichiometry).
- **Noise Cutoff:** Enable **Threshold Quant Results** at default **`3σ`** (99.7% confidence) to zero out insignificant trace noise/negatives.
- **Absorption Correction:** Enter **Thickness (nm)** and **Density (g/cm³)** in Quant Settings, then click **Re-Quantify** (or **Apply and Save**).

### Mass-Thickness Measurement Workflow (`Sec 9`, `Sec 16.1.2`)
- Standard: Oxford **Si₃N₄ membrane on Si support** (**P/N `51-1606-058`**), thin film facing beam, low-background Be holder, tilt **≥ 7°**.
- **Beam Measurement Gate:** Element = **`Si`**, Total Counts = **`600k`**, verify **no spurious Al peak**, repeat measurement and require **`≤ 2%` fluctuation** (beam stability), check a **600 × 600 µm** X/Y grid for holder shadowing.
- **Hard Rules:**
  - Ratio Standard **must** be **`Si K`** (other elements trigger warning).
  - **Cannot** combine with **Oxide by Stoichiometry** (run conventional Cliff-Lorimer using the thickness measured with direct O instead).
  - For **inhomogeneous / layered / embedded-particle** samples, check **Disable Absorption Correction** and use **areal density (`µg/cm²`)** instead of wt%.

### Mapping & `AutoPhaseMap` (`Sec 14`, `Sec 15`)
- **Map Mode Hygiene:** Standard = **Red**, TruMap = **Yellow**, QuantMap = **Green**. Switching away from Standard/TruMap discards them; **QuantMap** persists in `TEM Map Quant Results` and handles peak overlaps via deconvolution.
- **Reprocess Rule:** After changing **QuantMap Settings**, **Pixel Binning Factor**, or **Element List**, you **must click `Reprocess`**!
- **True Visual Comparison:** Enable **Discrete Color** + **Normalize Brightness** so identical colors mean identical concentration/count bands across different elemental maps (otherwise Auto Brightness scales every map independently to all 12 colors).
- **`AutoPhaseMap` (`Analyze Phases`) Tuning:**
  - Best run **after** map acquisition completes and elements are confirmed.
  - **Boundary Tolerance:** **Low** = pure phase spectra (mixed boundary pixels appear black); **High** = every pixel forced into best-fit phase (minor neighbor bleed).
  - **Grouping Level:** If real phases are merged together, **lower Grouping Level** first until all distinct phases separate, then right-click → **Merge Into...** on duplicates.
  - **Normalize:** Keep **OFF** by default for maximum selectivity; enable **ONLY** when wide FOV efficiency, beam current drift, LAM multi-FOV, or variable sample thickness alters intensity of the same phase.

### Calibration (`Optimize`, `Sec 16.1`)
- **Energy Calibration:** Permitted elements: **`K, Ca, Sc, Ti, V, Cr, Mn, Fe, Co, Ni, Cu, Zn`**. Prefer pure **`Co`, `Ni`, or `Cu`** with **no overlapping peaks within `100 eV`** (compounds can shift line energies by up to `2 eV`).

---

## 7. Real-Time Symptom → Root Cause → Immediate Action Table

| Live Symptom at Console | Likely Root Cause | Immediate Action in AZtec |
| :--- | :--- | :--- |
| **Start button disabled** | Detector warm (`Standby`/`Cooling`) or not `Fully In` | Open **EDS Detector Control** → **Operate** (wait for **`Cold`**) & **Insertion → In**. |
| **Detector suddenly retracts** | **Low-Mag Protection** or **Flux Protection** tripped | Switch out of low-mag / lower TEM beam current, then click **Insertion → In**. |
| **Unexpected P (2.01 keV), Ag (2.97 keV), or 12.8 keV peak** | **Pulse Pile-Up (Sum Peak)** from high count rate (`O+Al`, `Al+Al`, `Fe+Fe`) | Toggle **Show Without Pulse Pile-Up Correction**; lower beam current / check **Pulse Pile-Up Correction**. |
| **Low-energy tailing on peaks** | **Ballistic deficit** (Process Time too short) or **ICC** | Increase **Process Time** (toward `4`–`6`) and reduce input count rate. |
| **Output count rate drops as you raise beam current** | Pulse processor saturation / dead-time rollover | Reduce TEM spot size / beam current or shorten **Process Time** if mapping. |
| **Element symbol turns RED in MiniQuant** | Peak area `< 10σ` (low statistical confidence) | Check `wt%` vs `σ`: extend live time if `wt% > σ`; accept as near/below DL if `wt% < σ`. |
| **AutoLock History peak moves to the RIGHT** | High/unstable drift exceeding tracking cadence | Pause & stabilize specimen; switch to **Extended Field**, shorten **Measurement Interval**, or enable **Frame-by-Frame** / **Predictive** (if linear). |
| **QuantMap looks wrong after editing elements/binning** | Stale `TEM Map Quant Results` container | Click **Reprocess** (or **Apply and Save** in QuantMap Settings). |
| **Strong Cu signal not from sample** | FIB lift-out Cu grid fluorescence / shadowing | Rotate to **Config A** line-of-sight, tilt **20–30°**, and add `Cu` to **Strip Element Peaks**. |
| **Two distinct phases merged in `AutoPhaseMap`** | **Grouping Level** too high (or thickness variation) | Lower **Grouping Level** (then manually **Merge Into...**); enable **Normalize** only if sample thickness/beam varies. |
