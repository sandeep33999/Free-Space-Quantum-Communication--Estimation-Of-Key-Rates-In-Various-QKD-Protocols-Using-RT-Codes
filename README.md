# 🌌 ARTDECO — Atmospheric Radiative Transfer & QKD Channel Analysis

<p align="center">
  <strong>A Standalone Atmospheric Radiative Transfer Framework for Free-Space Optical Communication, Quantum Key Distribution & Telecom Applications</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ARTDECO-v1.2.0-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Fortran-gfortran-734F96?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Domain-Quantum%20Communication-8A2BE2?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Status-Research%20Project-success?style=for-the-badge" />
</p>

---

# 🌌 ARTDECO — Atmospheric Radiative Transfer & QKD Channel Analysis

<p align="center">
  <strong>A Standalone Atmospheric Radiative Transfer Framework for Free-Space Optical Communication, Quantum Key Distribution & Telecom Applications</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ARTDECO-v1.2.0-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/libRadtran-2.0.6-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Quantum-Communication-8A2BE2?style=for-the-badge" />
  <img src="https://img.shields.io/badge/QKD-Multiple%20Protocols-00897B?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Atmospheric%20Effects-on%20QKD%20Channels-4C8BF5?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Research-Project-success?style=for-the-badge" />
</p>

## 📖 Overview

This repository provides a portable, standalone integration of **ARTDECO v1.2.0** with a comprehensive Jupyter Notebook (`ARTDECO_ALL_RESULTS.ipynb`) for atmospheric radiative transfer simulation and optical channel characterization.

The framework investigates atmospheric transmission, scattering, molecular absorption, aerosol extinction, and polarization effects across practical free-space optical (FSO), Quantum Key Distribution (QKD), and telecom communication wavelengths.

### 🔬 Communication Wavelengths

| Application | Wavelength |
|:---|:---:|
| Optical / QKD Channel | 785 nm |
| Optical / QKD Channel | 808 nm |
| Optical / QKD Channel | 850 nm |
| Telecom O-band | 1310 nm |
| Telecom C-band | 1550 nm |

Additionally, the framework supports broadband spectral analysis across **300–2550 nm**, enabling detailed investigation of atmospheric optical properties.

## ✨ Key Features

| Feature | Description |
|:---|:---|
| 🌫️ Atmospheric Modeling | Rayleigh scattering and molecular absorption |
| 🧪 Gas Absorption | Native k-distribution libraries (`gamesw_1`–`gamesw_5`) |
| 🌍 Aerosol Modeling | OPAC `opac_waso70` aerosol database |
| 🔐 QKD & Telecom | Optical depth, transmittance and atmospheric loss |
| 🌈 Broadband Analysis | Spectral transmittance from 300–2550 nm |
| 💨 Gas Sensitivity | CO₂, CH₄, O₂ and H₂O spectral studies |
| 💧 PWV Analysis | Water-vapor sensitivity and AFGL climate profiles |
| 🌀 Polarization | Vector radiative transfer using the native `doad` solver |
| 📊 Visualization | Broadband spectra and atmospheric decomposition plots |

> **Important:** This implementation uses ARTDECO's native atmospheric, k-distribution, and OPAC aerosol libraries. It has no dependency on libRadtran and does not use synthetic optical-property overrides.

---

## 🏗️ Repository Structure

```text
ARTDECO_b23ph1019/
│
├── ARTDECO_ALL_RESULTS.ipynb
│   └── Main research and analysis notebook
│
├── ARTDECO_V1.2.0/
│   └── Standalone ARTDECO v1.2.0 installation
│       ├── src/
│       ├── config/
│       ├── data/
│       └── out/
│
├── data/
│   ├── csv/
│   │   └── Generated simulation datasets
│   │
│   └── plots/
│       └── Generated figures and visualizations
│
└── README.md
```

## ⚙️ Installation & Setup

### 1. Prerequisites

**System requirements**

- Linux environment
- Python 3.7+
- GNU Fortran (`gfortran`)
- GCC 10 or later

**Python dependencies**

```bash
pip install numpy pandas matplotlib jupyter
```

The notebook has been tested with Python 3.11 and 3.12.

### 2. Compile ARTDECO v1.2.0

Modern GNU Fortran compilers may require two compatibility modifications before compilation.

**Fix 1 — Update compiler flags**

Open:

```text
ARTDECO_V1.2.0/src/Makefile
```

Add the following flag to `FFLAGS`:

```makefile
FFLAGS += -fallow-argument-mismatch
```

**Fix 2 — Correct the `comp_Bl` argument list**

Open:

```text
ARTDECO_V1.2.0/src/trunc/trunc_deltafit.f90
```

Around line 227, correct the `CALL comp_Bl(...)` argument list to pass 8 arguments, matching the corresponding subroutine signature.

**Compile ARTDECO**

```bash
cd ARTDECO_V1.2.0/src
make
```

Verify the executable:

```text
ARTDECO_V1.2.0/src/artdeco
```

### 3. Configure the Jupyter Notebook

Open `ARTDECO_ALL_RESULTS.ipynb` using Jupyter Notebook or VS Code.

In **Cell 1 — Path Configuration**, specify the absolute path to the ARTDECO installation:

```python
ARTDECO_DIR = r"/path/to/your/ARTDECO_V1.2.0"
```

The notebook automatically creates the following directories:

```text
data/csv/
data/plots/
```

An empty or invalid installation path raises an error.

---

## 🔬 Research Workflow & Analysis Modules

The notebook is organized into independent analysis modules covering atmospheric transmission, molecular absorption, aerosol effects, water-vapor sensitivity, and polarized radiative transfer.

### Preliminary Validation — Rayleigh Optical Depth

Before the main analysis, the notebook performs fresh ARTDECO mono simulations to verify Rayleigh optical depth.

**Configurable parameters**

```python
CUSTOM_WAVELENGTHS_NM = [785.0, 808.0, 850.0, 1310.0, 1550.0]
CUSTOM_SZA_DEG = 10
```

**Workflow**

1. Executes ARTDECO mono for each selected wavelength.
2. Extracts `Tot. Ray. Opacity` directly from generated `.log` files.
3. Calculates atmospheric transmittance.
4. Prints the results without saving additional files.

| Output Parameter | Description |
|:---|:---|
| Wavelength (nm) | Optical communication wavelength |
| Optical Depth (τ) | Rayleigh optical depth |
| Transmittance (T) | Atmospheric transmission |

### Section 1 — QKD & Broadband Atmospheric Analysis

#### 1A. Three-Condition QKD & Telecom Benchmark

**Output:** `artdeco_qkd_three_conditions.csv`

Evaluates optical depth, atmospheric transmittance, and propagation loss (dB) across all five communication wavelengths.

Three atmospheric configurations are investigated:

| Condition | Configuration | Purpose |
|:---|:---|:---|
| 1 | Pure Rayleigh Scattering | Isolates molecular scattering |
| 2 | Rayleigh + Molecular Absorption | Includes atmospheric gas absorption |
| 3 | Rayleigh + Molecular Absorption + Aerosols | Full atmospheric configuration |

**Condition 1 — Pure Rayleigh**

- ARTDECO mono
- DISORT solver
- Isolates Rayleigh scattering effects.

**Condition 2 — Molecular Gas Absorption**

- ARTDECO kdis
- `gamesw_1` k-distribution
- Includes H₂O, CO₂, O₂ and O₃ absorption.

**Condition 3 — Full Atmospheric Model**

- Native OPAC `opac_waso70` water-soluble aerosol model.
- Native `mie3` solver.
- `interp = False`
- `H-G = False`
- Delta-M truncation.
- `TMS_correction = True`
- Aerosol optical depth: τ₅₅₀ = 0.16.
- Aerosol vertical distribution: 0–2 km.

#### 1B. Broadband Spectral Transmittance

**Output:** `artdeco_solar_spectrum_transmittance.csv`

Computes atmospheric transmittance across the 300–2550 nm spectral region.

**Configurable parameters**

```python
WVL_MIN_NM = 300.0
WVL_MAX_NM = 2550.0
WVL_STEP_NM = 0.5
```

**Execution workflow**

1. Ensures the native `opac_waso70` Mie3 anchor grid.
2. Computes each selected `gamesw_1` wavelength.
3. Evaluates all three atmospheric conditions.
4. Streams completed simulation results directly into the CSV file.

#### 1C. Broadband Visualization

**Output directory:** `data/plots/`

Generates two major visualization figures:

| Figure | Description |
|:---|:---|
| `artdeco_solar_spectrum_transmission.png` | Broadband atmospheric transmission comparison |
| `artdeco_three_panel_decomposition.png` | Three-panel atmospheric physical decomposition |

Both figures use the CSV outputs generated by Sections 1A and 1B.

### Section 2 — Individual Gas Spectral Sensitivity

Investigates the individual spectral absorption characteristics of atmospheric gases.

**Target gases**

- CO₂
- CH₄
- O₂
- H₂O

**Simulation configuration**

| Parameter | Configuration |
|:---|:---|
| Spectral Range | 700–1700 nm |
| k-distribution | `gamesw_2` |

Produces individual spectral sensitivity plots to investigate the influence of atmospheric gas absorption on optical communication channels.

### Section 3 — PWV Sweep & Atmospheric Profile Comparison

Investigates the influence of **Precipitable Water Vapor (PWV)** on atmospheric optical transmission.

**Analysis includes**

- Smooth PWV parameter sweep.
- AFGL atmospheric climate profile comparison.
- Evaluation across all five QKD and telecom wavelengths.

The objective is to characterize how variations in atmospheric water-vapor content influence optical channel transmission.

### Section 4 — Continuous Spectral Transmittance vs. PWV

Extends the PWV investigation to continuous spectral transmittance analysis.

**Spectral range:** 700–1700 nm

Compares atmospheric transmission curves across five PWV levels to identify water-vapor-dependent absorption features and spectral variations.

### Section 5 — k-Distribution Parameterization Comparison

Evaluates the influence of ARTDECO's five built-in k-distribution parameterizations on atmospheric spectral transmittance.

**Parameterizations**

```text
gamesw_1
gamesw_2
gamesw_3
gamesw_4
gamesw_5
```

The analysis compares the resulting spectral transmission characteristics across the selected parameterizations.

### Section 6 — Vector Polarized Radiative Transfer

Uses ARTDECO's native **DOAD solver** to investigate vector polarized radiative transfer.

**Investigated quantities**

- Degree of Linear Polarization (DoLP).
- Downward sky radiance.

This module extends the investigation beyond scalar atmospheric transmittance to polarization-dependent radiative transfer.

---

## 🛠️ Technology Stack

| Component | Technology |
|:---|:---|
| Radiative Transfer Framework | ARTDECO v1.2.0 |
| Computational Engine | Fortran |
| Compiler | GNU Fortran (gfortran) |
| Atmospheric Absorption | `gamesw_1`–`gamesw_5` |
| Aerosol Database | OPAC `opac_waso70` |
| Aerosol Scattering | Native `mie3` |
| Radiative Transfer Solvers | DISORT, DOAD |
| Data Processing | Python, NumPy, Pandas |
| Visualization | Matplotlib |
| Execution Environment | Jupyter Notebook |

---

## 📂 Generated Outputs

The framework organizes generated datasets and figures into separate directories.

```text
data/
│
├── csv/
│   ├── artdeco_qkd_three_conditions.csv
│   └── artdeco_solar_spectrum_transmittance.csv
│
└── plots/
    ├── artdeco_solar_spectrum_transmission.png
    └── artdeco_three_panel_decomposition.png
```

Additional outputs from the individual gas, PWV, k-distribution, and polarization studies are generated by their respective notebook modules.

---

## 🎯 Research Scope

This project brings together atmospheric physics, computational radiative transfer, and quantum communication to investigate the physical characteristics of free-space optical channels.

Its primary research directions include:

- Atmospheric transmission and optical channel attenuation.
- Molecular and aerosol-induced extinction.
- Spectral sensitivity of atmospheric gases.
- Water-vapor-dependent channel behavior.
- Atmospheric effects on QKD and telecom wavelengths.
- Polarization-dependent radiative transfer.

The framework provides a computational foundation for studying atmospheric optical channels and their relevance to free-space quantum communication.

---

<p align="center">
  <strong>ARTDECO v1.2.0</strong>
  <br>
  Atmospheric Radiative Transfer · Quantum Key Distribution · Free-Space Optical Communication
  <br><br>
  <i>Bridging atmospheric physics and quantum communication through computational modeling.</i>
</p>
