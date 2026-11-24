import numpy as np
import matplotlib.pyplot as plt
from simulateClosedLoop import simulateClosedLoopPD

# Parametri (tie paši kā simulateClosedLoopPD iekšā)
rr, mr, mk, Lk, g = 0.4, 2.0, 80.0, 1.0, 9.81
me = mr + (mr * rr**2) / rr**2      # riteņa efektīvā masa = 4 kg
mT = me + mk                        # 84 kg

# Gravitācijas slieksnis MŪSU modelim (ar riteņa reakcijas momentu -u*rr):
# linearizēti: theta'' = (mT*g/(me*Lk))*theta - k*u,  k = (1 + mT*rr/(mk*Lk))/(me*Lk)
# stabilitātei vajag k*Kp > mT*g/(me*Lk)  ->  Kp_crit = mT*g / (1 + mT*rr/(mk*Lk))
Kp_crit = mT * g / (1 + mT * rr / (mk * Lk))   # ≈ 580 N/rad
print(f"Kp_crit = {Kp_crit:.1f} N/rad")

# 4 pāri pēc uzdevuma parauga (10/30 un 0/1.5), mērogoti mūsu masai:
# Kp = 0.7*Kp_crit (zem sliekšņa) un 2*Kp_crit (virs), Kd = 0 un 30
pairs = [(0.7 * Kp_crit, 0), (0.7 * Kp_crit, 30),
         (2.0 * Kp_crit, 0), (2.0 * Kp_crit, 30)]
theta_0 = 0.1     # rad
t_end = 2.0       # s

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 7))
for Kp, Kd in pairs:
    sol = simulateClosedLoopPD(Kp, Kd, theta_0, t_end)
    ax1.plot(sol.t, sol.y[2], label=f"Kp = {Kp:.0f}, Kd = {Kd}")
    print(f"Kp={Kp:6.0f} Kd={Kd:3}:  theta(2 s) = {sol.y[2, -1]: .4f} rad")

ax1.set_ylim(-0.5, 0.5)
ax1.axhline(0, linestyle=":", color="k")
ax1.set_xlabel("t [s]"); ax1.set_ylabel("θ [rad]")
ax1.set_title("Slēgtā cilpa ar PD regulatoru, θ(0) = 0,1 rad")
ax1.legend(); ax1.grid(True)

# Labākais pāris: Kp = 2*Kp_crit, Kd = 30 -> arī x(t)
best = simulateClosedLoopPD(2.0 * Kp_crit, 30, theta_0, t_end)
ax2.plot(best.t, best.y[0])
ax2.set_xlabel("t [s]"); ax2.set_ylabel("x [m]")
ax2.set_title(f"Labākais pāris (Kp = {2*Kp_crit:.0f}, Kd = 30): x(t)")
ax2.grid(True)
print(f"x(2 s) = {best.y[0, -1]:.3f} m")

plt.tight_layout()
plt.savefig("runClosedLoop.png", dpi=130)
plt.show()
