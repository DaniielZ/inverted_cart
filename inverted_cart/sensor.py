import numpy as np
from pathlib import Path
from inverted_cart.csv_reader import readTwoColumnCsv, joinErrors, SENSOR_HEADER

def generateSensorData(t,theta, fails=Path("output/sensor_data.csv")):
    # fixed time step requirement
    # arange(min, max, 0.01) leaves out the end point (gives 500 rows for 0-5 s instead of 501),
    # so count the steps and include max(t)
    n = int(round((max(t) - min(t)) / 0.01))
    tg = min(t) + 0.01 * np.arange(n + 1)
    theta = np.interp(tg, t, theta)           
    
    theta_noise = theta + 0.005 * np.random.randn(len(theta))

    with open(fails, "w") as f:
        f.write("time_s,tilt_angle_rad\n")
        for k in range(len(tg)):
            f.write(f"{tg[k]:.2f},{theta_noise[k]:.5f}\n")

    return tg, theta, theta_noise

STEP = 0.01      # sensor time step [s]
TOL = 1e-6       # tolerance, the file stores time rounded to 0.01


def validateSensorData(t, theta):
    """Checks the sensor data against the course specification:
    time_s strictly increasing with a fixed 0.01 s step and no gaps;
    tilt_angle_rad within -0.3...0.3; no empty (NaN) values.
    Returns (ok, msg); msg names every broken rule and its data row (counted from 1)."""
    errors = []

    if len(t) != len(theta):
        return False, "columns are not the same length"
    if len(t) < 2:
        return False, f"only {len(t)} data row(s), cannot check the time step"

    for k in range(len(t)):
        row = k + 1

        # 1. is there an empty value (NaN)?
        if np.isnan(t[k]) or np.isnan(theta[k]):
            errors.append(f"data row {row}: empty or NaN value")
            continue

        # 2. is the angle within -0.3 ... 0.3 ?
        if abs(theta[k]) > 0.3:
            errors.append(f"data row {row}: angle {theta[k]:.3f} rad is outside -0.3...0.3")

        # 3. time step check (compared with the previous row)
        if k > 0 and not np.isnan(t[k - 1]):
            step = t[k] - t[k - 1]
            if abs(step) < TOL:
                errors.append(f"data row {row}: time {t[k]:.2f} s is duplicated")
            elif step < 0:
                errors.append(f"data row {row}: time goes backwards ({t[k - 1]:.2f} -> {t[k]:.2f} s)")
            elif step > STEP + TOL:
                errors.append(f"data row {row}: gap in time ({t[k - 1]:.2f} -> {t[k]:.2f} s)")
            elif step < STEP - TOL:
                errors.append(f"data row {row}: time step {step:.4f} s is not 0.01 s")

    if errors:
        return False, joinErrors(errors)
    return True, "data is valid"


def readSensorData(path: Path):
    # checks the column names and 2 columns per row; empty/text cells -> NaN
    return readTwoColumnCsv(path, SENSOR_HEADER)
