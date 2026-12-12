import numpy as np
from inverted_cart import params

def invertedCartRhs(t, state, u, p: params.CartParams):
    x, dx, theta, dtheta = state
    
    Ir = p.mr * p.rr**2
    me = p.mr + Ir / p.rr**2
    mT = me + p.mk
    
    # Check derivation in report
    # A @ [ddx, ddtheta] = B
    A = np.array(
        [[mT, p.mk * p.Lk * np.cos(theta)],
        [p.mk * p.Lk * np.cos(theta), p.mk * p.Lk**2]])
    
    B = np.array(
        [u + p.mk *p.Lk * dtheta**2 * np.sin(theta),
        p.mk * p.g * p.Lk * np.sin(theta) - u*p.rr])
    
    ddx, ddtheta = np.linalg.solve(A, B)
    
    return [dx, ddx, dtheta, ddtheta]

# the duplicate physics rhs left for more universal usage in future
# must follow same input structure as above
def testRhs(t, state, u, p: params.CartParams = params.TEST_ROBOT):
    Ir = p.mr * p.rr**2
    me = p.mr + Ir / p.rr**2
    M, m, L, g = me, p.mk, p.Lk, p.g
    x, dx, th, dth = state
    A = [[M + m, m * L * np.cos(th)], [m * L * np.cos(th), m * L**2]]
    B = [u + m * L * dth**2 * np.sin(th), m * g * L * np.sin(th)]
    ddx, ddth = np.linalg.solve(A, B)
    return [dx, ddx, dth, ddth]
