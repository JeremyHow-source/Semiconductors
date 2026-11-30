#!/usr/bin/env python3
"""Build 1080p HD narrated engineering walkthrough & chapter micro-videos
for the AZtec EDS (TEM) Real-Time Engineering Console Aid.

Uses Pillow (frame composition), edge-tts (neural narration), and ffmpeg.
Runs 100% on CPU (zero VRAM conflict with local Maya GLM server).
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import textwrap
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/user/Projects/Semiconductors/AZtec_EDS_TEM")
IMG_DIR = ROOT / "images" / "tem_guide"
OUT_DIR = ROOT / "real_time_aid" / "videos"
CH_DIR = OUT_DIR / "chapters"
WORK_DIR = OUT_DIR / "_work"

W, H = 1920, 1080
VOICE = "en-US-AndrewNeural"
RATE = "+4%"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Color palette (high-contrast dark TEM console theme)
BG = (11, 17, 27)
PANEL = (19, 28, 43)
PANEL_ALT = (26, 38, 58)
BORDER = (46, 68, 98)
TEXT = (232, 240, 250)
MUTED = (148, 168, 198)
ACCENT = (56, 189, 248)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
RED = (239, 68, 68)

CHAPTERS = [
    {
        "slug": "01_preflight_hardware",
        "num": 1,
        "title": "Pre-Flight Hardware, Tilt & Detector Safety",
        "tag": "PRE-FLIGHT GATE",
        "tag_color": ACCENT,
        "beats": [
            {
                "subtitle": "Line of Sight & Holder Geometry (Sec 2.2)",
                "badges": ["Config A Optimal", "Tilt 20-30 deg", "Avoid Cu Shadowing"],
                "bullets": [
                    "Orient FIB lift-out lamella in Config A for clear detector line of sight.",
                    "Avoid Config B & C: Cu pillar/grid blocks X-rays and adds spurious Cu background.",
                    "Tilt TEM specimen holder 20 to 30 degrees toward detector when possible.",
                    "Choose TEM spot size to balance spatial resolution against output count rate.",
                ],
                "alert": ("CRITICAL CHECK", "Grid Cu shadowing degrades counts & injects fake Cu peaks."),
                "img": "fig_p019_01.png",
                "img_caption": "FIB Lift-out Orientation Relative to EDS Detector (Sec 2.2)",
                "narration": (
                    "Chapter one: Pre-flight hardware, tilt, and detector safety. "
                    "Before clicking start in AZtec, verify line of sight. Orient a FIB lift-out lamella "
                    "in Configuration A so the copper pillar never shadows the detector, and tilt the holder "
                    "twenty to thirty degrees toward the detector whenever possible."
                ),
            },
            {
                "subtitle": "Detector Insertion, Cooling & Protection (Sec 2.4)",
                "badges": ["Status: Fully In", "Thermal: Cold", "Flux Protection ON"],
                "bullets": [
                    "Open Status Bar -> EDS Detector Control -> Insertion: confirm Fully In.",
                    "Thermal Control: click Operate and wait for Cold (Start stays disabled if warm).",
                    "Enable Flux Protection & confirm Low-Mag interlock to guard against high flux.",
                    "Note: custom protection thresholds revert on close and restore when AZtec opens.",
                ],
                "alert": ("IF DETECTOR RETRACTS", "Exit low-mag or lower beam current, then click Insertion -> In."),
                "img": "fig_p021_02.png",
                "img_caption": "EDS Detector Position Controls & Status LEDs (Sec 2.4.1)",
                "narration": (
                    "Next, open EDS Detector Control from the status bar. Confirm the position reads Fully In "
                    "and click Operate until Thermal Control shows Cold—otherwise the Start button remains disabled. "
                    "Keep Flux Protection active; if high flux or low-mag mode retracts the detector, lower the beam "
                    "current before re-inserting."
                ),
            },
        ],
    },
    {
        "slug": "02_navigation_azteclive",
        "num": 2,
        "title": "UI Layout, Guided vs Custom & AZtecLive",
        "tag": "REAL-TIME NAVIGATION",
        "tag_color": ACCENT,
        "beats": [
            {
                "subtitle": "Guided vs Custom Mode & Pre-Defined Elements (Sec 1.3 & 3.3)",
                "badges": ["Technology: EDS-TEM", "Guided vs Custom", "Pre-Defined = Green"],
                "bullets": [
                    "Select EDS-TEM in Technology Selector and your experiment in Navigator Selector.",
                    "Guided Mode steps you cleanly; Custom Mode docks 4 quadrants on one screen.",
                    "In Describe Specimen -> Pre-defined Elements, double-click expected elements green.",
                    "Keep Perform AutoID during acquisition ON for live peak labeling.",
                ],
                "alert": ("WORKFLOW TIP", "Save Pre-defined Elements to your User Profile for repeat samples."),
                "img": "fig_p015_01.png",
                "img_caption": "AZtec EDS Software Interface Overview (Sec 1.3)",
                "narration": (
                    "Chapter two: Interface navigation and AZtecLive. "
                    "Select EDS-TEM in the Technology Selector, and choose Guided Mode for step-by-step assurance "
                    "or Custom Mode for an all-in-one four-quadrant layout. In Describe Specimen, mark known dopants "
                    "or layers green under Pre-defined Elements so they are always tracked alongside AutoID."
                ),
            },
            {
                "subtitle": "Locate Unseen Phases Live with AZtecLive (Sec 4)",
                "badges": ["Live EDS + Image", "Stage-Move Ready", "Solves Similar-Z"],
                "bullets": [
                    "Electron imaging alone misses phases with similar average atomic number contrast.",
                    "AZtecLive acquires live EDS spectra and electron images simultaneously while moving.",
                    "Spot elemental hot spots in real time before committing to a long map or point scan.",
                    "Monitor Support Panel Mini Views for live Count Rate Meter and detector status.",
                ],
                "alert": ("TIME SAVER", "Survey with AZtecLive first so long maps target the exact defect."),
                "img": "fig_p027_01.png",
                "img_caption": "AZtecLive Real-Time Navigation Workspace (Sec 4.1)",
                "narration": (
                    "When electron contrast alone cannot distinguish phases with similar atomic number, "
                    "switch to AZtecLive. It streams elemental data and electron images simultaneously—even while "
                    "you move the stage—letting you lock onto the exact defect before starting a long acquisition."
                ),
            },
        ],
    },
    {
        "slug": "03_process_time_pileup",
        "num": 3,
        "title": "Process Time 1-6, eV/ch & Sum Peaks",
        "tag": "SIGNAL & ARTIFACTS",
        "tag_color": AMBER,
        "beats": [
            {
                "subtitle": "Process Time Trade-Off & Energy Dispersion (Sec 1.2.2 & 7.1.1)",
                "badges": ["PT 1: Fast Map", "PT 4-6: Quant/Overlaps", "0-20 keV @ 4K = 5 eV/ch"],
                "bullets": [
                    "Process Time 1 gives maximum count throughput; Process Time 6 gives sharpest FWHM.",
                    "Watch Acquisition Rate (Output): pushing input rate too high makes output DROP.",
                    "Too-short Process Time at high rate causes ballistic deficit (low-energy peak tailing).",
                    "Changing Process Time, Energy Range, or Channels does NOT require re-calibration.",
                ],
                "alert": ("AUTO STOP RULE", "Auto mode stops at 300,000 counts; Live Time compensates dead time."),
                "img": "fig_p012_01.png",
                "img_caption": "Throughput and Resolution Curves vs. Process Time (Sec 1.2.2)",
                "narration": (
                    "Chapter three: Process Time, channel dispersion, and sum peaks. "
                    "Process Time one maximizes throughput for fast mapping, while Process Times four to six "
                    "deliver the sharpest peak resolution for quantification and overlaps. Always watch the output "
                    "acquisition rate—pushing input counts too high causes dead-time rollover and ballistic deficit tailing."
                ),
            },
            {
                "subtitle": "Catching Phantom Pulse Pile-Up Sum Peaks (Sec 1.2.3 & 7.2.2)",
                "badges": ["Al+Al = 2.97 keV (Ag)", "O+Al = 2.01 keV (P)", "Fe+Fe = 12.8 keV"],
                "bullets": [
                    "Sum peaks appear at combined energies: O+Al looks like P; Al+Al looks like Ag or Ar.",
                    "Keep Pulse Pile-Up Correction checked in Acquire Spectra Settings.",
                    "In Confirm Elements, toggle Show Without Pulse Pile-Up Correction to verify removals.",
                    "Experimental proof: lower beam current—true sum peaks shrink or vanish.",
                ],
                "alert": ("HETEROGENEOUS CAVEAT", "Sum-peak math assumes steady rate; less accurate on mixed SmartMaps."),
                "img": "fig_p065_02.png",
                "img_caption": "Al2O3 Overlay Showing Removed Sum Peaks (Sec 7.2.2)",
                "narration": (
                    "At high count rates, two photons arriving together create phantom sum peaks—for example, "
                    "aluminum plus aluminum at two point nine seven keV mimics silver, and oxygen plus aluminum "
                    "mimics phosphorus. Keep Pulse Pile-Up Correction enabled, inspect the uncorrected overlay "
                    "in Confirm Elements, and if in doubt, re-acquire at a lower count rate to see if the peak vanishes."
                ),
            },
        ],
    },
    {
        "slug": "04_autolock_drift",
        "num": 4,
        "title": "AutoLock Drift Correction & Live Mini Views",
        "tag": "DRIFT CONTROL",
        "tag_color": ACCENT,
        "beats": [
            {
                "subtitle": "Extended Field vs In-Field AutoLock Setup (Sec 6.1)",
                "badges": ["Fresh Site Required", "Extended Field = Safer", "Stays ON Across Sites"],
                "bullets": [
                    "Fix physical drift first (soak, conductive path, lower probe current/dwell).",
                    "Configure AutoLock on a NEW Site with clear contrast (fails if data already exists).",
                    "In-Field reaches FOV edges but aborts quickly; Extended Field gives drift margin.",
                    "Enable Frame-by-Frame for fast maps, or Predictive Drift ONLY for smooth linear drift.",
                ],
                "alert": ("PERSISTENCE WARNING", "AutoLock stays ON across new Sites & restarts until set to Off."),
                "img": "fig_p054_01.png",
                "img_caption": "Extended Field Drift Extent Margin (Sec 6.2.3)",
                "narration": (
                    "Chapter four: Handling specimen drift with AutoLock. "
                    "Always configure AutoLock on a fresh Site containing clear contrast features. "
                    "Use Extended Field mode with Maintain Object Size whenever significant drift is expected, "
                    "and remember that once enabled, AutoLock stays active across new sites and software restarts "
                    "until you explicitly turn it off."
                ),
            },
            {
                "subtitle": "Reading Live AutoLock Mini Views (Sec 6.2)",
                "badges": ["History LEFT = Stable", "History RIGHT = STOP", "Extent: Green->Yellow->Red"],
                "bullets": [
                    "AutoLock Progress: yellow trace shows drift direction & linearity for Predictive mode.",
                    "AutoLock History histogram: left-clustered bars = stable; right-shifted = unstable.",
                    "AutoLock Info: watch Drift Extent % bar change Green -> Yellow -> Red near FOV edge.",
                    "If History shifts right, pause to stabilize or shorten Measurement Interval (5s-30m).",
                ],
                "alert": ("EXPORT OPTION", "Right-click AutoLock History histogram to export raw drift CSV."),
                "img": "fig_p052_02.png",
                "img_caption": "AutoLock History Performance Histogram (Sec 6.2.2)",
                "narration": (
                    "During acquisition, keep the AutoLock Mini Views open. A healthy specimen keeps the "
                    "AutoLock History histogram tightly clustered on the left and Drift Extent in the green. "
                    "If the histogram shifts to the right or Drift Extent turns yellow or red, pause acquisition, "
                    "let the specimen stabilize, or shorten the custom measurement interval."
                ),
            },
        ],
    },
    {
        "slug": "05_confirm_miniquant",
        "num": 5,
        "title": "Confirm Elements & MiniQuant Significance",
        "tag": "SPECTRUM AUDIT",
        "tag_color": GREEN,
        "beats": [
            {
                "subtitle": "5-Step Confirm Elements Audit (Sec 7.2)",
                "badges": ["K = Red", "L = Green", "M = Purple", "FLS Fitted Overlay"],
                "bullets": [
                    "Start with the largest peak: click '?' (Show Possible Elements) and double-click.",
                    "Check family markers: K-series Red, L-series Green, M-series Purple.",
                    "Turn on Show Fitted Spectrum (FLS) to catch missed trace elements or overlaps.",
                    "Double-click candidates in the stacked view and verify fit improves before locking.",
                ],
                "alert": ("AUDIT RULE", "Never trust AutoID blindly when Fitted Spectrum leaves residual gaps."),
                "img": "fig_p063_01.png",
                "img_caption": "Show Possible Elements Stacked Candidate List (Sec 7.2.1)",
                "narration": (
                    "Chapter five: Confirming elements and reading MiniQuant in real time. "
                    "Always audit spectra starting from the largest peak using the question-mark Show Possible Elements tool. "
                    "Verify consistent red K, green L, and purple M markers, then overlay Show Fitted Spectrum—any gap "
                    "between the fitted curve and raw data flags a missed trace element or peak overlap."
                ),
            },
            {
                "subtitle": "MiniQuant Red Symbol & Sigma Decision Rule (Sec 7.1.3)",
                "badges": ["Red Symbol = <10 sigma", "wt% > sigma -> Extend", "wt% < sigma -> Stop"],
                "bullets": [
                    "Live MiniQuant shows wt% and statistical error sigma without leaving acquisition.",
                    "A RED element symbol means peak area is below 10 sigma (low reliability).",
                    "If wt% > sigma (e.g. 0.20 +/- 0.12 wt%): EXTEND live time to boost precision.",
                    "If wt% < sigma (e.g. 0.20 +/- 0.40 wt%): STOP extending (at/below detection limit).",
                ],
                "alert": ("LINKED SETTINGS", "Changing MiniQuant settings also updates Calculate Composition."),
                "img": "fig_p061_01.png",
                "img_caption": "MiniQuant Live Bar Chart with Sigma Bands (Sec 7.1.3)",
                "narration": (
                    "In live MiniQuant, watch both the element color and sigma. A red element symbol warns that "
                    "the peak area is below ten sigma. Compare weight percent against sigma: if concentration exceeds "
                    "sigma, extending acquisition time will improve confidence; if sigma is larger than the measured "
                    "weight percent, stop extending—the element is at or below the detection limit."
                ),
            },
        ],
    },
    {
        "slug": "06_quant_mass_thickness",
        "num": 6,
        "title": "Cliff-Lorimer Quant & Mass-Thickness",
        "tag": "QUANTIFICATION",
        "tag_color": GREEN,
        "beats": [
            {
                "subtitle": "Cliff-Lorimer Quant, Peak Stripping & 3-Sigma Cutoff (Sec 7.3 & 16.2)",
                "badges": ["CA/CB = KAB * IA/IB", "Strip Grid Peaks", "3 sigma = 99.7%"],
                "bullets": [
                    "TEM thin films use Cliff-Lorimer k-factor ratios rather than thick-SEM matrix math.",
                    "Choose All Elements (alloys) vs Oxide Stoichiometry (set O ions + valencies).",
                    "Add Cu grid or protective coatings to Strip Element Peaks (stripped, not quantified).",
                    "Enable Threshold Quant Results at 3 sigma (99.7%) and enter thickness/density if known.",
                ],
                "alert": ("APPLY RULE", "After editing Quant Settings, always click Re-Quantify or Apply & Save."),
                "img": "fig_p066_01.png",
                "img_caption": "Calculate Composition Available Templates Selector (Sec 7.3)",
                "narration": (
                    "Chapter six: Cliff-Lorimer quantification and mass-thickness measurement. "
                    "For thin TEM specimens, choose All Elements for alloys or Oxide Stoichiometry when oxygen is "
                    "constrained, add copper grid or coating signals to Strip Element Peaks, and enable the three-sigma "
                    "quant threshold to zero out statistical noise."
                ),
            },
            {
                "subtitle": "Si3N4 Mass-Thickness Workflow (Sec 9 & 16.1.2)",
                "badges": ["P/N 51-1606-058", "600k Si Counts", "<= 2% Repeatability", "Ratio Std: Si K"],
                "bullets": [
                    "Load Si3N4 standard film-up in Be holder, tilt >= 7 deg, ~2 kcps @ Process Time 6.",
                    "Verify NO spurious Al peak; run Beam Measurement on Si to 600k counts (<=2% drift).",
                    "Map 600 x 600 um X/Y region once to confirm holder is not shadowing detector.",
                    "Ratio Standard MUST be Si K; disable absorption correction on layered/inhomogeneous films.",
                ],
                "alert": ("HARD CONSTRAINT", "Mass-Thickness cannot combine with Oxide by Stoichiometry."),
                "img": "fig_p074_01.png",
                "img_caption": "Oxford Si3N4 Mass-Thickness Reference Standard Label (Sec 9)",
                "narration": (
                    "When measuring mass-thickness with the silicon nitride reference standard, tilt at least "
                    "seven degrees in a beryllium holder, confirm no spurious aluminum peak, and run a six-hundred-"
                    "thousand-count silicon beam measurement repeatable within two percent. Keep Silicon K as the "
                    "ratio standard, and disable self-absorption correction on inhomogeneous or layered samples."
                ),
            },
        ],
    },
    {
        "slug": "07_quantmap_phases",
        "num": 7,
        "title": "QuantMap, Linescan & AutoPhaseMap",
        "tag": "MAPPING & PHASES",
        "tag_color": ACCENT,
        "beats": [
            {
                "subtitle": "QuantMap Deconvolution & Discrete Color Normalization (Sec 14.1)",
                "badges": ["QuantMap = Green", "Press Reprocess!", "Normalize Brightness"],
                "bullets": [
                    "Standard (Red) & TruMap (Yellow) are lost on mode switch; QuantMap (Green) persists.",
                    "QuantMap deconvolves overlapping peaks per pixel for true Wt%, At%, or Oxide% maps.",
                    "ALWAYS press Reprocess after changing Pixel Binning, Element List, or Quant Settings.",
                    "Turn on Discrete Color + Normalize Brightness so identical colors mean equal concentration.",
                ],
                "alert": ("SCOPED SETTING", "QuantMap Pulse Sum Peak Correction applies ONLY inside QuantMap/Line."),
                "img": "fig_p108_02.png",
                "img_caption": "Analyze Phases & Elemental Map Workspace (Sec 14.3)",
                "narration": (
                    "Chapter seven: Quantitative mapping and phase analysis. "
                    "Whenever spectra contain overlapping peaks, use green-icon QuantMap so each pixel is "
                    "deconvolved and preserved across mode switches. Remember to press Reprocess after any binning "
                    "or element list edit, and enable Discrete Color with Normalize Brightness so colors compare "
                    "true concentrations across different elements."
                ),
            },
            {
                "subtitle": "Tuning AutoPhaseMap: Boundary, Grouping & Normalize (Sec 14.3.5)",
                "badges": ["Run After Map Ends", "Lower Grouping First", "Normalize: OFF Default"],
                "bullets": [
                    "Run Find Phases after map acquisition finishes and elements are confirmed.",
                    "Low Boundary Tolerance = pure phase spectra (black edges); High = full pixel assignment.",
                    "If real phases merge, LOWER Grouping Level first, then right-click -> Merge Into...",
                    "Enable Normalize ONLY when wide-FOV efficiency, beam drift, or thickness varies.",
                ],
                "alert": ("SELECTIVITY TIP", "Normalize lowers selectivity—keep OFF unless intensity varies."),
                "img": "fig_p113_03.png",
                "img_caption": "Grouping Level & Phase Map Separation Comparison (Sec 14.3.5)",
                "narration": (
                    "In Analyze Phases, wait for full map acquisition before clicking Find Phases. "
                    "Use low Boundary Tolerance when you need pure phase spectra free of interface bleed. "
                    "If distinct phases get merged together, lower the Grouping Level until they separate and merge "
                    "duplicates manually—and only toggle Normalize on when sample thickness or beam current varies."
                ),
            },
        ],
    },
    {
        "slug": "08_optimize_troubleshooting",
        "num": 8,
        "title": "Optimize Calibration & Rapid Console Triage",
        "tag": "CALIBRATE & TRIAGE",
        "tag_color": RED,
        "beats": [
            {
                "subtitle": "Energy Calibration, k-factors & Sum Peak Optimization (Sec 16)",
                "badges": ["Cal: Co / Ni / Cu", "No Peak Within 100 eV", "Factory vs Custom Factor"],
                "bullets": [
                    "Energy Cal allows K through Zn; prefer pure Co, Ni, or Cu (compounds shift up to 2 eV).",
                    "Calibration peak must have NO neighboring peaks within 100 eV.",
                    "k-factors can be Experimentally Derived (kV/detector-specific) or Theoretical.",
                    "In Sum Peak Correction, compare solid corrected vs line uncorrected; click Apply & Save.",
                ],
                "alert": ("SINGLE CAL COVERS ALL", "One Energy Cal covers every Process Time, Range & Channel setting."),
                "img": "fig_p129_01.png",
                "img_caption": "Uncorrected Line vs. Sum-Peak-Corrected Spectrum (Sec 16.3)",
                "narration": (
                    "Chapter eight: Optimization and rapid live triage. "
                    "For Energy Calibration in the Optimize navigator, use pure cobalt, nickel, or copper with "
                    "no overlapping peak within one hundred electron volts. One energy calibration covers all "
                    "process times, ranges, and channels automatically, and Sum Peak Correction lets you inspect "
                    "the factory pile-up factor directly against the uncorrected spectrum."
                ),
            },
            {
                "subtitle": "5-Second Real-Time Console Triage Checklist",
                "badges": ["Cold + Fully In", "Left-Peaked Drift", "FLS + Uncorrected Check"],
                "bullets": [
                    "Start disabled? Check Cold + Fully In. Sudden retract? Check Low-Mag / Flux Protection.",
                    "Phantom P / Ag / 12.8 keV peak? Toggle Uncorrected Overlay & lower count rate.",
                    "MiniQuant Red (<10 sigma)? Extend only if wt% > sigma; stop if wt% <= sigma.",
                    "Wrong QuantMap or merged phases? Press Reprocess; lower Grouping Level -> Merge Into.",
                ],
                "alert": ("INTERACTIVE AID READY", "Use index.html beside AZtec for 1-click live symptom triage."),
                "img": "fig_p031_02.png",
                "img_caption": "Scan Image & Live Console Monitoring Workspace (Sec 5.1)",
                "narration": (
                    "Keep this five-second triage loop beside your console: confirm Cold and Fully In, "
                    "keep AutoLock History left-clustered, audit peaks with the fitted and uncorrected overlays, "
                    "apply the MiniQuant sigma test, and hit Reprocess after any QuantMap change. "
                    "Open the companion HTML console aid anytime for instant live troubleshooting."
                ),
            },
        ],
    },
]


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_rounded_rect(draw: ImageDraw.ImageDraw, xy, radius: int, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def render_slide(ch: dict, beat: dict, beat_idx: int, total_chapters: int, out_path: Path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Fonts
    f_tag = load_font(FONT_MONO, 22)
    f_title = load_font(FONT_BOLD, 44)
    f_sub = load_font(FONT_BOLD, 28)
    f_badge = load_font(FONT_MONO, 20)
    f_bullet = load_font(FONT_REG, 26)
    f_alert_t = load_font(FONT_BOLD, 22)
    f_alert_b = load_font(FONT_REG, 23)
    f_cap = load_font(FONT_REG, 20)
    f_foot = load_font(FONT_MONO, 20)

    # Top accent bar & header background
    draw.rectangle([0, 0, W, 8], fill=ch["tag_color"])
    draw.rectangle([0, 8, W, 148], fill=(15, 24, 39))
    draw.line([0, 148, W, 148], fill=BORDER, width=2)

    # Chapter pill
    pill_text = f"CH {ch['num']}/{total_chapters}  •  {ch['tag']}"
    tw = draw.textlength(pill_text, font=f_tag)
    draw_rounded_rect(draw, [56, 28, 56 + tw + 34, 68], 18, fill=(24, 39, 62), outline=ch["tag_color"], width=2)
    draw.text((73, 36), pill_text, font=f_tag, fill=ch["tag_color"])

    # Beat indicator right side of header
    beat_label = f"PART {beat_idx + 1}/2  |  AZTEC EDS (TEM) REAL-TIME AID"
    bw = draw.textlength(beat_label, font=f_tag)
    draw.text((W - 56 - bw, 36), beat_label, font=f_tag, fill=MUTED)

    # Main Title
    draw.text((56, 82), ch["title"], font=f_title, fill=TEXT)

    # LEFT PANEL: Heuristics & Rules (x: 56..960, y: 178..972)
    lx1, ly1, lx2, ly2 = 56, 178, 965, 972
    draw_rounded_rect(draw, [lx1, ly1, lx2, ly2], 18, fill=PANEL, outline=BORDER, width=2)

    # Subtitle (auto-fit width inside left panel)
    sub_size = 28
    f_sub = load_font(FONT_BOLD, sub_size)
    while draw.textlength(beat["subtitle"], font=f_sub) > (lx2 - lx1 - 64) and sub_size > 18:
        sub_size -= 2
        f_sub = load_font(FONT_BOLD, sub_size)
    draw.text((lx1 + 32, ly1 + 26 + (28 - sub_size) // 2), beat["subtitle"], font=f_sub, fill=ACCENT)
    draw.line([lx1 + 32, ly1 + 70, lx2 - 32, ly1 + 70], fill=BORDER, width=2)

    # Badges row
    bx = lx1 + 32
    by = ly1 + 88
    for btxt in beat["badges"]:
        btw = draw.textlength(btxt, font=f_badge)
        if bx + btw + 28 > lx2 - 32:
            bx = lx1 + 32
            by += 44
        draw_rounded_rect(draw, [bx, by, bx + btw + 26, by + 36], 10, fill=PANEL_ALT, outline=ch["tag_color"], width=1)
        draw.text((bx + 13, by + 7), btxt, font=f_badge, fill=TEXT)
        bx += btw + 38

    # Bullets
    cy = by + 62
    for b in beat["bullets"]:
        wrapped = textwrap.wrap(b, width=50)
        draw.ellipse([lx1 + 34, cy + 9, lx1 + 48, cy + 23], fill=ch["tag_color"])
        for wi, wline in enumerate(wrapped):
            draw.text((lx1 + 64, cy), wline, font=f_bullet, fill=TEXT)
            cy += 36
        cy += 18

    # Bottom Alert Box inside Left Panel
    ay1 = ly2 - 138
    ay2 = ly2 - 24
    draw_rounded_rect(draw, [lx1 + 28, ay1, lx2 - 28, ay2], 12, fill=(36, 26, 30), outline=AMBER, width=2)
    draw.rectangle([lx1 + 28, ay1, lx1 + 38, ay2], fill=AMBER)
    draw.text((lx1 + 54, ay1 + 14), beat["alert"][0], font=f_alert_t, fill=AMBER)
    alert_lines = textwrap.wrap(beat["alert"][1], width=54)
    for ai, aline in enumerate(alert_lines[:2]):
        draw.text((lx1 + 54, ay1 + 48 + ai * 28), aline, font=f_alert_b, fill=TEXT)

    # RIGHT PANEL: Authentic AZtec Figure (x: 995..1864, y: 178..972)
    rx1, ry1, rx2, ry2 = 995, 178, 1864, 972
    draw_rounded_rect(draw, [rx1, ry1, rx2, ry2], 18, fill=PANEL, outline=BORDER, width=2)

    # White figure viewport with padding so Oxford light-background diagrams look crisp
    vx1, vy1, vx2, vy2 = rx1 + 24, ry1 + 24, rx2 - 24, ry2 - 84
    draw_rounded_rect(draw, [vx1, vy1, vx2, vy2], 12, fill=(248, 250, 252), outline=BORDER, width=1)

    fig_path = IMG_DIR / beat["img"]
    if fig_path.exists():
        fig = Image.open(fig_path).convert("RGBA")
        # Composite onto white background if transparent
        white_bg = Image.new("RGBA", fig.size, (248, 250, 252, 255))
        fig = Image.alpha_composite(white_bg, fig).convert("RGB")
        max_w = (vx2 - vx1) - 32
        max_h = (vy2 - vy1) - 32
        scale = min(max_w / fig.width, max_h / fig.height, 2.2)
        nw, nh = max(1, int(fig.width * scale)), max(1, int(fig.height * scale))
        fig_resized = fig.resize((nw, nh), Image.Resampling.LANCZOS)
        px = vx1 + (vx2 - vx1 - nw) // 2
        py = vy1 + (vy2 - vy1 - nh) // 2
        img.paste(fig_resized, (px, py))

    # Figure caption
    cap_txt = f"Source Figure: {beat['img_caption']}"
    cw = draw.textlength(cap_txt, font=f_cap)
    draw.text((rx1 + (rx2 - rx1 - cw) // 2, ry2 - 58), cap_txt, font=f_cap, fill=MUTED)

    # Bottom global progress bar (y: 1002..1060)
    draw.rectangle([0, 996, W, H], fill=(14, 21, 34))
    draw.line([0, 996, W, 996], fill=BORDER, width=1)
    seg_w = (W - 112 - (total_chapters - 1) * 10) / total_chapters
    for ci in range(total_chapters):
        sx1 = int(56 + ci * (seg_w + 10))
        sx2 = int(sx1 + seg_w)
        if ci + 1 < ch["num"]:
            col = GREEN
        elif ci + 1 == ch["num"]:
            col = ch["tag_color"]
        else:
            col = (34, 48, 70)
        draw_rounded_rect(draw, [sx1, 1020, sx2, 1034], 6, fill=col)

    foot_l = "Oxford Instruments AZtec EDS (TEM)  •  Real-Time Console Heuristic Aid"
    foot_r = f"JeremyHow-source/Semiconductors  •  Chapter {ch['num']}/{total_chapters}"
    draw.text((56, 1044), foot_l, font=f_foot, fill=MUTED)
    frw = draw.textlength(foot_r, font=f_foot)
    draw.text((W - 56 - frw, 1044), foot_r, font=f_foot, fill=MUTED)

    img.save(out_path, "PNG")


async def synth_audio(text: str, out_mp3: Path):
    comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
    await comm.save(str(out_mp3))


def get_duration(media_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        text=True,
    ).strip()
    return float(out)


def run_ffmpeg(args: list[str]):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


async def build_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CH_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # Verify all required figures exist before starting
    missing = []
    for ch in CHAPTERS:
        for b in ch["beats"]:
            if not (IMG_DIR / b["img"]).exists():
                missing.append(b["img"])
    if missing:
        raise FileNotFoundError(f"Missing figures: {missing}")

    chapter_mp4s: list[Path] = []
    manifest = []

    for ch in CHAPTERS:
        slug = ch["slug"]
        beat_mp4s: list[Path] = []
        ch_dur = 0.0

        for bi, beat in enumerate(ch["beats"]):
            slide_png = WORK_DIR / f"{slug}_b{bi}.png"
            audio_mp3 = WORK_DIR / f"{slug}_b{bi}.mp3"
            beat_mp4 = WORK_DIR / f"{slug}_b{bi}.mp4"

            render_slide(ch, beat, bi, len(CHAPTERS), slide_png)
            if not audio_mp3.exists():
                await synth_audio(beat["narration"], audio_mp3)
            dur = get_duration(audio_mp3) + 0.9  # 0.9s breathing room after sentence
            ch_dur += dur

            # Encode crisp 1080p segment with gentle fade-in/out & padded silence
            run_ffmpeg([
                "-loop", "1",
                "-t", f"{dur:.3f}",
                "-i", str(slide_png),
                "-i", str(audio_mp3),
                "-filter_complex",
                f"[0:v]scale={W}:{H},format=yuv420p,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.1, dur-0.35):.3f}:d=0.35[v];"
                f"[1:a]apad=pad_dur=0.9,atrim=0:{dur:.3f},aresample=48000[a]",
                "-map", "[v]",
                "-map", "[a]",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "20",
                "-r", "30",
                "-c:a", "aac",
                "-b:a", "192k",
                "-ar", "48000",
                "-ac", "2",
                "-movflags", "+faststart",
                str(beat_mp4),
            ])
            beat_mp4s.append(beat_mp4)

        # Concat the 2 beats into the standalone chapter MP4
        concat_txt = WORK_DIR / f"{slug}_concat.txt"
        concat_txt.write_text("\n".join(f"file '{p}'" for p in beat_mp4s) + "\n")
        ch_mp4 = CH_DIR / f"{slug}.mp4"
        run_ffmpeg([
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            "-movflags", "+faststart",
            str(ch_mp4),
        ])
        chapter_mp4s.append(ch_mp4)
        real_dur = get_duration(ch_mp4)
        manifest.append({"slug": slug, "title": ch["title"], "duration_s": round(real_dur, 2)})
        print(f"BUILT {ch_mp4.name} ({real_dur:.1f}s)")

    # Build master full walkthrough video
    master_concat = WORK_DIR / "master_concat.txt"
    master_concat.write_text("\n".join(f"file '{p}'" for p in chapter_mp4s) + "\n")
    master_mp4 = OUT_DIR / "AZtec_EDS_TEM_Realtime_Walkthrough.mp4"
    run_ffmpeg([
        "-f", "concat",
        "-safe", "0",
        "-i", str(master_concat),
        "-c", "copy",
        "-movflags", "+faststart",
        str(master_mp4),
    ])
    total_dur = get_duration(master_mp4)
    (OUT_DIR / "manifest.json").write_text(
        json.dumps({"total_duration_s": round(total_dur, 2), "chapters": manifest}, indent=2)
    )
    print(f"\nMASTER VIDEO READY: {master_mp4} ({total_dur:.1f}s, {master_mp4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    asyncio.run(build_all())
