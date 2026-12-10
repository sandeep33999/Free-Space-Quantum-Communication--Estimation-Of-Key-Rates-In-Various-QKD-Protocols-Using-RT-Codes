#!/usr/bin/env python3
"""
BB84 Protocol Engine (Decoy-State WCP & Ideal Single-Photon Source).
Implements the GLLP / Ma-Fung-Lo asymptotic security framework.
"""

import numpy as np

def binary_entropy(p: float) -> float:
    """
    Computes the binary Shannon entropy H_2(p) = -p*log2(p) - (1-p)*log2(1-p).
    """
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-p * np.log2(p) - (1.0 - p) * np.log2(1.0 - p))

def compute_bb84_key_rate(eta: float, params: dict, source_type: str = None) -> dict:
    """
    Calculates the secret key rate R (bits/pulse and bps) for the BB84 protocol
    given total detection efficiency eta.
    
    Supports:
      - "decoy_wcp": Weak Coherent Pulse source with vacuum + weak decoy state
      - "single_photon": Ideal deterministic Single-Photon Source (SPS)
    """
    stype = source_type or params.get("source_type", "decoy_wcp")
    f_rep = params["rep_rate_hz"]
    q = params.get("sifting_factor_bb84", 0.50)
    p_dark = params["p_dark"]
    e_opt = params["e_optical"]
    f_EC = params["f_EC"]
    e0 = 0.50  # Error rate of background/dark counts

    # Background count rate for 2 detectors (Z or X basis)
    Y0 = 2.0 * p_dark

    if stype == "single_photon":
        # -------------------------------------------------------------
        # Ideal Single-Photon Source (SPS)
        # -------------------------------------------------------------
        # Overall click probability per pulse
        Q = Y0 + eta
        # Overall error rate
        E = (e0 * Y0 + e_opt * eta) / Q if Q > 0 else e0

        # Secret key rate per pulse
        r_pulse = q * Q * max(0.0, 1.0 - (1.0 + f_EC) * binary_entropy(E))
        r_bps = r_pulse * f_rep

        return {
            "protocol": "BB84 (Single-Photon)",
            "source_type": "single_photon",
            "eta": eta,
            "gain": Q,
            "QBER": E,
            "single_photon_yield": eta,
            "single_photon_error": e_opt,
            "key_rate_per_pulse": max(0.0, r_pulse),
            "key_rate_bps": max(0.0, r_bps)
        }

    else:
        # -------------------------------------------------------------
        # Weak Coherent Pulse (WCP) with 3-State Decoy (Signal, Decoy, Vacuum)
        # -------------------------------------------------------------
        mu = params["mu_signal"]
        nu = params["nu_decoy"]

        # Signal state gain and error
        Q_mu = Y0 + 1.0 - np.exp(-eta * mu)
        E_mu_Q_mu = e0 * Y0 + e_opt * (1.0 - np.exp(-eta * mu))
        E_mu = E_mu_Q_mu / Q_mu if Q_mu > 0 else e0

        # Decoy state gain and error
        Q_nu = Y0 + 1.0 - np.exp(-eta * nu)
        E_nu_Q_nu = e0 * Y0 + e_opt * (1.0 - np.exp(-eta * nu))

        # Decoy-state estimation (Ma et al. 2005 analytical bounds)
        # Lower bound on single-photon yield Y_1
        denom = (mu * nu - nu ** 2)
        term1 = Q_nu * np.exp(nu)
        term2 = Q_mu * np.exp(mu) * ((nu ** 2) / (mu ** 2))
        term3 = ((mu ** 2 - nu ** 2) / (mu ** 2)) * Y0
        Y1_L = (mu / denom) * (term1 - term2 - term3)
        Y1_L = max(0.0, min(1.0, Y1_L))

        # Upper bound on single-photon error rate e_1
        e1_U = (E_nu_Q_nu * np.exp(nu) - e0 * Y0) / (Y1_L * nu) if (Y1_L * nu) > 0 else e0
        e1_U = max(e_opt, min(0.5, e1_U))

        # Single-photon gain
        Q1_L = Y1_L * mu * np.exp(-mu)

        # Secret key rate per pulse formula (GLLP security bound):
        # R >= q * [ Q1 * (1 - H2(e1)) - Q_mu * f_EC * H2(E_mu) ]
        privacy_amp = Q1_L * (1.0 - binary_entropy(e1_U))
        error_corr = Q_mu * f_EC * binary_entropy(E_mu)
        r_pulse = q * (privacy_amp - error_corr)
        r_pulse = max(0.0, r_pulse)
        r_bps = r_pulse * f_rep

        return {
            "protocol": "BB84 (Decoy-State WCP)",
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

def compute_bb84_paper(eta_total: float, p_stray: float, params: dict = None) -> dict:
    """
    Computes QBER and Secret Key Rate for BB84 strictly following the theoretical model
    in arXiv:2308.01036v4 (Section 5.1, Eq. 14-16 & Section 6.1, Eq. 25).
    
    Parameters:
      eta_total: Overall detection efficiency (eta_d * eta_channel)
      p_stray: Probability of stray background photon count per pulse
      params: Dict of parameters (defaults to PAPER_2308_PARAMS)
    """
    if params is None:
        import sys, os
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
        from config import PAPER_2308_PARAMS
        p = PAPER_2308_PARAMS
    else:
        p = params

    mu = p.get("mu", 0.10)
    p_dark = p.get("p_dark", 5.0e-8)
    c_depol = p.get("depol_error_c", 0.01)
    f_ec = p.get("f_EC", 1.16)
    f_rep = p.get("rep_rate_hz", 100e6)

    # Eq. (16): psignal = 1 - exp(-eta_d * eta * mu)
    p_sig = 1.0 - np.exp(-eta_total * mu)

    # Eq. (15): pclick = psignal + pdark + pstraycounts
    p_click = p_sig + p_dark + p_stray

    # Eq. (14): e84 = [c * psignal + 0.5 * (pdark + pstray)] / pclick
    if p_click > 0:
        e84 = (c_depol * p_sig + 0.5 * (p_dark + p_stray)) / p_click
    else:
        e84 = 0.5

    # Privacy amplification factor tau(e84): Eq. (25) & text
    # tau(e) = log2(1 + 4e - 4e^2) if e < 0.5 else 1.0
    if e84 < 0.5:
        tau_val = float(np.log2(1.0 + 4.0 * e84 - 4.0 * (e84 ** 2)))
    else:
        tau_val = 1.0

    # Binary Shannon entropy H_2(e84)
    # Notice: e log2(e) + (1-e) log2(1-e) = - H_2(e)
    h2_val = binary_entropy(e84)

    # Eq. (25): R = 0.5 * pclick * [ 1 - tau(e84) + f(e84)*(e84*log2(e84) + (1-e84)*log2(1-e84)) ]
    bracket = 1.0 - tau_val - f_ec * h2_val
    r_pulse = max(0.0, 0.5 * p_click * bracket)
    r_bps = r_pulse * f_rep

    return {
        "protocol": "BB84 (Paper 2308.01036)",
        "eta_total": eta_total,
        "p_signal": p_sig,
        "p_dark": p_dark,
        "p_stray": p_stray,
        "p_click": p_click,
        "QBER": e84,
        "tau": tau_val,
        "H2": h2_val,
        "bracket": bracket,
        "key_rate_per_pulse": r_pulse,
        "key_rate_bps": r_bps
    }

if __name__ == "__main__":
    import sys, os
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from config import DEFAULT_QKD_PARAMS, PAPER_2308_PARAMS
    print("Testing BB84 Engine:")
    for test_loss_db in [10, 15, 20, 25, 30]:
        eta = 10.0 ** (-test_loss_db / 10.0)
        res_wcp = compute_bb84_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="decoy_wcp")
        res_sps = compute_bb84_key_rate(eta, DEFAULT_QKD_PARAMS, source_type="single_photon")
        print(f"Loss {test_loss_db:2d} dB (eta={eta:.2e}): "
              f"WCP R={res_wcp['key_rate_bps']:10.1f} bps (QBER={res_wcp['QBER']*100:.2f}%) | "
              f"SPS R={res_sps['key_rate_bps']:10.1f} bps (QBER={res_sps['QBER']*100:.2f}%)")
