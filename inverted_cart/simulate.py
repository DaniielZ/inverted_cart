from types import SimpleNamespace
from scipy.integrate import solve_ivp
import numpy as np
from inverted_cart.params import ROBOT
from inverted_cart import controllers, dynamics, motor

def simulateClosedLoopPD(Kp, Kd, theta_0, t_end, model=ROBOT, rhs=dynamics.invertedCartRhs):
    # x, dx, theta, dtheta
    state0 = [0, 0, theta_0, 0.0]
    t_span = (0, t_end)
    
    def func(t, state):
        u = controllers.controllerPD(state, Kp, Kd)
        return rhs(t, state, u, model)
        
    sol = solve_ivp(func, t_span, state0, method="RK45", rtol=1e-8, atol=1e-10)
    
    return sol

def simulateMotorLimited(Kp, Kd, theta_0, t_end, speed, torque, model=ROBOT, rhs=dynamics.invertedCartRhs):    
    def func(t, state):
            u = controllers.controllerPD(state, Kp, Kd)
            u = motor.limitMotor(u, state[1], model.rr, speed, torque)
            return rhs(t, state, u, model)
    # x, dx, theta, dtheta
    state0 = [0, 0, theta_0, 0.0]
    t_span = (0, t_end)
    
    sol = solve_ivp(func, t_span, state0, method="RK45", rtol=1e-8, atol=1e-10)
    return sol

def simulateDisturbed(Kp, Kd, theta_dot0, t_end, speed, torque, model=ROBOT, rhs=dynamics.invertedCartRhs):  #OH-WAH-AH-AH-AH!
    def func(t, state):
            u = controllers.controllerPD(state, Kp, Kd)
            u = motor.limitMotor(u, state[1], model.rr, speed, torque)
            return rhs(t, state, u, model)
    # x, dx, theta, dtheta
    state0 = [0, 0, 0, theta_dot0]
    t_span = (0, t_end)
    
    sol = solve_ivp(func, t_span, state0, method="RK45", rtol=1e-8, atol=1e-10)
    return sol

def simulateDisturbedSensor(Kp, Kd, theta_dot0, t_end, speed, torque, model=ROBOT, rhs=dynamics.invertedCartRhs,
                            noise_std=0.005, dt=0.01, seed=None):
    """Same push as simulateDisturbed, but the controller only sees the sensor:
    theta is measured every dt with Gaussian noise noise_std, theta_dot is the difference
    of two measurements / dt, and u is held constant between samples (like a microcontroller).
    Returns an object with .t and .y (4 x N) like solve_ivp, so it can be plotted the same way."""
    rng = np.random.default_rng(seed)
    state = np.array([0.0, 0.0, 0.0, theta_dot0])
    theta_prev = None
    ts, ys = [0.0], [state]
    for k in range(int(round(t_end / dt))):
        theta_meas = state[2] + noise_std * rng.standard_normal()
        dtheta_meas = 0.0 if theta_prev is None else (theta_meas - theta_prev) / dt
        theta_prev = theta_meas
        u = controllers.controllerPD([state[0], state[1], theta_meas, dtheta_meas], Kp, Kd)

        def func(t, s):
            return rhs(t, s, motor.limitMotor(u, s[1], model.rr, speed, torque), model)

        state = solve_ivp(func, (0, dt), state, rtol=1e-6, atol=1e-8).y[:, -1]
        ts.append((k + 1) * dt)
        ys.append(state)
        if abs(state[2]) > np.pi / 2:      # fallen, no point in continuing
            break
    return SimpleNamespace(t=np.array(ts), y=np.array(ys).T)
