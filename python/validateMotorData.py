import numpy as np


def validateMotorData(speed, torque):
    if len(speed) != len(torque) or len(speed) < 2:
        return False, "kolonnām jābūt vienāda garuma, vismaz 2 punkti"
    if np.any(np.isnan(speed)) or np.any(np.isnan(torque)):
        return False, "tabulā ir tukša vai nederīga vērtība"
    if len(np.unique(speed)) != len(speed):
        return False, "ātrums ir dublēts"
    if np.any(np.diff(speed) < 0):
        return False, "ātrums nav augošā secībā"
    if np.any(speed < 0) or np.any(speed > 50):
        return False, "ātrums ir ārpus 0–50 rad/s"
    if np.any(torque < 0):
        return False, "moments ir negatīvs"
    return True, "OK"
