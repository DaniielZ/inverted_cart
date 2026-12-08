from scipy.interpolate import PchipInterpolator


def limitMotor(u, xdot, r, speed, torque):
    omega = abs(xdot) / r
    if omega > speed[-1]:
        tauMax = 0.0                      # ārpus tabulas motors momentu nedod
    else:
        tauMax = float(PchipInterpolator(speed, torque)(omega))
    uMax = tauMax / r
    return max(-uMax, min(u, uMax))
