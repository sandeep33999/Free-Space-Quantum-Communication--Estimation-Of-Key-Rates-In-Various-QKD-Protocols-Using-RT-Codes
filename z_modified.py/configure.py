#System & Hardware Parameters

ZENITH_ANGLES = [0.0, 70.0] # degrees
WAVELENGTHS = [785.0, 1550.0] # nm
DETECTOR_EFFICIENCY = {785.0: 0.80, 1550.0: 0.65} # High efficiency for Si-SPADs and InGaAs
DARK_COUNT_PROB = 5e-8 # Standard dark count probability [Ref: Muskan et al. 2026]
ERROR_CORRECTION_INEFFICIENCY = 1.16 # Typical f(e) for modern LDPC
BASELINE_ERROR = 0.01 # 1% intrinsic optical misalignment (c)
WCP_MEAN_PHOTONS = 0.5 # Average photon number per pulse (mu)
SATELLITE_ALTITUDE = 500.0 # LEO altitude in km
EARTH_RADIUS = 6371.0 # km

# Realistic Downlink Optical Parameters
TX_APERTURE_RADIUS = 0.15 # 15 cm transmitter satellite aperture
RX_APERTURE_RADIUS = 0.50 # 50 cm receiver OGS aperture
INITIAL_BEAM_WAIST = 0.08 # 8 cm initial beam waist
POINTING_ERROR_RAD = 1.2e-6 # 1.2 microradians satellite jitter

# Background Noise Parameters (Night-time clear sky)
BACKGROUND_RADIANCE = 1.5e-6 # H_b in W/(m^2 sr nm)
AFOV = (100e-6)**2 # Angular field of view in sr (100 urad)
SPECTRAL_FILTER_WIDTH = 1.0 # B_f in nm
TIME_WINDOW = 1e-9 # Delta t in seconds (1 ns)

# Condition 1: Rayleigh, Condition 2: Ray+Mol, Condition 3: Ray+Mol+Aer

# ARTDECO Data: Using Direct Optical Depth (Tau)
TAU_DATA_ARTDECO = {
    785.0: {1: 0.022982, 2: 0.026211, 3: 0.132600},
    1550.0: {1: 0.001491, 2: 0.004909, 3: 0.038148}
}

# libRadtran Data: Using Direct Transmittance at Zenith
TRANS_DATA_LIBRADTRAN={
    785.0: {1: 0.977345, 2: 0.973577, 3: 0.875316},
    1550.0: {1: 0.998512, 2: 0.994187, 3: 0.961687}
}