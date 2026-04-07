import csv
import os
from datetime import datetime

# ---------------- PROCESSOR PROFILES ----------------
PROCESSORS = {
    "8086": {
        "clock_speed_hz": 5_000_000,
        "name": "Intel 8086"
    },
    "FAST_SIM": {
        "clock_speed_hz": 12_000_000,
        "name": "Hypothetical Faster Processor"
    }
}

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
LOG_FILE = os.path.join(BASE_DIR, "simulation_logs.csv")

# ---------------- INSTRUCTION PROFILES ----------------
INSTRUCTION_PROFILES = {
    "UPLOAD": [
        ("MOV AL, [DATA]", "Load plaintext byte", 8, 12),
        ("XOR AL, KEY", "Encrypt byte", 4, 6),
        ("MOV [ENC_DATA], AL", "Store encrypted byte", 9, 13)
    ],
    "VIEW": [
        ("MOV AL, [ENC_DATA]", "Load encrypted byte", 8, 12),
        ("XOR AL, KEY", "Decrypt byte", 4, 6),
        ("MOV [DATA], AL", "Store decrypted byte", 9, 13)
    ],
    "DOWNLOAD": [
        ("MOV AL, [ENC_DATA]", "Load encrypted byte", 8, 12),
        ("XOR AL, KEY", "Decrypt byte", 4, 6),
        ("MOV [DATA], AL", "Store decrypted byte", 9, 13),
        ("I/O TRANSFER", "Send byte to output", 12, 18)
    ],
    "DELETE": [
        ("FS METADATA OP", "Filesystem cleanup", 20, 30)
    ]
}

CSV_HEADER = [
    "timestamp",
    "processor",
    "operation",
    "file_size",
    "clock_speed_hz",
    "best_cycles_per_byte",
    "worst_cycles_per_byte",
    "total_cycles",
    "execution_time_ms"
]

# ---------------- LOGGING ----------------
def log_simulation(result):
    write_header = not os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(CSV_HEADER)

        writer.writerow([
            datetime.now().isoformat(),
            result["processor"],
            result["operation"],
            result["file_size"],
            result["clock_speed_hz"],
            result["best_cycles_per_byte"],
            result["worst_cycles_per_byte"],
            result["total_cycles"],
            result["time_ms"]
        ])


# ---------------- SIMULATION CORE ----------------
def simulate_8086(file_size, operation, processor="8086"):
    if processor not in PROCESSORS:
        raise ValueError("Unsupported processor")

    if operation not in INSTRUCTION_PROFILES:
        raise ValueError("Unsupported operation")

    file_size = int(file_size)
    processor_info = PROCESSORS[processor]
    clock_speed_hz = processor_info["clock_speed_hz"]

    best_cycles = 0
    worst_cycles = 0
    instructions = []

    memory_penalty = 4

    for instr, desc, best, worst in INSTRUCTION_PROFILES[operation]:
        best_adj = best + memory_penalty
        worst_adj = worst + memory_penalty

        instructions.append({
            "instruction": instr,
            "description": desc,
            "best_cycles": best_adj,
            "worst_cycles": worst_adj
        })

        best_cycles += best_adj
        worst_cycles += worst_adj

    if operation == "DELETE":
        total_cycles = worst_cycles + 50
    else:
        block_size = 16
        blocks = (file_size // block_size) + 1
        total_cycles = (blocks * worst_cycles) + (file_size * 2) + 50

    time_ms = round((total_cycles / clock_speed_hz) * 1000, 3)

    result = {
        "processor": processor_info["name"],
        "operation": operation,
        "file_size": file_size,
        "clock_speed_hz": clock_speed_hz,
        "instructions": instructions,
        "best_cycles_per_byte": best_cycles,
        "worst_cycles_per_byte": worst_cycles,
        "total_cycles": total_cycles,
        "time_ms": time_ms
    }

    log_simulation(result)
    return result