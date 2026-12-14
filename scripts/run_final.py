import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from inverted_cart import motor, simulate, sensor


# speed, torque = motor.readMotorData(Path("data/motor/bad_motor_data/motor_data_bad_slope.csv"))
def stop(file, msg):
    # print the broken rule(s) and stop: the simulation only runs on valid data
    print(f"{file} is not valid:")
    for e in msg.split("; "):
        print(f"  {e}")
    sys.exit(1)


motor_file = Path("data/motor/motor_data.csv")
try:
    speed, torque = motor.readMotorData(motor_file)
    status, msg = motor.validateMotorData(speed, torque)
except (OSError, ValueError) as e:
    status, msg = False, str(e)
if not status:
    stop(motor_file, msg)

# time, theta = sensor.readSensorData(Path("data/sensor/bad_sensor_data/sensor_data_bounds.csv"))
sensor_file = Path("data/sensor/sensor_data.csv")
try:
    time, theta = sensor.readSensorData(sensor_file)
    status, msg = sensor.validateSensorData(time, theta)
except (OSError, ValueError) as e:
    status, msg = False, str(e)
if not status:
    stop(sensor_file, msg)

Kp, Kd = 1161, 30 # from 7.
motor_multiplyer = 450 # from 8.

theta_dot = 5 #rad/s
sol_base = simulate.simulateDisturbed(Kp, Kd, theta_dot, 3, speed, torque*motor_multiplyer)
sol_bad = simulate.simulateDisturbed(Kp, Kd, theta_dot+0.5, 3, speed, torque*motor_multiplyer)


plt.plot(sol_base.t, np.rad2deg(sol_base.y[2]), label=f"omega0={theta_dot:.3f} rad/s")
plt.plot(sol_bad.t, np.rad2deg(sol_bad.y[2]), label=f"omega0={theta_dot + 0.5:.3f} rad/s")
plt.ylim(-90, 90)
plt.title("Disturbance effect on model stability")
plt.xlabel("t [s]"); plt.ylabel("θ [deg]"); plt.legend(); plt.grid(); plt.show()
