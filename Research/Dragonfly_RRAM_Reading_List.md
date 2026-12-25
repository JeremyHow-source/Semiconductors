# Dragonfly Eyes & RRAM — Research Reading List

Assembled December 2026 from Joe Chen's essay
["What a Dragonfly Can Teach Us About the Future of AI Chips"](https://www.linkedin.com/pulse/what-dragonfly-can-teach-us-future-ai-chips-joe-chen-g6dsc)
(Dec 24, 2026), which uses the dragonfly's visual interception system as an analogy for
memristive (RRAM) edge-AI chips that learn a representation of their environment and plan
on the same fabricated die. Every paper below was verified against its publisher
(Nature, Science, Cell/PubMed, eLife, PNAS) via Tavily.

The essay's core argument: **maximize the computational freedom of the hardware, minimize
the computational complexity of the task.** A dragonfly intercepts prey with ~95% success
using a nervous system of ~10⁷ neurons — not by reconstructing a 3D world, but by
representing only the task-relevant variables (target angle, angular velocity, expansion).
RRAM crossbars offer a physical substrate where the memory *is* the compute; the papers
below trace both ends of that analogy.

---

## 1. The anchor paper — learning and planning on silicon

- **T. Wang, W. Song, Y. Yang, J. J. Yang, W. Maass, Q. Xia, M. Hu, N. Ge, Q. Wu, J. Chen et al.,
  "On-chip training and planning with cognitive maps on a memristive chip," *Nature* (23 Dec 2026).**
  <https://www.nature.com/articles/s41586-026-11456-w>
  The paper the essay is built around. A 22 nm (TSMC-fab) memristive SoC — RRAM neural
  processing units + RISC-V CPU + on-chip programming engine — learns a hippocampus-inspired
  cognitive map (Q = observations, V = actions, embedded in a shared high-dimensional space)
  and then plans toward arbitrary goals, entirely on-chip. Benchmarks: 32-state/108-edge
  abstract graph (4.34-step routes vs 3.97 optimal), three-disk Tower of Hanoi in optimal
  moves, 10×10 maze navigation with unobserved long-range routes assembled from local
  connectivity. NPU vector-matrix multiply: 0.29 ms vs 7.2 ms on the on-chip CPU; peak
  efficiency 53.6 TOPS/W (~36.7× a matched INT8 GPU reference). Teams: TetraMem, USC,
  TU Graz, UMass Amherst, TSMC, AFRL.

  Secondary coverage (useful plain-language summaries):
  - The Times of Innovation — <https://timesofinnovation.com/articles/36-7-more-efficient-than-a-gpu-memristive-chip-learns-and-plans-on-its-own>
  - The Progress Register — <https://theprogressregister.com/events/memristive-cognitive-map>

## 2. The dragonfly neuroscience — prediction, not pursuit

- **M. Mischiati, H.-T. Lin, P. Herold, E. Imler, R. Olberg, A. Leonardo,
  "Internal models direct dragonfly interception steering," *Nature* 517, 333–338 (2015).**
  DOI: [10.1038/nature14045](https://www.nature.com/articles/nature14045) · PMID 25487153
  High-speed 3D motion capture of hunting *Plathemis lydia* shows the dragonfly steers from
  internal predictive models of both the prey's motion and its own body dynamics — flying to
  an interception point rather than chasing the target. The essay's central biological anchor.

- **H.-T. Lin, A. Leonardo, "Heuristic Rules Underlying Dragonfly Prey Selection and Interception,"
  *Current Biology* 27(8), 1124–1137 (2017).**
  DOI: [10.1016/j.cub.2017.03.010](https://www.cell.com/current-biology/fulltext/S0960-9822(17)30279-8) · PMID 28366742
  Perched dragonflies evaluate prey by angular size, speed, foveation error and zenith
  crossing before takeoff — selecting favorable initial conditions so the subsequent control
  problem is easy. The essay draws the engineering lesson: a good initial decision simplifies
  the whole control loop.

- **S. D. Wiederman, J. M. Fabian, J. R. Dunbier, D. C. O'Carroll,
  "A predictive focus of gain modulation encodes target trajectories in insect vision," *eLife* 6:e26478 (2017).**
  DOI: [10.7554/eLife.26478](https://elifesciences.org/articles/26478) · PMID 28738970
  Single-neuron mechanism behind the "dragonfly eye": Small Target Motion Detector (STMD)
  neurons shift their sensitivity focus *ahead* of the target's current position — the
  compound eye predicts where the target is going. This is the hardware-level basis of the
  essay's "dragonfly eyes" framing.

- **P. T. Gonzalez-Bellido, H. Peng, J. Yang, A. P. Georgopoulos, R. M. Olberg,
  "Eight pairs of descending visual neurons in the dragonfly give wing motor centers accurate
  population vector of prey direction," *PNAS* 110(2), 696–701 (2013).**
  DOI: [10.1073/pnas.1210489109](https://pmc.ncbi.nlm.nih.gov/articles/PMC3545807) · PMID 23213224
  How ~16 neurons encode prey direction as a population vector for the wing motor centers —
  a striking example of extreme representational compression, the essay's "minimize
  computational degrees of freedom" principle in biology.

- **(Preprint) Wireless recordings from dragonfly target-detecting neurons during prey
  interception flight,** *bioRxiv* (Nov 2024).
  <https://www.biorxiv.org/content/10.1101/2024.11.12.622977v1>
  In-flight neural recordings probing whether target-selective descending neurons (TSDNs)
  implement a parallel-navigation guidance strategy — fine-scale flight paths are *not*
  pure parallel navigation, keeping the prediction-vs-feedback debate open.

## 3. The RRAM device physics — from binary switch to analog computer

- **M. Rao, H. Tang, J. Wu, W. Song, … M. Hu, H. Wang, Q. Xia, N. Ge, J. J. Yang et al.,
  "Thousands of conductance levels in memristors integrated on CMOS," *Nature* 615, 823–829 (2023).**
  DOI: [10.1038/s41586-023-05759-5](https://www.nature.com/articles/s41586-023-05759-5) · PMID 36991190
  Up to 2,048 (11-bit) stable conductance levels in CMOS-integrated memristors — the device
  foundation that makes an analog weight physically realizable in one cell.

- **W. Song, M. Rao, Y. Li, … P. A. Beerel, M. S.-W. Chen, N. Ge, M. Hu, Q. Xia, J. J. Yang,
  "Programming memristor arrays with arbitrarily high precision for analog computing," *Science* 383, 903–910 (2024).**
  DOI: [10.1126/science.adi9405](https://www.science.org/doi/10.1126/science.adi9405) · PMID 38386733
  Multiple low-precision analog devices programmed together to synthesize higher effective
  precision — extending memristor computing beyond low-precision inference into training
  and scientific computing.

- **W. Wan, R. Kubendran, C. Schaefer, … H.-S. P. Wong, G. Cauwenberghs,
  "A compute-in-memory chip based on resistive random-access memory," *Nature* 608, 504–512 (2022).**
  DOI: [10.1038/s41586-022-04992-8](https://www.nature.com/articles/s41586-022-04992-8) · PMID 35978128
  **NeuRRAM** — the landmark RRAM compute-in-memory chip (Stanford/UCSD/TSRI): RRAM cores
  reconfigurable across model architectures, ~2× the energy efficiency of prior RRAM-CIM at
  4-bit inference accuracy comparable to software. The architectural ancestor of the 2026
  cognitive-map chip.

- **Y. Huang, C. He, Y. Ling, N. Ge, J. J. Yang, M. Hu, L. Katehi, Q. Xia,
  "Radiofrequency signal processing with a memristive system-on-a-chip," *Nature Electronics* 8, 587–596 (2025).**
  DOI: [10.1038/s41928-025-01409-y](https://www.nature.com/articles/s41928-025-01409-y)
  TetraMem's MX100 on the *Nature Electronics* cover: RF signal processing up to 6.8× more
  energy-efficient and 6.2× faster than digital platforms, >90% identification accuracy —
  the essay's "analog in, analog compute, analog out" argument in practice.

- **Z. Wang, W. Song, T. Wang, J. Yang, Q. Xia et al.,
  "Real-time signal processing enabled by fused networks on a memristor-based system on a chip," *Science Advances* 11 (Jul 2025).**
  DOI: [10.1126/sciadv.adv3436](https://pmc.ncbi.nlm.nih.gov/articles/PMC12292901) · PMC12292901
  A 128×128 memristor crossbar performs a real-time DFT on audio (33.49 dB PSNR) feeding a
  CNN that classifies spectrograms at 94.72% (AudioMNIST) — fused analog front-end to
  analog compute without intermediate digitization.

## 4. The learning algorithm — cognitive maps and local prediction

- **C. Stöckl, Y. Yang, W. Maass,
  "Local prediction-learning in high-dimensional spaces enables neural networks to plan," *Nature Communications* 15 (2024).**
  DOI: [10.1038/s41467-024-46586-0](https://www.nature.com/articles/s41467-024-46586-0)
  The **Cognitive Map Learner (CML)** — the algorithm ported onto the memristive chip.
  Observations and actions are embedded in a shared space; prediction error on each observed
  transition drives a *local* update (no backpropagation, no labels), and the learned
  geometry yields goal direction for many different goals from one map.

- **Follow-up: "Neural sampling from cognitive maps enables goal-directed imagination and
  planning," *Nature Machine Intelligence* (2026).**
  <https://www.nature.com/articles/s42256-026-01254-4>
  Extends the Q/V cognitive-map framework to imagination and planning with linear embeddings
  learned by local plasticity rules — the algorithmic trajectory the hardware line is following.

## 5. Bio-inspired engineering — dragonfly vision in robots

- **The Engineer (Univ. of Adelaide / U. Cambridge work): "Dragonfly inspires predictive
  vision for driverless cars."**
  <https://www.theengineer.co.uk/content/news/dragonfly-inspires-predictive-vision-for-driverless-cars>
  Replicating the CSTMD1 predictive-focus neuron in hardware for autonomous-vehicle
  target tracking — including predicting where a lost target will reappear.

- **IOP Publishing: "Robots take inspiration from insects to track targets" (2017).**
  <https://ioppublishing.org/news/robots-take-inspiration-from-insects-to-track-targets>
  Closed-loop target detection and tracking on a robot using STMD neuron recordings —
  first demonstration of dragonfly-neuron-derived algorithms on embodied hardware.

- **NICE 2023: "Modeling Coordinate Transformations in the Dragonfly Nervous System."**
  <https://dl.acm.org/doi/10.1145/3584954.3584959>
  Neural-network model transforming the compound eye's frame of reference into the body
  frame to compute interception turns — the sensorimotor geometry the essay describes.

## 6. Reviews — the wider RRAM neuromorphic landscape

- **M. Shooshtari et al., "Review of Memristors for In-Memory Computing and Spiking Neural
  Networks," *Advanced Intelligent Systems* (2026).**
  DOI: [10.1002/aisy.202500806](https://advanced.onlinelibrary.wiley.com/doi/10.1002/aisy.202500806)
  Device → array → hybrid CMOS-memristor integration survey, with NeuRRAM as the milestone
  monolithic RRAM-CIM chip.

- **"RRAM-Based Neuromorphic Devices for Artificial-Intelligence Hardware: Device Physics,
  Materials, Processing, and Packaging," *Micromachines* 17(9), 1032 (2026).**
  <https://www.mdpi.com/2072-666x/17/9/1032>
  Manufacturing-side review — MIM device physics through packaging, benchmarked against
  competing emerging NVMs. (Good companion for this repo's process-engineering focus.)

- **J. Appl. Phys. 124, 151903 (2018): "Perspective: A review on memristive hardware for
  neuromorphic computation."**
  <https://pubs.aip.org/aip/jap/article/124/15/151903/347883>
  The classic early review of memristor-based learning and crossbar training constraints.

## 7. Joe Chen's companion essays (LinkedIn)

- [Silicon Is Destiny](https://www.linkedin.com/pulse/silicon-destiny-joe-chen-0khpc) —
  introduces **computational degrees of freedom (CDOF)** and energy-per-CDOF.
- [The First Principles of Neuromorphic Compute](https://www.linkedin.com/pulse/first-principles-neuromorphic-compute-joe-chen-vaprc) —
  eight principles; #8: sufficient CDOF, not neuron-count mimicry.
- [The Melting Memory Wall](https://www.linkedin.com/pulse/melting-memory-wall-joe-chen-eds7c) —
  the SK hynix–TetraMem RRAM crossbar redesign and connectivity as a computational resource.
- [TetraMem Takes RRAM AI Computing to 12nm](https://www.linkedin.com/pulse/tetramem-takes-rram-ai-computing-12nm-joe-chen) —
  the scaling story behind the 22 nm demonstration chip.

---

*Transparency note: the essay's author (Joe Chen) is founding investor, President and
Chairman of TetraMem and a co-author of the December 2026 Nature paper — read the
benchmark claims (53.6 TOPS/W, 36.7× GPU) as chip-level results, not robot-level or
production-ready figures, as the essay itself cautions.*
