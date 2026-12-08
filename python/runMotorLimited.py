import glob
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator, CubicSpline
from validateMotorData import validateMotorData
from limitMotor import limitMotor
from simulateMotorLimited import simulateMotorLimited, myModel, testModel


def readCsv(path):
    # tukša šūna vai teksts -> NaN, lai to noķer validateMotorData
    data = np.genfromtxt(path, delimiter=",", skip_header=1, ndmin=2)
    if data.shape[1] != 2:
        raise ValueError
    return data[:, 0], data[:, 1]


# ---------- 1. Datu pārbaude ----------
print("1. DATU PĀRBAUDE")
for path in ["motor_data.csv"] + sorted(glob.glob("bojati_faili/*.csv")):
    try:
        ok, msg = validateMotorData(*readCsv(path))
    except ValueError:
        msg = "failu nevar nolasīt: katrā rindā jābūt 2 kolonnām"
    print(f"   {path}: {msg}")

speed, torque = readCsv("motor_data.csv")

# 2. Interpolācija
w = np.linspace(0, 50, 501)
tauLinear = np.interp(w, speed, torque)
tauPchip = PchipInterpolator(speed, torque)(w)
tauSpline = CubicSpline(speed, torque)(w)

plt.figure()
plt.plot(w, tauLinear, label="linear")
plt.plot(w, tauPchip, label="pchip")
plt.plot(w, tauSpline, label="spline")
plt.plot(speed, torque, "ko", label="tabula")
plt.xlabel("ω [rad/s]"); plt.ylabel("τmax [N·m]"); plt.legend(); plt.grid()
plt.savefig("motor_interpolacija.png", dpi=130)

print("\n2. INTERPOLĀCIJA")
print(f"   spline min τ = {tauSpline.min():.3f} N·m pie ω = {w[tauSpline.argmin()]:.0f} rad/s")
print(f"   spline max τ = {tauSpline.max():.3f} N·m (τ(0) = {torque[0]})")
print(f"   pchip  τ robežās {tauPchip.min():.3f} … {tauPchip.max():.3f} N·m")
print(f"   max |linear − spline| = {abs(tauLinear - tauSpline).max():.3f} N·m")


# 3. Simulācija ar ierobežotu motoru
def largestAngle(Kp, Kd, r, model):
    best = 0.0
    for theta0 in np.arange(0.05, 1.0, 0.05):
        t, y = simulateMotorLimited(Kp, Kd, theta0, 3, r, speed, torque, model)
        if abs(y[-1, 2]) >= 0.01:          # |θ(3 s)| >= 0.01 -> krīt
            break
        best = round(theta0, 2)
    return best


print("\n3. SIMULĀCIJA")
print(f"   limitMotor(10, 0, 0.05) = {limitMotor(10, 0, 0.05, speed, torque):.1f} N")
thTest = largestAngle(30, 1.5, 0.05, testModel)
thMine = largestAngle(1161, 30, 0.4, myModel)        # Kp, Kd no 7. posma
print(f"   pārbaudes modelis: lielākais atgūstamais θ(0) = {thTest} rad")
print(f"   mans modelis:      lielākais atgūstamais θ(0) = {thMine} rad")

def plotTheta(Kp, Kd, theta0, r, model, label, style="-"):
    t, y = simulateMotorLimited(Kp, Kd, theta0, 3, r, speed, torque, model)
    fallen = np.abs(y[:, 2]) > np.pi / 2          # zīmē līdz brīdim, kad robots nokrīt
    end = np.argmax(fallen) if fallen.any() else len(t)
    plt.plot(t[:end], y[:end, 2], style, label=f"{label}, θ(0) = {theta0:.2f} rad")


plt.figure()
plotTheta(30, 1.5, thTest, 0.05, testModel, "pārbaudes modelis")
plotTheta(30, 1.5, thTest + 0.05, 0.05, testModel, "pārbaudes modelis")
if thMine > 0:
    plotTheta(1161, 30, thMine, 0.4, myModel, "mans modelis", "--")
plotTheta(1161, 30, thMine + 0.05, 0.4, myModel, "mans modelis", "--")
plt.xlabel("t [s]"); plt.ylabel("θ [rad]"); plt.legend(); plt.grid()
plt.savefig("motor_atgusanas.png", dpi=130)

# moments, kas vajadzīgs, lai noturētu robotu pie θ = 0.05 rad (θ'' = 0, kā 1. posmā)
mT, mk, Lk, r = 84.0, 80.0, 1.0, 0.4
tauNeed = mT * 9.81 * 0.05 / (1 / r + mT / (mk * Lk))

# 4. Secinājumi
print("\n4. SECINĀJUMI")

print("   Izvēlos 'pchip': tā iet caur tabulas punktiem un nemaina datu monotonitāti,")
print("   tāpēc τ nekad nav negatīvs un nepārsniedz τ(0).")
if tauSpline.min() < 0 or tauSpline.max() > torque[0]:
    print(f"   'spline' dod τ robežās {tauSpline.min():.3f} … {tauSpline.max():.3f} N·m, t.i.,")
    print(f"   negatīvu τ vai τ > τ(0) = {torque[0]} N·m, kas fiziski nav iespējams.")
else:
    print("   Šai tabulai arī 'spline' nedod negatīvu τ un nepārsniedz τ(0), bet 'pchip'")
    print("   to garantē jebkurai monotonai tabulai.")
print("   Ārpus tabulas (ω > 50 rad/s) pieņemu τ = 0.\n")

print(f"   Pārbaudes modelis atgūstas no θ(0) = {thTest} rad, bet krīt pie {thTest + 0.05:.2f} rad.")
print(f"   Pie lielāka leņķa regulators prasa lielāku spēku, nekā motors spēj dot")
print(f"   (maks. {torque[0] / 0.05:.0f} N), tāpēc svārsts turpina krist. Ratiem paātrinoties,")
print("   ω aug un motora moments vēl samazinās, tāpēc robots vairs neatgūstas.\n")

if thMine > 0:
    print(f"   Dotais motors robotam ir atbilstošs: Robots (80 kg, r = 0.4 m)")
    print(f"   atgūstas no θ(0) = {thMine} rad, bet krīt pie {thMine + 0.05:.2f} rad.")
else:
    print("   Dotais motors robotam nav atbilstošs. Robots (80 kg, r = 0.4 m)")
    print(f"   neatgūstas pat no 0.05 rad: motors dod tikai τ(0) = {torque[0]} N·m, bet lai noturētu")
    print(f"   robotu pie 0.05 rad, vajag ≈ {tauNeed:.1f} N·m (≈ {tauNeed / torque[0]:.0f}× vairāk).")
    print("  robotam vajadzētu daudz jaudīgāku motoru vai motoru ar pārnesumu.")
plt.show()
