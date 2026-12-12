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
python scripts/validate_data.py   # checks all motor and sensor CSV files
python scripts/run_final.py       # final disturbance simulation
```

Notebooks are numbered by stage (2_3 to 10). Open them in Jupyter or VS Code and run them from the `notebooks/` folder.

## Files

**`inverted_cart/`** (library)
- `params.py` - model parameters (`ROBOT`, `TEST_ROBOT`)
- `dynamics.py` - nonlinear equations of motion
- `linear_model.py` - state-space matrices and equilibrium torque
- `controllers.py` - PD controller
- `motor.py` - motor table reading, validation and torque limit
- `sensor.py` - sensor data generation, reading and validation
- `simulate.py` - closed-loop, motor-limited and disturbed simulations

**`scripts/`**
- `validate_data.py` - prints PASS/FAIL for every CSV in `data/`
- `run_final.py` - validates the data, then simulates the recovery from an initial angular velocity

**`notebooks/`**
- `2_3_buildStateSpace.ipynb` - state-space model, stability, equilibrium torque
- `4_findEquilibriumAngle.ipynb` - equilibrium tilt for a constant force, nonlinear vs linearized
- `5_simulateDynamics.ipynb` - Euler vs `solve_ivp` on a simple pendulum
- `6_simulateFall.ipynb` - uncontrolled fall vs eigenvalue growth rate
- `7_simulateClosedLoop.ipynb` - PD gain selection
- `8_realisticMotor.ipynb` - motor interpolation, torque-limited simulation, required motor size
- `9_sensorData.ipynb` - generates noisy sensor data
- `10_simulateDisturbed.ipynb` - largest recoverable disturbance

**`data/`**
- `motor/motor_data.csv` - motor speed-torque table
- `motor/bad_motor_data/` - invalid motor files used to test validation
- `sensor/sensor_data.csv` - sensor time and tilt angle (0.01 s step)
- `sensor/bad_sensor_data/` - invalid sensor files used to test validation

**Other**
- `output/sensor_data.csv` - sensor data written by notebook 9
- `pyproject.toml` - package and dependency definition
- `requirements.txt` - pinned dependency versions

## Results and conclusions

- The upright position is unstable (eigenvalue +14.35 1/s, confirmed by the nonlinear simulation to within 0.3 %), so active control is required. 
- A PD controller with Kp = 1161 and Kd = 30 stabilizes the model with an ideal actuator. 
- With the supplied motor (peak torque 0.2 N·m) the largest recoverable initial tilt is only about 0.05°. Scaling the torque table by 450 (peak 90 N·m) raises this to about 20°. With that motor the largest recoverable disturbance is an initial angular velocity of 5.5 rad/s. 
- Sensor noise (sigma = 0.005 rad at 0.01 s sampling) was generated and passes data validation, but it is not yet fed back into the controller, so noise robustness is untested. Given the PD controller and current noise implementation the D term is likely to significantly affect the simulation. 
- To improve the design, use a stronger motor or a gear ratio (450× is unrealistic), and low-pass filter the derivative term. Next steps are to simulate the closed loop with the noisy measurements.
