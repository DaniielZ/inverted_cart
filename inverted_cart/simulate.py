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