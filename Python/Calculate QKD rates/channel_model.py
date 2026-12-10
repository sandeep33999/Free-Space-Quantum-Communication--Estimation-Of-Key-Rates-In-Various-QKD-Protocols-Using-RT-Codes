#!/usr/bin/env python3
"""
Channel model for Free-Space Optical Quantum Key Distribution (FSO-QKD).
Couples Radiative Transfer atmospheric transmittance (libRadtran and ARTDECO)
with slant-path airmass, geometric beam diffraction, receiver optics, and detector efficiency.
"""

import os
import numpy as np
from config import RT_DATA_FILES, DEFAULT_QKD_PARAMS, PAPER_2308_PARAMS, QKD_WAVELENGTHS

class AtmosphericChannelModel:
    def __init__(self, params: dict = None):
        self.params = params or DEFAULT_QKD_PARAMS
        self._rt_data_cache = {}

    def load_rt_transmittance(self, engine: str, condition: str) -> dict:
        """
        Loads the computed overhead direct atmospheric transmittance T_atm(lambda, 0 deg)
        from libRadtran or ARTDECO parsed outputs.
        """
        cache_key = (engine, condition)
        if cache_key in self._rt_data_cache:
            return self._rt_data_cache[cache_key]

        filepath = RT_DATA_FILES[engine][condition]
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Radiative transfer output file not found: {filepath}")

        trans_dict = {}
        with open(filepath, "r") as f:
            for line in f:
                parts = line.strip().split()
                if parts and parts[0].replace(".", "").isdigit():
                    wl = float(parts[0])
                    t_dir = float(parts[2])
                    trans_dict[round(wl, 1)] = t_dir

        self._rt_data_cache[cache_key] = trans_dict
        return trans_dict

    def airmass(self, zenith_deg: float) -> float:
        """
        Computes the relative optical airmass M(theta) with spherical Earth curvature correction (Kasten-Young model).
        For theta = 0 deg, M = 1.0; for theta = 60 deg, M = 2.0; accurate up to theta = 85 deg.
        """
        theta = float(zenith_deg)
        if theta < 0.0:
            theta = 0.0
        if theta > 85.0:
            theta = 85.0
        # Kasten & Young (1989) formula
        m = 1.0 / (np.cos(np.radians(theta)) + 0.50572 * ((96.07995 - theta) ** -1.6364))
        return float(m)

    def slant_range_km(self, zenith_deg: float, altitude_km: float = 500.0) -> float:
        """
        Computes slant distance L(theta) from ground receiver to a LEO satellite at given altitude,
        accounting for spherical Earth curvature (Earth radius R_E = 6371 km).
        """
        R_E = 6371.0  # Earth radius in km
        H = altitude_km
        theta_rad = np.radians(zenith_deg)
        # Spherical triangle law of cosines
        slant_km = np.sqrt((R_E * np.cos(theta_rad)) ** 2 + 2.0 * R_E * H + H ** 2) - R_E * np.cos(theta_rad)
        return float(slant_km)

    def geometric_efficiency(self, distance_km: float) -> float:
        """
        Computes the geometric beam collection efficiency by the receiver telescope.
        Models Gaussian beam spreading: w(L) = sqrt(w_0^2 + (theta_div * L / 2)^2).
        """
        d_tx = self.params["transmitter_diameter_m"]
        d_rx = self.params["receiver_diameter_m"]
        theta_div = self.params["beam_divergence_rad"]

        w_0 = d_tx / 2.0
        r_rx = d_rx / 2.0
        distance_m = distance_km * 1000.0

        # Beam radius at receiver distance
        w_L = np.sqrt(w_0 ** 2 + (theta_div * distance_m / 2.0) ** 2)
        
        # Fraction of power collected by circular aperture of radius r_rx
        # eta_geom = 1 - exp(-2 * (r_rx / w_L)^2)
        ratio = r_rx / w_L
        eta_geom = 1.0 - np.exp(-2.0 * (ratio ** 2))
        return float(np.clip(eta_geom, 1e-12, 1.0))

    def compute_total_transmission(self, wavelength_nm: float, zenith_deg: float,
                                   engine: str = "libRadtran",
                                   condition: str = "rayleigh_molecular_aerosols") -> dict:
        """
        Computes the complete end-to-end channel transmission efficiency:
          eta_total = T_atm(lambda, theta) * eta_geom(L(theta)) * eta_rx * eta_det(lambda)
        """
        wl = round(float(wavelength_nm), 1)
        rt_table = self.load_rt_transmittance(engine, condition)
        if wl not in rt_table:
            raise KeyError(f"Wavelength {wl} nm not available in {engine} table. Available: {list(rt_table.keys())}")

        # 1. Atmospheric transmission along slant path
        t_zenith = rt_table[wl]
        m = self.airmass(zenith_deg)
        t_atm = t_zenith ** m

        # 2. Slant distance and geometric collection efficiency
        h_sat = self.params["satellite_altitude_km"]
        distance_km = self.slant_range_km(zenith_deg, altitude_km=h_sat)
        eta_geom = self.geometric_efficiency(distance_km)

        # 3. Optical hardware and detector efficiency
        eta_rx = self.params["eta_receiver_optics"]
        eta_det = self.params["eta_det"].get(wl, 0.65)

        # Total detection efficiency
        eta_total = t_atm * eta_geom * eta_rx * eta_det
        loss_db = -10.0 * np.log10(eta_total) if eta_total > 0 else float("inf")

        return {
            "wavelength_nm": wl,
            "zenith_deg": zenith_deg,
            "distance_km": distance_km,
            "airmass": m,
            "T_atm_zenith": t_zenith,
            "T_atm_slant": t_atm,
            "eta_geom": eta_geom,
            "eta_rx": eta_rx,
            "eta_det": eta_det,
            "eta_total": eta_total,
            "loss_db": loss_db
        }

    def compute_horizontal_transmission(self, wavelength_nm: float, distance_km: float,
                                        engine: str = "libRadtran",
                                        condition: str = "rayleigh_molecular_aerosols",
                                        h_scale_km: float = 8.0) -> dict:
        """
        Computes total transmission efficiency for a horizontal ground-to-ground link of distance L:
          T_atm(L) = exp(- (tau_zenith / H_scale) * L)
        """
        wl = round(float(wavelength_nm), 1)
        rt_table = self.load_rt_transmittance(engine, condition)
        t_zenith = rt_table[wl]
        tau_zenith = -np.log(t_zenith) if t_zenith > 0 else 10.0

        # Atmospheric extinction coefficient at surface level
        alpha_surf = tau_zenith / h_scale_km  # per km
        t_atm = float(np.exp(-alpha_surf * distance_km))

        eta_geom = self.geometric_efficiency(distance_km)
        eta_rx = self.params["eta_receiver_optics"]
        eta_det = self.params["eta_det"].get(wl, 0.65)

        eta_total = t_atm * eta_geom * eta_rx * eta_det
        loss_db = -10.0 * np.log10(eta_total) if eta_total > 0 else float("inf")

        return {
            "wavelength_nm": wl,
            "distance_km": distance_km,
            "T_atm": t_atm,
            "eta_geom": eta_geom,
            "eta_total": eta_total,
            "loss_db": loss_db
        }

    def compute_paper_downlink_channel(self, zenith_deg: float,
                                       engine: str = "libRadtran",
                                       condition: str = "rayleigh_molecular_aerosols",
                                       params: dict = None) -> dict:
        """
        Computes satellite downlink channel metrics according to arXiv:2308.01036v4 (Section 3).
        Incorporates:
          1. Rayleigh-Sommerfeld diffraction / circular beam propagation: w_d(d)
          2. 2D Gaussian pointing error convolution: w_eff = sqrt(w_d^2 + 4 * (sigma_p * d)^2)
          3. Receiver circular aperture collection: P / P0 = 1 - exp(-2 * a^2 / w_eff^2)
          4. Radiative transfer slant atmospheric transmittance T_atm(theta) from libRadtran or ARTDECO
          5. 3 dB fixed optical component loss (polarization analyzer, optics, telescope coupling)
          6. Detector efficiency eta_d
        """
        p = params or PAPER_2308_PARAMS
        wl = round(float(p["wavelength_nm"]), 1)
        lam = wl * 1e-9

        # Atmospheric transmittance
        rt_table = self.load_rt_transmittance(engine, condition)
        t_zenith = rt_table[wl]
        m = self.airmass(zenith_deg)
        t_atm = t_zenith ** m

        # Geometry
        H_sat = p["satellite_altitude_km"] * 1000.0
        R_E = 6371.0 * 1000.0
        theta_rad = np.radians(zenith_deg)
        d = np.sqrt((R_E * np.cos(theta_rad)) ** 2 + 2.0 * R_E * H_sat + H_sat ** 2) - R_E * np.cos(theta_rad)

        # Beam propagation & pointing error
        r_T = p["transmitter_radius_m"]
        a = p["receiver_radius_m"]
        sigma_p = p["pointing_error_rad"]

        w0 = r_T
        z_R = np.pi * (w0 ** 2) / lam
        w_d = w0 * np.sqrt(1.0 + (d / z_R) ** 2)
        sigma_r = sigma_p * d
        w_eff = np.sqrt(w_d ** 2 + 4.0 * (sigma_r ** 2))

        # Power ratio collected by circular aperture of radius a
        ratio_p = 1.0 - np.exp(-2.0 * (a ** 2) / (w_eff ** 2))

        # Fixed 3 dB optical loss
        fixed_loss_factor = 10.0 ** (-p["fixed_optical_loss_db"] / 10.0)

        # Channel transmittance (excluding detector)
        eta_channel = t_atm * ratio_p * fixed_loss_factor

        # Total detection efficiency (including detector)
        eta_det = p["eta_det"]
        eta_total = eta_det * eta_channel
        loss_db = -10.0 * np.log10(eta_total) if eta_total > 0 else float("inf")

        return {
            "engine": engine,
            "condition": condition,
            "wavelength_nm": wl,
            "zenith_deg": zenith_deg,
            "slant_distance_km": d / 1000.0,
            "airmass": m,
            "T_atm_zenith": t_zenith,
            "T_atm_slant": t_atm,
            "w_diffraction_m": w_d,
            "w_eff_m": w_eff,
            "P_ratio": ratio_p,
            "eta_channel": eta_channel,
            "eta_det": eta_det,
            "eta_total": eta_total,
            "loss_db": loss_db
        }

    def compute_paper_stray_counts(self, regime: str = "night", params: dict = None) -> float:
        """
        Computes the effective detected background stray count probability per pulse
        according to arXiv:2308.01036v4 (Section 4, Eq. 12-13).
        """
        p = params or PAPER_2308_PARAMS
        cfg = p[regime]
        lam = p["wavelength_nm"] * 1e-9
        h_planck = 6.62607015e-34
        c_light = 299792458.0
        h_nu = h_planck * (c_light / lam)

        H_b = cfg["H_b"]
        B_f = cfg["B_f_nm"]
        omega_fov = cfg["omega_fov_sr"]
        a = p["receiver_radius_m"]
        A_rx = np.pi * (a ** 2)
        dt = p["time_gate_ns"] * 1e-9

        # Eq. (13): N_down = (H_b / h_nu) * omega_fov * pi * a^2 * B_f * dt
        N_down = (H_b / h_nu) * omega_fov * A_rx * B_f * dt
        p_stray = cfg["stray_efficiency"] * N_down
        return float(p_stray)


if __name__ == "__main__":
    channel = AtmosphericChannelModel()
    print("Testing AtmosphericChannelModel (Satellite Downlink, 785 nm):")
    for theta in [0.0, 30.0, 60.0, 75.0]:
        res_lib = channel.compute_total_transmission(785.0, theta, engine="libRadtran")
        res_art = channel.compute_total_transmission(785.0, theta, engine="ARTDECO")
        print(f"Zenith {theta:4.1f} deg (L={res_lib['distance_km']:5.1f} km): "
              f"libRadtran T_atm={res_lib['T_atm_slant']:.4f}, eta_tot={res_lib['eta_total']:.4e} ({res_lib['loss_db']:.2f} dB) | "
              f"ARTDECO T_atm={res_art['T_atm_slant']:.4f}, eta_tot={res_art['eta_total']:.4e} ({res_art['loss_db']:.2f} dB)")
