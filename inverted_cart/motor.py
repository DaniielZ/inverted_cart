import numpy as np
from scipy.interpolate import PchipInterpolator
from pathlib import Path

def validateMotorData(speed, torque):
    if len(speed) != len(torque) or len(speed) < 2:
        return False, "columns must be the same length, with at least 2 points"
    if np.any(np.isnan(speed)) or np.any(np.isnan(torque)):
        return False, "table contains an empty or invalid value"
    if len(np.unique(speed)) != len(speed):
        return False, "speed contains duplicates"
    if np.any(np.diff(speed) < 0):
        return False, "speed is not in increasing order"
    if np.any(speed < 0) or np.any(speed > 50):
        return False, "speed is outside 0-50 rad/s"
    if np.any(torque < 0):
        return False, "torque is negative"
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
    data = np.genfromtxt(path, delimiter=",", skip_header=1, ndmin=2)
    if data.shape[1] != 2:
        raise ValueError
    return data[:, 0], data[:, 1]