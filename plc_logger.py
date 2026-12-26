import sqlite3
import time
from datetime import datetime
from pymodbus.client import ModbusTcpClient

# 1. Connect to SQLite database (creates file automatically)
conn = sqlite3.connect("factory_data.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS production_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        motor_run INTEGER,
        good_parts INTEGER,
        reject_parts INTEGER,
        fault_code INTEGER
    )
""")
conn.commit()

# 2. Connect to CODESYS Control Win V3 (Modbus TCP Server)
client = ModbusTcpClient("192.168.1.139", port=502)

if not client.connect():
    print("Could not connect to CODESYS. Make sure Simulation Mode is OFF and Control Win V3 is running.")
    exit()

print("Connected to CODESYS! Logging Input Registers every 2 seconds (Ctrl+C to stop)...")

try:
    while True:
        # Read 4 Input Registers (%QW0 to %QW3)
        res = client.read_input_registers(address=0, count=4)

        if not res.isError():
            motor_run, good_parts, reject_parts, fault_code = res.registers
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                "INSERT INTO production_log (timestamp, motor_run, good_parts, reject_parts, fault_code) VALUES (?, ?, ?, ?, ?)",
                (now, motor_run, good_parts, reject_parts, fault_code)
            )
            conn.commit()

            print(f"[{now}] Motor={motor_run} | Good={good_parts} | Reject={reject_parts} | Fault={fault_code}")
        else:
            print("Read error:", res)

        time.sleep(2)

except KeyboardInterrupt:
    print("\nStopping logger...")
finally:
    client.close()
    conn.close()