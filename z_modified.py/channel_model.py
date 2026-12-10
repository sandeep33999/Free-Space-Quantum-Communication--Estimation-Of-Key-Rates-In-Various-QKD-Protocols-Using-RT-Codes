# channel_model.py
import numpy as np
import configure as cfg

class FSOChannel:
    def __init__(self, wavelength, condition, zenith_angle, software="ARTDECO"):
        self.wavelength = wavelength
        self.condition = condition
        self.zenith_angle = zenith_angle
        self.software = software
        self.eta_detector = cfg.DETECTOR_EFFICIENCY[self.wavelength]
        
    def calculate_distance(self):
        """Calculates slant-path distance in km based on LEO geometry."""
        theta_rad = np.radians(self.zenith_angle)
        Re = cfg.EARTH_RADIUS
        H = cfg.SATELLITE_ALTITUDE
        
        # Quadratic solution for slant path geometry
        term1 = (Re * np.cos(theta_rad))**2
        term2 = 2 * Re * H + H**2
        distance = np.sqrt(term1 + term2) - Re * np.cos(theta_rad)
        return distance

    def get_atmospheric_transmittance(self):
        """Calculates T_atm based on the chosen RT software."""
        theta_rad = np.radians(self.zenith_angle)
        if np.cos(theta_rad) <= 0.01:
            return 0.0
            
        sec_theta = 1.0 / np.cos(theta_rad)
        
        if self.software == "ARTDECO":
            tau_zenith = cfg.TAU_DATA_ARTDECO[self.wavelength][self.condition]
            return np.exp(-tau_zenith * sec_theta)
        elif self.software == "libRadtran":
            t_zenith = cfg.TRANS_DATA_LIBRADTRAN[self.wavelength][self.condition]
            return t_zenith ** sec_theta
        else:
            raise ValueError("Unsupported software selected.")
            
    def get_stray_count_prob(self):
        """Calculates stray counts dynamically based on wavelength and receiver optics."""
        h_planck = 6.626e-34 # J*s
        c_light = 3.0e8 # m/s
        wavelength_m = self.wavelength * 1e-9
        photon_energy = h_planck * c_light / wavelength_m
        
        # Power of background light (P_b)
        aperture_area = np.pi * (cfg.RX_APERTURE_RADIUS ** 2)
        power_bg = cfg.BACKGROUND_RADIANCE * cfg.AFOV * aperture_area * cfg.SPECTRAL_FILTER_WIDTH
        
        # N_down = (P_b / photon_energy) * time_window
        stray_counts_per_sec = power_bg / photon_energy
        p_stray = stray_counts_per_sec * cfg.TIME_WINDOW
        return p_stray
    
    def get_total_efficiency(self):
        """
        Combines atmospheric transmittance, fixed system loss (3dB), 
        realistic Gaussian beam diffraction, pointing jitter, and detector efficiency.
        """
        t_atm = self.get_atmospheric_transmittance()
        distance_km = self.calculate_distance()
        distance_m = distance_km * 1000.0
        
        # Realistic Gaussian Beam Diffraction Loss
        wavelength_m = self.wavelength * 1e-9
        w_0 = cfg.INITIAL_BEAM_WAIST
        r_r = cfg.RX_APERTURE_RADIUS
        
        # Rayleigh Range
        z_r = (np.pi * w_0**2) / wavelength_m
        
        # Beam waist at receiver distance w(L)
        w_L = w_0 * np.sqrt(1 + (distance_m / z_r)**2)
        
        # Fraction of power captured by the receiver aperture
        geometric_loss = 1.0 - np.exp(-2 * (r_r**2) / (w_L**2))
        
        # Pointing Error Loss (Gaussian jitter convolution)
        sigma_p = cfg.POINTING_ERROR_RAD
        pointing_loss = 1.0 / (1.0 + 2.0 * ((sigma_p * distance_m)**2) / (w_L**2))
        
        fixed_loss_linear = 10 ** (-3.0 / 10) # 3 dB fixed hardware loss
        eta_total = t_atm * geometric_loss * pointing_loss * fixed_loss_linear * self.eta_detector
        return eta_total