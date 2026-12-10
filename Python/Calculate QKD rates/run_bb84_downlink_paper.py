#!/usr/bin/env python3
"""
BB84 Satellite Downlink Benchmark according to arXiv:2308.01036v4
(Muskan, Ramniwas Meena, Subhashish Banerjee - IIT Jodhpur)
"Performance Analysis of Satellite-Based QKD Protocols"

Computes QBER and Secret Key Rate (bits/pulse and bps) for:
  - Downlink Night
  - Downlink Day
Comparing libRadtran and ARTDECO atmospheric transmittances across zenith angles (0 to 60 degrees).
Saves structured JSON and CSV results for publication-grade plotting.
"""

import os
import json
import csv
import numpy as np

from config import (
    PAPER_2308_PARAMS,
    RESULTS_DIR
)
from channel_model import AtmosphericChannelModel
from protocols.bb84 import compute_bb84_paper

def run_bb84_paper_benchmark(params: dict = None):
    p = params or PAPER_2308_PARAMS
    channel = AtmosphericChannelModel(p)

    engines = ["libRadtran", "ARTDECO"]
    regimes = ["night", "day"]
    zenith_angles = p["zenith_angles_deg"]
    wl = p["wavelength_nm"]

    results = []

    print("=" * 85)
    print("RUNNING BB84 SATELLITE DOWNLINK SIMULATION (arXiv:2308.01036v4)")
    print(f"Wavelength: {wl} nm | Satellite Altitude: {p['satellite_altitude_km']} km")
    print(f"Transmitter radius: {p['transmitter_radius_m']*100:.1f} cm | Receiver radius: {p['receiver_radius_m']*100:.1f} cm")
    print(f"Pointing error: {p['pointing_error_rad']*1e6:.1f} urad | Detector efficiency: {p['eta_det']*100:.0f}%")
    print(f"Depolarization error c: {p['depol_error_c']*100:.1f}% | f_EC: {p['f_EC']:.2f} | mu: {p['mu']:.2f}")
    print("=" * 85)

    for eng in engines:
        for regime in regimes:
            p_stray = channel.compute_paper_stray_counts(regime, params=p)
            for theta in zenith_angles:
                ch = channel.compute_paper_downlink_channel(
                    zenith_deg=theta,
                    engine=eng,
                    condition="rayleigh_molecular_aerosols",
                    params=p
                )

                bb84_res = compute_bb84_paper(
                    eta_total=ch["eta_total"],
                    p_stray=p_stray,
                    params=p
                )

                entry = {
                    "engine": eng,
                    "regime": regime,
                    "wavelength_nm": wl,
                    "zenith_deg": theta,
                    "slant_distance_km": round(ch["slant_distance_km"], 2),
                    "airmass": round(ch["airmass"], 4),
                    "T_atm_zenith": round(ch["T_atm_zenith"], 6),
                    "T_atm_slant": round(ch["T_atm_slant"], 6),
                    "w_diffraction_m": round(ch["w_diffraction_m"], 4),
                    "w_eff_m": round(ch["w_eff_m"], 4),
                    "P_ratio": round(ch["P_ratio"], 6),
                    "loss_db": round(ch["loss_db"], 2),
                    "eta_channel": ch["eta_channel"],
                    "eta_total": ch["eta_total"],
                    "p_signal": bb84_res["p_signal"],
                    "p_dark": bb84_res["p_dark"],
                    "p_stray": bb84_res["p_stray"],
                    "p_click": bb84_res["p_click"],
                    "QBER": round(bb84_res["QBER"], 5),
                    "key_rate_per_pulse": bb84_res["key_rate_per_pulse"],
                    "key_rate_bps": bb84_res["key_rate_bps"]
                }
                results.append(entry)

    # Save to JSON
    json_path = os.path.join(RESULTS_DIR, "bb84_downlink_paper_results.json")
    with open(json_path, "w") as f:
        json.dump(results, f, indent=2)

    # Save to CSV
    csv_path = os.path.join(RESULTS_DIR, "bb84_downlink_paper_results.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"\nSuccessfully generated {len(results)} simulation points.")
    print(f"Results saved to:")
    print(f"  - JSON: {json_path}")
    print(f"  - CSV:  {csv_path}")

    # Print summary table comparing libRadtran vs ARTDECO for Night and Day
    print("\n" + "=" * 92)
    print("SUMMARY RESULTS: DOWNLINK NIGHT (libRadtran vs. ARTDECO)")
    print("=" * 92)
    print(f"{'Zenith':<8} {'Dist (km)':<11} {'T_lib':<10} {'T_art':<10} {'QBER_lib':<11} {'QBER_art':<11} {'R_lib (bits/p)':<16} {'R_art (bits/p)':<16}")
    print("-" * 92)
    for theta in [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 55.0, 60.0]:
        r_lib = next(r for r in results if r["engine"] == "libRadtran" and r["regime"] == "night" and r["zenith_deg"] == theta)
        r_art = next(r for r in results if r["engine"] == "ARTDECO" and r["regime"] == "night" and r["zenith_deg"] == theta)
        print(f"{theta:<8.1f} {r_lib['slant_distance_km']:<11.1f} {r_lib['T_atm_slant']:<10.4f} {r_art['T_atm_slant']:<10.4f} "
              f"{r_lib['QBER']:<11.4f} {r_art['QBER']:<11.4f} {r_lib['key_rate_per_pulse']:<16.4e} {r_art['key_rate_per_pulse']:<16.4e}")

    print("\n" + "=" * 92)
    print("SUMMARY RESULTS: DOWNLINK DAY (libRadtran vs. ARTDECO)")
    print("=" * 92)
    print(f"{'Zenith':<8} {'Dist (km)':<11} {'T_lib':<10} {'T_art':<10} {'QBER_lib':<11} {'QBER_art':<11} {'R_lib (bits/p)':<16} {'R_art (bits/p)':<16}")
    print("-" * 92)
    for theta in [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 55.0, 60.0]:
        r_lib = next(r for r in results if r["engine"] == "libRadtran" and r["regime"] == "day" and r["zenith_deg"] == theta)
        r_art = next(r for r in results if r["engine"] == "ARTDECO" and r["regime"] == "day" and r["zenith_deg"] == theta)
        print(f"{theta:<8.1f} {r_lib['slant_distance_km']:<11.1f} {r_lib['T_atm_slant']:<10.4f} {r_art['T_atm_slant']:<10.4f} "
              f"{r_lib['QBER']:<11.4f} {r_art['QBER']:<11.4f} {r_lib['key_rate_per_pulse']:<16.4e} {r_art['key_rate_per_pulse']:<16.4e}")

    return results

if __name__ == "__main__":
    run_bb84_paper_benchmark()
