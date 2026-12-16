window.FA_VIDEO_LAB_DATA = {
  "part2": {
    "heading": "Part 2 Chapters — DualBeam SEM & FIB (10 Physics Simulations)",
    "sub": "Anchored to ZEISS Crossbeam 340, Auriga, GeminiSEM 500/560, ZMCC Ep 10 & 36, and Hitachi SU8700 workflows.",
    "src": "videos/sem_fib_flow_v1.mp4",
    "poster": "posters/part2_sem_fib_poster.jpg",
    "vtt": "captions/part2_en.vtt",
    "total": 299.21,
    "allSim": true,
    "mapNodes": [
      {
        "label": "1. Coincidence",
        "sub": "54°/52° & 5 mm WD",
        "ch": "sf_02_coincidence"
      },
      {
        "label": "2. Field Conflict",
        "sub": "Immersion vs Gemini",
        "ch": "sf_03_field_conflict"
      },
      {
        "label": "3. Alignment",
        "sub": "Wobbler & Stig X/Y",
        "ch": "sf_04_alignment"
      },
      {
        "label": "4. Beam Decel",
        "sub": "5 kV − 4 kV = 1 kV",
        "ch": "sf_05_deceleration"
      },
      {
        "label": "5. Deconvolution",
        "sub": "MED-SEM & Ringing",
        "ch": "sf_06_deconvolution"
      },
      {
        "label": "6. Detectors",
        "sub": "InLens · SE2 · EsB",
        "ch": "sf_07_detectors"
      },
      {
        "label": "7. Charging",
        "sub": "E2 · NanoVP · DCFA",
        "ch": "sf_08_charging"
      },
      {
        "label": "8. FIB Milling",
        "sub": "GIS Pt & Curtaining",
        "ch": "sf_09_fib_milling"
      }
    ],
    "chapters": [
      {
        "num": 1,
        "id": "sf_01_intro",
        "stage": "PART 2 · NANOSCALE FAILURE ANALYSIS",
        "title": "DUALBEAM SEM & FIB — COLUMN INTERACTION & SOFTWARE PHYSICS",
        "start": 0.0,
        "dur": 27.17,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Welcome to Part Two: DualBeam SEM and Focused Ion Beam physics. After mechanical cross-sectioning brings us to the micron scale, DualBeam systems take over at the nanometer scale—combining an electron imaging column and an ion milling column inside one vacuum chamber. In this briefing, we simulate how both columns interact, how software modes like beam deceleration and true deconvolution change your image, and how to eliminate charging and curtaining artifacts.",
        "analogy": "Think of mechanical polishing as bulldozing a highway to the right neighborhood, and DualBeam FIB-SEM as using a surgical scalpel under a magnifying glass on a single brick.",
        "why": "Mechanical cross-sectioning achieves ~1–5 µm placement accuracy; DualBeam FIB-SEM shrinks site-specific milling precision to ~10–50 nm with <1 nm SEM imaging resolution inside one vacuum chamber."
      },
      {
        "num": 2,
        "id": "sf_02_coincidence",
        "stage": "STAGE 1 · DUALBEAM GEOMETRY",
        "title": "EUCENTRIC HEIGHT & 54° SEM–FIB COINCIDENCE POINT",
        "start": 27.17,
        "dur": 27.0,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "A DualBeam microscope mounts a vertical electron column and a tilted gallium or xenon ion column at fifty-two to fifty-four degrees. If the stage sits at the wrong working distance, the two beams strike different locations and tilting swings your target out of view. Calibrating eucentric Z-height locks the sample face at the five-millimeter coincidence point, where both beams intersect one exact spot—letting the SEM watch live FIB cross-section milling in real time.",
        "analogy": "Imagine two flashlights aimed at a floor from different angles: their beams only overlap at one exact floor height. Raise or lower the floor and the two light spots drift apart.",
        "why": "Because the FIB column is tilted 52°–54° relative to the vertical SEM column, both axes intersect at exactly one eucentric working distance (e.g. 5.0 mm WD on ZEISS Crossbeam 340). Stage Z error ΔZ creates lateral beam miss ΔX = ΔZ · tan(θ)."
      },
      {
        "num": 3,
        "id": "sf_03_field_conflict",
        "stage": "STAGE 2 · COLUMN FIELD INTERACTION",
        "title": "MAGNETIC IMMERSION & BIAS vs. GEMINI FIELD-FREE OPTICS",
        "start": 54.17,
        "dur": 30.71,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Why do the two columns sometimes fight each other when you toggle software modes? On magnetic-immersion DualBeams, turning on immersion mode or negative stage bias leaks strong magnetic and electric fields onto the sample, bending the tilted ion beam away from coincidence. That forces you to mill in field-free mode first, then switch to immersion for imaging. By contrast, a ZEISS Gemini column uses an internal beam booster with zero magnetic leakage at the sample, keeping SEM and FIB aligned even during live voltage changes.",
        "analogy": "Trying to aim an ion beam through a leaking SEM magnet is like shooting an arrow through a strong crosswind—whereas a shielded Gemini lens keeps the wind locked inside the pipe.",
        "why": "Magnetic immersion lenses leak strong B-fields onto the sample, exerting Lorentz force F = q(v × B) on tilted 30 kV Ga+ ions and shifting coincidence. ZEISS Gemini's +8 kV internal beam booster confines magnetic flux inside the column (B_sample ≈ 0), permitting simultaneous SEM-during-FIB."
      },
      {
        "num": 4,
        "id": "sf_04_alignment",
        "stage": "STAGE 3 · SMARTSEM COLUMN ALIGNMENT",
        "title": "FISHEYE → RESOLUTION → APERTURE WOBBLER → STIGMATION",
        "start": 84.87,
        "dur": 26.92,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Before high-magnification imaging, clean software alignment beats every post-processing filter. Start in fisheye or low-mag survey mode to locate the defect, then switch to resolution mode above one thousand X. Run the aperture wobbler: if the image shifts sideways while focus oscillates, center aperture X and Y until it breathes symmetrically in place. Finally, adjust X and Y stigmation coils to collapse an elliptical probe into a crisp circular spot.",
        "analogy": "Wobbler alignment is like centering a camera lens over its mount so zooming doesn't slide the photo sideways; stigmation is squeezing an oval spotlight back into a perfect circle.",
        "why": "Off-axis objective aperture rays shift laterally when focal length modulates (±Δf). Astigmatism arises from asymmetric lens fields/contamination creating orthogonal sagittal and tangential focal planes; octupole X/Y stigmator coils restore cylindrical symmetry."
      },
      {
        "num": 5,
        "id": "sf_05_deceleration",
        "stage": "STAGE 4 · BEAM DECELERATION MODE",
        "title": "DECEL / STAGE BIAS: HIGH-kV OPTICS, LOW-kV LANDING",
        "start": 111.79,
        "dur": 29.04,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Many operators confuse beam deceleration mode with deconvolution, because both sharpen low-voltage images. Beam deceleration is pure electron optics: the column fires electrons at five kilovolts—keeping lens aberrations tiny—while a negative four-kilovolt stage bias slows them gently right above the surface to a one-kilovolt landing energy. That shrinks the subsurface teardrop interaction volume dramatically, cuts insulator charging, and pulls secondary electrons straight up into the in-lens detector.",
        "analogy": "Like throwing a dart fast and straight through windy air, then having a soft air cushion slow it right before it touches a delicate soap bubble.",
        "why": "Chromatic aberration scales as d_c = C_c · α · (ΔE / E_col). Running the column at 5 kV minimizes column aberrations, while a -4 kV negative stage bias decelerates electrons right above the surface to 1 kV landing energy (shrinking Kanaya-Okayama penetration depth ~10×) and accelerates escaping SE1 straight into the InLens detector."
      },
      {
        "num": 6,
        "id": "sf_06_deconvolution",
        "stage": "STAGE 5 · TRUE DECONVOLUTION MODES",
        "title": "MED-SEM, PSF KERNEL SHARPENING & THE RINGING TRAP",
        "start": 140.83,
        "dur": 33.04,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "True deconvolution is a computational solver, not a column lens mode. In Multi-Energy Deconvolution SEM, stepping landing energy probes progressively deeper volumes, allowing software to mathematically isolate thin subsurface Z-slices between FIB cuts. In lateral PSF deconvolution, inverting the beam blur sharpens nanoscale edges—and in EDS it separates overlapping X-ray peaks like silicon and tungsten. Warning: over-driving PSF deconvolution on noisy scans amplifies shot noise and invents fake ringing edges that look like voids.",
        "analogy": "Deconvolution is like mathematically un-blurring a photo taken with a known camera shake—helpful when you know the exact blur, but push it too hard on a grainy photo and it invents ghostly halos that aren't really there.",
        "why": "MED-SEM solves depth-weighted inverse equations across stepped kV interaction volumes to isolate subsurface Z-slices. Lateral PSF deconvolution inverts I_meas = I_true ⊗ PSF + noise; high-frequency noise amplification produces Gibbs overshoot/undershoot rings that mimic cracks/voids. Always validate against raw scans."
      },
      {
        "num": 7,
        "id": "sf_07_detectors",
        "stage": "STAGE 6 · MULTI-DETECTOR PHYSICS",
        "title": "INLENS SE1, SE2, EsB & HITACHI SU8700 SIGNAL MIXING",
        "start": 173.87,
        "dur": 32.08,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Every detector samples a different escape depth from the same interaction teardrop. Below seven millimeters working distance, the in-lens or upper detector collects shallow SE1 electrons for pure nanoscale surface detail. Chamber-mounted SE2 or lower detectors capture angled topography and tolerate charging better. Backscatter detectors like EsB and the Hitachi SU8700 middle detector reveal atomic-number material contrast—and modern software mixes upper, middle, and lower signals live into one composite image.",
        "analogy": "Like shining one flashlight into a pond: surface ripples reflect immediately (SE1), tilted bank shadows show depth (SE2), and bright pebbles on the deep bottom reveal what the bed is made of (BSE).",
        "why": "SE1 escape depth is <5 nm (pure probe-limited surface detail captured by InLens/Upper below 7 mm WD); SE2 captures 3D cliff relief; high-energy BSE yield η rises monotonically with atomic number Z (EsB / Hitachi SU8700 Middle detector)."
      },
      {
        "num": 8,
        "id": "sf_08_charging",
        "stage": "STAGE 7 · NON-CONDUCTIVE SAMPLES",
        "title": "E2 CHARGE BALANCE, NANOVP BEAM SLEEVE & 50-FRAME DCFA",
        "start": 205.96,
        "dur": 29.67,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Insulators distort both columns whenever incoming electrons outnumber escaping ones. Dropping landing energy toward the E2 charge-balance crossover equalizes electron yield and halts drift. When vacuum charge control is needed, standard variable-pressure gas scatters the primary beam into a fuzzy skirting halo. ZEISS NanoVP inserts a beam sleeve that shrinks the gas path right above the sample—eliminating skirting—while fast-scan fifty-frame drift-corrected averaging suppresses residual charging noise.",
        "analogy": "Balancing electrons at E2 is like keeping a sink's faucet flow equal to its drain so the basin never overflows; NanoVP puts a narrow umbrella around the beam so gas only touches the surface.",
        "why": "When total electron yield σ = δ + η < 1 (above E2), insulators trap negative charge, deflecting the beam and causing flare/drift. Lowering EHT to E2 (~0.8–1.2 kV) restores σ = 1. Normal VP gas scatters primaries along the full chamber path (beam skirting); ZEISS NanoVP's beam sleeve minimizes gas path length while 50-frame DCFA boosts SNR by √50 ≈ 7×."
      },
      {
        "num": 9,
        "id": "sf_09_fib_milling",
        "stage": "STAGE 8 · FIB CROSS-SECTION PHYSICS",
        "title": "GIS PLATINUM CAP, SPUTTER CASCADE & CURTAINING CONTROL",
        "start": 235.62,
        "dur": 30.17,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "When the thirty-kilovolt gallium ion beam hits an unprotected surface, hard phases and voids sputter unevenly, carving deep vertical curtaining stripes and rounding the top edge. Before milling, the gas injection needle deposits a protective platinum or carbon cap—first gently with the electron beam, then thicker with the ion beam. Milling rough trenches at high nanoamp current and finishing with low-picoamp polishing currents leaves a dead-flat, curtain-free cross-section ready for SEM, EDS, or EBSD.",
        "analogy": "A protective GIS platinum cap works like laying masking tape across uneven wood grain before sawing—it stops hard knots from steering the saw into vertical ridges.",
        "why": "Sputter yield varies across materials and voids; without a uniform sacrificial Pt/C buffer (e-beam seed first to avoid Ga+ surface amorphization, then i-beam cap), differential milling creates vertical curtaining topography. Stepping current down (30 nA → 1 nA → 50 pA) minimizes Ga+ damage depth."
      },
      {
        "num": 10,
        "id": "sf_10_workflow",
        "stage": "PART 2 · OPERATOR DECISION GUIDE",
        "title": "END-TO-END DUALBEAM SEM & FIB SOFTWARE WORKFLOW",
        "start": 265.79,
        "dur": 33.42,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "To get artifact-free failure analysis every run, follow five disciplined rules. Mount insulators with silver paint and tune to E2 low voltage, NanoVP, or ultra-thin FIB platinum. Align wobbler and stigmation in resolution mode before touching software filters. Lock eucentric Z and coincidence before milling. Protect the edge with a GIS platinum cap and step down ion polish current. Finally, rely on physical optics—beam deceleration and multi-detector mixing—first, and always validate computational deconvolution against raw scans.",
        "analogy": "Treat SEM/FIB like photography: nail lighting, focus, and lens physics first—never rely on heavy post-processing filters to rescue a blurry, charging shot.",
        "why": "Physical fixes (silver paint grounding, E2/NanoVP, wobbler/stigmation, 5 mm coincidence, GIS Pt, beam deceleration) improve true signal-to-noise; computational deconvolution should only refine already clean optical data."
      }
    ]
  },
  "part1": {
    "heading": "Part 1 Chapters — Metallographic Cross-Sectioning v5 (26 Stages · 7 Live Physics Sims)",
    "sub": "Deterministic CPU simulations for SiC groove cutting, 800-grit embedment, Sanabria 60s SiC decay, 4-pad fluid matrix, SAC305 recovery & Silica CMP.",
    "src": "videos/allied_cross_section_flow_v5.mp4",
    "poster": "posters/part1_cross_section_poster.jpg",
    "vtt": "captions/part1_en.vtt",
    "total": 261.58,
    "allSim": false,
    "mapNodes": [
      {
        "label": "1. Cut & Mount",
        "sub": "Saw · Cold/Hot Epoxy",
        "ch": "xs_sectioning"
      },
      {
        "label": "2. SiC Grinding",
        "sub": "240 → 600 · 90° Turn",
        "ch": "xs_micro_grit_interact"
      },
      {
        "label": "3. Grit Traps",
        "sub": "Skip 800 · 60s Decay",
        "ch": "xs_ref_sic_decay"
      },
      {
        "label": "4. Pad Matrix",
        "sub": "4 Pads × Fluids",
        "ch": "xs_pads_overview"
      },
      {
        "label": "5. Soft Solder",
        "sub": "SAC305 3-Step Fix",
        "ch": "xs_ref_solder_embed"
      },
      {
        "label": "6. Silica CMP",
        "sub": "0.05 µm Beilby Wipe",
        "ch": "xs_interact_silica"
      },
      {
        "label": "7. Clean & Dry",
        "sub": "4× Ultra · 35° Air",
        "ch": "xs_clean"
      },
      {
        "label": "8. Verify",
        "sub": "Optical -> SEM/EBSD",
        "ch": "xs_inspect_hi"
      }
    ],
    "chapters": [
      {
        "num": 1,
        "id": "xs_intro",
        "stage": "OVERVIEW · STABLE BENCHTOP METALLOGRAPHY",
        "title": "METALLOGRAPHIC CROSS-SECTIONING — SAW CUT TO SEM · FULL BENCHTOP PROCESS FLOW",
        "start": 0.0,
        "dur": 8.5,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Metallographic cross-sectioning transforms a raw metal coupon into a mirror-flat, distortion-free surface on stable benchtop equipment.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 2,
        "id": "xs_sectioning",
        "stage": "STAGE 1 · SECTIONING",
        "title": "PRECISION WAFERING SAW — WET DIAMOND CUT · MINIMIZE HEAT & BURR",
        "start": 8.5,
        "dur": 8.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Stage one: precision wet diamond wafering slices the coupon cleanly under steady coolant flow, minimizing cutting heat and burr.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 3,
        "id": "xs_mount_cold",
        "stage": "STAGE 2a · COLD MOUNTING",
        "title": "COLD MOUNT — EPOXY 100:12 + ~20% CONDUCTIVE FILLER · 8 H CURE",
        "start": 17.04,
        "dur": 7.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "For heat-sensitive samples, cold mounting pours two-part epoxy with conductive filler around the coupon for an eight-hour cure.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 4,
        "id": "xs_mount_hot",
        "stage": "STAGE 2b · HOT MOUNTING",
        "title": "HOT MOUNT — CONDUCTIVE HYDRAULIC PRESS · 10 MIN HEAT + 4 MIN COOL",
        "start": 24.58,
        "dur": 8.33,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "For robust samples, a hydraulic hot mounting press cures a rigid conductive phenolic puck in ten minutes of heat and four minutes of cooling.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 5,
        "id": "xs_g240",
        "stage": "STAGE 3a · COARSE PLANAR GRINDING (300 RPM)",
        "title": "SiC 240 GRIT (~52 µm) — SAMPLE HELD STATIC WHILE BENCHTOP WHEEL TURNS",
        "start": 32.92,
        "dur": 8.88,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Coarse two-forty grit silicon carbide flattens the face at three hundred R-P-M. Keep the specimen chuck static while the benchtop wheel turns underneath.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 6,
        "id": "xs_g400",
        "stage": "STAGE 3b · INTERMEDIATE GRINDING · 90° Z-AXIS ROTATION",
        "title": "SiC 400 GRIT (~22 µm) — ROTATE SAMPLE 90° ABOUT Z-AXIS TO LEVEL DEEP GROOVES",
        "start": 41.79,
        "dur": 9.96,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "At four hundred grit, rotate the sample ninety degrees about its vertical Z-axis so finer scratches cut perpendicularly across and level deep prior grooves.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 7,
        "id": "xs_g600",
        "stage": "STAGE 3c · FINE GRINDING (PRESET 250 RPM)",
        "title": "SiC 600 GRIT (~15 µm) — DYNAMIC SPINNING WHEEL AT PRESET RPM · STATIC SAMPLE",
        "start": 51.75,
        "dur": 9.29,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Fine six hundred grit runs dynamically at a preset two hundred fifty R-P-M for controlled removal rate while the specimen stays held static on the wet disc.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 8,
        "id": "xs_micro_grit_interact",
        "stage": "STAGE 3d · MICROSCOPIC ABRASIVE MECHANICS",
        "title": "MICROSCOPIC SiC GRIT INTERACTION — SHARP GRAINS MICRO-CUT PARALLEL GROOVES",
        "start": 61.04,
        "dur": 9.42,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "At the microscopic scale, sharp angular silicon carbide grains micro-plow uniform parallel grooves while flowing water flushes metallic chips away.",
        "analogy": "Step-down grinding is like mowing tall grass in clean crossed passes—each 90° turn lets you immediately spot whether any tall stripes from the previous blade remain.",
        "why": "Rotating 90° between 240 → 400 → 600 → 1200 SiC makes residual grooves from the prior grit visually unmistakable, ensuring complete removal of the prior subsurface plastic-deformation zone before advancing."
      },
      {
        "num": 9,
        "id": "xs_micro_skip_800",
        "stage": "STAGE 3e · WHY 800 GRIT IS SKIPPED (SOFT METALS)",
        "title": "MICROSCOPIC FAILURE MODE — 800-GRIT SiC EMBEDS & SMEARS SOFT DUCTILE ALLOYS",
        "start": 70.46,
        "dur": 10.62,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "On softer ductile metals, eight hundred grit is usually skipped: fractured fine silicon carbide shards wedge and embed into smeared metal, causing hidden gouges.",
        "analogy": "Using brittle 800-grit SiC on soft copper or solder is like pressing tiny glass splinters into warm butter—the butter folds over them until they gouge your mirror polish later.",
        "why": "Fine 800-grit SiC fractures easily under load and becomes mechanically impregnated into ductile alloys (<50 HV); skipping directly from fresh 600 grit to 1200 grit or 6–9 µm diamond on a hard woven pad eliminates abrasive embedment."
      },
      {
        "num": 10,
        "id": "xs_ref_sic_decay",
        "stage": "STAGE 3f · SOURCE REF · SiC PAD ACTIVE LIFE (≤ 60s)",
        "title": "REMOVING MATERIAL OR HIDING SCRATCHES? — SiC DECAYS TO ~15% AFTER 1 MIN (SANABRIA)",
        "start": 81.08,
        "dur": 16.0,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Source study by Charlie Sanabria: sharp six-hundred-grit silicon carbide grains dull within thirty seconds, and removal drops to fifteen percent after one minute. Grinding longer only smears metal to hide scratches—swap fresh pads every sixty seconds.",
        "analogy": "A SiC pad cuts like a fresh razor for 30 seconds, then turns into a butter knife after 60 seconds—flattening scratches down like smeared frosting while leaving deep damage hidden underneath.",
        "why": "Charlie Sanabria's empirical 600-grit SiC copper study (200 RPM, 1/5/10 lbs) showed exponential removal-rate decay dropping to ~15% after 1.0 min regardless of force. Beyond 60 s, ductile smearing hides scratches without removing subsurface strain—swap fresh pads or step finer instead of grinding longer."
      },
      {
        "num": 11,
        "id": "xs_g1200",
        "stage": "STAGE 3f · ULTRA-FINE GRINDING (PRESET 150 RPM)",
        "title": "SiC 1200 GRIT (~5 µm) — LOW-RPM SPINNING WHEEL · MINIMAL SUBSURFACE DAMAGE",
        "start": 97.08,
        "dur": 8.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Ultra-fine twelve hundred grit spins smoothly at one hundred fifty R-P-M, leaving minimal subsurface deformation before diamond polishing.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 12,
        "id": "xs_grit_compare",
        "stage": "STAGE 3g · GRIT OUTCOME COMPARISON",
        "title": "GRIT SIZE OUTCOMES — 240 → 400 → 600 → 1200 GRIT PROGRESSIVE SURFACE REFINEMENT",
        "start": 105.62,
        "dur": 8.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Across two-forty, four hundred, six hundred, and twelve hundred grit, coarse grooves refine step by step into a uniform near-mirror satin.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 13,
        "id": "xs_pads_overview",
        "stage": "STAGE 4a · POLISHING PAD CATEGORIES & MECHANICS",
        "title": "4 METALLOGRAPHIC PAD CATEGORIES — TEXTURE CONTROLS FLUID & MICRO-CUTTING",
        "start": 114.17,
        "dur": 11.0,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Four polishing pad categories govern fluid retention and flatness: hard napless nylon, medium-nap synthetic, soft high-nap velour, and porous ChemoMet foam.",
        "analogy": "Polishing pads behave like brushes from stiff broom to plush velvet to wet sponge—stiffer weaves shave flat, while soft pores carry chemical polish without digging.",
        "why": "Pad compliance and nap height directly govern abrasive suspension retention, cutting rate, and edge flatness: Hard Woven Nylon (flatness/zero rounding) → Medium Nap (intermediate removal) → Soft Velour (fine sheen) → Porous ChemoMet (alkaline CMP)."
      },
      {
        "num": 14,
        "id": "xs_pad_hard_nylon",
        "stage": "STAGE 4b · HARD NAPLESS PAD (9–6 µm DIAMOND)",
        "title": "HANDHELD DECANTED BOTTLE DOSING + STATIC SPECIMEN JIG OVER SPINNING NYLON PAD",
        "start": 125.17,
        "dur": 9.96,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "On hard napless nylon, dispense nine-micron diamond suspension from a handheld decanted bottle while a rigid static jig holds the specimens still over the spinning pad.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 15,
        "id": "xs_interact_diamond",
        "stage": "STAGE 4c · MICRO-INTERACTION (9–6 µm DIAMOND + NYLON)",
        "title": "FLUID IN TAUT NYLON WEAVE — SUSPENDED DIAMONDS FLATTEN & ERASE GRINDING GROOVES",
        "start": 135.12,
        "dur": 9.58,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Microscopically, liquid carrier floods the tight woven nylon valleys, suspending rolling diamond grains that shear flat across the metal without rounding edges.",
        "analogy": "Hard napless nylon holds rolling diamonds like marbles riding across a tight drumhead—shaving high metal peaks dead-level without dipping into softer epoxy beside the edge.",
        "why": "Rigid low-compliance weave prevents fibers from flexing downward into softer mounting resin, preserving 0.00 µm edge rounding and keeping multi-phase hard/soft interfaces coplanar."
      },
      {
        "num": 16,
        "id": "xs_pad_med_nap",
        "stage": "STAGE 4d · MICRO-INTERACTION (3 µm DIAMOND + MEDIUM NAP)",
        "title": "3 µm SUSPENSION IN MEDIUM-NAP FIBERS — FLEXING TUFTS ERASE INTERMEDIATE SCRATCHES",
        "start": 144.71,
        "dur": 9.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Next, three-micron diamond suspension pools inside flexing medium-nap synthetic tufts, gently sweeping away prior six-to-nine-micron scratches.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 17,
        "id": "xs_pad_soft_velour",
        "stage": "STAGE 4e · MICRO-INTERACTION (1 & 0.5 µm DIAMOND + VELOUR)",
        "title": "1 & 0.5 µm DIAMOND IN SOFT VELOUR — PLUSH FIBERS BUFF TO MIRROR LUSTER",
        "start": 154.25,
        "dur": 8.92,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Soft high-nap velour cushions one-micron and half-micron diamond suspension, allowing plush micro-fibers to buff away the finest hair-thin streaks.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 18,
        "id": "xs_ref_solder_embed",
        "stage": "STAGE 4f · SOURCE REF · SOFT SOLDER EMBEDDING (SAC305)",
        "title": "PREVENT DIAMOND EMBEDDING — LOW-NAP + FEATHER-LIGHT LOAD + 0.05 µm SILICA RECOVERY",
        "start": 163.17,
        "dur": 17.5,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Watch soft solder like S-A-C 305: Allied Technologies notes show heavy pressure on high-nap cloth drives hard one-micron diamonds into ductile solder. Prevent embedding with low-nap cloth and feather-light load, or recover with I-P-A ultrasonic cleaning, mild etching, and colloidal silica.",
        "analogy": "Pressing 1 µm diamonds into soft SAC305 solder with a plush red high-nap cloth is like pushing gravel into wet clay with a thick mop—switch to a smooth cloth and feather-light pressure, or dissolve the thin top skin to let trapped grains float out.",
        "why": "Allied Technologies SAC305 protocol: Hardness mismatch (~9000 HV diamond vs <20 HV solder) + compliant high-nap fibers + heavy force causes plastic encapsulation. Prevent via low-nap silk/synthetic + specimen-weight load + high lubrication; recover via 01 IPA ultrasonic → 02 mild chemical etch → 03 0.05 µm OP-S colloidal silica."
      },
      {
        "num": 19,
        "id": "xs_pad_chemomet_silica",
        "stage": "STAGE 4f · VIBROMET CHEMOMET + COLLOIDAL SILICA",
        "title": "VIBRATORY POLISHER — BOWL DRIVES MOTION · STATIC WEIGHTS VIBRATE ALONG RIM",
        "start": 180.67,
        "dur": 11.08,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "In final vibratory polishing on a porous ChemoMet pad with alkaline colloidal silica, the bowl drives motion while weighted holders vibrate gently along the outer rim without spinning.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 20,
        "id": "xs_interact_silica",
        "stage": "STAGE 4g · MICRO-INTERACTION (1/0.5 µm DIAMOND → SILICA CMP)",
        "title": "ALUMINA & ALKALINE COLLOIDAL SILICA (0.05 µm) — CHEMO-MECHANICAL FINAL FINISH",
        "start": 191.75,
        "dur": 12.0,
        "isSim": true,
        "sensory": "Calm Physics Diagram · Steady Voice",
        "narration": "Following one- and half-micron diamond, zero-point-zero-five-micron alkaline colloidal silica emerges from ChemoMet pores, softening and wiping away the final nanometer strained layer.",
        "analogy": "Colloidal silica CMP works like wiping a foggy mirror with gentle soapy water—chemistry softens the nanometer-thin strained skin so soft pores wipe it away completely stress-free.",
        "why": "Mechanical diamond polishing always leaves a thin plastically deformed Beilby layer. Alkaline colloidal silica (0.05 µm, pH ~10) chemically hydrates a nanometer surface film that porous ChemoMet wipes away deformation-free (Ra < 3 nm), exposing true crystal grains for SEM/EBSD. Rinse immediately with DI water to prevent silica crystallization."
      },
      {
        "num": 21,
        "id": "xs_longitudinal",
        "stage": "STAGE 5 · PRECISION REMOVAL CONTROL",
        "title": "CALIPER TRACKING — VERIFY EXACT DEPTH REMOVAL (~0.35 mm ON 0.8 mm WIRE)",
        "start": 203.75,
        "dur": 9.71,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Between stages, track exact cross-section depth with a digital caliper—such as removing zero-point-three-five millimeters to reach the center plane of a wire.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 22,
        "id": "xs_rinse",
        "stage": "STAGE 6a · INTER-STAGE RINSE",
        "title": "DEIONIZED WATER RINSE — FLUSH ALKALINE SILICA IMMEDIATELY TO PREVENT CRYSTALLIZATION",
        "start": 213.46,
        "dur": 9.38,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Immediately after colloidal silica, flush the specimen face thoroughly with deionized water from a wash bottle before alkaline silica can crystallize.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 23,
        "id": "xs_clean",
        "stage": "STAGE 6b · ULTRASONIC CLEANING (4× CYCLES)",
        "title": "4× ULTRASONIC CAVITATION CYCLES — PROGRESSIVELY LIFT ENTRAPPED ABRASIVES",
        "start": 222.83,
        "dur": 11.17,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Four ultrasonic deionized-water cycles generate acoustic cavitation micro-bubbles that detach coarse grit, clear pore edges, and lift sub-micron slurry until zero abrasives remain.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 24,
        "id": "xs_dry",
        "stage": "STAGE 6c · OBLIQUE COMPRESSED AIR DRYING",
        "title": "DRY COMPRESSED AIR (~35° ANGLE) — BEADS & SWEEPS RESIDUAL WATER OFF EDGE",
        "start": 234.0,
        "dur": 9.79,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Dry with clean compressed air—never a water jet—aimed at a thirty-five-degree grazing angle so residual water beads up and sweeps cleanly off the far edge.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 25,
        "id": "xs_inspect_lo",
        "stage": "STAGE 7a · OPTICAL MICROSCOPY CHECK",
        "title": "BRIGHTFIELD OPTICAL INSPECTION — ZERO SCRATCHES · FLAT EDGES · ZERO PULL-OUT",
        "start": 243.79,
        "dur": 8.25,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "Brightfield optical microscopy confirms a flat, scratch-free copper matrix with razor-sharp filament boundaries and zero pull-out.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      },
      {
        "num": 26,
        "id": "xs_inspect_hi",
        "stage": "STAGE 7b · FINAL SEM / EBSD VERIFICATION",
        "title": "DISTORTION-FREE FINAL SURFACE — CRYSTALLINE GRAINS & THIN COATINGS RESOLVED",
        "start": 252.04,
        "dur": 9.54,
        "isSim": false,
        "sensory": "Benchtop Lab Clip · Steady Voice",
        "narration": "High-magnification verification reveals crisp, distortion-free crystalline grains and intact thin coatings—ready for optical and S-E-M analysis.",
        "analogy": "Observe how each physical parameter (speed, fluid, angle, or pressure) controls one clear variable at a time so artifacts never accumulate downstream.",
        "why": "Every metallographic preparation step removes the prior step's damage zone cleanly while preventing cross-contamination, thermal drift, or edge relief before microscopy."
      }
    ]
  }
};
