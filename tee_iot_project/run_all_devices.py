import subprocess
import time

for i in range(1, 11):
    subprocess.Popen(
        ["python", "-m", "iot_device.device", f"device_{i}"]
    )
    time.sleep(0.1)  # tiny delay to avoid network burst
