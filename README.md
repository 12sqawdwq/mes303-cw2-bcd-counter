# Synchronous BCD Counter in 45 nm CMOS (GPDK045)

![Process](https://img.shields.io/badge/Process-GPDK045%2045%20nm-blue)
![Corner](https://img.shields.io/badge/Corner-TT%20%7C%201.1%20V%20%7C%2025%20%C2%B0C-informational)
![Post-Layout fmax](https://img.shields.io/badge/Post--Layout%20fmax-2.25%20GHz-success)
![Area](https://img.shields.io/badge/Counter%20Area-229.1%20%C2%B5m%C2%B2-lightgrey)
![Verification](https://img.shields.io/badge/PVS-DRC%20%2F%20LVS%20Clean-brightgreen)

A full-custom digital standard-cell design flow from a **symmetric CMOS inverter and buffer** to a **NAND2 gate**, **pulse transition detector (PTD)**, **pulse-triggered JK flip-flop**, and **synchronous BCD (0–9) counter** in the 45 nm GPDK045 v6.0 process. Every block passes schematic simulation, custom row-based layout, PVS DRC/LVS, Quantus RC extraction, and post-layout Spectre simulation.

![Full GPDK045 synchronous BCD counter layout (71.6 x 3.2 µm)](figures/task3/bcd_layout.png)

> **Key engineering takeaway:** Extraction adds only **+6%** to a single inverter's delay, but **+116%** to the counter's minimum clock period (**206 → 445 ps**). In a single-row 71.6 µm layout, long Metal3 routing and internal feedback nets dominate over transistor count.

---

## Summary Results

All measurements share one common bench: `tt` corner, **1.1 V**, **25 °C**, **20 ps** linear input edges, **10 fF** external load per output, and **100 MHz** for average power.

| Block | Area (µm²) | Theory (ps) | Schematic (ps) | Post-Layout (ps) | Power @ 100 MHz (µW) | DRC / LVS |
|---|---:|---:|---:|---:|---:|:---:|
| **INV** ($t_{pd}$) | 5.12 | 46.0 | 51.9 | 55.1 | 1.28 → 1.32 | Clean |
| **NAND2** (worst $t_{pd}$) | 3.84 | 47.6 | 55.2 | 59.2 | 1.39 → 1.45 | Clean |
| **BUF** 1×–4× ($t_{pd}$) | 5.76 | 24.7 | 38.8 | 48.7 | 1.77 → 2.02 | Clean |
| **JKFF** ($t_{cq}$, $Q$ rising) | 52.5 | 92.3 | 138.0 | 241.0 | 3.57 → 5.87 | Clean |
| **BCD Counter** (min period) | 229.1 | 131.3 | 206.0 | 445.0 | 8.41 → 16.36 | Clean |

Source data: [`data/summary_delay.csv`](data/summary_delay.csv) · Comparison chart: [`data/summary_delay.comparison.pdf`](data/summary_delay.comparison.pdf)

---

## Design Progression

### 1. Inverter & 1×–4× Buffer (Task 1)

- Sized `nmos1v` ($W_n = 240\text{ nm}$, $L = 45\text{ nm}$) and `pmos1v` ($W_p = 450\text{ nm}$) for equal propagation delay ($R_p W_p / R_n W_n \Rightarrow W_p = 446\text{ nm}$).
- The buffer pairs a compact abuttable inverter (`INV_STD`, 0.80 µm wide) with a two-finger `INVX4` output stage (1.00 µm wide), reducing post-layout fall time from **105.6 ps** to **34.7 ps** into 10 fF.
- A post-layout PMOS width sweep ([`data/task1/inv_post_wp_sweep.csv`](data/task1/inv_post_wp_sweep.csv)) shows extracted delay symmetry shifts to $W_p \approx 360\text{ nm}$.

| Compact INV (`0.80 µm`) | Two-finger INVX4 (`1.00 µm`) | Complete Buffer (`1.80 µm`) |
|:---:|:---:|:---:|
| ![Compact inverter layout](figures/task1/inv_std_layout.png) | ![Two-finger INVX4 layout](figures/task1/invx4_layout.png) | ![Abutted buffer layout](figures/task1/buf_layout.png) |

| Rising edge: schematic vs. extracted |
|:---:|
| ![Buffer rising edge comparison](figures/task1/buf_pre_post_a_rise.png) |

### 2. NAND2, Pulse Transition Detector & JK Flip-Flop (Task 2)

- **NAND2** ($W_n = 480\text{ nm}$, $W_p = 450\text{ nm}$, 1.20 µm wide): worst-case input $B$ (bottom NMOS) is 2.2 ps slower than $A$.
- **5-stage PTD** (6.00 µm wide): 3 inverters fail to set the latch reliably; 5 and 7 both toggle cleanly without race-around. Extraction widens the loaded pulse from **47.0 ps** to **93.8–99.0 ps**.
- **JK Flip-Flop** (16.40 µm wide): built strictly from NAND2 and inverter cells with buffered outputs $Q$ and $\overline{Q}$. All ten functional edges pass post-layout.

| NAND2 (`1.20 µm`) | Five-stage PTD (`6.00 µm`) |
|:---:|:---:|
| ![NAND2 layout](figures/task2/nand2_layout.png) | ![PTD layout](figures/task2/ptd_layout.png) |

![Complete JK flip-flop row](figures/task2/jkff_layout.png)

| PTD pulse widths (3, 5, and 7 stages) | JKFF DRC / LVS summary |
|:---:|:---:|
| ![PTD pulse width comparison](figures/task2/ptd_pulse_3_5_7.png) | ![JKFF DRC and LVS pass](figures/task2/jkff_drc_lvs_pass.png) |

### 3. Synchronous BCD Counter (Task 3)

- Four JK flip-flops (65.6 µm) and three NAND2–inverter pairs (6.0 µm) share one **71.6 × 3.2 µm** standard-cell row with Metal3 inter-cell buses.
- Excitation equations: $J_0 = K_0 = 1$, $J_1 = Q_0 \overline{Q_3}$, $K_1 = Q_0$, $J_2 = K_2 = Q_1 Q_0$, $J_3 = Q_2 Q_1 Q_0$, $K_3 = Q_0$.
- Counts `0000 → 1001 → 0000` cleanly at **100 MHz** (**163.6 fJ/count** post-layout) and recovers from all six unused states in at most two clocks (`10→11→4`, `12→13→4`, `14→15→0`).
- Clock skew across all four flip-flops is **0.26 ps**. Capacitive coupling between $Q_0$ and the clock net (`3.87 fF` of `12.1 fF`) causes a 0.147 V glitch on low $Q_0$—well below the 0.54 V switching threshold.

| Post-layout simulation (two decades at 100 MHz) | PVS DRC & LVS checks |
|:---:|:---:|
| ![Extracted BCD counter waveforms](figures/task3/bcd_post_two_decades.png) | ![BCD counter DRC and LVS pass](figures/task3/bcd_drc_lvs_pass.png) |

---

## Reproducibility Matrix

| Layer | Reproducible Offline? | Tooling | Entry Point |
|---|:---:|---|---|
| Analytical sizing, logical effort & BCD state checks | **Yes** | Python 3 (stdlib) | `make theory` |
| Theory / Schematic / Post-layout bar chart | **Yes** | Python 3 (`numpy`, `matplotlib`) or `uv` | `make plots` |
| Full LaTeX report (`report/report.pdf`) | **Yes** | `pdflatex` | `make report` |
| Consistency, CSV, figure, link & page-limit checks | **Yes** | Python 3 (stdlib) | `make verify` |
| OpenAccess PDK sanity probe | Requires GPDK045 | Virtuoso IC23.1 | [`cadence/check_gpdk045.il`](cadence/check_gpdk045.il) |
| Schematic / layout / DRC / LVS / PEX / Spectre | Requires GPDK045 | Cadence IC23.1 + PVS + Quantus | [`docs/reproduction_guide.md`](docs/reproduction_guide.md) |

---

## Quick Start

```sh
git clone https://github.com/12sqawdwq/mes303-cw2-bcd-counter.git
cd mes303-cw2-bcd-counter

# Run analytical scripts
make theory

# Compile the PDF report (runs pdflatex twice for TOC and references)
make report

# Run automated verification checks
make verify

# Or regenerate plots + report + checks together
make all
```

If your TeX environment restricts writes to `~/.texlive`, run `TEXMFVAR=/tmp/texmf-var make report`.

---

## Repository Layout

```text
.
├── cadence/
│   └── check_gpdk045.il          # Batch SKILL probe verifying GPDK045 OA library & PCells
├── data/
│   ├── summary_delay.csv         # Theory vs. schematic vs. post-layout delay/period summary
│   ├── summary_delay.comparison.pdf
│   ├── task1/                    # VTC, transient, and post-layout PMOS width sweep CSVs
│   ├── task2/                    # NAND2, PTD (5/7-stage), and JKFF CSV traces
│   └── task3/                    # BCD counter pre/post-layout CSV traces
├── docs/
│   ├── gpdk045.md                # Verified GPDK045 v6.0 tool versions and device parameters
│   ├── conventions.md            # Standard-cell row geometry, pin names, and testbench rules
│   └── reproduction_guide.md     # Step-by-step offline and Cadence reproduction guide
├── figures/
│   ├── task1/                    # Virtuoso schematics, layouts, PVS checks & ViVA plots
│   ├── task2/
│   └── task3/
├── report/
│   └── report.tex                # Complete A4 LaTeX report source (<= 30 main-text pages)
├── scripts/
│   ├── task1_theory.py           # Inverter sizing, delay, power & buffer taper model
│   ├── task2_theory.py           # NAND2, PTD pulse window & JKFF timing model
│   ├── task3_bcd.py              # BCD excitation equations, illegal states & critical path
│   ├── compare.py                # Generates comparison bar chart from summary CSV
│   └── verify_all.py             # Automated offline verification suite
├── Makefile                      # One-command build & verification targets
└── README.md
```

---

## Documentation & License Notice

- [`docs/gpdk045.md`](docs/gpdk045.md) — PDK environment, threshold voltages, and inverter characterization
- [`docs/conventions.md`](docs/conventions.md) — Cell pitch, metal routing rules, pin naming, and measurement conventions
- [`docs/reproduction_guide.md`](docs/reproduction_guide.md) — Full reproduction instructions (offline + Cadence)

**Notice:** No licensed PDK files, installation paths, Spectre model decks, or OpenAccess databases are included in this repository. All GPDK045 design rules and models remain the property of Cadence Design Systems.
