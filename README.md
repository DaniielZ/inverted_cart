# Inverted Cart

Simulation of a wheeled inverted pendulum (inverted cart): linear and nonlinear model, PD controller, realistic motor limits, sensor data and disturbance tests.

## Requirements

- Python 3.10+
- `numpy`, `scipy`, `matplotlib` (installed automatically; `jupyter` is needed for the notebooks)
- Data files in `data/` (included)

## Setup

From the repository root in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

`pip install -e .` makes `inverted_cart` importable from the scripts and notebooks. Leave the environment with `deactivate`.

## How to run

Run scripts from the repository root:

```powershell
python scripts/validate_data.py                     # checks all motor and sensor CSV files in data/
python scripts/validate_data.py path\to\file.csv    # checks any given file(s); type is detected from the header
python scripts/run_final.py                         # final disturbance simulation
python scripts/animate_robot.py                     # animation: test robot, pushes 3.0 and 3.5 rad/s
python scripts/animate_robot.py --robot own         # animation: our robot, pushes 5.0 and 5.5 rad/s
python scripts/animate_robot.py 2.0 4.0 --gif       # other pushes, saved to output/robot_demo.gif
```

Notebooks are numbered by stage (2_3 to 10). Open them in Jupyter or VS Code and run them from the `notebooks/` folder.

## Files

**`inverted_cart/`** (library)
- `params.py` - model parameters (`ROBOT`, `TEST_ROBOT`)
- `dynamics.py` - nonlinear equations of motion
- `linear_model.py` - state-space matrices and equilibrium torque
- `controllers.py` - PD controller
- `csv_reader.py` - reads a two-column CSV and checks the column names in the first row
- `motor.py` - motor table reading, validation and torque limit
- `sensor.py` - sensor data generation, reading and validation
- `simulate.py` - closed-loop, motor-limited and disturbed simulations (also with a noisy sampled sensor)

**`scripts/`**
- `validate_data.py` - prints PASS/FAIL and every broken rule for each CSV in `data/`, or for the files given as arguments
- `run_final.py` - validates the data (prints the broken rule and stops if invalid), then simulates the recovery from an initial angular velocity
- `animate_robot.py` - animation of the robot after a push, one run that recovers and one that falls

**`notebooks/`**
- `2_3_buildStateSpace.ipynb` - state-space model, stability, equilibrium torque
- `4_findEquilibriumAngle.ipynb` - equilibrium tilt for a constant force, nonlinear vs linearized
- `5_simulateDynamics.ipynb` - Euler vs `solve_ivp` on a simple pendulum
- `6_simulateFall.ipynb` - uncontrolled fall vs eigenvalue growth rate
- `7_simulateClosedLoop.ipynb` - PD gain selection
- `8_realisticMotor.ipynb` - motor interpolation, torque-limited simulation, required motor size
- `9_sensorData.ipynb` - generates noisy sensor data
- `10_simulateDisturbed.ipynb` - largest recoverable disturbance, check against the course test values, sensor noise test

**`data/`**
- `motor/motor_data.csv` - motor speed-torque table
- `motor/bad_motor_data/` - invalid motor files used to test validation
- `sensor/sensor_data.csv` - sensor time and tilt angle (0.01 s step)
- `sensor/bad_sensor_data/` - invalid sensor files used to test validation

**Other**
- `output/sensor_data.csv` - sensor data written by notebook 9
- `output/robot_demo.gif` - animation from `animate_robot.py --gif`
- `pyproject.toml` - package and dependency definition
- `requirements.txt` - pinned dependency versions

## Results and conclusions

- The upright position is unstable (eigenvalue +14.35 1/s, confirmed by the nonlinear simulation to within 0.3 %), so active control is required. 
- A PD controller with Kp = 1161 and Kd = 30 stabilizes the model with an ideal actuator. 
- With the supplied motor (peak torque 0.2 N·m) the largest recoverable initial tilt is only about 0.05°. Scaling the torque table by 450 (peak 90 N·m) raises this to about 20°. With that motor the largest recoverable disturbance is an initial angular velocity of 5.0 rad/s (5.5 rad/s falls). 
- The course test model (`TEST_ROBOT` with `dynamics.testRhs`) reproduces the given check values: 0.5 rad/s -> max |θ| 0.020 rad, 3.0 rad/s -> recovers (max |θ| 0.161 rad, x 2.71 m), 3.5 rad/s -> falls.
- Sensor noise (sigma = 0.005 rad at 0.01 s sampling) fed back into the controller lowers the largest reliably recoverable push from 5.0 to about 4.0 rad/s (at 4.5 rad/s 1 of 10 noise seeds falls). The noise enters mainly through the D term, because θ' is a difference of two noisy samples.
- To improve the design, use a stronger motor or a gear ratio (450× is unrealistic), and low-pass filter the derivative term.
