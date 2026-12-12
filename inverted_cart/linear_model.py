import numpy as np
from inverted_cart import params

def _coefficients(p: params.CartParams):

    # theta'' = th_th * theta + th_tau * tau
    # x''     = x_th  * theta + x_tau  * tau

    Ir = p.mr * p.rr**2
    me = p.mr + Ir / p.rr**2
    mT = me + p.mk

    th_th  =  (mT * p.g) / (me * p.Lk)
    th_tau = -(1 / p.rr + mT / (p.mk * p.Lk)) / (me * p.Lk)
    x_th   = -(p.mk * p.g) / me
    x_tau  =  (1 / p.rr + 1 / p.Lk) / me
    return th_th, th_tau, x_th, x_tau


def buildStateSpace(p: params.CartParams):
    th_th, th_tau, x_th, x_tau = _coefficients(p)

    A = np.array([
        # theta, theta', x,  x'
        [0,      1,      0,  0],    # theta'  = theta'
        [th_th,  0,      0,  0],    # theta'' = th_th * theta
        [0,      0,      0,  1],    # x'      = x'
        [x_th,   0,      0,  0],    # x''     = x_th * theta
    ])
    B = np.array([
        [0],        # theta'
        [th_tau],   # theta''
        [0],        # x'
        [x_tau],    # x''
    ])
    return A, B


def computeEquilibriumTorque(theta0, p: params.CartParams):
    # tau, a = x''
    #   eq 1:  0 = th_th * theta0 + th_tau * tau
    #   eq 2:  a = x_th  * theta0 + x_tau  * tau

    th_th, th_tau, x_th, x_tau = _coefficients(p)

    K = np.array([
        [th_tau,  0.0],     # th_tau * tau          = -th_th * theta0
        [-x_tau,  1.0],     # a - x_tau * tau       =  x_th * theta0
    ])
    rhs = np.array([-th_th * theta0, x_th * theta0])

    tau, a = np.linalg.solve(K, rhs)
    return tau, a