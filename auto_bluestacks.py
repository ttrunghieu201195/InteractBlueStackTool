import os
import cv2
import numpy as np
import subprocess
from datetime import datetime
from pathlib import Path
import shutil
import platform

# Bluestack address
BLUESTACKS_ADDRESS = "127.0.0.1:5555"
LOG_FILE = "bluestacks_log.txt"
ADB = None

def log(message: str):
    """
    Log a message to the console.
    
    :param message: Message to log
    """
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"{ts} - {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as log_file:
        log_file.write(line + "\n")

def adb_path() -> str:
    """return adb executable path
        - Priority adb inside project, then system PATH
    """
    root = Path(__file__).parent
    plat = platform.system().lower() # 'linux', 'darwin', 'windows'
    adb_name = "adb.exe" if plat == "windows" else "adb"

    # Check if adb is in the project directory
    adb_exe = root / "bin" / "platform-tools" / adb_name
    if adb_exe.exists():
        return str(adb_exe)
    
    # If not, check system PATH
    adb_exe = shutil.which(adb_name)
    if adb_exe:
        return adb_exe
    
    # If adb is not found, raise an error
    raise FileNotFoundError(f"ADB executable not found. Please ensure ADB is installed and in your PATH or in the project directory.")

def run(cmd, capture=False, check=False):
    """
    Run a command in the shell.
    
    :param cmd: Command to run
    :param capture: If True, capture the output of the command
    :param check: If True, raise an error if the command fails
    :return: Output of the command if capture_output is True
    """
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check)
        if capture:
            return res.stdout.decode('utf-8')
        elif res.returncode != 0:
            log(f"Command failed: {' '.join(cmd)} | Error: {res.stderr.decode('utf-8')}")
            return res.returncode
    except Exception as e:
        log(f"Error running command {' '.join(cmd)}: {e}")
        return None

# Connect to Bluestacks using ADB
def connect_to_bluestacks():
    out= run([ADB, "devices"], capture=True)
    print(out)
    if BLUESTACKS_ADDRESS not in out:
        log(f"Connecting to Bluestacks at {BLUESTACKS_ADDRESS}...")
        run([ADB, "connect", BLUESTACKS_ADDRESS])
        log("Connected to Bluestacks.")
    else:
        log("Already connected to Bluestacks.")

def main():
    """
    Main function to connect to Bluestacks and perform operations.
    """
    log("Starting connection to Bluestacks...")
    
    # Connect to Bluestacks
    connect_to_bluestacks()

if __name__ == "__main__":
    # Set ADB path
    ADB = adb_path()
    main()
