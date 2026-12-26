# 📚 Semiconductor Reading Notes

[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20Me%20☕-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/jeremyhow)
[![Link Health CI](https://github.com/JeremyHow-source/Semiconductors/actions/workflows/link-check.yml/badge.svg)](https://github.com/JeremyHow-source/Semiconductors/actions/workflows/link-check.yml)

A curated collection of technical reading notes on semiconductor engineering, failure analysis, IC packaging, and advanced 3D microelectronic packaging.

## 📖 Live Site (Consolidated Hub)

- **[🌐 Semiconductors Command Hub (3D Fab, 7 Studios, Labs & 7 Handbooks) →](https://jeremyhow-source.github.io/Semiconductors/)**
- **3D GigaFab & 7 Internal Equipment Studios:**
  - **[🏭 300mm TSMC-Benchmarked GigaFab Walkthrough (5 Zones · 22 Tools) →](https://jeremyhow-source.github.io/Semiconductors/wafer-fab/)**
  - **[🔬 Interactive Internal Equipment Studios (EUV · GAA Etch · ALD/SABRE · Wet Clean · CD-SEM/OHT · 3DFabric) →](https://jeremyhow-source.github.io/Semiconductors/wafer-fab/studio.html?module=euv)**
  - **[⚙️ Zone 3A Hero Studio: 7-OEM 300mm CMP Polisher & Vibration Isolation Lab →](https://jeremyhow-source.github.io/Semiconductors/wafer-fab/cmp-lab.html)**
- **Interactive Physics Simulators & Video Labs:**
  - **[🧪 CMP Process Physics & Real-Time Defect State-Space Lab (Sim + 5:11 Video) →](https://jeremyhow-source.github.io/Semiconductors/CMP/)**
  - **[🎬 Failure Analysis Physics Video Lab (Cross-Sectioning, SEM & FIB) →](https://jeremyhow-source.github.io/Semiconductors/Failure/video_lab/)**
  - **[⚛️ Oxford AZtec EDS (TEM) Real-Time Engineering Console →](https://jeremyhow-source.github.io/Semiconductors/AZtec_EDS_TEM/real_time_aid/)**
- **[🧭 Inclusive & Sensory-Aware Content Design First Principles →](CONTENT_DESIGN_PRINCIPLES.md)**

## 🏭 OpenUSD 300mm Semiconductor Wafer Fab Model

A modular, `usdchecker`-validated **OpenUSD** (`Z-up`, meters) **TSMC GigaFab-benchmarked (N2 / A16 SPR / A14)** 300mm semiconductor wafer fab (`49m × 22m`, 5 cleanroom zones including Zone 5 **3DFabric™ SoIC-X / CoWoS-L & SMP Digital Twin**, 20 vendor-specific & TSMC in-house equipment models, dual-tier **Multi-Level Express OHT** rails with 14 animated shuttles, and interactive ownership filtering), compiled to WebGL for browser walkthroughs and collaborative community suggestions:

- **TSMC GigaFab Benchmark Dossier:** [`wafer-fab/TSMC_GigaFab_Benchmark.md`](wafer-fab/TSMC_GigaFab_Benchmark.md) (N2/A16/A14 vs Intel 18A & Samsung SF2, TSMC proprietary in-house systems vs Taiwan co-developed vs Tier-1 global vendors)
- **Master USD Stage:** [`wafer-fab/fab_master.usda`](wafer-fab/fab_master.usda)
- **Standalone Vendor & TSMC USD Assets:** [`wafer-fab/assets/`](wafer-fab/assets) (ASML `NXE:3800E` + `EXE:5000` High-NA + inline TEL `LITHIUS Pro Z`, TSMC Fab 3 CNT EUV Pellicle + Lasertec `ACTIS A150`, Lam `Kiyo`/TEL Cryo/AMAT `Sym3` etch, AMAT `Endura`/ASM `XP8` ALD/Lam `SABRE` dep, AMAT `Reflexion` + Ebara `F-REX300XA` CMP, SCREEN `SU-3300`/Scientech clean, KLA `3935`/Hitachi `CG7300` + TSMC AI ADC, Murata/Daifuku + Gudeng EUV Dual-Pod stocker, TSMC `SoIC-X` + `CoWoS-L` 5.5× + `SMP` console, and Multi-Level Express OHT)
- **Composed USD Layers (5):** [`wafer-fab/layers/`](wafer-fab/layers) (`overrides.usda`, `lighting.usda`, `materials.usda`, `layout.usda`, `architecture.usda`)
- **Parametric Spec & Tooling:** [`wafer-fab/config.py`](wafer-fab/config.py), [`wafer-fab/scripts/`](wafer-fab/scripts) (OpenUSD builder, Blender ↔ USD two-way sync, GLB exporter, and GitHub Issue → USD importer)
- **Hero 300mm CMP Cutaway & 7-OEM Live Architecture Lab:** [`wafer-fab/cmp-lab.html`](wafer-fab/cmp-lab.html), [`wafer-fab/subfab_pit.usda`](wafer-fab/subfab_pit.usda), [`wafer-fab/assets/oems/`](wafer-fab/assets/oems) (7 collision-verified switchable OpenUSD OEM machines: AMAT Reflexion 4-pad/6-head, Ebara F-REX dual-module swing-arm, Hwatsing Universal-300, KC Tech Ventus enclosed chambers, ACM Ultra SFP non-contact electrolyte bowls, ACCRETECH/DISCO 3-chuck cup-wheel grinder + TAIKO CMP, and Axus Capstone dual 150/200mm SiC), plus [`wafer-fab/CMP_Research_and_Architecture.md`](wafer-fab/CMP_Research_and_Architecture.md) (25 cited sources & 4-layer vibration isolation simulator)
- **Interactive Internal Equipment Studios (6 Modules + 6 Engineering Dossiers):** [`wafer-fab/studio.html`](wafer-fab/studio.html), [`wafer-fab/studio_data.js`](wafer-fab/studio_data.js), [`wafer-fab/dossiers/`](wafer-fab/dossiers) (live animated cutaways, 0–100% exploded sub-assemblies, clickable `p1`–`p7` internal parts breakdown, live physics sliders, and KaTeX-rendered dossiers for Zone 1 EUV & TSMC CNT Pellicle, Zone 2A GAA/Cryo Etch, Zone 2B ALD/SABRE 3D, Zone 3B Wet Clean/Marangoni, Zone 4 CD-SEM/AI ADC/Multi-OHT, and Zone 5 3DFabric SoIC-X/CoWoS-L/SMP)
- **Unified Repo Suite Navigator:** [`shared/nav.js`](shared/nav.js) (`Explore Hub ⌘K` consolidated launcher embedded across all pages)
- **Web Walkthrough & Collaborative Pins:** [`wafer-fab/index.html`](wafer-fab/index.html) + [`wafer-fab/fab.glb`](wafer-fab/fab.glb) (WASD walkthrough, Orbit/Pan, 1-click entry into every tool's Internal Studio, and Minecraft-style 3D suggestion pins backed by GitHub Issues labeled `fab-suggestion`)

## 📘 Books Covered

| Book | Chapters | Topics |
|------|----------|--------|
| **Failure Analysis of Integrated Circuits** | Ch. 3–15 | Electrical fault isolation, SEM, FIB, EDS, AES, SIMS, FTIR, sample prep |
| **Failure Analysis — Bâzu (2011)** | Ch. 1–8 | Reliability theory, bathtub curve, acceleration models, failure mechanisms |
| **Reliability Technology for IC Packaging** | Ch. 1–2 | Package types, material properties, CTE, thermal/electrical fundamentals |
| **3D Microelectronic Packaging** | Ch. 4, 6, 8–10 | TSV, micro-Raman, metal pumping, Cu microstructure, SAB, hybrid bonding, Cu sintering, TCB, process materials |
| **Bruker QUANTAX EDS Advanced Training** | Modules 1–5 | SDD detector physics, pulse processing, beam-matter interactions, interaction volumes, specimen prep, ZAF/$\Phi(\rho z)$ matrix corrections, standardless vs standard quantification, carbon anomaly analysis |

## ☕ Support This Project

If you find these notes useful for your studies or work, please consider supporting me!

<a href="https://ko-fi.com/jeremyhow" target="_blank">
  <img src="https://storage.ko-fi.com/cdn/kofi2.png?v=3" alt="Buy Me a Coffee at ko-fi.com" height="50">
</a>

Every contribution helps me continue curating and expanding this semiconductor knowledge base. Thank you! 🙏

## 📝 Features

- **Automated Link Health CI ([`.github/workflows/link-check.yml`](.github/workflows/link-check.yml))** — Zero-dependency static + headless Chrome E2E verifier ([`scripts/check_links.py`](scripts/check_links.py)) auditing all links, dossiers, studios, and handbooks under `/Semiconductors/` on every push and weekly
- **3D Interactive Wafer Fab (`wafer-fab/`)** — First-person WASD walkthrough, orbit/pan viewer, live animated OHT shuttles, and collaborative Minecraft-style 3D suggestion pins synced via GitHub Issues (`fab-suggestion`) back to OpenUSD
- **Waterfall Markdown View** — Full-length, continuous reading with embedded figures, tables, and Mermaid diagrams
- **Snippet Card View** — Quick-reference cards with search and section filtering
- **Multiple Themes** — Dracula (default), Deep Blue, Dark Amethyst, Forest Dark, Amber/Copper, Electric Cyan (Bruker EDS)
- **Technical Figures** — Generated diagrams illustrating key packaging concepts and processes
- **Mermaid Diagrams** — Interactive flowcharts, process maps, and decision trees

## 📂 Repository Structure

```
├── index.html                        # Main interactive web application
├── CONTENT_DESIGN_PRINCIPLES.md      # Inclusive, neurodivergent & sensory-aware content first principles
├── CMP/                              # Semiconductor CMP Real-Time State-Space Defect Lab & Video
│   ├── index.html                    # 60 FPS 12-variable + custom-variable CMP sandbox, 4 live canvases & adaptive video lab
│   ├── cmp_engine.js                 # Preston MRR, Stribeck, Cu-BTA, Dishing/Erosion, Glazing, LPC, 300mm WIWNU% engine
│   ├── CMP_Manufacturing_Defects_Guide.md # Quantitative CMP defect equations, root causes & mitigation handbook
│   ├── chapters.json                 # Exact 9-chapter timestamps synced with narrated video
│   ├── captions/cmp_en.vtt           # WebVTT closed captions
│   ├── posters/cmp_defects_poster.jpg # Video poster preview frame
│   └── videos/cmp_process_defects_v1.mp4 # 9-chapter narrated 24 FPS physics video (5:11, incl. Marangoni vs. SRD)
├── wafer-fab/                        # Interactive 3D 300mm Wafer Fab (WebGL + OpenUSD sources)
│   ├── index.html          # Browser 3D walkthrough, orbit/pan & collaborative suggestion pins
│   ├── fab.glb             # Compiled WebGL fab model (exported from fab_master.usda)
│   ├── suggestions.json    # Curated roadmap pins (merged live with GitHub Issues)
│   ├── fab_master.usda     # Modular OpenUSD master stage
│   ├── config.py           # Single-source-of-truth dimensions & tool placement
│   ├── cmp-lab.html        # 7-OEM live-swappable 3D CMP Lab, wafer-contact views & 4-layer vibration simulator
│   ├── subfab_pit.glb      # Shared decoupled sub-fab concrete waffle-slab pit & walkway
│   ├── oems/               # 7 compiled switchable OEM CMP WebGL assemblies (cmp_amat.glb .. cmp_axus.glb)
│   ├── assets/             # Standalone OpenUSD equipment assets + assets/oems/ (7 OEM CMP .usda files)
│   ├── layers/             # 5 composed USD layers (overrides, lighting, materials, layout, architecture)
│   ├── launch_blender.sh   # Local Blender 5.3 <-> OpenUSD live-sync workspace launcher
│   └── scripts/            # OpenUSD builder, Blender two-way sync, GLB export & GitHub Issue sync
├── vendor/                 # Local offline libraries (marked, mermaid, katex, three.js)
├── Failure/                 # Failure analysis notes & interactive physics video lab
│   ├── video_lab/           # Narrated 24 FPS HTML5 video player & chapter navigator
│   │   ├── index.html       # Adaptive Part 1 + Part 2 player (Visual-Spatial, Auditory-Sequential, Calm/Low-Stim, Captions)
│   │   ├── lab_data.js      # Synced chapter transcripts, analogies, deep-why physics & holistic maps
│   │   ├── captions/        # WebVTT closed captions (part1_en.vtt, part2_en.vtt)
│   │   ├── chapters.json    # Exact ffprobe chapter timestamps
│   │   ├── posters/         # Video preview poster frames
│   │   └── videos/          # allied_cross_section_flow_v5.mp4 (Part 1) & sem_fib_flow_v1.mp4 (Part 2)
│   ├── FA_IC_Notes.md
│   ├── Bazu_FA_Notes.md
│   ├── IC_Packaging_Reliability_Notes.md
│   ├── Bruker_EDS_Training_Notes.md
│   └── extracted_assets/    # High-resolution EDS figures, spectra, and schematics
├── Packaging/               # 3D packaging notes
│   ├── 3D_Microelectronic_Packaging_Notes.md
│   └── figures/             # Technical figures and diagrams
└── README.md
```

## 🛠️ Tech Stack

- **HTML/CSS/JS** — Single-page application, no build step required
- **[OpenUSD](https://openusd.org/) + [Three.js](https://threejs.org/)** — Modular `.usda` scene authoring compiled to `.glb` for offline-ready WebGL walkthroughs
- **[Marked.js](https://marked.js.org/)** — GitHub Flavored Markdown rendering
- **[Mermaid.js](https://mermaid.js.org/)** — Interactive diagram rendering
- **GitHub Pages** — Static hosting

---

<p align="center">
  <a href="https://ko-fi.com/jeremyhow">
    <img src="https://img.shields.io/badge/☕_Buy_me_a_coffee-Support_on_Ko--fi-FF5E5B?style=for-the-badge" alt="Support on Ko-fi">
  </a>
</p>

<p align="center">
  Made with ❤️ by <a href="https://ko-fi.com/jeremyhow">Jeremy</a>
</p>
