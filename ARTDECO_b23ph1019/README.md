# ARTDECO Atmospheric Radiative Transfer & QKD Channel Analysis

Portable, standalone integration of **ARTDECO v1.2.0** (`ARTDECO_V1.2.0`) with [ARTDECO_ALL_RESULTS.ipynb](ARTDECO_ALL_RESULTS.ipynb) for free-space optical / QKD and telecom channel atmospheric modeling (`785`, `808`, `850`, `1310`, `1550 nm`) across broadband (`300–2550 nm`) and molecular/aerosol regimes.

This setup uses **ARTDECO** and its built-in atmospheric, `k`-distribution (`gamesw_1`–`gamesw_5`), and OPAC aerosol (`opac_waso70`) libraries — with no `libRadtran` dependency and no synthetic optical-property overrides.

---

## Directory Structure

```text
ARTDECO_b23ph1019/
├── ARTDECO_ALL_RESULTS.ipynb   # Main portable Jupyter notebook
├── ARTDECO_V1.2.0/             # Fresh ARTDECO v1.2.0 installation
├── data/
│   ├── csv/                    # Generated CSV tables
│   └── plots/                  # Generated PNG figures
└── README.md
```

---

## Prerequisites & Compiling ARTDECO v1.2.0

### 1. Python Environment
- **Python 3.7+** (tested with Python 3.11 / 3.12 and NumPy 1.x / 2.x)
- Required packages: `numpy`, `pandas`, `matplotlib`, `jupyter`

### 2. Compiling ARTDECO on Modern `gfortran` (GCC 10+)
Before compiling `ARTDECO_V1.2.0` with modern `gfortran`, apply two small compatibility fixes in `ARTDECO_V1.2.0/src/`:

1. **`ARTDECO_V1.2.0/src/Makefile`** — add `-fallow-argument-mismatch` to `FFLAGS`:
   ```makefile
   FFLAGS += -fallow-argument-mismatch
   ```
2. **`ARTDECO_V1.2.0/src/trunc/trunc_deltafit.f90`** — fix the `CALL comp_Bl(...)` argument list (around line 227) to pass 8 arguments matching its subroutine signature.

Then build the Fortran binary:
```bash
cd ARTDECO_V1.2.0/src
make
```
Verify that `ARTDECO_V1.2.0/src/artdeco` is created.

---

## How to Run `ARTDECO_ALL_RESULTS.ipynb`

1. Open [ARTDECO_ALL_RESULTS.ipynb](ARTDECO_ALL_RESULTS.ipynb) in Jupyter or VS Code.
2. **Cell 1 (Path Configuration):** Paste the absolute path to your local `ARTDECO_V1.2.0` folder into `ARTDECO_DIR`:
   ```python
   ARTDECO_DIR = r"/path/to/your/ARTDECO_V1.2.0"
   ```
   *(Leaving `ARTDECO_DIR` empty or invalid raises an error. Output folders `./data/csv/` and `./data/plots/` are created automatically.)*
3. **Cell 2 (Helpers):** Loads `TARGET_CHANNELS` and `execute_artdeco()`, which runs ARTDECO with `-B` (`PYTHONDONTWRITEBYTECODE=1`), clears stale `out/<run>/` outputs before re-running, and removes duplicate `.log` files from `ARTDECO_V1.2.0/` root while preserving all run logs inside `ARTDECO_V1.2.0/out/<run>/log/`.

---

## Notebook Workflow

- **Preliminary Check (`Tot. Ray. Opacity` Verification):**
  Edit `CUSTOM_WAVELENGTHS_NM` (default `[785.0, 808.0, 850.0, 1310.0, 1550.0]`) and `CUSTOM_SZA_DEG` (default `10`). Runs ARTDECO `mono` freshly, parses `Tot. Ray. Opacity` directly from the `.log` file, and prints `Wavelength (nm)`, `Optical Depth (tau)`, and `Transmittance (T)` without saving files.

- **Section 1A — 3-Condition QKD & Telecom Benchmark (`artdeco_qkd_three_conditions.csv`):**
  Computes optical depth, transmittance, and loss (dB) at `785, 808, 850, 1310, 1550 nm` across:
  1. **Condition 1:** Pure Rayleigh scattering (`mono` + `disort`).
  2. **Condition 2:** Rayleigh + molecular gas absorption (`kdis`, `gamesw_1`: $H_2O, CO_2, O_2, O_3$).
  3. **Condition 3:** Full atmosphere with built-in OPAC water-soluble aerosols (`opac_waso70`, native `mie3` solver, `interp = False`, `H-G = False`, `dm` truncation, `TMS_correction = True`, $\tau_{550} = 0.16$ in `0–2 km`).

- **Section 1B — Broadband Transmittance Streaming (`artdeco_solar_spectrum_transmittance.csv`):**
  Configurable via `WVL_MIN_NM` (`300.0`), `WVL_MAX_NM` (`2550.0`), and `WVL_STEP_NM` (`0.5`). Ensures the native `opac_waso70` `mie3` anchor grid, then computes each selected `gamesw_1` wavelength across all 3 conditions and writes each row immediately to `data/csv/artdeco_solar_spectrum_transmittance.csv`.

- **Section 1C — Broadband Plots (`artdeco_solar_spectrum_transmission.png`, `artdeco_three_panel_decomposition.png`):**
  Reads `data/csv/artdeco_solar_spectrum_transmittance.csv` and `data/csv/artdeco_qkd_three_conditions.csv` to render the overlay spectrum and three-panel physical decomposition plots into `data/plots/`.

- **Sections 2–6 — Sensitivity, Parameterization & Polarization Studies:**
  - **Section 2 (Task 1):** Individual spectral sensitivity plots for $CO_2$, $CH_4$, and $O_2 / H_2O$ (`700–1700 nm`, `gamesw_2`).
  - **Section 3 (Task 2A):** Smooth PWV sweep and AFGL climate profile comparison across 5 QKD/telecom channels.
  - **Section 4 (Task 2B):** Continuous spectral transmittance curves (`700–1700 nm`) across 5 PWV levels.
  - **Section 5 (Task 3):** `gamesw_1` through `gamesw_5` parameterization comparison.
  - **Section 6 (Task 4):** Vector polarized radiative transfer (`doad` solver) for Degree of Linear Polarization ($\text{DoLP}$) and downward sky radiance.




<------------>

"ARTDECO_b23ph1019"
"z_modified.py"
qkd_analysis_data.csv

A_LibRatran_3_condition.ipynb