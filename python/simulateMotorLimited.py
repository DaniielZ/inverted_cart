import numpy as np
from scipy.integrate import solve_ivp
from robotDynamics import ddx_ddtheta
from controllers import controllerPD
from limitMotor import limitMotor


def myModel(state, u, r):
    # mans robots no 1.–7. posma: mr = 2, mk = 80, Lk = 1
    return ddx_ddtheta(0, state, u, 2.0, 80.0, 1.0, r, 9.81)


def testModel(state, u, r):
    # uzdevuma pārbaudes modelis: M = 0.5, m = 1.0, L = 0.2
    M, m, L, g = 0.5, 1.0, 0.2, 9.81
    x, dx, th, dth = state
    A = [[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L**2]]
    B = [u + m * L * dth**2 * np.sin(th), m * g * L * np.sin(th)]
    ddx, ddth = np.linalg.solve(A, B)
    return [dx, ddx, dth, ddth]


def simulateMotorLimited(Kp, Kd, theta0, tEnd, r, speed, torque, model=myModel):
    def rhs(t, state):
        u = controllerPD(state, Kp, Kd)
        u = limitMotor(u, state[1], r, speed, torque)
        return model(state, u, r)

    sol = solve_ivp(rhs, (0, tEnd), [0, 0, theta0, 0], rtol=1e-8, atol=1e-10)
    return sol.t, sol.y.T
