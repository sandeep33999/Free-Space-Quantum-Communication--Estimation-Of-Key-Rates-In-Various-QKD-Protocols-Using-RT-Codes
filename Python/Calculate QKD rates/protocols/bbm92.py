#!/usr/bin/env python3
"""
BBM92 / E91 Protocol Engine (Entanglement-Based QKD).
Models Bennett-Brassard-Mermin (1992) / Ekert (1991) protocol using polarization-entangled
photon pairs (|Phi+> = (|HH> + |VV>) / sqrt(2)).
Inherently robust against Photon Number Splitting (PNS) attacks at the source.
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

def compute_bbm92_key_rate(eta: float, params: dict, eta_alice: float = 0.85) -> dict:
    """
    Calculates the secret key rate R for the BBM92 / E91 protocol.
    eta: Total transmission efficiency to Bob (through atmospheric channel + receiver optics + detectors).
    eta_alice: Local detection efficiency at Alice's terminal (e.g. onboard satellite or local node).
    """
    pair_rate = params.get("pair_generation_rate", 10e6)  # 10 MHz pair source
    p_dark = params["p_dark"]
    f_EC = params["f_EC"]
    q = 0.50  # Basis sifting factor (Z and X bases)
    fidelity = params.get("source_fidelity", 0.985)
    e_source = 1.0 - fidelity  # Intrinsic state generation error ~ 1.5%
    e0 = 0.50

    # Probability of true correlated coincidence per pair
    p_coinc_true = eta_alice * eta

    # Accidental coincidences from detector dark counts (per time gate)
    # Alice dark count and Bob detection, or Bob dark count and Alice detection, or both dark
    p_accidental = 2.0 * p_dark * (eta_alice + eta) + 4.0 * (p_dark ** 2)

    # Total coincidence probability per pump cycle
    p_coinc_total = p_coinc_true + p_accidental

    # Coincidence QBER
    if p_coinc_total > 0:
        E_coinc = (e_source * p_coinc_true + e0 * p_accidental) / p_coinc_total
    else:
        E_coinc = e0

    # Secret key rate per generated pair
    if E_coinc >= 0.11:
        r_pair = 0.0
    else:
        fraction = 1.0 - (1.0 + f_EC) * binary_entropy(E_coinc)
        r_pair = q * p_coinc_total * max(0.0, fraction)

    # Secret key generation rate in bits per second (bps)
    r_bps = r_pair * pair_rate

    return {
        "protocol": "BBM92 / E91 (Entangled Pairs)",
        "source_type": "entangled_pairs",
        "eta_channel": eta,
        "eta_alice": eta_alice,
        "coincidence_prob": p_coinc_total,
        "QBER": E_coinc,
        "key_rate_per_pair": r_pair,
        "key_rate_bps": r_bps
    }

if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from config import DEFAULT_QKD_PARAMS
    print("Testing BBM92 / E91 Protocol Engine:")
    for test_loss_db in [10, 15, 20, 25, 30]:
        eta = 10.0 ** (-test_loss_db / 10.0)
        res = compute_bbm92_key_rate(eta, DEFAULT_QKD_PARAMS)
        print(f"Loss {test_loss_db:2d} dB (eta={eta:.2e}): "
              f"R={res['key_rate_bps']:10.1f} bps (QBER={res['QBER']*100:.2f}%) | "
              f"P_coinc={res['coincidence_prob']:.2e}")
