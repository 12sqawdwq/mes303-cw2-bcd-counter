# Reproduction Guide

This repository separates what can be reproduced **offline from public files** from what requires a **licensed Cadence EDA environment with GPDK045 v6.0**.

## Tier 1: Offline Reproduction (100% Automated)

Everything below runs on a standard Linux/macOS machine with Python 3 and `pdflatex` (no PDK or Cadence license required).

### Prerequisites

- **Python 3.11+** (standard library only for theory scripts and verification; `numpy` + `matplotlib` or [`uv`](https://docs.astral.sh/uv/) for regenerating plots)
- **pdfLaTeX** with `geometry`, `amsmath`, `booktabs`, `graphicx`, and `hyperref`
  - Arch Linux: `sudo pacman -S texlive-basic texlive-latex texlive-latexrecommended`
  - Debian / Ubuntu: `sudo apt install texlive-latex-base texlive-latex-recommended`
- **GNU Make**

### Commands

Run all commands from the repository root:

```sh
# 1. Run analytical sizing, timing, and BCD state-transition scripts
make theory

# 2. Regenerate the Theory vs. Schematic vs. Post-layout delay chart
make plots

# 3. Compile report/report.tex into report/report.pdf (two passes for TOC & refs)
make report

# 4. Run automated consistency, CSV, figure, link, and page-limit checks
make verify

# Run everything end-to-end
make all

# Remove generated LaTeX build artifacts
make clean
```

> **Note:** If your environment restricts writes to `~/.texlive`, pass a writable cache directory when building the report, e.g. `TEXMFVAR=/tmp/texmf-var make report`.

### Setting Student Name and ID for Submission

To populate the title page without committing personal identifiers to Git, create a local gitignored file `report/student_info.tex`:

```latex
\renewcommand{\studentname}{Your Name}
\renewcommand{\studentid}{12345678}
```

Then run `make report`. Public builds without this file fall back cleanly to placeholders.

### Expected Verification Output

`make verify` executes [`scripts/verify_all.py`](../scripts/verify_all.py) and checks:

1. `scripts/task1_theory.py`, `scripts/task2_theory.py`, and `scripts/task3_bcd.py` all exit `0`.
2. Computed analytical values match the `Theory` column in [`data/summary_delay.csv`](../data/summary_delay.csv) within `0.15 ps`:
   - `INV tpd`: 46.0 ps
   - `NAND2 tpd`: 47.6 ps
   - `BUF tpd`: 24.7 ps
   - `JKFF tcq`: 92.3 ps
   - `BCD period`: 131.3 ps
3. Every CSV under `data/` is non-empty and parses cleanly.
4. Every `\includegraphics` path in [`report/report.tex`](../report/report.tex) exists.
5. Every relative Markdown link in `README.md` and `docs/*.md` resolves to an existing file or directory.
6. If `report/report.toc` exists, Appendix A starts on page ≤ 31 (main text ≤ 30 pages).

---

## Tier 2: Cadence EDA Reproduction (Licensed GPDK045 v6.0)

Transistor-level simulation, layout verification, and parasitic extraction require access to Cadence Virtuoso IC23.1, Spectre 23.1, PVS 23.1, Quantus 23.1, and the licensed **GPDK045 v6.0** kit (not redistributed here).

### 1. Environment Check

Create a private working directory outside this repository containing a `cds.lib` with only:

```text
INCLUDE /path/to/gpdk045_v_6_0/cds.lib
```

Set `CDS_Netlisting_Mode=Analog`, copy [`cadence/check_gpdk045.il`](../cadence/check_gpdk045.il) into that directory, and run:

```sh
virtuoso -nograph -cdslib ./cds.lib -replay ./check_gpdk045.il -log ./probe.log
```

Confirm exit status `0` and `CW2 OA PASS` in `probe.log`. See [`docs/gpdk045.md`](gpdk045.md) for verified tool versions and PDK parameters.

### 2. Design & Cell Conventions

Follow [`docs/conventions.md`](conventions.md) for every cell (`INV`, `INV_STD`, `INVX4`, `BUF`, `NAND2`, `PTD`, `JKFF`, `BCD`):

- **Row pitch:** 3.20 µm height, 0.20 µm horizontal site pitch
- **Power rails:** Metal1 `GND` (y = 0.00–0.40 µm) and `VDD` (y = 2.80–3.20 µm)
- **N-well boundary:** y = 1.60 µm (PMOS above, NMOS below)
- **Metal layers:** M1 local horizontal, M2 vertical pin escapes, M3 horizontal inter-cell buses and clock branches
- **Corner & stimulus:** `tt`, 1.1 V, 25 °C, 20 ps linear ramps (0–100%), 100 MHz (10 ns period), 10 fF external load per measured output

### 3. Flow Per Block

1. **Schematic & Symbol:** Build using `nmos1v` and `pmos1v` (`L = 45 nm`).
2. **Pre-layout Simulation (Spectre):** Run DC/VTC and transient benches; measure 50%–50% delays, 10%–90% transitions, and average DUT supply power over complete cycles.
3. **Layout:** Abut cells along the 3.20 µm row with substrate and well taps in every leaf cell.
4. **Physical Verification (PVS):** Require `0 DRC results` and `LVS MATCH`.
5. **Parasitic Extraction (Quantus):** Extract RC network using `qrc/typical`.
6. **Post-layout Simulation (Spectre):** Re-run the exact same testbench with only the view switched to the extracted netlist.
7. **Export Waveforms & Summary:** Save CSV traces under `data/task{1,2,3}/` and update `data/summary_delay.csv` with the exact header:

```csv
Case,Theory,Schematic,Post-layout
```

Then run `make all` to regenerate plots, rebuild `report/report.pdf`, and verify consistency.
