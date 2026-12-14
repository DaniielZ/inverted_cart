# Stage 10 demo: animation of the motor-limited robot after a push theta_dot(0).
# Two runs side by side (by default one that recovers and one that falls).
#
#   python scripts/animate_robot.py                    -> course test robot, pushes 3.0 and 3.5 rad/s
#   python scripts/animate_robot.py --robot own        -> our robot (torque x450), pushes 5.0 and 5.5 rad/s
#   python scripts/animate_robot.py 2.0 4.0            -> other pushes
#   python scripts/animate_robot.py --gif              -> save output/robot_demo.gif instead of opening a window
import argparse
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle

from inverted_cart import controllers, dynamics, motor, simulate
from inverted_cart.params import ROBOT, TEST_ROBOT

ROOT = Path(__file__).resolve().parents[1]
DT = 0.02     # frame step [s]
SLOW = 2      # animation is slowed down 2x

#slīdnis, kas nav slīdnis, jo ir manuāli jāraksta lol
SETUPS = {
    # model, rhs, Kp, Kd, motor torque multiplier, default pushes, simulated time
    "test": dict(model=TEST_ROBOT, rhs=dynamics.testRhs, Kp=30, Kd=1.5, mult=1, pushes=[3.0, 3.5], t_end=3.0),
    "own": dict(model=ROBOT, rhs=dynamics.invertedCartRhs, Kp=1161, Kd=30, mult=450, pushes=[4.5, 5.0], t_end=5.0),
}


def simulateForAnimation(w0, s, speed, torque):
    """Simulate and resample onto a uniform time grid.
    Once the robot falls (|theta| > pi/2) it stays lying on the ground."""
    m = s["model"]
    sol = simulate.simulateDisturbed(s["Kp"], s["Kd"], w0, s["t_end"], speed, torque, model=m, rhs=s["rhs"])
    recovers = bool(np.all(np.abs(sol.y[2]) < np.pi / 2))
    tg = np.arange(0, s["t_end"] + DT / 2, DT)
    yg = np.column_stack([np.interp(tg, sol.t, sol.y[i]) for i in range(4)])
    fallen = np.abs(yg[:, 2]) > np.pi / 2
    if fallen.any():
        k = np.argmax(fallen)
        fallen[k:] = True
        yg[k:, 0] = yg[k, 0]                          # cart stops
        yg[k:, 2] = np.sign(yg[k, 2]) * np.pi / 2     # body lies on the ground
        yg[k:, [1, 3]] = 0
    # motor force and its limit in every frame (shows when the motor is at its limit)
    u = np.array([controllers.controllerPD(st, s["Kp"], s["Kd"]) for st in yg])
    uMax = np.array([motor.limitMotor(1e12, st[1], m.rr, speed, torque) for st in yg])
    u = np.where(fallen, 0.0, np.clip(u, -uMax, uMax))
    return tg, yg, u, uMax, recovers, fallen


def main():
    ap = argparse.ArgumentParser(description="Animate the robot after a push.")
    ap.add_argument("pushes", nargs="*", type=float, help="initial theta_dot values [rad/s]")
    ap.add_argument("--robot", choices=SETUPS, default="test", help="test = course test robot, own = our robot")
    ap.add_argument("--gif", action="store_true", help="save output/robot_demo.gif instead of showing a window")
    a = ap.parse_args()

    s = SETUPS[a.robot]
    m = s["model"]
    R, L = m.rr, m.Lk
    pushes = a.pushes or s["pushes"]

    speed, torque = motor.readMotorData(ROOT / "data" / "motor" / "motor_data.csv")
    ok, msg = motor.validateMotorData(speed, torque)
    if not ok:
        raise SystemExit(f"motor_data.csv is not valid: {msg}")
    torque = torque * s["mult"]

    runs = [simulateForAnimation(w0, s, speed, torque) for w0 in pushes]
    tg = runs[0][0]

    fig = plt.figure(figsize=(5 * len(pushes), 6.5))
    gs = fig.add_gridspec(2, len(pushes), hspace=0.35, wspace=0.08, left=0.08, right=0.98, top=0.9, bottom=0.08)
    axTheta = fig.add_subplot(gs[1, :])
    fig.suptitle(f"Push with motor limit ({a.robot} robot, Kp = {s['Kp']}, Kd = {s['Kd']}) - slowed down {SLOW}x")

    half = 2 * L                  # camera half-width
    artists = []
    for i, (w0, (t, y, u, uMax, recovers, fallen)) in enumerate(zip(pushes, runs)):
        ax = fig.add_subplot(gs[0, i])
        ax.set_aspect("equal")
        ax.set_ylim(-0.25 * L, R + 1.6 * L)
        ax.set_yticks([])
        ax.set_xlabel("x [m]")
        ax.set_title(f"θ'(0) = {w0:.1f} rad/s - {'recovers' if recovers else 'falls'}",
                     color="tab:green" if recovers else "tab:red")
        # ground with hatches so the motion is visible
        ax.axhline(0, color="k", lw=1.5)
        xmax = np.max(np.abs(y[:, 0])) + 2 * half
        for gx in np.arange(-xmax, xmax, 0.5 * L):
            ax.plot([gx, gx - 0.15 * L], [0, -0.15 * L], color="0.5", lw=0.8)
        wheel = Circle((0, R), R, fill=False, lw=2, color="0.2")
        ax.add_patch(wheel)
        spoke, = ax.plot([], [], color="0.2", lw=1.5)
        body, = ax.plot([], [], lw=4, color="tab:purple", solid_capstyle="round")
        mass, = ax.plot([], [], "o", ms=16, color="tab:purple")
        info = ax.text(0.02, 0.97, "", transform=ax.transAxes, va="top", family="monospace", fontsize=9)
        line, = axTheta.plot([], [], label=f"θ'(0) = {w0:.1f} rad/s")
        dot, = axTheta.plot([], [], "o", color=line.get_color())
        artists.append((ax, wheel, spoke, body, mass, info, line, dot, t, y, u, uMax, fallen))

    axTheta.set_xlim(0, s["t_end"])
    axTheta.set_ylim(-0.3, 1.7)
    axTheta.axhline(0, color="k", lw=0.8)
    axTheta.set_xlabel("t [s]")
    axTheta.set_ylabel("θ [rad]")
    axTheta.grid(True)
    axTheta.legend(loc="upper right")

    def draw(k):
        out = []
        for ax, wheel, spoke, body, mass, info, line, dot, t, y, u, uMax, fallen in artists:
            x, th = y[k, 0], y[k, 2]
            ax.set_xlim(x - half, x + half)              # camera follows the robot
            wheel.center = (x, R)
            phi = -x / R                                  # wheel rolls without slipping
            spoke.set_data([x, x + R * np.sin(phi)], [R, R + R * np.cos(phi)])
            tipX, tipY = x + L * np.sin(th), R + L * np.cos(th)
            body.set_data([x, tipX], [R, tipY])
            mass.set_data([tipX], [tipY])
            status = "FALLEN" if fallen[k] else ("motor at limit" if abs(u[k]) >= uMax[k] - 1e-9 else "")
            info.set_text(f"t = {t[k]:4.2f} s   θ = {th:+.3f} rad\n"
                          f"x = {x:5.2f} m   u = {u[k]:+.1f} N (max {uMax[k]:.1f})\n{status}")
            line.set_data(t[:k + 1], y[:k + 1, 2])
            dot.set_data([t[k]], [y[k, 2]])
            out += [wheel, spoke, body, mass, info, line, dot]
        return out

    anim = FuncAnimation(fig, draw, frames=len(tg), interval=1000 * DT * SLOW, blit=False, repeat=True)
    if a.gif:
        out = ROOT / "output" / "robot_demo.gif"
        anim.save(out, writer=PillowWriter(fps=1 / (DT * SLOW)))
        print(f"saved: {out}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
