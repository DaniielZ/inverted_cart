from inverted_cart import motor, sensor
from pathlib import Path

# Adjust as needed
motor_data_path = Path("data/motor")
sensor_data_path = Path("data/sensor")


GREEN = "\033[32m"
RED = "\033[31m"
RESET = "\033[0m"

def report(folder, read, validate):
    for file in sorted(folder.rglob("*.csv")):
        try:
            ok, msg = validate(*read(file))
        except ValueError as e:
            ok, msg = False, f"cannot read file: {e}"
        status = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
        print(f"{status}  {file.relative_to(folder)}: {msg}")


print("MOTOR DATA")
report(motor_data_path, motor.readMotorData, motor.validateMotorData)

print("\nSENSOR DATA")
report(sensor_data_path, sensor.readSensorData, sensor.validateSensorData)