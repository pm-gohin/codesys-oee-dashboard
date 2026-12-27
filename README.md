# Automated Production Line with Live OEE Dashboard

I built this project to connect the two sides of modern factory automation: PLC control on the shop floor (OT) and data logging and analytics on the software side (IT). Using a local soft-PLC in CODESYS V3.5, I simulated a production line that makes a part every two seconds, tracks rejects, and responds to faults. A Python script polls those live values over Modbus TCP, saves them to a SQLite database, and generates an Overall Equipment Effectiveness (OEE) dashboard.

![OEE Dashboard](oee_dashboard.png)

## How It Works

`CODESYS V3.5 (Structured Text)` → `Modbus TCP Server (Port 502)` → `Python (pymodbus)` → `SQLite (factory_data.db)` → `Matplotlib OEE Report`

- **PLC / Control Layer:** CODESYS V3.5 SP22 Patch 6 (`CODESYS Control Win V3 x64`) running a Structured Text program (`PLC_PRG`) with a 2-second cycle timer (`TON`), part counters, and fault interlocks.
- **Communication:** Modbus TCP Server exposing internal PLC tags as Input Registers (`%QW0`–`%QW3`) on port `502`.
- **Data Acquisition & Storage:** `plc_logger.py` reads the registers every 2 seconds and logs every timestamped sample into `factory_data.db` (`production_log` table).
- **Reporting & Analytics:** `oee_dashboard.py` calculates Availability, Performance, Quality, and Overall OEE, then exports `oee_dashboard.png`.

## Modbus TCP Register Map

I set up the CODESYS Modbus TCP Server with 10 Input Registers starting at address `0`. Only the first four 16-bit `WORD` registers are needed to carry the live line state over to Python:

| Address | IEC Address | PLC Variable | Type | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `%QW0` | `Motor_Run` | `WORD` | Line status (`1` = running, `0` = stopped) |
| `1` | `%QW1` | `Good_Parts` | `WORD` | Running total of good parts (4 out of every 5) |
| `2` | `%QW2` | `Reject_Parts` | `WORD` | Running total of rejects (every 5th part via `MOD 5`) |
| `3` | `%QW3` | `Fault_Code` | `WORD` | Fault status (`0` = healthy, `1` = fault latched) |

## Fault-Injection Test & Results

In `PLC_PRG`, a `TON` timer (`T#2S`) drives the cycle whenever `Start_Btn` is active and `Fault_Sim` is `FALSE`. Every fifth part increments `Reject_Parts`, giving an 80.0% baseline quality rate.

To test real fault handling while the logger was running, I forced `Fault_Sim = TRUE` from `22:00:10` to `22:00:57` (~47 seconds):

- The motor immediately stopped (`Motor_Run = 0`).
- The fault flag latched (`Fault_Code = 1`).
- Both counters held steady (`Good = 273`, `Reject = 68`).

When I reset `Fault_Sim = FALSE`, the motor restarted at `22:00:57` and resumed counting right where it left off without losing any data.

## OEE Breakdown (221 Logged Samples)

| Metric | Result | Takeaway |
| :--- | :--- | :--- |
| **Samples Logged** | `221` | Recorded every 2 seconds across normal run, fault downtime, and recovery |
| **Availability** | `89.6%` | Dropped from 100% due to the ~47-second injected fault window |
| **Performance** | `98.5%` | Stayed right on pace with the 2-second ideal cycle time while running |
| **Quality** | `80.0%` | Matched the 4:1 good-to-reject logic built into `PLC_PRG` |
| **Overall OEE** | **`70.6%`** | Availability × Performance × Quality |

## Files in This Repository

- `Automated Production Line with OEE Dashboard.project` — CODESYS V3.5 project (Structured Text PLC logic & Modbus TCP server)
- `plc_logger.py` — Python Modbus TCP client & SQLite telemetry logger
- `oee_dashboard.py` — OEE calculation script & Matplotlib dashboard generator
- `oee_dashboard.png` — Exported performance chart showing normal run, fault flatline, and recovery
- `factory_data.db` — Recorded SQLite database with all 221 samples
- `Project 1 - Automated Production Line & OEE Dashboard.pdf` — Full technical documentation for the project

## How to Run Locally

1. Open the CODESYS project, log in (`Alt+F8`), and start the PLC (`F5`).
2. Install the required Python packages:
   ```bash
   python -m pip install pymodbus matplotlib
   ```
3. Run the live logger (make sure the IP in `plc_logger.py` matches your CODESYS Ethernet adapter IP):
   ```bash
   python plc_logger.py
   ```
4. Press `Ctrl+C` when finished logging, then generate the dashboard:
   ```bash
   python oee_dashboard.py
   ```
