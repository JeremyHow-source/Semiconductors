/* Unified Suite Navigator — Consolidates all 3D Fab Studios, Physics Labs & 7 Handbooks
 * across every page in the Semiconductors repository.
 * Auto-resolves relative depth from its own <script src="...shared/nav.js"> attribute.
 */
(function () {
  if (window.__semiSuiteNavLoaded) return;
  window.__semiSuiteNavLoaded = true;

  // Resolve exact absolute repository root URL from this script's own resolved .src
  // Works reliably at ANY folder depth, with/without trailing slashes, locally and on GitHub Pages.
  let rootPrefix = './';
  const curScript = document.currentScript || Array.from(document.querySelectorAll('script[src]')).find((s) => (s.getAttribute('src') || '').includes('shared/nav.js'));
  if (curScript && curScript.src) {
    try {
      rootPrefix = new URL('../', curScript.src).href;
    } catch (_) {
      const rawSrc = curScript.getAttribute('src') || '';
      const idx = rawSrc.indexOf('shared/nav.js');
      if (idx !== -1) rootPrefix = rawSrc.slice(0, idx) || './';
    }
  }

  const SECTIONS = [
    {
      title: '3D GigaFab & 8 Equipment Studios',
      accent: '#34d399',
      items: [
        { label: '300mm TSMC GigaFab Walkthrough', desc: '5-Zone Cleanroom · 22 Tools · Multi-OHT · Pins', path: 'wafer-fab/index.html', tag: '3D Fab' },
        { label: 'Z1 · EUV Litho & CNT Pellicle Studio', desc: 'ASML NXE/EXE · Zeiss Optics · TSMC Fab 3 Pellicle', path: 'wafer-fab/studio.html?module=euv', tag: 'Studio' },
        { label: 'Z2A · GAA & Cryo HAR Etch Studio', desc: 'Lam Kiyo · TEL Cryo (-60°C) · AMAT Sym3', path: 'wafer-fab/studio.html?module=etch', tag: 'Studio' },
        { label: 'Z2B · ALD Gate-Wrap & SABRE 3D Studio', desc: 'ASM XP8 ALD · AMAT Endura · Lam Cu Superfill', path: 'wafer-fab/studio.html?module=dep', tag: 'Studio' },
        { label: 'Z2B Live · CVD & PVD Process Lab', desc: 'Interactive PECVD / Magnetron PVD + Tier 1–3 Supply Chain', path: 'wafer-fab/dep-lab.html', tag: 'Live Lab' },
        { label: 'Z3A · 300mm CMP Polisher 3D Studio', desc: '7 Switchable OpenUSD OEMs · Exploded · 6 Slurries', path: 'wafer-fab/cmp-lab.html', tag: '7 OEMs' },
        { label: 'Z3B · Wet Clean & Marangoni Dry Studio', desc: 'SCREEN SU-3300 · Scientech TW · Zero-Collapse Dry', path: 'wafer-fab/studio.html?module=clean', tag: 'Studio' },
        { label: 'Z4 · CD-SEM, AI ADC & Multi-OHT Studio', desc: 'Hitachi CG7300 · KLA 3935 · Express OHT & Gudeng', path: 'wafer-fab/studio.html?module=metro', tag: 'Studio' },
        { label: 'Z5 · TSMC 3DFabric (SoIC-X / CoWoS-L)', desc: 'Bumpless Hybrid Bonding · 5.5× AI/HBM4 · SMP Twin', path: 'wafer-fab/studio.html?module=packaging', tag: 'Studio' },
      ],
    },
    {
      title: 'Interactive Simulators & Video Labs',
      accent: '#38bdf8',
      items: [
        { label: 'Semiconductors Home Hub', desc: 'Consolidated 3-pillar portal & instant search', path: 'index.html', tag: 'Hub' },
        { label: 'CMP 60 FPS Defect State-Space Lab', desc: '12+ Coupled Variables · 9 Presets · 5:11 Video', path: 'CMP/index.html', tag: 'Sim + Vid' },
        { label: 'Failure Analysis Physics Video Lab', desc: 'Part 1 Cross-Section (4:22) · Part 2 SEM/FIB (4:59)', path: 'Failure/video_lab/index.html', tag: 'Video Lab' },
        { label: 'Oxford AZtec EDS (TEM) Real-Time Aid', desc: 'Live Detector Console & Heuristic Guide', path: 'AZtec_EDS_TEM/real_time_aid/index.html', tag: 'Console' },
        { label: 'Dragonfly Eyes & RRAM Reading List', desc: 'Dec 2026 Nature Memristive Cognitive-Map Chip & RRAM Papers', path: 'Research/Dragonfly_RRAM_Reading_List.md', tag: 'Research' },
      ],
    },
    {
      title: 'Technical Reference Handbooks (7)',
      accent: '#f59e0b',
      items: [
        { label: '3D Microelectronic Packaging', desc: 'Ch. 1–18 Complete · 433 Figs · TSV · CoWoS · Hybrid Bond', path: 'index.html?book=3d', tag: 'Book' },
        { label: 'Hitachi SEM & Characterization', desc: 'Ch. 1–6 · STEM · EDX · CL · EBSD · FIB (96 Figs)', path: 'index.html?book=hitachi', tag: 'Book' },
        { label: 'Failure Analysis of Integrated Circuits', desc: 'Ch. 3–15 · Fault Isolation · SEM · FIB · TEM', path: 'index.html?book=fa-ic', tag: 'Book' },
        { label: 'Failure Analysis — Bâzu (2011)', desc: 'Ch. 2–5 · Reliability · FMEA · FTA · HCI · EM', path: 'index.html?book=bazu', tag: 'Book' },
        { label: 'Reliability Technology for IC Packaging', desc: 'Ch. 1–2 · Package Types · CTE · Thermal · Failures', path: 'index.html?book=packaging', tag: 'Book' },
        { label: 'Bruker QUANTAX EDS Training', desc: 'Modules 1–5 · SDD · Pulse Proc · ZAF · Carbon', path: 'index.html?book=bruker-eds', tag: 'Book' },
        { label: 'Oxford AZtec EDS (TEM) Guide', desc: 'Ch. 1–16 Bilingual EN/中文 · 405 Embedded Visuals', path: 'index.html?book=aztec-eds-tem', tag: 'Book' },
      ],
    },
  ];

  // Inject scoped CSS once
  const style = document.createElement('style');
  style.textContent = `
    .semi-nav-trigger {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 5px 10px; min-height: 32px; border-radius: 8px;
      background: linear-gradient(135deg, rgba(14,165,233,0.18), rgba(16,185,129,0.18));
      border: 1px solid rgba(56,189,248,0.52); color: #e0f2fe;
      font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
      font-size: 12px; font-weight: 700; cursor: pointer; white-space: nowrap;
      transition: background 0.15s, border-color 0.15s, transform 0.12s;
    }
    .semi-nav-trigger:hover {
      background: linear-gradient(135deg, rgba(14,165,233,0.32), rgba(16,185,129,0.32));
      border-color: #6ee7b7;
    }
    .semi-nav-kbd {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10px;
      padding: 1px 5px; border-radius: 4px; background: rgba(0,0,0,0.32);
      border: 1px solid rgba(255,255,255,0.18); color: #bae6fd;
    }
    .semi-nav-backdrop {
      position: fixed; inset: 0; z-index: 9999; display: none;
      align-items: flex-start; justify-content: center; padding: 52px 16px 24px;
      background: rgba(3, 10, 24, 0.78); backdrop-filter: blur(10px);
      font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    }
    .semi-nav-backdrop.open { display: flex; }
    .semi-nav-dialog {
      width: 100%; max-width: 1060px; max-height: calc(100vh - 80px);
      display: flex; flex-direction: column; overflow: hidden;
      background: #081529; border: 1px solid rgba(56,189,248,0.48);
      border-radius: 14px; box-shadow: 0 28px 72px rgba(0,0,0,0.75); color: #e6eef8;
    }
    .semi-nav-head {
      display: flex; align-items: center; gap: 10px; padding: 12px 16px;
      background: #0c213f; border-bottom: 1px solid rgba(56,189,248,0.24);
    }
    .semi-nav-search {
      flex: 1; padding: 8px 12px; border-radius: 8px;
      background: #050f20; border: 1px solid rgba(56,189,248,0.35);
      color: #f8fafc; font-size: 13px; outline: none;
    }
    .semi-nav-search:focus { border-color: #34d399; }
    .semi-nav-close {
      width: 32px; height: 32px; border-radius: 8px; border: 1px solid rgba(56,189,248,0.3);
      background: transparent; color: #93aac7; font-size: 19px; cursor: pointer;
    }
    .semi-nav-close:hover { color: #fff; border-color: #f87171; }
    .semi-nav-grid {
      flex: 1; overflow-y: auto; padding: 14px 16px 18px;
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
    }
    .semi-nav-col { display: flex; flex-direction: column; gap: 7px; }
    .semi-nav-col-title {
      font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
      padding-bottom: 6px; border-bottom: 1px solid rgba(56,189,248,0.2);
    }
    .semi-nav-item {
      display: flex; flex-direction: column; gap: 2px; padding: 8px 10px;
      border-radius: 9px; background: rgba(13, 30, 56, 0.78);
      border: 1px solid rgba(56,189,248,0.18); text-decoration: none !important;
      color: #e6eef8 !important; transition: all 0.14s;
    }
    .semi-nav-item:hover {
      background: rgba(20, 48, 86, 0.96); border-color: #38bdf8; transform: translateY(-1px);
    }
    .semi-nav-item.current {
      border-color: #34d399; background: rgba(16, 185, 129, 0.16);
    }
    .semi-nav-item-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
    .semi-nav-item-top strong { font-size: 12.2px; color: #f8fafc; line-height: 1.25; }
    .semi-nav-tag {
      font-size: 9.5px; font-weight: 800; padding: 1px 6px; border-radius: 999px;
      background: rgba(56,189,248,0.16); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.35);
      white-space: nowrap; flex-shrink: 0;
    }
    .semi-nav-item.current .semi-nav-tag { background: #10b981; color: #041d15; border-color: #34d399; }
    .semi-nav-desc { font-size: 10.8px; color: #93aac7; line-height: 1.35; }
    .semi-nav-foot {
      padding: 8px 16px; background: rgba(5,14,28,0.85);
      border-top: 1px solid rgba(56,189,248,0.18);
      display: flex; justify-content: space-between; align-items: center;
      font-size: 11px; color: #93aac7;
    }
    @media (max-width: 860px) {
      .semi-nav-grid { grid-template-columns: 1fr; }
    }
    /* Shared In-App Styled Markdown Dossier / Full-Read Reader */
    .semi-md-backdrop {
      position: fixed; inset: 0; z-index: 10010; display: none;
      align-items: center; justify-content: center; padding: 18px;
      background: rgba(3, 10, 24, 0.82); backdrop-filter: blur(10px);
      font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    }
    .semi-md-backdrop.open { display: flex; }
    .semi-md-card {
      width: 100%; max-width: 940px; height: 86vh; display: flex; flex-direction: column;
      background: #081529; border: 1px solid rgba(56,189,248,0.52); border-radius: 14px;
      box-shadow: 0 28px 72px rgba(0,0,0,0.8); overflow: hidden; color: #dbeafe;
    }
    .semi-md-head {
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 12px 16px; background: #0c213f; border-bottom: 1px solid rgba(56,189,248,0.26);
    }
    .semi-md-head-left { display: flex; align-items: center; gap: 8px; min-width: 0; }
    .semi-md-head-left strong { font-size: 14.5px; color: #f8fafc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .semi-md-head-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
    .semi-md-btn {
      padding: 5px 9px; border-radius: 7px; border: 1px solid rgba(56,189,248,0.38);
      background: rgba(14,42,74,0.8); color: #bae6fd; font-size: 11.5px; font-weight: 700;
      cursor: pointer; text-decoration: none; white-space: nowrap;
    }
    .semi-md-btn:hover { background: rgba(56,189,248,0.24); color: #fff; }
    .semi-md-body {
      flex: 1; overflow-y: auto; padding: 20px 24px; font-size: 13.5px; line-height: 1.65; color: #dbeafe;
    }
    .semi-md-body h1 { font-size: 19px; color: #f8fafc; margin: 0 0 10px; }
    .semi-md-body h2 { font-size: 15.5px; color: #6ee7b7; margin: 18px 0 8px; padding-bottom: 5px; border-bottom: 1px solid rgba(56,189,248,0.22); }
    .semi-md-body h3 { font-size: 14px; color: #7dd3fc; margin: 14px 0 6px; }
    .semi-md-body p { margin: 0 0 10px; }
    .semi-md-body ul, .semi-md-body ol { margin: 0 0 12px 20px; }
    .semi-md-body li { margin-bottom: 5px; }
    .semi-md-body blockquote { border-left: 3px solid #34d399; background: rgba(16,185,129,0.09); padding: 9px 13px; border-radius: 6px; margin: 0 0 12px; color: #d1fae5; font-size: 12.5px; }
    .semi-md-body table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 12.2px; }
    .semi-md-body th, .semi-md-body td { border: 1px solid rgba(56,189,248,0.25); padding: 8px 10px; text-align: left; vertical-align: top; }
    .semi-md-body th { background: rgba(14,42,74,0.85); color: #7dd3fc; }
    .semi-md-body code { background: rgba(56,189,248,0.14); padding: 1px 5px; border-radius: 4px; font-family: ui-monospace, monospace; font-size: 12px; color: #bae6fd; }
    .semi-md-body pre { background: #050f20; border: 1px solid rgba(56,189,248,0.25); padding: 12px; border-radius: 8px; overflow-x: auto; margin-bottom: 12px; }
    .semi-md-body a { color: #38bdf8; text-decoration: underline; text-underline-offset: 2px; }
    .semi-md-body a:hover { color: #6ee7b7; }
  `;
  document.head.appendChild(style);

  function isCurrentPath(relPath) {
    const loc = window.location.pathname + window.location.search;
    const [p, q] = relPath.split('?');
    if (q) return loc.includes(p) && window.location.search.includes(q);
    return loc.endsWith('/' + p) || (p === 'index.html' && (loc.endsWith('/') || loc.endsWith('/Semiconductors/')) && !window.location.search);
  }

  // Build modal
  const backdrop = document.createElement('div');
  backdrop.className = 'semi-nav-backdrop';
  backdrop.id = 'semi-nav-modal';
  backdrop.setAttribute('role', 'dialog');
  backdrop.setAttribute('aria-modal', 'true');
  backdrop.setAttribute('aria-label', 'Semiconductors Consolidated Suite Navigator');
  backdrop.innerHTML = `
    <div class="semi-nav-dialog">
      <div class="semi-nav-head">
        <strong style="font-size:13.5px;color:#6ee7b7;white-space:nowrap;">Semiconductors Hub</strong>
        <input class="semi-nav-search" id="semi-nav-search" type="search" placeholder="Filter 3D fab, studios (EUV, Etch, ALD, CMP, Wet Clean, Metrology, 3DFabric), video labs, or books…">
        <button class="semi-nav-close" id="semi-nav-close" aria-label="Close suite navigator">×</button>
      </div>
      <div class="semi-nav-grid" id="semi-nav-grid"></div>
      <div class="semi-nav-foot">
        <span>Consolidated Repo Navigator · 21 destinations in 3 pillars</span>
        <span>Shortcut: Ctrl+K / ⌘K · ESC to close</span>
      </div>
    </div>
  `;
  document.body.appendChild(backdrop);

  function renderGrid(query = '') {
    const q = query.trim().toLowerCase();
    const grid = document.getElementById('semi-nav-grid');
    grid.innerHTML = '';
    for (const sec of SECTIONS) {
      const matched = sec.items.filter((it) => !q || (it.label + ' ' + it.desc + ' ' + it.tag).toLowerCase().includes(q));
      const col = document.createElement('div');
      col.className = 'semi-nav-col';
      col.innerHTML = `<div class="semi-nav-col-title" style="color:${sec.accent}">${sec.title}</div>`;
      if (!matched.length) {
        col.innerHTML += `<div style="font-size:11.5px;color:#64748b;padding:8px;">No matching items</div>`;
      } else {
        for (const it of matched) {
          const cur = isCurrentPath(it.path);
          const a = document.createElement('a');
          a.className = `semi-nav-item${cur ? ' current' : ''}`;
          a.href = rootPrefix + it.path;
          a.innerHTML = `
            <div class="semi-nav-item-top">
              <strong>${it.label}</strong>
              <span class="semi-nav-tag">${cur ? 'Current' : it.tag}</span>
            </div>
            <div class="semi-nav-desc">${it.desc}</div>
          `;
          col.appendChild(a);
        }
      }
      grid.appendChild(col);
    }
  }

  function openSuiteNav() {
    renderGrid('');
    backdrop.classList.add('open');
    const inp = document.getElementById('semi-nav-search');
    inp.value = '';
    setTimeout(() => inp.focus(), 20);
  }
  function closeSuiteNav() {
    backdrop.classList.remove('open');
  }
  window.openSuiteNav = openSuiteNav;

  document.getElementById('semi-nav-search').addEventListener('input', (e) => renderGrid(e.target.value));
  document.getElementById('semi-nav-close').addEventListener('click', closeSuiteNav);
  backdrop.addEventListener('click', (e) => { if (e.target === backdrop) closeSuiteNav(); });

  window.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (backdrop.classList.contains('open')) closeSuiteNav();
      else openSuiteNav();
    } else if (e.key === 'Escape' && backdrop.classList.contains('open')) {
      closeSuiteNav();
    }
  });

  // Mount trigger button into #suite-nav-mount if present
  function mountTrigger() {
    const host = document.getElementById('suite-nav-mount');
    if (!host || host.dataset.mounted) return;
    host.dataset.mounted = '1';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'semi-nav-trigger';
    btn.title = 'Open consolidated suite navigator across all 3D studios, video labs & handbooks (Ctrl+K)';
    btn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg> Explore Hub <span class="semi-nav-kbd">⌘K</span>`;
    btn.addEventListener('click', openSuiteNav);
    host.appendChild(btn);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountTrigger);
  else mountTrigger();

  // =========================================================================
  // UNIFIED MARKDOWN LINK REBASER & IN-APP STYLED DOSSIER READER (SemiDossier)
  // Fixes relative link resolution when a .md file in a subdirectory (e.g.
  // wafer-fab/dossiers/*.md) is rendered inside a parent HTML page, AND opens
  // cross-linked .md dossiers/guides in a styled Markdown+KaTeX reader modal.
  // =========================================================================
  let markedLoaderPromise = null;
  function ensureMarkedLoaded() {
    if (window.marked) return Promise.resolve(window.marked);
    if (markedLoaderPromise) return markedLoaderPromise;
    markedLoaderPromise = new Promise((resolve) => {
      const s = document.createElement('script');
      s.src = rootPrefix + 'vendor/marked/marked.min.js';
      s.onload = () => resolve(window.marked || null);
      s.onerror = () => resolve(null);
      document.head.appendChild(s);
    });
    return markedLoaderPromise;
  }

  let katexLoaderPromise = null;
  function ensureKatexLoaded() {
    if (window.renderMathInElement) return Promise.resolve(true);
    if (katexLoaderPromise) return katexLoaderPromise;
    katexLoaderPromise = new Promise((resolve) => {
      if (!document.querySelector('link[href*="katex.min.css"]')) {
        const lk = document.createElement('link');
        lk.rel = 'stylesheet';
        lk.href = rootPrefix + 'vendor/katex/katex.min.css';
        document.head.appendChild(lk);
      }
      const loadAuto = () => {
        const ar = document.createElement('script');
        ar.src = rootPrefix + 'vendor/katex/contrib/auto-render.min.js';
        ar.onload = () => resolve(true);
        ar.onerror = () => resolve(false);
        document.head.appendChild(ar);
      };
      if (window.katex) { loadAuto(); return; }
      const ks = document.createElement('script');
      ks.src = rootPrefix + 'vendor/katex/katex.min.js';
      ks.onload = loadAuto;
      ks.onerror = () => resolve(false);
      document.head.appendChild(ks);
    });
    return katexLoaderPromise;
  }

  function renderMdWithAnchors(mdText) {
    const headingIds = [];
    const cleaned = String(mdText || '').replace(/^(#{1,6})\s+(.+?)\s+\{#([a-z0-9-]+)\}\s*$/gm, (_, hashes, title, id) => {
      headingIds.push({ title: title.trim(), id });
      return `${hashes} ${title}`;
    });
    // Protect $...$ and $$...$$ math blocks before marked.parse so underscores aren't turned into <em>
    const mathBlocks = [];
    const protectedMd = cleaned.replace(/\$\$[\s\S]*?\$\$|\$[^\$\n]+?\$/g, (m) => {
      const token = `@@SEMI_MATH_${mathBlocks.length}@@`;
      mathBlocks.push(m);
      return token;
    });
    let html = window.marked ? window.marked.parse(protectedMd) : `<pre style="white-space:pre-wrap">${cleaned.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))}</pre>`;
    html = html.replace(/@@SEMI_MATH_(\d+)@@/g, (_, idx) => {
      const raw = mathBlocks[Number(idx)] || '';
      return raw.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    });
    return { html, headingIds };
  }

  function applyHeadingIdsAndMath(container, headingIds) {
    if (headingIds && headingIds.length) {
      container.querySelectorAll('h1, h2, h3, h4, h5, h6').forEach((hEl) => {
        const plain = hEl.textContent.trim();
        const match = headingIds.find((x) => plain.includes(x.title.replace(/`|\*/g, '').slice(0, 18)));
        if (match) hEl.id = match.id;
      });
    }
    if (window.renderMathInElement) {
      try {
        window.renderMathInElement(container, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false },
          ],
          throwOnError: false,
        });
      } catch (e) { /* keep raw text fallback */ }
    }
  }

  function isLocalMarkdownUrl(resolvedUrl) {
    try {
      const u = new URL(resolvedUrl, window.location.href);
      return u.origin === window.location.origin && /\.md$/i.test(u.pathname);
    } catch (_) {
      return false;
    }
  }

  function rebaseLinks(container, sourceFileUrl, opts = {}) {
    if (!container || !sourceFileUrl) return;
    let baseUrl;
    try {
      baseUrl = new URL(sourceFileUrl, window.location.href);
    } catch (_) {
      return;
    }
    const onLocalMd = opts.onLocalMdClick || ((url, title) => openDossierUrl(url, title, true));

    // Rebase relative images if not already absolute/root-resolved
    if (opts.rebaseImages !== false) {
      container.querySelectorAll('img[src]').forEach((img) => {
        const raw = img.getAttribute('src');
        if (!raw || /^(https?:|data:|blob:|\/)/i.test(raw)) return;
        try { img.src = new URL(raw, baseUrl).href; } catch (_) {}
      });
    }

    container.querySelectorAll('a[href]').forEach((a) => {
      if (a.dataset.rawMd === '1') return;
      const raw = (a.getAttribute('href') || '').trim();
      if (!raw || raw.startsWith('javascript:') || raw.startsWith('mailto:')) return;
      if (raw.startsWith('#')) {
        a.addEventListener('click', (e) => {
          const id = decodeURIComponent(raw.slice(1));
          const target = container.querySelector(`[id="${CSS.escape(id)}"]`) || document.getElementById(id);
          if (target) {
            e.preventDefault();
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        });
        return;
      }
      if (/^https?:\/\//i.test(raw)) {
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        return;
      }
      let resolved;
      try {
        resolved = new URL(raw, baseUrl);
      } catch (_) {
        return;
      }
      a.href = resolved.href;
      if (isLocalMarkdownUrl(resolved.href)) {
        a.removeAttribute('target');
        a.addEventListener('click', (e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey) return;
          e.preventDefault();
          onLocalMd(resolved.href, a.textContent.trim() || resolved.pathname.split('/').pop());
        });
      }
    });
  }

  // Global in-app styled Markdown modal (for cross-dossier links & .md links on lab pages)
  const mdBackdrop = document.createElement('div');
  mdBackdrop.className = 'semi-md-backdrop';
  mdBackdrop.id = 'semi-md-modal';
  mdBackdrop.setAttribute('role', 'dialog');
  mdBackdrop.setAttribute('aria-modal', 'true');
  mdBackdrop.setAttribute('aria-label', 'Engineering Dossier Reader');
  mdBackdrop.innerHTML = `
    <div class="semi-md-card">
      <div class="semi-md-head">
        <div class="semi-md-head-left">
          <button type="button" class="semi-md-btn" id="semi-md-back" style="display:none;">← Back</button>
          <strong id="semi-md-title">Engineering Dossier</strong>
        </div>
        <div class="semi-md-head-right">
          <a class="semi-md-btn" id="semi-md-raw" data-raw-md="1" href="#" target="_blank" rel="noopener noreferrer">Raw .md ↗</a>
          <button type="button" class="semi-nav-close" id="semi-md-close" aria-label="Close dossier reader">×</button>
        </div>
      </div>
      <div class="semi-md-body" id="semi-md-body">Loading document…</div>
    </div>
  `;
  document.body.appendChild(mdBackdrop);

  const mdHistory = [];
  async function openDossierUrl(mdUrl, title, pushHistory = false) {
    const resolved = new URL(mdUrl, window.location.href);
    const hash = resolved.hash ? resolved.hash.slice(1) : '';
    const fetchUrl = resolved.origin + resolved.pathname + resolved.search;

    const currentUrl = mdBackdrop.dataset.currentUrl;
    if (pushHistory && currentUrl && currentUrl !== fetchUrl && mdBackdrop.classList.contains('open')) {
      mdHistory.push({ url: currentUrl, title: document.getElementById('semi-md-title').textContent });
    } else if (!mdBackdrop.classList.contains('open')) {
      mdHistory.length = 0;
    }

    mdBackdrop.dataset.currentUrl = fetchUrl;
    mdBackdrop.classList.add('open');
    document.getElementById('semi-md-back').style.display = mdHistory.length ? 'inline-flex' : 'none';
    document.getElementById('semi-md-title').textContent = title || resolved.pathname.split('/').pop();
    const rawLink = document.getElementById('semi-md-raw');
    rawLink.href = fetchUrl;

    const body = document.getElementById('semi-md-body');
    body.innerHTML = 'Loading engineering document…';
    body.scrollTop = 0;
    try {
      await Promise.all([ensureMarkedLoaded(), ensureKatexLoaded()]);
      const res = await fetch(fetchUrl, { cache: 'no-cache' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const mdText = await res.text();
      const { html, headingIds } = renderMdWithAnchors(mdText);
      body.innerHTML = html;
      applyHeadingIdsAndMath(body, headingIds);
      rebaseLinks(body, fetchUrl, {
        onLocalMdClick: (nextUrl, nextTitle) => openDossierUrl(nextUrl, nextTitle, true),
      });
      if (hash) {
        setTimeout(() => {
          const target = body.querySelector(`[id="${CSS.escape(hash)}"]`);
          if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 40);
      }
    } catch (err) {
      body.innerHTML = `<p style="color:#fca5a5;">Could not load ${fetchUrl} (${err.message}). <a data-raw-md="1" href="${fetchUrl}" target="_blank" rel="noopener noreferrer">Open raw file ↗</a></p>`;
    }
  }

  document.getElementById('semi-md-back').addEventListener('click', () => {
    const prev = mdHistory.pop();
    if (prev) openDossierUrl(prev.url, prev.title, false);
  });
  function closeMdModal() { mdBackdrop.classList.remove('open'); }
  document.getElementById('semi-md-close').addEventListener('click', closeMdModal);
  mdBackdrop.addEventListener('click', (e) => { if (e.target === mdBackdrop) closeMdModal(); });
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && mdBackdrop.classList.contains('open')) closeMdModal();
  });

  // Intercept direct same-origin .md links on regular pages (e.g. CMP/index.html, Failure/video_lab/index.html)
  // so visitors get a styled rendered dossier instead of raw plain-text markdown.
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href]');
    if (!a || a.dataset.rawMd === '1' || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
    if (a.closest('#dossier-body, #research-body, #semi-md-body')) return;
    const raw = (a.getAttribute('href') || '').trim();
    if (!raw || raw.startsWith('#') || raw.startsWith('javascript:') || raw.startsWith('mailto:')) return;
    let resolved;
    try { resolved = new URL(raw, window.location.href); } catch (_) { return; }
    if (isLocalMarkdownUrl(resolved.href)) {
      e.preventDefault();
      openDossierUrl(resolved.href, a.textContent.replace(/→|↗/g, '').trim(), true);
    }
  });

  window.SemiDossier = {
    open: openDossierUrl,
    rebaseLinks,
    renderMdWithAnchors,
    applyHeadingIdsAndMath,
  };
})();
