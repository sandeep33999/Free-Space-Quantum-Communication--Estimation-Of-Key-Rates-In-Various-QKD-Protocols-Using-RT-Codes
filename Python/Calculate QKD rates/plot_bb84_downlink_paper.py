#!/usr/bin/env python3
"""
Publication-Quality Plotting Script for Satellite Downlink BB84 Protocol
According to the Theoretical Model in arXiv:2308.01036v4.

Generates:
  1. Downlink QBER vs. Zenith Angle (libRadtran vs. ARTDECO for Night and Day).
  2. Secret Key Rate (bits/pulse) vs. Zenith Angle (libRadtran vs. ARTDECO for Night and Day).
  3. Comprehensive Dual-Axis Plot (Matching Figure 1b & 1c of arXiv:2308.01036v4).
"""

import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import RESULTS_DIR, PLOTS_DIR

def load_bb84_results():
    json_path = os.path.join(RESULTS_DIR, "bb84_downlink_paper_results.json")
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Results file not found: {json_path}")
    with open(json_path, "r") as f:
        data = json.load(f)
    return data

def plot_qber_downlink(data):
    """
    Plot 1: Downlink QBER vs. Zenith Angle (libRadtran vs. ARTDECO)
    """
    plt.figure(figsize=(9, 6), dpi=300)

    # Filter data
    lib_night = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "night"]
    art_night = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "night"]
    lib_day = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "day"]
    art_day = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "day"]

    thetas = [d["zenith_deg"] for d in lib_night]

    # Plot Night
    plt.plot(thetas, [d["QBER"] for d in lib_night], "o-", color="#1f77b4", linewidth=2.2, markersize=6,
             label="libRadtran (Night Downlink)")
    plt.plot(thetas, [d["QBER"] for d in art_night], "s--", color="#17becf", linewidth=1.8, markersize=5,
             label="ARTDECO (Night Downlink)")

    # Plot Day
    plt.plot(thetas, [d["QBER"] for d in lib_day], "d-", color="#d62728", linewidth=2.2, markersize=6,
             label="libRadtran (Day Downlink)")
    plt.plot(thetas, [d["QBER"] for d in art_day], "^--", color="#ff7f0e", linewidth=1.8, markersize=5,
             label="ARTDECO (Day Downlink)")

    # Reference points from arXiv:2308.01036v4
    # Night: 0 deg -> 0.0105, 55 deg -> 0.0125
    # Day: 0 deg -> 0.0111, 55 deg -> 0.0150
    plt.scatter([0.0, 55.0], [0.0105, 0.0125], color="black", marker="*", s=120, zorder=5,
                label="Paper Benchmark [2308.01036] (Night)")
    plt.scatter([0.0, 55.0], [0.0111, 0.0150], color="#8c564b", marker="X", s=90, zorder=5,
                label="Paper Benchmark [2308.01036] (Day)")

    plt.title("BB84 Protocol: Downlink Quantum Bit Error Rate (QBER) vs. Zenith Angle\n"
              "Comparison of libRadtran vs. ARTDECO Atmospheric Transmittance (LEO 500 km, $\\lambda = 785$ nm)",
              fontsize=11.5, fontweight="bold", pad=12)
    plt.xlabel("Zenith Angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
    plt.ylabel("Quantum Bit Error Rate (QBER)", fontsize=11, fontweight="bold")
    plt.xticks(thetas, [f"{int(t)}$^\\circ$" for t in thetas], fontsize=9.5)
    plt.ylim(0.009, 0.018)
    plt.grid(True, which="both", linestyle="--", alpha=0.55)
    plt.legend(fontsize=9, loc="upper left", framealpha=0.92)
    plt.tight_layout()

    out_path = os.path.join(PLOTS_DIR, "bb84_downlink_qber_comparison.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def plot_keyrate_downlink(data):
    """
    Plot 2: Downlink Secret Key Rate vs. Zenith Angle (libRadtran vs. ARTDECO)
    """
    plt.figure(figsize=(9, 6), dpi=300)

    lib_night = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "night"]
    art_night = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "night"]
    lib_day = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "day"]
    art_day = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "day"]

    thetas = [d["zenith_deg"] for d in lib_night]

    # Plot Night
    plt.plot(thetas, [d["key_rate_per_pulse"] for d in lib_night], "o-", color="#1f77b4", linewidth=2.2, markersize=6,
             label="libRadtran (Night Downlink)")
    plt.plot(thetas, [d["key_rate_per_pulse"] for d in art_night], "s--", color="#17becf", linewidth=1.8, markersize=5,
             label="ARTDECO (Night Downlink)")

    # Plot Day
    plt.plot(thetas, [d["key_rate_per_pulse"] for d in lib_day], "d-", color="#d62728", linewidth=2.2, markersize=6,
             label="libRadtran (Day Downlink)")
    plt.plot(thetas, [d["key_rate_per_pulse"] for d in art_day], "^--", color="#ff7f0e", linewidth=1.8, markersize=5,
             label="ARTDECO (Day Downlink)")

    # Reference values from paper:
    # Night: 0 deg -> 1.81e-3, 55 deg -> 3.72e-4
    # Day: 0 deg -> 1.80e-3, 55 deg -> 3.59e-4
    plt.scatter([0.0, 55.0], [1.81e-3, 3.72e-4], color="black", marker="*", s=120, zorder=5,
                label="Paper Benchmark [2308.01036] (Night)")
    plt.scatter([0.0, 55.0], [1.80e-3, 3.59e-4], color="#8c564b", marker="X", s=90, zorder=5,
                label="Paper Benchmark [2308.01036] (Day)")

    plt.yscale("log")
    plt.title("BB84 Protocol: Secret Key Rate vs. Zenith Angle\n"
              "Comparison of libRadtran vs. ARTDECO Atmospheric Transmittance (LEO 500 km, $\\lambda = 785$ nm)",
              fontsize=11.5, fontweight="bold", pad=12)
    plt.xlabel("Zenith Angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
    plt.ylabel("Secret Key Rate $R$ (bits per pulse, log scale)", fontsize=11, fontweight="bold")
    plt.xticks(thetas, [f"{int(t)}$^\\circ$" for t in thetas], fontsize=9.5)
    plt.grid(True, which="both", linestyle="--", alpha=0.55)
    plt.legend(fontsize=9, loc="lower left", framealpha=0.92)
    plt.tight_layout()

    out_path = os.path.join(PLOTS_DIR, "bb84_downlink_keyrate_comparison.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def plot_dual_axis_paper_replica(data):
    """
    Plot 3: Side-by-side replica of Figure 1(b) (Day) and Figure 1(c) (Night) from arXiv:2308.01036v4,
    incorporating both libRadtran and ARTDECO results on twin y-axes.
    """
    fig, (ax_day, ax_night) = plt.subplots(1, 2, figsize=(16, 6.5), dpi=300)

    # -------------------------------------------------------------
    # Panel (b): Downlink Day-Time
    # -------------------------------------------------------------
    lib_day = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "day"]
    art_day = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "day"]
    thetas = [d["zenith_deg"] for d in lib_day]

    ax_day_r = ax_day.twinx()

    # Left axis: QBER
    l1 = ax_day.plot(thetas, [d["QBER"] for d in lib_day], "o-", color="#1f77b4", linewidth=2.0, markersize=5,
                     label="QBER (libRadtran)")
    l2 = ax_day.plot(thetas, [d["QBER"] for d in art_day], "s--", color="#1f77b4", linewidth=1.5, markersize=4, alpha=0.8,
                     label="QBER (ARTDECO)")
    ax_day.scatter([0.0, 55.0], [0.0111, 0.0150], color="#1f77b4", marker="*", s=110, zorder=5, label="Paper QBER")

    # Right axis: Key Rate
    l3 = ax_day_r.plot(thetas, [d["key_rate_per_pulse"] for d in lib_day], "^-", color="#d62728", linewidth=2.0, markersize=5,
                       label="Key Rate (libRadtran)")
    l4 = ax_day_r.plot(thetas, [d["key_rate_per_pulse"] for d in art_day], "v--", color="#d62728", linewidth=1.5, markersize=4, alpha=0.8,
                       label="Key Rate (ARTDECO)")
    ax_day_r.scatter([0.0, 55.0], [1.80e-3, 3.59e-4], color="#d62728", marker="X", s=80, zorder=5, label="Paper Key Rate")

    ax_day_r.set_yscale("log")
    ax_day.set_xlabel("Zenith angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
    ax_day.set_ylabel("QBER", color="#1f77b4", fontsize=11, fontweight="bold")
    ax_day_r.set_ylabel("Keyrate (bits per pulse)", color="#d62728", fontsize=11, fontweight="bold")
    ax_day.tick_params(axis='y', labelcolor="#1f77b4")
    ax_day_r.tick_params(axis='y', labelcolor="#d62728")
    ax_day.set_ylim(0.009, 0.022)
    ax_day_r.set_ylim(1e-4, 2.5e-3)
    ax_day.set_xticks(thetas)
    ax_day.set_xticklabels([f"{int(t)}" for t in thetas])
    ax_day.grid(True, linestyle="--", alpha=0.5)
    ax_day.set_title("(b) Downlink (Day-Time)\n$H_b = 1.5\\times 10^{-3}$ W m$^{-2}$ sr$^{-1}$ nm$^{-1}$, $B_f = 0.2$ nm",
                     fontsize=11.5, fontweight="bold", pad=10)

    # Combined legend for Panel (b)
    lines_b = l1 + l2 + l3 + l4
    labels_b = [l.get_label() for l in lines_b]
    ax_day.legend(lines_b, labels_b, loc="center left", fontsize=8.5, framealpha=0.9)

    # -------------------------------------------------------------
    # Panel (c): Downlink Night-Time
    # -------------------------------------------------------------
    lib_night = [d for d in data if d["engine"] == "libRadtran" and d["regime"] == "night"]
    art_night = [d for d in data if d["engine"] == "ARTDECO" and d["regime"] == "night"]

    ax_night_r = ax_night.twinx()

    # Left axis: QBER
    l5 = ax_night.plot(thetas, [d["QBER"] for d in lib_night], "o-", color="#1f77b4", linewidth=2.0, markersize=5,
                       label="QBER (libRadtran)")
    l6 = ax_night.plot(thetas, [d["QBER"] for d in art_night], "s--", color="#1f77b4", linewidth=1.5, markersize=4, alpha=0.8,
                       label="QBER (ARTDECO)")
    ax_night.scatter([0.0, 55.0], [0.0105, 0.0125], color="#1f77b4", marker="*", s=110, zorder=5, label="Paper QBER")

    # Right axis: Key Rate
    l7 = ax_night_r.plot(thetas, [d["key_rate_per_pulse"] for d in lib_night], "^-", color="#d62728", linewidth=2.0, markersize=5,
                         label="Key Rate (libRadtran)")
    l8 = ax_night_r.plot(thetas, [d["key_rate_per_pulse"] for d in art_night], "v--", color="#d62728", linewidth=1.5, markersize=4, alpha=0.8,
                         label="Key Rate (ARTDECO)")
    ax_night_r.scatter([0.0, 55.0], [1.81e-3, 3.72e-4], color="#d62728", marker="X", s=80, zorder=5, label="Paper Key Rate")

    ax_night_r.set_yscale("log")
    ax_night.set_xlabel("Zenith angle $\\theta$ (degrees)", fontsize=11, fontweight="bold")
    ax_night.set_ylabel("QBER", color="#1f77b4", fontsize=11, fontweight="bold")
    ax_night_r.set_ylabel("Keyrate (bits per pulse)", color="#d62728", fontsize=11, fontweight="bold")
    ax_night.tick_params(axis='y', labelcolor="#1f77b4")
    ax_night_r.tick_params(axis='y', labelcolor="#d62728")
    ax_night.set_ylim(0.009, 0.018)
    ax_night_r.set_ylim(1e-4, 2.5e-3)
    ax_night.set_xticks(thetas)
    ax_night.set_xticklabels([f"{int(t)}" for t in thetas])
    ax_night.grid(True, linestyle="--", alpha=0.5)
    ax_night.set_title("(c) Downlink (Night-Time)\n$H_b = 1.5\\times 10^{-6}$ W m$^{-2}$ sr$^{-1}$ nm$^{-1}$, $B_f = 1.0$ nm",
                       fontsize=11.5, fontweight="bold", pad=10)

    # Combined legend for Panel (c)
    lines_c = l5 + l6 + l7 + l8
    labels_c = [l.get_label() for l in lines_c]
    ax_night.legend(lines_c, labels_c, loc="center left", fontsize=8.5, framealpha=0.9)

    plt.suptitle("BB84 Satellite Downlink: QBER and Key Rate vs. Zenith Angle [arXiv:2308.01036v4 Replica]\n"
                 "Evaluation of libRadtran vs. ARTDECO Atmospheric Transmittance ($H = 500$ km, $\\lambda = 785$ nm)",
                 fontsize=12.5, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.93])

    out_path = os.path.join(PLOTS_DIR, "bb84_downlink_paper_fig1_replica.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

def generate_all_bb84_plots():
    data = load_bb84_results()
    plot_qber_downlink(data)
    plot_keyrate_downlink(data)
    plot_dual_axis_paper_replica(data)
    print("\nAll BB84 downlink comparison plots successfully generated in:", PLOTS_DIR)

if __name__ == "__main__":
    generate_all_bb84_plots()
