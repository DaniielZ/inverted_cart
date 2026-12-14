import numpy as np
from scipy.interpolate import PchipInterpolator
from pathlib import Path
from inverted_cart.csv_reader import readTwoColumnCsv, joinErrors, MOTOR_HEADER

def validateMotorData(speed, torque):
    """Checks the motor table against the course specification:
    speed_rad_s strictly increasing, 0-50, no duplicates; torque_Nm 0-2.0;
    at least 5 data rows; no empty (NaN) values.
    Returns (ok, msg); msg names every broken rule and its data row (counted from 1)."""
    errors = []

    if len(speed) != len(torque):
        return False, "columns are not the same length"
    if len(speed) < 5:
        errors.append(f"only {len(speed)} data rows, at least 5 required")

    for k in range(len(speed)):
        row = k + 1
        w, tau = speed[k], torque[k]

        # 1. empty or invalid value
        if np.isnan(w) or np.isnan(tau):
            errors.append(f"data row {row}: empty or invalid value")
            continue

        # 2. speed 0-50 rad/s
        if w < 0 or w > 50:
            errors.append(f"data row {row}: speed {w:g} rad/s is outside 0-50")

        # 3. torque 0-2.0 N*m
        if tau < 0:
            errors.append(f"data row {row}: torque {tau:g} N·m is negative")
        elif tau > 2.0:
            errors.append(f"data row {row}: torque {tau:g} N·m is larger than 2.0")

        # 4. speed strictly increasing (compared with the previous row)
        if k > 0 and not np.isnan(speed[k - 1]):
            if w == speed[k - 1]:
                errors.append(f"data row {row}: speed {w:g} is duplicated (same as row {row - 1})")
            elif w < speed[k - 1]:
                errors.append(f"data row {row}: speed is not increasing ({speed[k - 1]:g} -> {w:g})")

    if errors:
        return False, joinErrors(errors)
    return True, "OK"


def limitMotor(u, xdot, r, speed, torque):
    omega = abs(xdot) / r
    if omega > speed[-1]:
        tau_max = 0.0              # beyond the table the motor gives no torque!
    else:
        tau_max = float(PchipInterpolator(speed, torque)(omega))
    u_max = tau_max / r
    return max(-u_max, min(u, u_max))

def readMotorData(path: Path):
    # checks the column names and 2 columns per row; empty/text cells -> NaN
    return readTwoColumnCsv(path, MOTOR_HEADER)
