"""Checks motor and sensor CSV files against the course specification.

    python scripts/validate_data.py                         -> every CSV in data/motor and data/sensor
    python scripts/validate_data.py file1.csv file2.csv     -> only these files, in any order

For given files the type (motor or sensor) is detected from the column names,
then from the file name, and if both are missing, from the content.
"""
import sys
from pathlib import Path
from inverted_cart import motor, sensor

# Adjust as needed
motor_data_path = Path("data/motor")
sensor_data_path = Path("data/sensor")


GREEN = "\033[32m"
RED = "\033[31m"
RESET = "\033[0m"

KINDS = {
    "motor": (motor.readMotorData, motor.validateMotorData),
    "sensor": (sensor.readSensorData, sensor.validateSensorData),
}


def check(file, read, validate):
    try:
        return validate(*read(file))
    except OSError as e:
        return False, f"cannot open file: {e.strerror}"
    except ValueError as e:
        return False, f"file structure: {e}"


def show(name, ok, msg):
    status = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
    errors = msg.split("; ")
    print(f"{status}  {name}: {errors[0]}")
    for e in errors[1:]:                       # one line per broken rule
        print(f"      {' ' * len(name)}  {e}")


def report(folder, read, validate):
    for file in sorted(folder.rglob("*.csv")):
        show(str(file.relative_to(folder)), *check(file, read, validate))


def fileKind(path: Path):
    """'motor', 'sensor' or None."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    first = lines[0].lower() if lines else ""
    # 1) from the column names (also with a typo)
    if any(w in first for w in ("speed", "torque")):
        return "motor"
    if any(w in first for w in ("time", "tilt", "angle")):
        return "sensor"
    # 2) from the file name
    name = path.name.lower()
    if "motor" in name:
        return "motor"
    if "sensor" in name:
        return "sensor"
    # 3) from the content: sensor time grows by 0.01 s, motor speed by much more
    try:
        col = [float(line.split(",")[0]) for line in lines[:5]]
    except (ValueError, IndexError):
        return None
    steps = [abs(b - a) for a, b in zip(col, col[1:])]
    if not steps:
        return None
    return "sensor" if max(steps) < 0.1 else "motor"


if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:]]
    if not files:
        print("MOTOR DATA")
        report(motor_data_path, motor.readMotorData, motor.validateMotorData)
        print("\nSENSOR DATA")
        report(sensor_data_path, sensor.readSensorData, sensor.validateSensorData)
    else:
        for file in files:
            if not file.is_file():
                show(str(file), False, "file not found")
                continue
            kind = fileKind(file)
            if kind is None:
                show(str(file), False, "cannot tell if this is a motor or a sensor file")
                continue
            ok, msg = check(file, *KINDS[kind])
            show(f"{file} [{kind}]", ok, msg)
