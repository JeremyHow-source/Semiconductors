# Content Generation First Principles — Inclusive, Sensory-Aware & Neurodivergent-Friendly Design

> **Purpose:** Engineering standard governing every video, physics simulation, technical guide, and interactive lab in this repository. Designed so learners with **different thinking styles, physical/sensory limitations, and heightened sensory sensitivities** can consume the exact same rigorous semiconductor & failure-analysis content on their own terms — without dumbing down the physics or overwhelming the nervous system.

---

## 1. Dual-Path Thinking Styles (Always Ship Both)

Every module must serve **both** cognitive processing modes natively, rather than forcing one pathway:

### Auditory-Sequential Learners
*Prefer verbal explanations, remember via language, process sequentially one task at a time, analyze logically, and thrive on concrete structure.*

- **Linear Step-by-Step Spine:** Numbered progression (`01 → 02 → 03`) with explicit prerequisites, single-task focus mode (dims surrounding chrome), and clean audio narration.
- **Full Synced Text & Captions:** Every spoken segment must ship with exact WebVTT closed captions (`.vtt`) and a synchronized readable transcript so verbal learners can follow word-for-word or read silently.
- **Logical Cause-and-Effect Chains:** State explicit rules, quantitative thresholds (`≤ 60 s` SiC pad life, `WD = 5.0 mm`, `σ = 1.0`), and step-by-step checklists.

### Visual-Spatial Learners
*Prefer visual explanations, remember via images, process holistically (seeing the whole system at once), synthesize intuitively, and thrive on abstract, open, non-linear exploration.*

- **Big-Picture First (Holistic Map):** Provide an interactive system-level overview map showing how all chapters and physical mechanisms connect *before* zooming into step-level detail.
- **Direct Physics Visualization:** Animate actual cause-and-effect mechanisms (heightfield groove removal, field-line bending, shrinking interaction teardrops) instead of pasting dense text slides or static screenshots.
- **Non-Linear Navigation:** Allow free jumping to any chapter, concept filtering, and cross-linking across related modules without locking content behind forced sequential gates.

---

## 2. Maximize Developmental Potential (Self-Paced Velocity & Depth)

- **Velocity Control:** *"If they want to learn fast, keep up the pace; if they want to learn slower and in depth, go deeper."*
  - Provide continuous playback speed control (`0.5×`, `0.75×`, `1.0×`, `1.25×`, `1.5×`, `2.0×`) and quick keyboard/button chapter skipping.
- **Progressive Depth Layers (`Quick` · `Standard` · `Deep "Why?"`):**
  - Never dilute technical accuracy for beginners, and never bury curious learners behind shallow summaries.
  - Pair every chapter with an expandable **First-Principles "Why?" Deep Dive** covering governing physics, edge cases, failure traps, and open-ended lab challenges.
- **Peer & Interest Alignment:** Connect advanced learners to collaborative spaces (GitHub Issues/Discussions, collaborative 3D lab pins, real-world lab playlists) so they can engage with intellectual peers around shared interests.

---

## 3. Modulating Overexcitabilities (Dabrowski's 5 OEs) & Sensory Limitations

Every generated asset (video, UI, text) must actively support regulation across all five sensory/cognitive dimensions:

### A. Sensual OE & Sensory Sensitivity (Sight, Sound, Glare, Clutter)
*Enhanced sensory refinement brings deep aesthetic appreciation — and acute distress under sensory overload.*

- **Learner Control Over Workspace:** Give learners persistent, one-click control over their visual and acoustic environment (`localStorage` saved):
  - **Low-Stimulation / Calm Mode:** Replace neon borders, high-saturation glows, pulsing accents, and hover motion with warm, low-glare muted tones (`prefers-reduced-motion` honored strictly).
  - **Zero Unprompted Stimuli:** Never autoplay audio/video unexpectedly. Keep audio levels normalized and non-clipping (`~ -22 to -24 dB` mean, peak `< -3 dB`, zero jarring sound effects or sudden volume spikes).
  - **Mute / Text-First Mode & Adjustable Typography:** Support silent caption + transcript study (serves both auditory hypersensitivity and deaf/hard-of-hearing learners), adjustable text scale (`100% / 115% / 130%`), and high-contrast / dyslexia-friendly spacing for visual limitations.
  - **Aesthetic Craft ("Dwell in Delight"):** Use crisp typography, balanced negative space, and clean scientific diagrams — never cluttered walls of text or overlapping labels.

### B. Psychomotor OE (High Energy, Movement Need, Restlessness)
- **Active Micro-Interactions:** Offer interactive toggles, chapter filtering, speed stepping, and concrete hands-on lab checklists rather than passive 45-minute unbroken lectures.
- **Chunked Micro-Chapters:** Keep video segments tight (`8–35 s` per chapter) with clear visual milestones.
- **Choice-Based Breaks (Never Punitive):** Provide an opt-in **"Take a Calm Reset / Stretch Break"** pause helper framed positively — taking a break is a smart self-regulation choice, never a penalty or setback.

### C. Intellectual OE (Insatiable Curiosity, Constant "Why?", Search for Truth)
- **Honor Every "Why?":** Never hand-wave physical mechanisms ("just click this setting"). Explain *why* `800`-grit SiC fractures and embeds in soft metals, *why* magnetic immersion bends a `52°` FIB beam, and *why* aggressive PSF deconvolution creates Gibbs ringing halos.
- **Honest Limitations & Artifact Warnings:** Explicitly document where tools or algorithms lie (e.g., fading-scratch smearing illusion, over-deconvolution artifacts) so truth-seeking learners trust the source.
- **Self-Directed Exploration:** Expose source scripts, raw parameters, and open questions so learners can run their own experiments and step away from the screen for physical grounding when needed.

### D. Imaginational OE (Vivid Imagery, Metaphor, Creative Synthesis)
- **Separate Analogy from Physical Reality:** Pair vivid mental models (`💡 Mental Model / Analogy`) alongside verified physics (`🔬 Verified Physical Reality`) in clearly labeled badges — harnessing creative imagery to make abstract physics memorable while keeping the boundary between metaphor and lab truth unmistakable.
- **Rich Visual Storytelling:** Use progressive multi-act physics animations (e.g., 3-act SAC305 embedding → prevention → recovery) that reward visual imagination.

### E. Emotional OE (Intensity, Anticipation, Depth of Meaning)
- **Predictability & Rehearsal ("What to Expect"):** Before playback, display each chapter's exact duration, modality tag (`Benchtop Lab` vs `Animated Physics Sim`), and sensory load badge (`Calm Visual`, `Moderate Motion`, `Narration + Captions`) so learners can anticipate the sensory experience in advance.
- **Supportive, Non-Judgmental Tone:** Acknowledge confusion, sensory fatigue, and steep learning curves as normal parts of mastering complex instrumentation — never condescend, rush, or gamify guilt (no streaks, countdown shame, or red failure alarms).

---

## 4. Psychological Safety & Belonging (The 4 A's)

Every learning experience should embody four human-centered anchors:

1. **Validation:** Explicitly recognize that processing intensely, visually, non-linearly, or with sensory accommodations is real, legitimate, and valuable in engineering.
2. **Affirmation:** Reinforce learner autonomy through clear controls ("Learn at your pace, in your sensory comfort zone — every setting stays saved for your next visit").
3. **Affiliation:** Connect learners with peers sharing the same craft through open notes, feedback channels, and collaborative lab tools without requiring conformity.
4. **Affinity:** Tie every technical step to real-world purpose — uncovering root causes in microelectronics, preventing field failures, and advancing scientific understanding.

---

## 5. Pre-Publish Generation Checklist (For Agents & Authors)

Before publishing any new video, simulation, or web guide, verify:

- [ ] **Dual-Path Delivery:** Both a **Visual-Spatial Holistic Map** and an **Auditory-Sequential Transcript + Checklist** exist.
- [ ] **Captions & Silent Usability:** Timestamped WebVTT captions (`.vtt`) and full text transcript included; zero meaning lost if muted.
- [ ] **Audio Comfort:** Speech normalized near `-23 dB` mean / peak `< -3 dB`; no abrupt loud intros, alarms, or autoplay.
- [ ] **Visual Comfort:** Zero text clipping/overlap; zero strobing/flashing (`< 3 Hz` strict); Low-Stimulation Calm mode + reduced-motion CSS verified.
- [ ] **Pacing & Depth:** `0.5×–2.0×` speed control + `Quick / Standard / Deep "Why?"` layer + `Analogy` vs `Verified Physics` separation.
- [ ] **Predictability & Breaks:** Duration & sensory-load preview shown before play; non-punitive calm break option available.
