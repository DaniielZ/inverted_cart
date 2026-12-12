import numpy as np
from pathlib import Path

def generateSensorData(t,theta, fails=Path("output/sensor_data.csv")):
    # fixed time step requirement
    tg = np.arange(min(t),max(t), 0.01) 
    theta = np.interp(tg, t, theta)           
    
    theta_noise = theta + 0.005 * np.random.randn(len(theta))

    with open(fails, "w") as f:
        f.write("time_s,tilt_angle_rad\n")
        for k in range(len(tg)):
            f.write(f"{tg[k]:.2f},{theta_noise[k]:.5f}\n")

    return tg, theta, theta_noise

def validateSensorData(t, theta):
    for k in range(len(t)):
        row = k + 1                              
        # 1. is there an empty value (NaN)?
        if np.isnan(t[k]) or np.isnan(theta[k]):
            return False, f"NaN value, data row {row}"

        # 2. is the angle within -0.3 ... 0.3 ?
        if abs(theta[k]) > 0.3:
            return False, f"angle {theta[k]:.3f} is outside -0.3...0.3, data row {row}"

        # 3. time step check 
        if k > 0:
            step = t[k] - t[k - 1]                 
            if abs(step) < 1e-6:
                return False, f"duplicate time, data row {row}"
            if step < 0:
                return False, f"time goes backwards, data row {row}"
            if abs(step - 0.01) > 1e-6:
                return False, f"time step is not 0.01 s (gap), data row {row}"

    return True, "data is valid"

def readSensorData(path: Path):
    data = np.genfromtxt(path, delimiter=",", skip_header=1, ndmin=2)
    if data.shape[1] != 2:
        raise ValueError
    return data[:, 0], data[:, 1]