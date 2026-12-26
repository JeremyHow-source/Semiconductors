# Zone 2B Dossier — Atomic Layer Deposition (ALD), Selective Epi & SABRE 3D Plating

> **Studio Module:** `Zone 2 · Deposition, ALD & Plating Bay` · **3D Fab Prim Paths:** `/World/Equipment/Dep_CVD_R1`, `Dep_CVD_R2`, `Dep_CVD_R3`
> **Covered Variants:** ASM International XP8 QCM ALD · Applied Materials Endura / Centura PVD + Epi · Lam Research Striker ALD & SABRE 3D Cu Electroplating

---

## 1. Internal Operating Physics & Process Mechanisms

Once Zone 2A suspends N2 silicon nanosheets and opens deep BEOL/backside trenches, Zone 2B builds the **atomic-scale gate stack**, **ultra-thin barrier liners**, and **void-free copper interconnects**.

1. **Self-Limiting 4-Step Atomic Layer Deposition (`ASM XP8 QCM`):**
   - **Pulse A (Precursor):** Metal-organic precursor (e.g., $\text{HfCl}_4$ or $\text{TiCl}_4$) chemisorbs onto every exposed surface of the suspended 360° nanosheets until every surface reactive site saturates (self-limiting).
   - **Purge 1 ($\text{N}_2/\text{Ar}$):** High-flow inert gas sweeps excess precursor out so no gas-phase CVD particles form.
   - **Pulse B (Co-Reactant):** $\text{H}_2\text{O}$ / $\text{O}_3$ / $\text{NH}_3$ plasma converts the chemisorbed layer into **1 exact atomic monolayer (~0.1 nm)** of high-k $\text{HfO}_2$ or work-function metal ($\text{TiN}$, $\text{TiAlC}$).
   - **Purge 2:** Clears reaction byproducts; repeating 15–40 cycles wraps the GAA channel with **100% step coverage** inside sub-10 nm gaps, directly enabling **TSMC NanoFlex** multi-$V_t$ cell libraries.
2. **UHV Selective Epitaxy & PVD Barrier Liners (`AMAT Endura / Centura`):**
   - Grows alternating crystalline $\text{Si}/\text{SiGe}$ superlattices and strained source/drain stressors, then transfers wafers under unbroken $10^{-8}\text{ Torr}$ vacuum into PVD chambers sputtering **Ru / TaN / Cu seed** liners (eliminating interface oxidation that would spike via resistance).
3. **Bottom-Up Electrochemical Superfill (`Lam SABRE 3D`):**
   - Immerses the seed-coated 300 mm wafer face-down in a $\text{CuSO}_4 + \text{H}_2\text{SO}_4$ electrolyte fountain cell containing **suppressors, accelerators (SPS), and levelers**. Accelerators concentrate at the bottom of nanoscale damascene trenches and deep TSVs, plating copper **bottom-up without pinch-off seams or voids**—minimizing electromigration (EM) failures and feeding directly into Zone 3 CMP planarization.

---

## 2. Internal Parts Breakdown

| Part ID | Internal Sub-Assembly | Material / Vendor | Critical Role & Failure Mode |
| --- | --- | --- | --- |
| `p1` | **Fast-Switch ALD Precursor Manifold & Ampoules** | ASM XP8 / Lam Striker | Switches precursor/purge valves in <50 ms; valve lag causes parasitic CVD thickening & seam voids. |
| `p2` | **Micro-Volume Showerhead & Heated Chamber Lid** | Nickel / Quartz | Distributes atomic gas pulses uniformly across 300 mm; cold spots condense precursor droplets. |
| `p3` | **360° GAA Nanosheet Conformal Wrap Zone** | High-k $\text{HfO}_2$ + WFM | Coats top, bottom, and sides of suspended Si channels; incomplete wrap causes threshold voltage ($V_t$) shift. |
| `p4` | **PVD Magnetron Target & UHV Chamber (`Endura`)** | Ru / Ta / Cu Ultra-Pure | Sputters 1–3 nm barrier/seed liners; target overhang pinches trench openings before Cu fill. |
| `p5` | **SABRE 3D Fountain Plating Cell & Cu Anode** | Lam Research | Drives bottom-up Cu superfill using suppressor/accelerator chemistry; additive imbalance creates keyholes/voids. |
| `p6` | **Heated Susceptor Pedestal & Temp Zones** | Ceramic Multi-Zone | Holds 250–650 °C within ±0.5 °C; thermal gradient shifts ALD growth-per-cycle (GPC) edge-to-center. |
| `p7` | **High-Throughput Quad-Module Transfer Frame** | ASM / AMAT / Lam | Runs 4+ reactors in parallel per footprint to offset ALD's slow monolayer-by-monolayer cycle speed. |

---

## 3. TSMC Foundry Benchmark Context

- **NanoFlex & A16 Backside Metallurgy:** TSMC's N2 *NanoFlex* design-technology co-optimization relies on angstrom-controlled multi-work-function ALD stacks (`ASM XP8`), while A16 *Super Power Rail* relies on low-resistance Ru/W/Cu gapfill (`AMAT Endura` + `Lam SABRE 3D`) to cut IR drop by 15–20%.
- **Related Repository Handbooks & Live Labs:** [Live Interactive CVD & PVD Process Lab](../dep-lab.html) · [TSMC GigaFab Benchmark](../TSMC_GigaFab_Benchmark.md) · [Bâzu Reliability & Electromigration](../../index.html?book=bazu) · [Bruker QUANTAX EDS Analysis](../../index.html?book=bruker-eds) · [Oxford AZtec TEM EDS](../../index.html?book=aztec-eds-tem)
