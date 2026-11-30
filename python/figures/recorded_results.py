"""Recorded results transcribed from the ATTAM/VCCS source documents.

Every number here is copied from a test run, measurement, or projection that
appears in the original `Physics_Bounded_Cognitive_Substrate_Part_*.md` files.
The provenance comment on each block names the part and section it came from, so
the figures in `make_figures.py` can be traced back to the source.

These are *recorded* values. Where the live reference model in `vccs/` is used
to regenerate data (the dashboard), that is done in `make_figures.py` instead.
"""

from __future__ import annotations

# --- Memory scaling: 1,000,000-step run -------------------------------------
# Source: Part 1, "The 'Infinite Room, Tiny Light' in Practice" (output block).
# Active cone stays pinned at 512 the whole time; committed memory stays tiny.
MEMORY_SCALING_STEPS = [1, 100_000, 200_000, 1_000_000]
MEMORY_SCALING_VISITED = [1, 100_001, 200_001, 1_000_001]
MEMORY_SCALING_COMMITTED = [0, 632, 894, 1_996]
MEMORY_SCALING_RATIO = [0.0, 0.0063, 0.0045, 0.0020]
MEMORY_SCALING_ACTIVE = 512  # constant (hard cap)

# --- Energy / power ----------------------------------------------------------
# Source: Part 2, section 8.3 "Energy Consumption Measurement".
POWER_MW = {
    "Idle MCU": 45.0,
    "VCCS active": 82.0,
    "TinyML model": 210.0,
}

# Source: Part 6, section 5 "The Physical Reality" (energy per cognitive step).
ENERGY_PER_STEP_UJ = {
    "VCCS": 0.092,        # measured
    "Mouse brain": 100.0,
    "SLAM (per frame)": 10_000.0,
    "GPT-3 (per token)": 1_000_000.0,
}
ENERGY_PER_STEP_THEORETICAL_UJ = 0.1  # Part 4, section 14 (10^4 FLOPs x 10 pJ)

# --- Learning efficiency -----------------------------------------------------
# Source: Part 2, section 8.2 "Learning Efficiency Comparison" (maze task).
LEARNING_REPETITIONS = {
    "VCCS": 12.0,
    "Q-Learning (MCU)": 85.0,
    "TinyML NN": 200.0,  # did not converge within 200
}
LEARNING_ERRORS = {
    "VCCS": 3.0,
    "Q-Learning (MCU)": 15.0,
    "TinyML NN": 0.0,
}
LEARNING_DID_NOT_CONVERGE = {"TinyML NN"}

# --- Seizure boundary casebook ----------------------------------------------
# Source: Part 2, "Casebook of the Seizure" (cases 1-4).
# Each case: dominant frequency, half-period threshold (ms), corrective latency
# (ms). A case is "in seizure" when latency exceeds the half-period.
SEIZURE_CASES = [
    # label, frequency_hz, half_period_ms, latency_ms, note
    ("Neurology\n(3 Hz)", 3.0, 166.7, 200.0, "inhibition arrives late"),
    ("Machining\n(650 Hz)", 650.0, 0.77, 5.0, "2-8 ms loop latency"),
    ("Vehicle\n(7 Hz)", 7.0, 71.4, 225.0, "200-250 ms reaction"),
    ("Robotics\n(100 Hz)", 100.0, 5.0, 5.0, "combined latency ~ half"),
]

# --- Persistence decay (Monday -> Wednesday -> Monday) ----------------------
# Source: Part 2, "Memory as Invariant Carving (Revised)" and the
# Monday-to-Monday table. W(t) = W0 * exp(-lambda * dt); each encounter adds dW.
PERSISTENCE_LAMBDA_PER_HOUR = 0.01
PERSISTENCE_ENCOUNTERS_HOURS = [0.0, 48.0, 168.0]  # Mon, Wed, following Mon
PERSISTENCE_W0 = 1.0
PERSISTENCE_DW = 1.0
PERSISTENCE_THRESHOLD = 2.2  # crossed only after the third encounter

# --- Memory footprint projection --------------------------------------------
# Source: Part 4, section 14 "Performance Projections" (from first principles).
FOOTPRINT_KB = {
    "Active cone\n(512 x 3 x 8 B)": 12.0,
    "Invariant memory\n(~2000 edges)": 48.0,
}
FOOTPRINT_TOTAL_KB = 60.0  # ~60 KB worst case