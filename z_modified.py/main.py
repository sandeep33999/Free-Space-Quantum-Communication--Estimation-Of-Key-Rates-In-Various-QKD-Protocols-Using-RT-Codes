# main.py
import csv
import numpy as np
import configure as cfg
from channel_model import FSOChannel
from protocols import BB84, SixState, B92, BBM92

def main():
    results = []
    
    # Expanding the zenith array to capture fine-grained distance profiles for plotting
    plot_zenith_angles = np.linspace(0, 70, 15) 
    
    # Condition 1: Rayleigh, Condition 2: Ray+Mol, Condition 3: Ray+Mol+Aer
    conditions = [1, 2, 3]
    softwares = ["ARTDECO", "libRadtran"]
    
    #The iteration pipeline
    protocols_to_run = [("BB84", BB84), ("SixState", SixState), ("B92", B92), ("BBM92", BBM92)]

    for sw in softwares:
        for condition in conditions:
            for wl in cfg.WAVELENGTHS:
                for zenith in plot_zenith_angles:
                    for src in ["SPS", "WCP"]:
                        
                        ch = FSOChannel(wavelength=wl, condition=condition, zenith_angle=zenith, software=sw)
                        dist = ch.calculate_distance()
                        
                        for proto_name, ProtoClass in protocols_to_run:
                            qkd_sys = ProtoClass(channel=ch, source_type=src)
                            
                            qber = qkd_sys.calculate_qber()
                            key_rate = qkd_sys.calculate_key_rate()
                            
                            results.append({
                                "Software": sw,
                                "Protocol": proto_name,
                                "Condition": condition,
                                "Wavelength_nm": wl,
                                "Zenith_deg": round(zenith, 2),
                                "Distance_km": round(dist, 2),
                                "Source": src,
                                "QBER": qber,
                                "Key_Rate_bit_per_pulse": key_rate
                            })
                        
    output_filename = "qkd_analysis_data.csv"
    with open(output_filename, 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=results[0].keys())
        dict_writer.writeheader()
        dict_writer.writerows(results)
        
    print(f"Simulation complete. Data saved to {output_filename}.")

if __name__ == "__main__":
    main()