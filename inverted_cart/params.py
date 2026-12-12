from dataclasses import dataclass

@dataclass(frozen=True)
class CartParams: 
    # SI units
    mr: float = 2.0      # wheel mass 
    rr: float = 0.4      # wheel radius
    mk: float = 80.0     # body mass 
    Lk: float = 1.0      # body leangth
    g: float = 9.81

ROBOT = CartParams()                                    
TEST_ROBOT = CartParams(mr=0.25, mk=1.0, Lk=0.2, rr=0.05)  