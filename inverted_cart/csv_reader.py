import numpy as np
from pathlib import Path

# Shared CSV reading for motor_data.csv and sensor_data.csv.
# Checks the file STRUCTURE (column names, 2 columns per row).
# The VALUES are checked by motor.validateMotorData / sensor.validateSensorData.

MOTOR_HEADER = ["speed_rad_s", "torque_Nm"]
SENSOR_HEADER = ["time_s", "tilt_angle_rad"]


def readTwoColumnCsv(path: Path, header):
    """Read a 2-column CSV file and return (column1, column2) as arrays.
    An empty cell or text instead of a number becomes NaN, so validation reports it with its row.
    Raises ValueError with an explanation if the file structure is wrong."""
    with open(path, encoding="utf-8-sig") as f:            # utf-8-sig: drops the BOM Excel adds
        lines = [line.strip() for line in f.read().splitlines()]
    while lines and lines[-1] == "":                        # ignore empty lines at the end
        lines.pop()
    if not lines:
        raise ValueError("file is empty")

    # row 1 must hold the column names
    names = [s.strip() for s in lines[0].split(",")]
    if names != header:
        if all(not np.isnan(_toFloat(c)) for c in names):
            raise ValueError(f"row 1 has no column names (should be '{','.join(header)}')")
        raise ValueError(f"wrong column names '{lines[0]}' (should be '{','.join(header)}')")

    a, b = [], []
    for row, line in enumerate(lines[1:], start=1):         # row = data row number
        cells = line.split(",")
        if len(cells) != 2:
            raise ValueError(f"data row {row} has {len(cells)} columns, should be 2: '{line}'")
        a.append(_toFloat(cells[0]))
        b.append(_toFloat(cells[1]))
    return np.array(a), np.array(b)


def joinErrors(errors, max_shown=10):
    """All errors in one message; very long lists are shortened."""
    msg = "; ".join(errors[:max_shown])
    if len(errors) > max_shown:
        msg += f"; ... and {len(errors) - max_shown} more"
    return msg


def _toFloat(s):
    try:
        return float(s)
    except ValueError:
        return np.nan                                       # empty or text -> NaN
