
import shutil
import time
import logging
import subprocess
#-----------------------
# Logging Configuration
#-----------------------

logging.basicConfig(
    filename="monitor.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Thresholds
DISK_THRESHOLD = 80
RAM_THRESHOLD = 80
CPU_THRESHOLD = 80


def get_cpu_usage():
    """Calculate CPU usage between two measurements."""

    with open("/proc/stat", "r") as file:
        first_measurement = list(map(int, file.readline().split()[1:]))

    time.sleep(1)

    with open("/proc/stat", "r") as file:
        second_measurement = list(map(int, file.readline().split()[1:]))

    idle_first = first_measurement[3]
    idle_second = second_measurement[3]

    total_first = sum(first_measurement)
    total_second = sum(second_measurement)

    total_difference = total_second - total_first
    idle_difference = idle_second - idle_first

    if total_difference == 0:
        return 0.0

    usage = (1 - idle_difference / total_difference) * 100

    return usage

print("=== Linux Server Monitor ===")


def check_services():
    """Check whether important Linux services are running."""

    services = ["ssh", "cron"]

    print("\n--- Service Monitoring ---")

    for service in services:
        result = subprocess.run(
            ["systemctl", "is-active", service],
            capture_output=True,
            text=True
        )

        status = result.stdout.strip()

        if status == "active":
            print(f"OK: {service} is running.")
            logging.info(f"Service {service} is running.")
        else:
            print(f"WARNING: {service} is not running. Status: {status}")
            logging.warning(f"Service {service} is not running. Status: {status}")



# -------------------------
# Security Checker
# -------------------------

def check_open_ports():
    """Display listening network ports."""

    print("\n--- Network Security ---")

    result = subprocess.run(
        ["ss", "-tulnH"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("WARNING: Could not check network ports.")
        logging.warning("Could not check network ports.")
        return

    lines = result.stdout.strip().splitlines()

    if not lines:
        print("INFO: No listening ports found.")
        return

    for line in lines:
        parts = line.split()

        if len(parts) >= 5:
            protocol = parts[0]
            address = parts[4]

            print(f"INFO: {protocol} listening on {address}")
            logging.info(
                f"Listening port: {protocol} {address}"
            )


def check_ssh_security():
    """Check basic SSH security configuration."""

    print("\n--- SSH Security ---")

    result = subprocess.run(
        ["sshd", "-T"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("WARNING: Could not check SSH configuration.")
        logging.warning("Could not check SSH configuration.")
        return

    settings = {}

    for line in result.stdout.splitlines():
        parts = line.split(maxsplit=1)

        if len(parts) == 2:
            settings[parts[0]] = parts[1]

    root_login = settings.get("permitrootlogin")

    if root_login == "no":
        print("OK: Root login over SSH is disabled.")
        logging.info("SSH root login is disabled.")
    else:
        print(
            f"WARNING: SSH root login setting: {root_login}"
        )
        logging.warning(
            f"SSH root login setting: {root_login}"
        )

# -------------------------
# Disk Monitoring
# -------------------------

disk = shutil.disk_usage("/")
disk_used_percentage = (disk.used / disk.total) * 100

print("\n--- Disk Usage ---")
print(f"Total: {disk.total / (1024**3):.2f} GB")
print(f"Used: {disk.used / (1024**3):.2f} GB")
print(f"Free: {disk.free / (1024**3):.2f} GB")
print(f"Usage: {disk_used_percentage:.2f}%")

if disk_used_percentage >= DISK_THRESHOLD:
    print("WARNING: Disk usage is too high!")
else:
    print("OK: Disk usage is normal.")

# -------------------------
# RAM Monitoring
# -------------------------

memory = {}

with open("/proc/meminfo", "r") as file:
    for line in file:
        key, value = line.split(":", 1)
        memory[key] = int(value.strip().split()[0])

total_ram = memory["MemTotal"]
available_ram = memory["MemAvailable"]

used_ram = total_ram - available_ram
ram_used_percentage = (used_ram / total_ram) * 100

print("\n--- RAM Usage ---")
print(f"Total: {total_ram / (1024**2):.2f} GB")
print(f"Used: {used_ram / (1024**2):.2f} GB")
print(f"Available: {available_ram / (1024**2):.2f} GB")
print(f"Usage: {ram_used_percentage:.2f}%")

if ram_used_percentage >= RAM_THRESHOLD:
    print("WARNING: RAM usage is too high!")
else:
    print("OK: RAM usage is normal.")

# -------------------------
# CPU Monitoring
# -------------------------

cpu_usage = get_cpu_usage()

print("\n--- CPU Usage ---")
print(f"Usage: {cpu_usage:.2f}%")

if cpu_usage >= CPU_THRESHOLD:
    print("WARNING: CPU usage is too high!")
else:
    print("OK: CPU usage is normal.")


check_services()
check_open_ports()
check_ssh_security()
logging.info("Linux Server Monitor finished")
