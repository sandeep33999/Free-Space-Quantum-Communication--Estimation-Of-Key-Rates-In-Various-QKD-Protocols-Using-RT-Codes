# protocols.py
import numpy as np
import configure as cfg

def shannon_entropy(e):
    if e <= 0 or e >= 1:
        return 0
    return -e * np.log2(e) - (1 - e) * np.log2(1 - e)

class ProtocolQKD:
    def __init__(self, channel, source_type="SPS"):
        self.channel = channel
        self.source_type = source_type
        self.eta = self.channel.get_total_efficiency()
        self.p_dark = cfg.DARK_COUNT_PROB
        self.p_stray = self.channel.get_stray_count_prob()
        self.c = cfg.BASELINE_ERROR
        self.f_e = cfg.ERROR_CORRECTION_INEFFICIENCY
        
    def get_p_signal(self):
        if self.source_type == "SPS":
            return self.eta
        elif self.source_type == "WCP":
            mu = cfg.WCP_MEAN_PHOTONS
            return 1 - np.exp(-self.eta * mu)
            
    def get_p_click(self):
        return self.get_p_signal() + self.p_dark + self.p_stray

class BB84(ProtocolQKD):
    def __init__(self, channel, source_type="SPS"):
        super().__init__(channel, source_type)
        self.sifting_factor = 0.5
        self.qber_threshold = 0.11
        
    def calculate_qber(self):
        p_click = self.get_p_click()
        p_signal = self.get_p_signal()
        if p_click == 0: return 1.0
        error_counts = self.c * p_signal + 0.5 * (self.p_dark + self.p_stray)
        return error_counts / p_click
        
    def calculate_key_rate(self):
        qber = self.calculate_qber()
        p_click = self.get_p_click()
        
        if qber > self.qber_threshold:
            return 0.0
            
        if self.source_type == "SPS":
            h2_e = shannon_entropy(qber)
            rate = self.sifting_factor * p_click * (1 - h2_e - self.f_e * h2_e)
            return max(0.0, rate)
            
        elif self.source_type == "WCP":
            mu = cfg.WCP_MEAN_PHOTONS
            Y1 = self.eta + self.p_dark 
            Q1 = Y1 * mu * np.exp(-mu)
            e1 = (self.c * self.eta * mu * np.exp(-mu) + 0.5 * self.p_dark) / Q1 if Q1 > 0 else 0.5
            
            if e1 > self.qber_threshold:
                return 0.0
                
            h2_qber = shannon_entropy(qber)
            h2_e1 = shannon_entropy(e1)
            
            rate = self.sifting_factor * (Q1 * (1 - h2_e1) - p_click * self.f_e * h2_qber)
            return max(0.0, rate)

class SixState(BB84):
    def __init__(self, channel, source_type="SPS"):
        super().__init__(channel, source_type)
        self.sifting_factor = 1/3
        self.qber_threshold = 0.126

class B92(ProtocolQKD):
    def __init__(self, channel, source_type="SPS"):
        super().__init__(channel, source_type)
        self.sifting_factor = 0.25
        self.qber_threshold = 0.048 

    def calculate_qber(self):
        p_click = self.get_p_click()
        if p_click == 0: return 1.0
        p_signal = self.get_p_signal()
        # B92 error calculations modified for conclusive measurements
        error_counts = self.c * p_signal + 0.25 * (self.p_dark + self.p_stray)
        return error_counts / (p_click / 2.0) 
        
    def calculate_key_rate(self):
        qber = self.calculate_qber()
        p_click = self.get_p_click()
        
        if qber > self.qber_threshold:
            return 0.0
            
        if self.source_type == "SPS":
            h2_e = shannon_entropy(qber)
            rate = self.sifting_factor * p_click * (1 - h2_e - self.f_e * h2_e)
            return max(0.0, rate)
            
        elif self.source_type == "WCP":
            mu = cfg.WCP_MEAN_PHOTONS
            Y1 = self.eta + self.p_dark 
            Q1 = Y1 * mu * np.exp(-mu)
            
            e1 = (self.c * self.eta * mu * np.exp(-mu) + 0.25 * self.p_dark) / (Q1 / 2.0) if Q1 > 0 else 0.5
            
            if e1 > self.qber_threshold:
                return 0.0
                
            h2_qber = shannon_entropy(qber)
            h2_e1 = shannon_entropy(e1)
            
            rate = self.sifting_factor * (Q1 * (1 - h2_e1) - p_click * self.f_e * h2_qber)
            return max(0.0, rate)

class BBM92(ProtocolQKD):
    def __init__(self, channel, source_type="SPS"):
        # For BBM92, source_type represents the behavior of the Spontaneous Parametric Down-Conversion (SPDC)
        super().__init__(channel, source_type) 
        self.sifting_factor = 0.5
        self.qber_threshold = 0.11

    def calculate_qber(self):
        # Using channel efficiency as true coincidence probability for satellite-based source
        p_true = self.get_p_signal()
        p_false = 2 * self.p_dark 
        p_stray_coin = self.p_stray ** 2 
        
        p_coin = p_true + p_false + p_stray_coin
        if p_coin == 0: return 1.0
        
        error_counts = self.c * p_true + 0.5 * (p_false + p_stray_coin)
        return error_counts / p_coin
        
    def calculate_key_rate(self):
        qber = self.calculate_qber()
        
        p_true = self.get_p_signal()
        p_false = 2 * self.p_dark
        p_stray_coin = self.p_stray ** 2
        p_coin = p_true + p_false + p_stray_coin
        
        if qber > self.qber_threshold:
            return 0.0
            
        if self.source_type == "SPS":
            # Ideal entangled source
            h2_e = shannon_entropy(qber)
            rate = self.sifting_factor * p_coin * (1 - h2_e - self.f_e * h2_e)
            return max(0.0, rate)
            
        elif self.source_type == "WCP":
            # Evaluates BBM92 using practical SPDC characteristics with decoy-like constraints
            mu = cfg.WCP_MEAN_PHOTONS
            Y1 = self.eta + self.p_dark 
            Q1 = Y1 * mu * np.exp(-mu)
            
            e1 = (self.c * self.eta * mu * np.exp(-mu) + 0.5 * self.p_dark) / Q1 if Q1 > 0 else 0.5
            
            if e1 > self.qber_threshold:
                return 0.0
                
            h2_qber = shannon_entropy(qber)
            h2_e1 = shannon_entropy(e1)
            
            rate = self.sifting_factor * (Q1 * (1 - h2_e1) - p_coin * self.f_e * h2_qber)
            return max(0.0, rate)