#!/usr/bin/env python3
"""
Configuration module for Quantum Key Distribution (QKD) key rate calculations.
Defines experimental, detector, source, optics, and geometry parameters.
Allows seamless switching between Single-Photon Sources (SPS) and Weak Coherent Pulses (WCP) with Decoy States.
"""

import os

# Base paths
BASE_DIR = "/home/sandeep/Music/pp"
PARSE_OUTPUTS_DIR = os.path.join(BASE_DIR, "Python/parse outputs")
QKD_DIR = os.path.join(BASE_DIR, "Python/Calculate QKD rates")
RESULTS_DIR = os.path.join(QKD_DIR, "results")
PLOTS_DIR = os.path.join(QKD_DIR, "plots")

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

# File mappings for radiative transfer transmission outputs
RT_DATA_FILES = {
    "libRadtran": {
        "rayleigh_only": os.path.join(PARSE_OUTPUTS_DIR, "libRadtran_Rayleigh_only.txt"),
        "rayleigh_molecular": os.path.join(PARSE_OUTPUTS_DIR, "LibRadtran_Raylein_molecular.txt"),
        "rayleigh_molecular_aerosols": os.path.join(PARSE_OUTPUTS_DIR, "LibRadtran_Raylein_molecular_aerosols.txt"),
    },
    "ARTDECO": {
        "rayleigh_only": os.path.join(PARSE_OUTPUTS_DIR, "ARTDECO_Rayleigh_only.txt"),
        "rayleigh_molecular": os.path.join(PARSE_OUTPUTS_DIR, "ARTDECO_Raylein_molecular.txt"),
        "rayleigh_molecular_aerosols": os.path.join(PARSE_OUTPUTS_DIR, "ARTDECO_Raylein_molecular_aerosols.txt"),
    }
}

# Standard QKD optical communication wavelengths (nm)
QKD_WAVELENGTHS = [785.0, 808.0, 850.0, 1310.0, 1550.0]

# Baseline QKD System & Hardware Parameters
DEFAULT_QKD_PARAMS = {
    # -------------------------------------------------------------
    # Source Parameters
    # -------------------------------------------------------------
    # Switch: "decoy_wcp" (Weak Coherent Pulse with Decoy States) or "single_photon" (Ideal SPS)
    "source_type": "decoy_wcp",
    "rep_rate_hz": 100e6,           # Source pulse repetition rate (100 MHz)
    
    # Decoy-state intensities (mean photon number per pulse)
    "mu_signal": 0.50,              # Signal state intensity mu
    "nu_decoy": 0.10,               # Weak decoy state intensity nu
    "omega_vacuum": 0.00,           # Vacuum decoy state intensity omega
    
    # Probabilities of emitting signal, decoy, and vacuum pulses
    "p_mu": 0.70,                   # Fraction of signal pulses
    "p_nu": 0.20,                   # Fraction of decoy pulses
    "p_omega": 0.10,                # Fraction of vacuum pulses

    # -------------------------------------------------------------
    # Detector Parameters (Superconducting Nanowire / InGaAs APD)
    # -------------------------------------------------------------
    # Quantum efficiency at standard QKD wavelengths
    "eta_det": {
        785.0: 0.70,
        808.0: 0.70,
        850.0: 0.70,
        1310.0: 0.70,
        1550.0: 0.70
    },
    "p_dark": 1.0e-6,               # Dark count probability per detector per gate window
    "dead_time_ns": 20.0,           # Detector dead time in nanoseconds
    "gate_window_ns": 1.0,          # Detection time window (1.0 ns)

    # -------------------------------------------------------------
    # Optical Hardware & Sifting / Error Correction
    # -------------------------------------------------------------
    "e_optical": 0.015,             # 1.5% intrinsic optical misalignment error
    "eta_receiver_optics": 0.80,    # Receiver optical transmission (filters, beam splitters, lenses)
    "f_EC": 1.16,                   # Error correction efficiency factor (Cascade/LDPC ~ 1.16)
    "sifting_factor_bb84": 0.50,    # Standard BB84 sifting factor (0.5 for symmetric basis choice)
    "sifting_factor_six_state": 1.0 / 3.0, # Six-state sifting factor (1/3 for symmetric basis choice)

    # -------------------------------------------------------------
    # Entanglement-Based Source (for BBM92 / E91)
    # -------------------------------------------------------------
    "pair_generation_rate": 10e6,   # 10 MHz entangled photon pair generation rate
    "source_fidelity": 0.98,        # Entangled state fidelity (2% intrinsic state error)

    # -------------------------------------------------------------
    # Channel & Geometry (Satellite-to-Ground LEO Link / Free Space)
    # -------------------------------------------------------------
    "satellite_altitude_km": 500.0, # 500 km Low Earth Orbit (LEO)
    "transmitter_diameter_m": 0.30, # Transmitter aperture (30 cm)
    "receiver_diameter_m": 1.00,    # Ground station receiver telescope aperture (1.0 m)
    "beam_divergence_rad": 10.0e-6, # 10 microrad full-angle beam divergence
    
    # Zenith angles for angular sweep (degrees)
    "zenith_angles_deg": [0.0, 15.0, 30.0, 45.0, 60.0, 70.0, 75.0, 80.0],
    
    # Horizontal link distances for distance sweep (km)
    "horizontal_distances_km": [1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0]
}

# =============================================================================
# Parameters from arXiv:2308.01036v4 (Muskan, Meena, Banerjee - IIT Jodhpur)
# "Performance Analysis of Satellite-Based QKD Protocols"
# =============================================================================
PAPER_2308_PARAMS = {
    # Signal wavelength
    "wavelength_nm": 785.0,
    
    # Downlink Geometry & Optics (Table 1)
    "satellite_altitude_km": 500.0, # Minimum altitude H = 500 km (zenith)
    "transmitter_radius_m": 0.15,   # r_T = 15 cm (satellite aperture radius)
    "receiver_radius_m": 0.50,      # a = 50 cm (ground receiver telescope radius)
    "pointing_error_rad": 1.2e-6,   # sigma_P = 1.2 microrad (standard deviation)
    
    # Detector Properties (Table 1)
    "eta_det": 0.50,                # Detector quantum efficiency eta_d = 0.5
    "p_dark": 5.0e-8,               # Dark count probability p_dark = 5 x 10^-8 per pulse
    "time_gate_ns": 1.0,            # Delta t = 1.0 ns detection gate window
    
    # Channel Loss & Optical Components (Section 3, Eq. 10)
    "fixed_optical_loss_db": 3.0,   # 3 dB intrinsic loss (polarization analyzer, coupling, optics)
    
    # Source Parameters (Section 5.1 & Lütkenhaus 2000)
    "mu": 0.10,                     # Mean photon number per pulse mu = 0.10
    "rep_rate_hz": 100e6,           # Pulse repetition rate (100 MHz)
    
    # Errors & Error Correction (Section 5.1 & Section 6.1)
    "depol_error_c": 0.01,          # c = 1% depolarization / optical misalignment error
    "f_EC": 1.16,                   # Error correction efficiency factor f(e)
    
    # Stray Background Light - Downlink Night (Table 1 & Eq. 12-13)
    "night": {
        "H_b": 1.5e-6,              # Night clear sky background radiance (W m^-2 sr^-1 nm^-1)
        "B_f_nm": 1.0,              # Spectral optical filter bandwidth (nm)
        "omega_fov_sr": 1.0e-8,     # Angular Field of View (100 microrad)^2 sr
        "stray_efficiency": 0.10    # Effective optical throughput / detector coupling for stray light
    },
    
    # Stray Background Light - Downlink Day (Table 1 & Eq. 12-13)
    "day": {
        "H_b": 1.5e-3,              # Day clear sky background radiance (W m^-2 sr^-1 nm^-1)
        "B_f_nm": 0.2,              # Narrower daytime optical filter (0.2 nm)
        "omega_fov_sr": 1.0e-10,    # Narrower daytime FOV (10 microrad)^2 sr
        "stray_efficiency": 0.10    # Effective optical throughput / detector coupling for stray light
    },
    
    # Angular sweep range matching Figure 1 (0 to 60 degrees)
    "zenith_angles_deg": [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0]
}

