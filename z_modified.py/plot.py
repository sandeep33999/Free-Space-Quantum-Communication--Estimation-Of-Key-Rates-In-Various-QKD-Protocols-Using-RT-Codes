import os
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.ticker import (
    FormatStrFormatter,
    MaxNLocator,
    LogLocator,
    FuncFormatter
)

# ============================================================
# 1. CONFIGURATION
# ============================================================

CSV_FILE = "/home/sandeep/Music/pp/qkd_analysis_data.csv"

OUTPUT_DIR_COMBINED = (
    "/home/sandeep/Music/pp/z_modified.py/graphs"
)

os.makedirs(OUTPUT_DIR_COMBINED, exist_ok=True)

SAVE_DPI = 300

CONDITIONS = {
    1: "Rayleigh",
    2: "Rayleigh + Molecular (Ray + Mol)",
    3: "Rayleigh + Molecular + Aerosol (Ray + Mol + Aer)",
}

# ============================================================
# 2. LOAD AND CLEAN CSV
# ============================================================

df = pd.read_csv(CSV_FILE)


def clean_column_name(name):
    name = str(name).strip()
    name = name.replace("*", "")
    name = name.replace(",", "")
    name = re.sub(r"[^a-zA-Z0-9_]", "", name)
    return name.lower()


ALIASES = {
    "software": "Software",
    "protocol": "Protocol",
    "condition": "Condition",
    "wavelengthnm": "Wavelength_nm",
    "zenithdeg": "Zenith_deg",
    "distancekm": "Distance_km",
    "source": "Source",
    "qber": "QBER",
    "keyratebitperpulse": "Key_Rate_bit_per_pulse",
    "keyrateperpulse": "Key_Rate_bit_per_pulse",
}

rename_map = {}

for column in df.columns:
    cleaned = clean_column_name(column)

    if cleaned in ALIASES:
        rename_map[column] = ALIASES[cleaned]

df = df.rename(columns=rename_map)

required = [
    "Software",
    "Protocol",
    "Condition",
    "Wavelength_nm",
    "Zenith_deg",
    "Source",
    "QBER",
    "Key_Rate_bit_per_pulse",
]

missing_columns = [col for col in required if col not in df.columns]

if missing_columns:
    raise ValueError(
        f"Missing required CSV columns: {missing_columns}\n"
        f"Available columns: {df.columns.tolist()}"
    )

# Convert numeric columns
numeric_columns = [
    "Condition",
    "Wavelength_nm",
    "Zenith_deg",
    "QBER",
    "Key_Rate_bit_per_pulse",
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Clean text columns
df["Source"] = df["Source"].astype(str).str.strip().str.upper()
df["Protocol"] = df["Protocol"].astype(str).str.strip()
df["Software"] = df["Software"].astype(str).str.strip()

# Remove invalid data
df = df.dropna(subset=required)

# Logarithmic key-rate axis requires positive values
df = df[df["Key_Rate_bit_per_pulse"] > 0]

df = df.sort_values("Zenith_deg")

# ============================================================
# 3. GLOBAL PLOTTING STYLE
# ============================================================

plt.rcParams.update({
    # Font
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Serif"],
    "font.size": 13,
    "font.weight": "bold",

    # Axis labels
    "axes.labelsize": 17,
    "axes.labelweight": "bold",

    # Titles
    "axes.titlesize": 15,
    "axes.titleweight": "bold",

    # Tick labels
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,

    # Legend
    "legend.fontsize": 11,

    # Curves
    "lines.linewidth": 2.8,
    "lines.markersize": 7,

    # Figure and export
    "figure.dpi": 150,
    "savefig.dpi": SAVE_DPI,
    "savefig.bbox": "tight",

    # Thicker plot frames
    "axes.linewidth": 1.6,

    # Mathematical notation
    "mathtext.fontset": "stix",
})

# ============================================================
# 4. CURVE STYLES
# ============================================================

SOURCE_STYLES = {
    "SPS": {"linestyle": "--"},
    "WCP": {"linestyle": "-"},
}

SOFTWARE_MARKERS = {
    "ARTDECO": "o",
    "LIBRADTRAN": "s",
}

# Colours
COLOR_QBER = "#f50101"
COLOR_RATE = "#000080"

# ============================================================
# 5. KEY-RATE TICK FORMATTER
# ============================================================

def format_keyrate(value, position):
    """Format logarithmic ticks as powers of ten."""

    if value <= 0:
        return ""

    exponent = int(np.floor(np.log10(value)))
    coefficient = value / (10.0 ** exponent)

    if np.isclose(coefficient, 1.0):
        return rf"$10^{{{exponent}}}$"

    return rf"${coefficient:g}\times10^{{{exponent}}}$"


# ============================================================
# 6. GENERATE COMPARATIVE PLOTS
# ============================================================

protocols = sorted(df["Protocol"].unique())
wavelengths = sorted(df["Wavelength_nm"].unique())
conditions = sorted(df["Condition"].unique())

softwares_available = ["ARTDECO", "libRadtran"]

for protocol in protocols:
    for wavelength in wavelengths:
        for condition in conditions:

            condition_name = CONDITIONS.get(
                int(condition),
                f"Condition {condition}"
            )

            # ------------------------------------------------
            # Create vertically stacked subplots
            # ------------------------------------------------

            fig, (ax_top, ax_bot) = plt.subplots(
                2,
                1,
                figsize=(9.5, 10.5),
                sharex=True
            )

            axes = [ax_top, ax_bot]
            plotted_any = False

            # ------------------------------------------------
            # Plot ARTDECO and libRadtran
            # ------------------------------------------------

            for software, ax_left in zip(
                softwares_available,
                axes
            ):

                subset = df[
                    (df["Protocol"] == protocol)
                    & (df["Wavelength_nm"] == wavelength)
                    & (df["Condition"] == condition)
                    & (
                        df["Software"].str.upper()
                        == software.upper()
                    )
                ].copy()

                if subset.empty:
                    ax_left.text(
                        0.5,
                        0.5,
                        f"No data for {software}",
                        ha="center",
                        va="center",
                        transform=ax_left.transAxes,
                        fontsize=13,
                        fontweight="bold"
                    )
                    continue

                plotted_any = True

                # ============================================
                # LEFT Y-AXIS: QBER (LINEAR SCALE)
                # ============================================

                ax_left.set_ylabel(
                    "QBER",
                    color=COLOR_QBER,
                    fontsize=17,
                    fontweight="bold",
                    labelpad=10
                )

                ax_left.set_yscale("linear")

                ax_left.yaxis.set_major_formatter(
                    FormatStrFormatter("%.3f")
                )

                ax_left.yaxis.set_major_locator(
                    MaxNLocator(nbins=6)
                )

                ax_left.tick_params(
                    axis="y",
                    which="major",
                    labelcolor=COLOR_QBER,
                    labelsize=13,
                    width=1.4,
                    length=5
                )

                # ============================================
                # RIGHT Y-AXIS: KEY RATE (LOG SCALE)
                # ============================================

                ax_right = ax_left.twinx()

                ax_right.set_ylabel(
                    "Key rate (bits/pulse)",
                    color=COLOR_RATE,
                    fontsize=17,
                    fontweight="bold",
                    labelpad=12
                )

                ax_right.set_yscale("log")

                ax_right.yaxis.set_major_locator(
                    LogLocator(
                        base=10,
                        subs=(1.0, 2.0, 5.0),
                        numticks=8
                    )
                )

                ax_right.yaxis.set_major_formatter(
                    FuncFormatter(format_keyrate)
                )

                # Hide minor tick labels
                ax_right.tick_params(
                    axis="y",
                    which="minor",
                    labelright=False,
                    labelleft=False
                )

                ax_right.tick_params(
                    axis="y",
                    which="major",
                    labelcolor=COLOR_RATE,
                    labelsize=12,
                    length=5,
                    width=1.3
                )

                # ============================================
                # SOFTWARE NAME INSIDE THE PLOT FRAME
                # ============================================

                software_label = (
                    "libRadtran"
                    if software.upper() == "LIBRADTRAN"
                    else "ARTDECO"
                )

                ax_left.text(
                    0.015,
                    1.015,
                    f"Software: {software_label}",
                    transform=ax_left.transAxes,
                    ha="left",
                    va="bottom",
                    fontsize=14,
                    fontweight="bold",
                    clip_on=False
                )

                # ============================================
                # PLOT SPS AND WCP
                # ============================================

                marker_type = SOFTWARE_MARKERS.get(
                    software.upper(),
                    "o"
                )

                for source in ["SPS", "WCP"]:

                    data = subset[
                        subset["Source"] == source
                    ].sort_values("Zenith_deg")

                    if data.empty:
                        continue

                    style = SOURCE_STYLES[source]

                    # ----------------------------------------
                    # QBER curves
                    # ----------------------------------------

                    ax_left.plot(
                        data["Zenith_deg"],
                        data["QBER"],
                        color=COLOR_QBER,
                        linestyle=style["linestyle"],
                        marker=marker_type,
                        markersize=7,
                        markeredgewidth=0.8,
                        linewidth=2.8,
                        label=f"{source} QBER",
                        zorder=3
                    )

                    # ----------------------------------------
                    # Key-rate curves
                    # ----------------------------------------

                    ax_right.plot(
                        data["Zenith_deg"],
                        data["Key_Rate_bit_per_pulse"],
                        color=COLOR_RATE,
                        linestyle=style["linestyle"],
                        marker=marker_type,
                        markersize=7,
                        markeredgewidth=0.8,
                        linewidth=2.8,
                        label=f"{source} Key Rate",
                        zorder=3
                    )

                # ============================================
                # BOLD TICK LABELS
                # ============================================

                for label in (
                    ax_left.get_xticklabels()
                    + ax_left.get_yticklabels()
                    + ax_right.get_yticklabels()
                ):
                    label.set_fontfamily("Liberation Serif")
                    label.set_fontweight("bold")

                # ============================================
                # THICKER FRAME / SPINES
                # ============================================

                for spine in ax_left.spines.values():
                    spine.set_linewidth(1.6)

                # Keep right-axis frame consistent
                ax_right.spines["right"].set_linewidth(1.6)

                # Avoid duplicate left/top/bottom borders
                ax_right.spines["left"].set_visible(False)
                ax_right.spines["top"].set_visible(False)
                ax_right.spines["bottom"].set_visible(False)

                # No grid
                ax_left.grid(False)
                ax_right.grid(False)

                # ============================================
                # MERGED LEGEND
                # ============================================

                lines_left, labels_left = (
                    ax_left.get_legend_handles_labels()
                )

                lines_right, labels_right = (
                    ax_right.get_legend_handles_labels()
                )

                ax_left.legend(
                    lines_left + lines_right,
                    labels_left + labels_right,
                    loc="upper right",
                    frameon=True,
                    framealpha=0.9,
                    edgecolor="0.75",
                    fancybox=True,
                    borderpad=0.6,
                    handlelength=2.2,
                    markerscale=1.1,
                    prop={
                        "family": "Liberation Serif",
                        "size": 11,
                        "weight": "bold"
                    }
                )

            # ------------------------------------------------
            # Skip if neither software has data
            # ------------------------------------------------

            if not plotted_any:
                plt.close(fig)
                continue

            # =================================================
            # 7. X-AXIS CONFIGURATION
            # =================================================

            ax_bot.set_xlabel(
                "Zenith angle (degrees)",
                fontsize=17,
                fontweight="bold",
                labelpad=7
            )

            ax_bot.xaxis.set_major_locator(
                MaxNLocator(integer=True, nbins=8)
            )

            # Bold x-axis tick values on both panels
            for ax in axes:
                ax.tick_params(
                    axis="x",
                    which="major",
                    labelsize=13,
                    width=1.4,
                    length=5
                )

                for label in ax.get_xticklabels():
                    label.set_fontfamily("Liberation Serif")
                    label.set_fontweight("bold")

            # =================================================
            # 8. MAIN TITLE AND SPACING
            # =================================================

            fig.suptitle(
                f"{protocol} | {wavelength:.0f} nm | "
                f"{condition_name}\n"
                "Comparative Software Evaluations",
                fontsize=17,
                fontweight="bold",
                fontfamily="Liberation Serif",
                y=0.975,
                linespacing=1.05
            )

            # Reduce gap between title and first graph.
            # Adjust margins and subplot spacing.
            fig.subplots_adjust(
                left=0.13,
                right=0.88,
                bottom=0.10,
                top=0.89,
                hspace=0.16
            )

            # =================================================
            # 9. SAVE FIGURE
            # =================================================

            filename = (
                f"{protocol}_{int(wavelength)}nm_"
                f"Condition{int(condition)}_"
                "software_comparison.png"
            )

            # Remove characters unsuitable for filenames
            filename = re.sub(
                r'[<>:"/\\|?*]',
                "_",
                filename
            )

            filepath = os.path.join(
                OUTPUT_DIR_COMBINED,
                filename
            )

            fig.savefig(
                filepath,
                dpi=SAVE_DPI,
                bbox_inches="tight",
                facecolor="white"
            )

            plt.show()
            plt.close(fig)

            print("Saved:", filepath)

print("\nAll comparative plots generated successfully.")
