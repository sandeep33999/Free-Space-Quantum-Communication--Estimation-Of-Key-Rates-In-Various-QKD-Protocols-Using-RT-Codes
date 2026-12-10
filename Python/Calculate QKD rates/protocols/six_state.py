#!/usr/bin/env python3
"""
Six-State Protocol Engine (Decoy-State WCP & Ideal Single-Photon Source).
Encodes quantum states in 3 Mutually Unbiased Bases (X, Y, Z).
Tolerates a higher critical QBER threshold (~12.6%) compared to BB84 (~11.0%).
"""

import os
import sys
import numpy as np

def binary_entropy(p: float) -> float:
    """
    Computes binary Shannon entropy H_2(p) = -p*log2(p) - (1-p)*log2(1-p).
    """
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-p * np.log2(p) - (1.0 - p) * np.log2(1.0 - p))

def six_state_privacy_bound(e: float) -> float:
    """
    Computes the fraction of privacy amplification required for the Six-State protocol:
      1 - e - (1 - e) * H_2( (e / 2) / (1 - e) )
    which yields the ~12.6% threshold.
    """
    if e <= 0.0:
        return 1.0
    if e >= 0.1261:
        return 0.0
    arg = (e / 2.0) / (1.0 - e)
    bound = 1.0 - e - (1.0 - e) * binary_entropy(arg)
    return max(0.0, float(bound))

def compute_six_state_key_rate(eta: float, params: dict, source_type: str = None) -> dict:
    """
    Calculates the secret key rate R (bits/pulse and bps) for the Six-State protocol.
    """
    stype = source_type or params.get("source_type", "decoy_wcp")
    f_rep = params["rep_rate_hz"]
    q = params.get("sifting_factor_six_state", 1.0 / 3.0)
    p_dark = params["p_dark"]
    e_opt = params["e_optical"]
    f_EC = params["f_EC"]
    e0 = 0.50

    # Background detection probability across the 2 detectors in the chosen basis
    Y0 = 2.0 * p_dark

    if stype == "single_photon":
        Q = Y0 + eta
        E = (e0 * Y0 + e_opt * eta) / Q if Q > 0 else e0

        privacy_term = six_state_privacy_bound(E)
        ec_term = f_EC * binary_entropy(E)
        r_pulse = q * Q * max(0.0, privacy_term - ec_term)
        r_bps = r_pulse * f_rep

        return {
            "protocol": "Six-State (Single-Photon)",
            "source_type": "single_photon",
            "eta": eta,
            "gain": Q,
            "QBER": E,
            "key_rate_per_pulse": max(0.0, r_pulse),
            "key_rate_bps": max(0.0, r_bps)
        }

    else:
        mu = params["mu_signal"]
        nu = params["nu_decoy"]

        # Signal state gain and error
        Q_mu = Y0 + 1.0 - np.exp(-eta * mu)
        E_mu_Q_mu = e0 * Y0 + e_opt * (1.0 - np.exp(-eta * mu))
        E_mu = E_mu_Q_mu / Q_mu if Q_mu > 0 else e0

        # Decoy state gain and error
        Q_nu = Y0 + 1.0 - np.exp(-eta * nu)
        E_nu_Q_nu = e0 * Y0 + e_opt * (1.0 - np.exp(-eta * nu))

        # Decoy-state estimation bounds
        denom = (mu * nu - nu ** 2)
        term1 = Q_nu * np.exp(nu)
        term2 = Q_mu * np.exp(mu) * ((nu ** 2) / (mu ** 2))
        term3 = ((mu ** 2 - nu ** 2) / (mu ** 2)) * Y0
        Y1_L = (mu / denom) * (term1 - term2 - term3)
        Y1_L = max(0.0, min(1.0, Y1_L))

        e1_U = (E_nu_Q_nu * np.exp(nu) - e0 * Y0) / (Y1_L * nu) if (Y1_L * nu) > 0 else e0
        e1_U = max(e_opt, min(0.5, e1_U))

        Q1_L = Y1_L * mu * np.exp(-mu)

        # Six-state secret key rate formula:
        # R >= q * [ Q1 * (1 - e1 - (1-e1)*H2( (e1/2)/(1-e1) )) - Q_mu * f_EC * H2(E_mu) ]
        privacy_amp = Q1_L * six_state_privacy_bound(e1_U)
        error_corr = Q_mu * f_EC * binary_entropy(E_mu)
        r_pulse = q * (privacy_amp - error_corr)
        r_pulse = max(0.0, r_pulse)
        r_bps = r_pulse * f_rep

        return {
            "protocol": "Six-State (Decoy-State WCP)",
            "source_type": "decoy_wcp",
            "eta": eta,
            "gain": Q_mu,
            "QBER": E_mu,
            "single_photon_yield": Y1_L,
            "single_photon_gain": Q1_L,
            "single_photon_error": e1_U,
            "key_rate_per_pulse": r_pulse,
            "key_rate_bps": r_bps
        }

if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from config import DEFAULT_QKD_PARAMS
    print("Testing Six-State Protocol Engine:")
    for test_loss_db in [10, 15, 20, 25, 30]:
        eta = 10.0 ** (-test_loss_db / 10.0)
        res_wcp = compute_six_state_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="decoy_wcp")
        res_sps = compute_six_state_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="single_photon")
        print(f"Loss {test_loss_db:2d} dB (eta={eta:.2e}): "
              f"WCP R={res_wcp['key_rate_bps']:10.1f} bps (QBER={res_wcp['QBER']*100:.2f}%) | "
              f"SPS R={res_sps['key_rate_bps']:10.1f} bps (QBER={res_sps['QBER']*100:.2f}%)")
