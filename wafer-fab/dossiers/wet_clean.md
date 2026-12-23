# Zone 3B Dossier — Single-Wafer Wet Clean, Megasonics & IPA Marangoni Dry

> **Studio Module:** `Zone 3 · Wet Clean Bay` · **3D Fab Prim Paths:** `/World/Equipment/WetClean_R1`, `WetClean_R2`
> **Covered Variants:** SCREEN Holdings SU-3300 (16-Chamber Single-Wafer) · Scientech (Taiwan Co-Developed) / TEL CELLESTA Advanced Packaging & Post-Etch Clean

---

## 1. Internal Operating Physics & Pattern-Collapse Prevention

A modern 300 mm N2/A16 wafer undergoes **>100 wet cleaning steps**—after every etch, ash, CMP, and prior to every epitaxy, ALD, and SoIC-X hybrid bond. At sub-2 nm pitch, **conventional spin-rinse-dry (SRD) destroys delicate suspended nanosheets and high-aspect-ratio fins** via capillary Laplace forces.

1. **Multi-Tier Single-Wafer Spin Chambers (`SCREEN SU-3300`):** Stacks up to 16 independent single-wafer chambers in 4 vertical tiers, replacing legacy batch wet benches so every 300 mm wafer sees **fresh, point-of-use heated chemicals** with zero wafer-to-wafer cross-contamination.
2. **Electrostatic Particle Lift-Off (SC1 / SC2 / DHF / Post-CMP):**
   - **SC1 ($\text{NH}_4\text{OH} + \text{H}_2\text{O}_2 + \text{DIW}$):** Shifts zeta potential ($\zeta$) of both silicon and silica abrasive particles strongly negative so double-layer repulsion lifts nanoparticles off while gently undercutting ~0.2 nm of oxide.
   - **SC2 ($\text{HCl} + \text{H}_2\text{O}_2 + \text{DIW}$):** Complexes and removes trace metallic contaminants ($\text{Cu}$, $\text{Fe}$, $\text{Ni}$) that would kill gate oxide breakdown voltage.
   - **DHF (Dilute HF):** Strips native oxide cleanly right before SiGe epitaxy or Ru/Cu metallization.
   - **Megasonic Nozzle (~1 MHz):** Acoustic streaming shrinks the fluid boundary layer down to ~0.5 µm to dislodge <20 nm slurry particles without cavitation damage to fragile 5 nm nanosheets.
3. **IPA Marangoni Vapor Drying (Zero Pattern Collapse):**
   - Capillary collapse pressure scales with liquid surface tension $\gamma$: $\Delta P = \frac{2\gamma\cos\theta}{d}$. Pure DI water ($\gamma \approx 72\text{ mN/m}$) pulls neighboring high-aspect-ratio structures together until they permanently snap (stiction).
   - Dispensing warm **isopropyl alcohol (IPA) vapor** ($\gamma \approx 21\text{ mN/m}$) across the receding DIW meniscus creates a surface-tension gradient (**Marangoni flow**) that smoothly pulls water out of nanometer gaps with near-zero watermark residue and zero fin/nanosheet collapse!

---

## 2. Internal Parts Breakdown

| Part ID | Internal Sub-Assembly | Material / Vendor | Critical Role & Failure Mode |
| --- | --- | --- | --- |
| `p1` | **16-Chamber Multi-Tier Clean Frame** | SCREEN SU-3300 / Scientech | Processes up to 16 wafers concurrently; maximizes WPH per cleanroom square meter. |
| `p2` | **High-Speed Vacuum / Grip-Pin Spin Chuck** | PTFE / PEEK Non-Contact | Spins 300 mm wafer 50–2,000 RPM without scratching backside; pin wear sheds polymer defects. |
| `p3` | **Oscillating Multi-Chemical Dispense Arm** | PFA Fluoropolymer | Sweeps SC1, SC2, DHF, and ozonated DIW evenly center-to-edge; nozzle drips cause watermarks. |
| `p4` | **1 MHz Megasonic Acoustic Transducer** | Quartz Piezo Transducer | Acoustic micro-streaming dislodges sub-20 nm CMP silica particles; over-power fractures fragile fins. |
| `p5` | **IPA Vapor / $\text{N}_2$ Marangoni Dry Hood** | Heated $\text{N}_2$ + IPA Manifold | Eliminates capillary Laplace stiction on N2 nanosheets & prevents oxygen-induced drying spots. |
| `p6` | **3-Tier Segregated Chemical Splash Cup** | Movable Acid/Alkali/Solvent Cups | Moves vertically to separate HF, $\text{NH}_4\text{OH}$, and IPA drains for safe recycling & zero exothermic mixing. |
| `p7` | **Point-of-Use Inline Heater & Sub-10nm Filter** | Ultra-Pure PFA / PTFE | Filters chemicals down to <5 nm right before nozzle dispense; filter shedding causes sudden defect excursions. |

---

## 3. TSMC Foundry Benchmark Context

- **Tier-1 + Taiwan Co-Development Strategy:** TSMC pairs **SCREEN SU-3300** (global #1 front-end single-wafer wet clean) with **Scientech** (Taiwanese co-developed wet-etch & flux/slurry cleaning platforms) to rapidly scale **CoWoS / 3DFabric** and N2 capacity while cutting tool lead times in half.
- **Related Repository Labs:** [CMP 60 FPS Defect Lab & IPA Marangoni Video (Ch. 9)](../../CMP/index.html) · [CMP 3D Polisher Lab](../cmp-lab.html) · [Manual DI Flush Video Lab](../../Failure/video_lab/index.html?part=part1&ch=xs_rinse)
