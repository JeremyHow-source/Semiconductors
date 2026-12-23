# Zone 2A Dossier — GAA Nanosheet Selective Etch & A16 Cryogenic HAR Etch

> **Studio Module:** `Zone 2 · Plasma Etch Bay` · **3D Fab Prim Paths:** `/World/Equipment/Etch_Cluster_L1`, `Etch_Cluster_L2`, `Etch_Cluster_L3`
> **Covered Variants:** Lam Research Kiyo / Vantex (6-Chamber GAA Etch) · Tokyo Electron (TEL) Tactras / Certas Cryo HAR Etch · Applied Materials Sym3 Y Magnum

---

## 1. Internal Operating Physics & Process Mechanisms

Transitioning from FinFET to **TSMC N2 Gate-All-Around (GAA) Nanosheets** and **A16 Super Power Rail (SPR)** backside power delivery turns plasma etching into a 3D atomic sculpting problem with selectivity requirements exceeding **>100:1**.

1. **Radial Vacuum Transfer Core:** A central octagonal/hexagonal ultra-high-vacuum transfer chamber (`<10⁻⁶ Torr`) houses a dual-blade robotic arm moving 300 mm wafers from dual N₂-purged load locks to 6 independent process chambers without breaking vacuum (preventing native $\text{SiO}_2$ growth).
2. **Inductively Coupled Plasma (ICP) & Dual-RF Pulsing (`Lam Kiyo` / `AMAT Sym3 Y`):**
   - A top RF coil (13.56 MHz) ignites a dense plasma of reactive radicals ($\text{F}^*$, $\text{Cl}^*$, $\text{CF}_x^*$).
   - An independent bottom RF bias applied to the electrostatic chuck (ESC) accelerates ions vertically across the plasma sheath to achieve anisotropic trench/fin sidewalls, while synchronous **RF pulsing** dissipates charge buildup in deep high-aspect-ratio (HAR) trenches.
3. **Isotropic SiGe Nanosheet Release (`N2 GAA`):** Alternating epitaxial layers of $\text{Si}$ and $\text{Si}_{0.75}\text{Ge}_{0.25}$ are etched laterally using selective radical chemistry that carves away sacrificial $\text{SiGe}$ *between* the silicon channels while leaving 5 nm silicon nanosheets suspended in space with angstrom-level uniformity.
4. **Cryogenic HAR Etch (`TEL Tactras / Certas` for `A16 SPR`):** Cooling the electrostatic chuck below **$-60\text{ °C}$** freezes fluorocarbon/HF reaction byproducts cleanly onto trench sidewalls—dramatically accelerating etch rate while preventing sidewall bowing, twisting, or CD blowout on deep backside power vias reaching transistor source/drain nodes.

---

## 2. Internal Parts Breakdown

| Part ID | Internal Sub-Assembly | Material / Vendor | Critical Role & Failure Mode |
| --- | --- | --- | --- |
| `p1` | **RF Matching Network & Spiral ICP Coil** | Lam / AMAT / TEL | Couples 13.56 MHz plasma power uniformly; plasma non-uniformity causes center-to-edge CD skew. |
| `p2` | **Gas Showerhead & Quartz Dielectric Window** | Ceramic $\text{Y}_2\text{O}_3$ / Quartz | Injects multi-zone etch gases ($\text{SF}_6$, $\text{C}_4\text{F}_8$, $\text{HBr}$, $\text{Cl}_2$); polymer flaking causes killer particle fallout. |
| `p3` | **Plasma Sheath & Optical Emission Endpoint (OES)** | TSMC APC Closed-Loop | Monitors spectral lines ($\text{SiF}$, $\text{GeF}$, $\text{CO}$) at >100 Hz to stop etch within ±0.2 nm of nanosheet boundary. |
| `p4` | **Multi-Zone Electrostatic Chuck (ESC) & Cryo Plate** | AlN Ceramic + Chiller | Clamps 300 mm wafer with He backside cooling (down to $-60\text{ °C}$ in TEL Cryo); chuck arcing pits silicon backsides. |
| `p5` | **Dual-Blade Vacuum Wafer Transfer Robot** | Central UHV Core | Cycles wafers across 6 process chambers + load locks in vacuum; robot drift causes wafer edge chipping. |
| `p6` | **Symmetric Turbo-Molecular Pump & Throttle Valve** | Sub-Chamber Exhaust | Holds exact 5–50 mTorr residence time; asymmetric pumping tilts etch profiles across the wafer. |
| `p7` | **Rear Cryogenic Chiller & Local Gas Abatement** | TEL Cryo / Sub-Fab | Supplies sub-zero dielectric coolant and scrubs toxic/PFC exhaust gases before house abatement. |

---

## 3. TSMC Foundry Benchmark Context

- **Multi-Vendor Best-of-Breed:** TSMC deliberately deploys **Lam Kiyo** for conductor/GAA nanosheet release, **TEL Cryo** for extreme-aspect-ratio A16 backside vias, and **AMAT Sym3 Y Magnum** for low-damage ULK BEOL damascene trenches—tying all three into **TSMC Advanced Process Control (APC)** so OES spectra feed forward immediately to Zone 2B ALD and Zone 3 CMP.
- **Related Repository Handbooks:** [TSMC GigaFab Benchmark](../TSMC_GigaFab_Benchmark.md) · [Failure Analysis of ICs](../../index.html?book=fa-ic) · [3D Microelectronic Packaging (TSV DRIE)](../../index.html?book=3d)
