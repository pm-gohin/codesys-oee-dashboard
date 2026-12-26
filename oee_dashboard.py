import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

# Load logged data from SQLite
conn = sqlite3.connect("factory_data.db")
rows = conn.execute(
    "SELECT timestamp, motor_run, good_parts, reject_parts, fault_code FROM production_log ORDER BY id"
).fetchall()
conn.close()

timestamps = [datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S") for r in rows]
motor_run = [r[1] for r in rows]
good = [r[2] for r in rows]
reject = [r[3] for r in rows]
fault = [r[4] for r in rows]

# Calculate OEE metrics across the logged window
total_samples = len(rows)
running_samples = sum(1 for m in motor_run if m == 1)
availability = (running_samples / total_samples) * 100 if total_samples else 0

good_produced = good[-1] - good[0]
reject_produced = reject[-1] - reject[0]
total_produced = good_produced + reject_produced
quality = (good_produced / total_produced) * 100 if total_produced else 0

# Ideal cycle time in PLC_PRG is 2 seconds per part
run_seconds = (running_samples * 2)
ideal_parts = run_seconds / 2
performance = (total_produced / ideal_parts) * 100 if ideal_parts else 0
performance = min(performance, 100.0)  # Cap at 100% for display

oee = (availability / 100) * (performance / 100) * (quality / 100) * 100

print(f"Samples Logged: {total_samples}")
print(f"Availability:   {availability:.1f}%")
print(f"Performance:    {performance:.1f}%")
print(f"Quality:        {quality:.1f}%")
print(f"Overall OEE:    {oee:.1f}%")

# Build dashboard figure
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
fig.suptitle(
    f"Simulated Production Line OEE Dashboard | OEE: {oee:.1f}% "
    f"(A: {availability:.1f}% | P: {performance:.1f}% | Q: {quality:.1f}%)",
    fontsize=12, fontweight="bold"
)

# Top chart: Cumulative Good vs Reject parts
ax1.plot(timestamps, good, label="Good Parts", color="#2e7d32", linewidth=2)
ax1.plot(timestamps, reject, label="Reject Parts", color="#c62828", linewidth=2)
ax1.set_ylabel("Part Count")
ax1.legend(loc="upper left")
ax1.grid(True, alpha=0.3)

# Bottom chart: Motor Run vs Fault state
ax2.step(timestamps, motor_run, where="post", label="Motor Run (1=ON)", color="#1565c0", linewidth=2)
ax2.step(timestamps, fault, where="post", label="Fault Code (1=FAULT)", color="#ef6c00", linewidth=2)
ax2.set_ylabel("State (0 / 1)")
ax2.set_xlabel("Timestamp")
ax2.set_ylim(-0.2, 1.3)
ax2.legend(loc="upper left")
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("oee_dashboard.png", dpi=150)
plt.show()