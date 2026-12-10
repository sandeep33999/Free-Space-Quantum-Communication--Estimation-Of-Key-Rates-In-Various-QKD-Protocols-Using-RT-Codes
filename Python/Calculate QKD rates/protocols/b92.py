#!/usr/bin/env python3
"""
B92 Protocol Engine (2 Non-Orthogonal States).
Models Bennett (1992) protocol where Alice sends non-orthogonal states (|0>, |+>)
and Bob performs unambiguous state discrimination via projection onto orthogonal subspace.
Sensitive to channel loss and dark counts with a lower critical QBER threshold (~4.2%).
"""

import os
import sys
import numpy as np

def binary_entropy(p: float) -> float:
    """
    Computes binary Shannon entropy H_2(p).
    """
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-p * np.log2(p) - (1.0 - p) * np.log2(1.0 - p))

def compute_b92_key_rate(eta: float, params: dict, source_type: str = None) -> dict:
    """
    Calculates the secret key rate R for the B92 protocol.
    """
    stype = source_type or params.get("source_type", "decoy_wcp")
    f_rep = params["rep_rate_hz"]
    p_dark = params["p_dark"]
    e_opt = params["e_optical"]
    f_EC = params["f_EC"]
    e0 = 0.50

    # 2 detectors for Bob's measurements
    Y0 = 2.0 * p_dark

    # Unambiguous detection probability factor for |<0|+>|^2 = 1/2
    # In B92, valid conclusive detection probability per transmitted photon is (1 - |<0|+>|) / 2 ~ 0.1464
    b92_sift = 0.50 * (1.0 - 1.0 / np.sqrt(2.0))  # ~ 0.146447

    if stype == "single_photon":
        # Conclusive detection gain
        Q_conclusive = b92_sift * eta + Y0
        # Error in conclusive results
        E = (e_opt * b92_sift * eta + e0 * Y0) / Q_conclusive if Q_conclusive > 0 else e0

        # Critical QBER threshold for B92 is ~ 4.2%
        if E >= 0.0425:
            r_pulse = 0.0
        else:
            r_pulse = Q_conclusive * max(0.0, 1.0 - (1.0 + f_EC) * binary_entropy(E))
        r_bps = r_pulse * f_rep

        return {
            "protocol": "B92 (Single-Photon)",
            "source_type": "single_photon",
            "eta": eta,
            "gain": Q_conclusive,
            "QBER": E,
            "key_rate_per_pulse": max(0.0, r_pulse),
            "key_rate_bps": max(0.0, r_bps)
        }

    else:
        # Weak Coherent Pulse (WCP)
        mu = params["mu_signal"]
        
        # Conclusive click probability from Poisson pulse
        q_signal = 1.0 - np.exp(-b92_sift * eta * mu)
        Q_conclusive = q_signal + Y0
        E = (e_opt * q_signal + e0 * Y0) / Q_conclusive if Q_conclusive > 0 else e0

        # Single-photon component fraction
        p_single = mu * np.exp(-mu)
        
        if E >= 0.0425:
            r_pulse = 0.0
        else:
            # Privacy amplification against unambiguous state discrimination
            privacy_term = p_single * b92_sift * eta * (1.0 - binary_entropy(E / (1.0 - E) if E < 0.5 else 0.5))
            ec_term = Q_conclusive * f_EC * binary_entropy(E)
            r_pulse = max(0.0, privacy_term - ec_term)

        r_bps = r_pulse * f_rep

        return {
            "protocol": "B92 (Weak Coherent Pulse)",
            "source_type": "decoy_wcp",
            "eta": eta,
            "gain": Q_conclusive,
            "QBER": E,
            "key_rate_per_pulse": max(0.0, r_pulse),
            "key_rate_bps": max(0.0, r_bps)
        }

if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from config import DEFAULT_QKD_PARAMS
    print("Testing B92 Protocol Engine:")
    for test_loss_db in [10, 15, 20, 25, 30]:
        eta = 10.0 ** (-test_loss_db / 10.0)
        res_wcp = compute_b92_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="decoy_wcp")
        res_sps = compute_b92_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="single_photon")
        print(f"Loss {test_loss_db:2d} dB (eta={eta:.2e}): "
              f"WCP R={res_wcp['key_rate_bps']:10.1f} bps (QBER={res_wcp['QBER']*100:.2f}%) | "
              f"SPS R={res_sps['key_rate_bps']:10.1f} bps (QBER={res_sps['QBER']*100:.2f}%)")
