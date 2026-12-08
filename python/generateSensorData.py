import numpy as np
import matplotlib.pyplot as plt
from simulateMotorLimited import simulateMotorLimited, testModel


def nolasitMotor(fails="motor_data.csv"):
    """Nolasa motora tabulu"""
    dati = np.loadtxt(fails, delimiter=",", skiprows=1)
    return dati[:, 0], dati[:, 1]                    # ātrums, moments


def generateSensorData(speed, torque, fails="sensor_data.csv"):
    """Izveido sensora datu failu. Atgriež laiku, tīro un trokšņaino leņķi."""
    # 1. simulācija: uzdevuma pārbaudes modelis, θ(0) = 0.1 rad, 5 s
    t, y = simulateMotorLimited(30, 1.5, 0.1, 5, 0.05, speed, torque, model=testModel)

    # 2. risinātāja laika soļi nav vienādi, tāpēc pārrēķinām uz laikiem 0, 0.01, ... 5
    tg = np.arange(0, 5.0001, 0.01)                  # 501 laika moments
    theta = np.interp(tg, t, y[:, 2])                # tīrais leņķis (y 3. kolonna)

    # 3. mērījumu troksnis
    thetaNoisy = theta + 0.005 * np.random.randn(len(theta))

    # 4. ierakstām failā: 1. rinda nosaukumi, tālāk viena rinda katram laikam
    with open(fails, "w") as f:
        f.write("time_s,tilt_angle_rad\n")
        for k in range(len(tg)):
            f.write(f"{tg[k]:.2f},{thetaNoisy[k]:.5f}\n")

    return tg, theta, thetaNoisy


def zimetGrafiku(tg, theta, thetaNoisy):
    """Trokšņainais leņķis punktiem, tīrais kā līnija."""
    plt.figure(figsize=(8, 4))
    plt.plot(tg, thetaNoisy, ".", markersize=4, label="trokšņainais")
    plt.plot(tg, theta, linewidth=2, label="tīrais")
    plt.xlabel("t [s]")
    plt.ylabel("θ [rad]")
    plt.title("Sensora dati: tīrais un trokšņainais leņķis")
    plt.grid(True)
    plt.legend()


if __name__ == "__main__":
    speed, torque = nolasitMotor()
    tg, theta, thetaNoisy = generateSensorData(speed, torque)
    zimetGrafiku(tg, theta, thetaNoisy)
    plt.show()
