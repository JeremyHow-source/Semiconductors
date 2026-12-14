# 📚 Semiconductor Reading Notes

[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20Me%20☕-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/jeremyhow)

A curated collection of technical reading notes on semiconductor engineering, failure analysis, IC packaging, and advanced 3D microelectronic packaging.

## 📖 Live Site

**[🌐 View the Interactive Notes →](https://jeremyhow-source.github.io/Semiconductors/)**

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

- **3D Interactive Wafer Fab (`wafer-fab/`)** — First-person WASD walkthrough, orbit/pan viewer, live animated OHT shuttles, and collaborative Minecraft-style 3D suggestion pins synced via GitHub Issues (`fab-suggestion`) back to OpenUSD
- **Waterfall Markdown View** — Full-length, continuous reading with embedded figures, tables, and Mermaid diagrams
- **Snippet Card View** — Quick-reference cards with search and section filtering
- **Multiple Themes** — Dracula (default), Deep Blue, Dark Amethyst, Forest Dark, Amber/Copper, Electric Cyan (Bruker EDS)
- **Technical Figures** — Generated diagrams illustrating key packaging concepts and processes
- **Mermaid Diagrams** — Interactive flowcharts, process maps, and decision trees

## 📂 Repository Structure

```
├── index.html              # Main interactive web application
├── wafer-fab/              # Interactive 3D 300mm Wafer Fab (WebGL + OpenUSD sources)
│   ├── index.html          # Browser 3D walkthrough, orbit/pan & collaborative suggestion pins
│   ├── fab.glb             # Compiled WebGL fab model (exported from fab_master.usda)
│   ├── suggestions.json    # Curated roadmap pins (merged live with GitHub Issues)
│   ├── fab_master.usda     # Modular OpenUSD master stage (assets/ + layers/ + scripts/)
│   └── scripts/            # OpenUSD builder, Blender two-way sync, GLB export & GitHub Issue sync
├── vendor/                 # Local offline libraries (marked, mermaid, katex, three.js)
├── Failure/                 # Failure analysis notes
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
