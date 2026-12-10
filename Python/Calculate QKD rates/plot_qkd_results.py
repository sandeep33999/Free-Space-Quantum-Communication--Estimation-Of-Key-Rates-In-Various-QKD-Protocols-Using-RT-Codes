#!/usr/bin/env python3
"""
Publication-quality plotting script for Quantum Key Distribution (QKD) key rates.
Plots:
  1. Secret Key Rate R vs. Zenith Angle (libRadtran vs. ARTDECO for BB84, Six-State, B92, BBM92).
  2. Secret Key Rate R vs. Distance (Horizontal Link at 850 nm and 1550 nm).
  3. Four-Protocol Benchmark Comparison (BB84, Six-State, B92, BBM92).
  4. Decoy-State WCP vs. Ideal Single-Photon Source (SPS).
"""

import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import RESULTS_DIR, PLOTS_DIR

def load_json_data():
    zenith_file = os.path.join(RESULTS_DIR, "qkd_zenith_results.json")
    dist_file = os.path.join(RESULTS_DIR, "qkd_distance_results.json")

    with open(zenith_file, "r") as f:
        zenith_data = json.load(f)
    with open(dist_file, "r") as f:
        dist_data = json.load(f)

    return zenith_data, dist_data

def plot_key_rate_vs_zenith(zenith_data):
    """
    Plots Secret Key Rate R vs. Zenith Angle comparing libRadtran and ARTDECO
    under Condition 3 (Full atmosphere: Rayleigh + Gases + Aerosols).
    """
    wavelengths = [785.0, 850.0, 1550.0]

    for wl in wavelengths:
        lib_pts = [d for d in zenith_data if d["engine"] == "libRadtran" and d["condition"] == "rayleigh_molecular_aerosols" and d["wavelength_nm"] == wl]
        art_pts = [d for d in zenith_data if d["engine"] == "ARTDECO" and d["condition"] == "rayleigh_molecular_aerosols" and d["wavelength_nm"] == wl]

        thetas = [d["zenith_deg"] for d in lib_pts]
        
        # Key rates
        r_bb84_lib = [d["R_bb84_wcp_bps"] for d in lib_pts]
        r_bb84_art = [d["R_bb84_wcp_bps"] for d in art_pts]

        r_six_lib = [d["R_six_wcp_bps"] for d in lib_pts]
        r_six_art = [d["R_six_wcp_bps"] for d in art_pts]

        r_b92_lib = [d["R_b92_wcp_bps"] for d in lib_pts]
        r_b92_art = [d["R_b92_wcp_bps"] for d in art_pts]

        r_bbm92_lib = [d["R_bbm92_bps"] for d in lib_pts]
        r_bbm92_art = [d["R_bbm92_bps"] for d in art_pts]

        plt.figure(figsize=(10, 6.5), dpi=300)

        # Plot libRadtran (solid + circle) and ARTDECO (dashed + square)
        plt.plot(thetas, r_bb84_lib, "o-", color="#1f77b4", linewidth=2.0, markersize=7, label="BB84 (libRadtran)")
        plt.plot(thetas, r_bb84_art, "s--", color="#1f77b4", linewidth=1.6, markersize=6, alpha=0.85, label="BB84 (ARTDECO)")

        plt.plot(thetas, r_six_lib, "o-", color="#2ca02c", linewidth=2.0, markersize=7, label="Six-State (libRadtran)")
        plt.plot(thetas, r_six_art, "s--", color="#2ca02c", linewidth=1.6, markersize=6, alpha=0.85, label="Six-State (ARTDECO)")

        plt.plot(thetas, r_bbm92_lib, "o-", color="#d62728", linewidth=2.0, markersize=7, label="BBM92 / E91 (libRadtran)")
        plt.plot(thetas, r_bbm92_art, "s--", color="#d62728", linewidth=1.6, markersize=6, alpha=0.85, label="BBM92 / E91 (ARTDECO)")

        plt.plot(thetas, r_b92_lib, "o-", color="#9467bd", linewidth=2.0, markersize=7, label="B92 (libRadtran)")
        plt.plot(thetas, r_b92_art, "s--", color="#9467bd", linewidth=1.6, markersize=6, alpha=0.85, label="B92 (ARTDECO)")

        plt.yscale("log")
        plt.title(f"QKD Secret Key Rate vs. Zenith Angle ($\\lambda = {int(wl)}$ nm)\nFull Atmosphere: Rayleigh + Gas Absorption + Aerosols (LEO 500 km Downlink)", fontsize=12, fontweight="bold", pad=12)
        plt.xlabel("Zenith Angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
        plt.ylabel("Secret Key Rate $R$ (bits / second, log scale)", fontsize=11, fontweight="bold")
        plt.xticks(thetas, [f"{int(t)}$^\\circ$" for t in thetas], fontsize=10)
        plt.grid(True, which="both", linestyle="--", alpha=0.5)
        plt.legend(fontsize=9, loc="upper right", framealpha=0.92, ncol=2)
        plt.tight_layout()

        out_path = os.path.join(PLOTS_DIR, f"qkd_rate_vs_zenith_{int(wl)}nm.png")
        plt.savefig(out_path, dpi=300)
        plt.close()
        print(f"Saved: {out_path}")

def plot_four_protocols_comparison(zenith_data):
    """
    Side-by-side comparison of the 4 protocols at 850 nm and 1550 nm.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.5), dpi=300)

    for ax, wl in zip([ax1, ax2], [850.0, 1550.0]):
        lib_pts = [d for d in zenith_data if d["engine"] == "libRadtran" and d["condition"] == "rayleigh_molecular_aerosols" and d["wavelength_nm"] == wl]
        thetas = [d["zenith_deg"] for d in lib_pts]

        ax.plot(thetas, [d["R_bb84_wcp_bps"] for d in lib_pts], "o-", color="#1f77b4", linewidth=2.2, label="Decoy-State BB84")
        ax.plot(thetas, [d["R_six_wcp_bps"] for d in lib_pts], "^-", color="#2ca02c", linewidth=2.0, label="Six-State Protocol")
        ax.plot(thetas, [d["R_bbm92_bps"] for d in lib_pts], "d-", color="#d62728", linewidth=2.0, label="BBM92 / E91 (Entangled)")
        ax.plot(thetas, [d["R_b92_wcp_bps"] for d in lib_pts], "s-", color="#9467bd", linewidth=2.0, label="B92 Protocol")

        ax.set_yscale("log")
        ax.set_title(f"$\\lambda = {int(wl)}$ nm (Satellite Downlink)", fontsize=12, fontweight="bold")
        ax.set_xlabel("Zenith Angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
        ax.set_ylabel("Secret Key Rate $R$ (bps, log scale)", fontsize=11, fontweight="bold")
        ax.set_xticks(thetas)
        ax.set_xticklabels([f"{int(t)}$^\\circ$" for t in thetas])
        ax.grid(True, which="both", linestyle="--", alpha=0.5)
        ax.legend(fontsize=9.5, loc="upper right")

    plt.suptitle("Comparative Evaluation of Four Discrete-Variable QKD Protocols\nFull Atmospheric Extinction Model (Rayleigh + Gases + Aerosols)", fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])

    out_path = os.path.join(PLOTS_DIR, "qkd_four_protocols_comparison.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def plot_wcp_vs_single_photon(zenith_data):
    """
    Compares Decoy-State Weak Coherent Pulse (WCP) against ideal Single-Photon Source (SPS).
    """
    plt.figure(figsize=(9, 6), dpi=300)
    lib_pts = [d for d in zenith_data if d["engine"] == "libRadtran" and d["condition"] == "rayleigh_molecular_aerosols" and d["wavelength_nm"] == 850.0]
    thetas = [d["zenith_deg"] for d in lib_pts]

    r_wcp = [d["R_bb84_wcp_bps"] for d in lib_pts]
    r_sps = [d["R_bb84_sps_bps"] for d in lib_pts]

    plt.plot(thetas, r_sps, "D-", color="#ff7f0e", linewidth=2.2, markersize=7, label="Ideal Single-Photon Source (SPS)")
    plt.plot(thetas, r_wcp, "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="Decoy-State WCP ($\\mu = 0.5, \\nu = 0.1$)")

    plt.yscale("log")
    plt.title("BB84 Protocol: Ideal Single-Photon Source vs. Decoy-State WCP (850 nm)\nImpact of Multi-Photon Vulnerability and Decoy-State Sifting Penalty", fontsize=12, fontweight="bold", pad=12)
    plt.xlabel("Zenith Angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
    plt.ylabel("Secret Key Rate $R$ (bps, log scale)", fontsize=11, fontweight="bold")
    plt.xticks(thetas, [f"{int(t)}$^\\circ$" for t in thetas], fontsize=10)
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend(fontsize=10, loc="upper right", framealpha=0.92)
    plt.tight_layout()

    out_path = os.path.join(PLOTS_DIR, "qkd_wcp_vs_single_photon.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def plot_key_rate_vs_distance(dist_data):
    """
    Plots Secret Key Rate R vs. Distance for a horizontal ground-to-ground terrestrial link.
    """
    plt.figure(figsize=(9.5, 6), dpi=300)

    # 850 nm and 1550 nm (libRadtran)
    pts_850 = [d for d in dist_data if d["engine"] == "libRadtran" and d["wavelength_nm"] == 850.0]
    pts_1550 = [d for d in dist_data if d["engine"] == "libRadtran" and d["wavelength_nm"] == 1550.0]

    dists = [d["distance_km"] for d in pts_850]
    r_850 = [d["R_bb84_wcp_bps"] for d in pts_850]
    r_1550 = [d["R_bb84_wcp_bps"] for d in pts_1550]

    plt.plot(dists, r_1550, "s-", color="#d62728", linewidth=2.2, markersize=7, label="BB84 at 1550 nm (Telecom C-band)")
    plt.plot(dists, r_850, "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="BB84 at 850 nm (Near-IR)")

    plt.yscale("log")
    plt.title("Horizontal Terrestrial Free-Space QKD: Key Rate vs. Link Distance\nDecoy-State BB84 (Full Atmosphere: Rayleigh + Gas + Rural Aerosols)", fontsize=12, fontweight="bold", pad=12)
    plt.xlabel("Link Distance $L$ (km)", fontsize=11, fontweight="bold")
    plt.ylabel("Secret Key Rate $R$ (bps, log scale)", fontsize=11, fontweight="bold")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend(fontsize=10.5, loc="upper right", framealpha=0.92)
    plt.tight_layout()

    out_path = os.path.join(PLOTS_DIR, "qkd_rate_vs_horizontal_distance.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def generate_all_plots():
    zenith_data, dist_data = load_json_data()
    plot_key_rate_vs_zenith(zenith_data)
    plot_four_protocols_comparison(zenith_data)
    plot_wcp_vs_single_photon(zenith_data)
    plot_key_rate_vs_distance(dist_data)
    print("\nAll QKD plots successfully generated in:", PLOTS_DIR)

if __name__ == "__main__":
    generate_all_plots()
