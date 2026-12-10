#!/usr/bin/env python3
"""
Master benchmark runner for Quantum Key Distribution (QKD) key rate calculations.
Feeds libRadtran and ARTDECO atmospheric transmittance into:
  1. BB84 (Decoy-State WCP and Single-Photon)
  2. Six-State Protocol
  3. B92 Protocol
  4. BBM92 / E91 Entanglement-Based Protocol
Computes key rates vs. Zenith Angle (satellite downlink) and vs. Distance (horizontal link).
Saves results in JSON and CSV formats in 'results/'.
"""

import os
import json
import csv
import numpy as np

from config import (
    DEFAULT_QKD_PARAMS,
    QKD_WAVELENGTHS,
    RESULTS_DIR
)
from channel_model import AtmosphericChannelModel
from protocols.bb84 import compute_bb84_key_rate
from protocols.six_state import compute_six_state_key_rate
from protocols.b92 import compute_b92_key_rate
from protocols.bbm92 import compute_bbm92_key_rate

def run_benchmarks(params: dict = None):
    p = params or DEFAULT_QKD_PARAMS
    channel = AtmosphericChannelModel(p)

    engines = ["libRadtran", "ARTDECO"]
    conditions = ["rayleigh_only", "rayleigh_molecular", "rayleigh_molecular_aerosols"]
    zenith_angles = p["zenith_angles_deg"]
    distances = p["horizontal_distances_km"]

    all_zenith_results = []
    all_distance_results = []

    print("=" * 80)
    print("STARTING QKD KEY RATE BENCHMARKS (libRadtran vs ARTDECO)")
    print(f"Repetition rate: {p['rep_rate_hz']/1e6:.1f} MHz | Source: {p['source_type']}")
    print(f"Detectors: dark prob = {p['p_dark']:.1e}, eta_det = {p['eta_det']}")
    print("=" * 80)

    # -------------------------------------------------------------
    # 1. Sweep over Zenith Angle (Satellite-to-Ground Downlink)
    # -------------------------------------------------------------
    for eng in engines:
        for cond in conditions:
            for wl in QKD_WAVELENGTHS:
                for theta in zenith_angles:
                    ch_info = channel.compute_total_transmission(wl, theta, engine=eng, condition=cond)
                    eta = ch_info["eta_total"]

                    # Compute for all protocols
                    res_bb84_wcp = compute_bb84_key_rate(eta, p, source_type="decoy_wcp")
                    res_bb84_sps = compute_bb84_key_rate(eta, p, source_type="single_photon")
                    
                    res_six_wcp = compute_six_state_key_rate(eta, p, source_type="decoy_wcp")
                    res_six_sps = compute_six_state_key_rate(eta, p, source_type="single_photon")

                    res_b92_wcp = compute_b92_key_rate(eta, p, source_type="decoy_wcp")
                    res_b92_sps = compute_b92_key_rate(eta, p, source_type="single_photon")

                    res_bbm92 = compute_bbm92_key_rate(eta, p)

                    record = {
                        "engine": eng,
                        "condition": cond,
                        "wavelength_nm": wl,
                        "zenith_deg": theta,
                        "slant_distance_km": round(ch_info["distance_km"], 2),
                        "T_atm_slant": ch_info["T_atm_slant"],
                        "loss_db": round(ch_info["loss_db"], 2),
                        "eta_total": eta,
                        # BB84
                        "R_bb84_wcp_bps": round(res_bb84_wcp["key_rate_bps"], 2),
                        "R_bb84_sps_bps": round(res_bb84_sps["key_rate_bps"], 2),
                        "qber_bb84": round(res_bb84_wcp["QBER"] * 100.0, 3),
                        # Six-State
                        "R_six_wcp_bps": round(res_six_wcp["key_rate_bps"], 2),
                        "R_six_sps_bps": round(res_six_sps["key_rate_bps"], 2),
                        "qber_six": round(res_six_wcp["QBER"] * 100.0, 3),
                        # B92
                        "R_b92_wcp_bps": round(res_b92_wcp["key_rate_bps"], 2),
                        "R_b92_sps_bps": round(res_b92_sps["key_rate_bps"], 2),
                        "qber_b92": round(res_b92_wcp["QBER"] * 100.0, 3),
                        # BBM92
                        "R_bbm92_bps": round(res_bbm92["key_rate_bps"], 2),
                        "qber_bbm92": round(res_bbm92["QBER"] * 100.0, 3)
                    }
                    all_zenith_results.append(record)

    # -------------------------------------------------------------
    # 2. Sweep over Distance (Horizontal Ground-to-Ground Link)
    # -------------------------------------------------------------
    for eng in engines:
        for cond in ["rayleigh_molecular_aerosols"]:  # Realistic full atmosphere
            for wl in [850.0, 1550.0]:  # Primary terrestrial telecom windows
                for dist in distances:
                    ch_info = channel.compute_horizontal_transmission(wl, dist, engine=eng, condition=cond)
                    eta = ch_info["eta_total"]

                    res_bb84_wcp = compute_bb84_key_rate(eta, p, source_type="decoy_wcp")
                    res_six_wcp = compute_six_state_key_rate(eta, p, source_type="decoy_wcp")
                    res_b92_wcp = compute_b92_key_rate(eta, p, source_type="decoy_wcp")
                    res_bbm92 = compute_bbm92_key_rate(eta, p)

                    record = {
                        "engine": eng,
                        "condition": cond,
                        "wavelength_nm": wl,
                        "distance_km": dist,
                        "T_atm": ch_info["T_atm"],
                        "loss_db": round(ch_info["loss_db"], 2),
                        "eta_total": eta,
                        "R_bb84_wcp_bps": round(res_bb84_wcp["key_rate_bps"], 2),
                        "R_six_wcp_bps": round(res_six_wcp["key_rate_bps"], 2),
                        "R_b92_wcp_bps": round(res_b92_wcp["key_rate_bps"], 2),
                        "R_bbm92_bps": round(res_bbm92["key_rate_bps"], 2)
                    }
                    all_distance_results.append(record)

    # Save to JSON
    json_path = os.path.join(RESULTS_DIR, "qkd_zenith_results.json")
    with open(json_path, "w") as f:
        json.dump(all_zenith_results, f, indent=2)

    dist_json_path = os.path.join(RESULTS_DIR, "qkd_distance_results.json")
    with open(dist_json_path, "w") as f:
        json.dump(all_distance_results, f, indent=2)

    # Save to CSV
    csv_path = os.path.join(RESULTS_DIR, "qkd_zenith_results.csv")
    if all_zenith_results:
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=all_zenith_results[0].keys())
            writer.writeheader()
            writer.writerows(all_zenith_results)

    print(f"Saved Zenith Sweep results ({len(all_zenith_results)} entries) to:")
    print(f"  - {json_path}")
    print(f"  - {csv_path}")

    # Print summary comparison table for Condition 3 (Full atmosphere) at Overhead (0 deg)
    print("\n" + "=" * 90)
    print("SUMMARY COMPARISON: Full Atmosphere (Condition 3), Overhead (Zenith = 0 deg)")
    print("=" * 90)
    header = f"{'Wav (nm)':<9} {'Engine':<11} {'Loss(dB)':<10} {'BB84(bps)':<14} {'Six-State(bps)':<16} {'B92(bps)':<14} {'BBM92(bps)':<12}"
    print(header)
    print("-" * 90)

    for wl in QKD_WAVELENGTHS:
        for eng in ["libRadtran", "ARTDECO"]:
            # find match
            match = next((r for r in all_zenith_results if r["engine"] == eng and r["condition"] == "rayleigh_molecular_aerosols" and r["wavelength_nm"] == wl and r["zenith_deg"] == 0.0), None)
            if match:
                row = f"{wl:<9.1f} {eng:<11} {match['loss_db']:<10.2f} {match['R_bb84_wcp_bps']:<14.1f} {match['R_six_wcp_bps']:<16.1f} {match['R_b92_wcp_bps']:<14.1f} {match['R_bbm92_bps']:<12.1f}"
                print(row)
        print("-" * 90)

    return all_zenith_results, all_distance_results

if __name__ == "__main__":
    run_benchmarks()
