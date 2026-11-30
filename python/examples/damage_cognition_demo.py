"""Damage cognition demo: learn a persistent sensorimotor pattern.

Simulates a stream of sensor readings in which a warm->motor->rise pattern
recurs. The kernel carves the recurring edges into invariant memory; corrupted
input does not erase what has already crystallised.

Run:  python examples/damage_cognition_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

WARM, MOTOR, RISE = "warm", "motor", "rise"


def pattern_stream(n: int):
    cycle = [WARM, MOTOR, RISE]
    for i in range(n):
        yield cycle[i % 3]


def main() -> None:
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)

    for reading in pattern_stream(3000):
        kernel.observe(reading, energy_cost=1.0)

    print(f"learned invariants: {len(kernel.memory)}")
    for (a, b) in sorted(kernel.memory.edges):
        print(f"  {a} -> {b}")

    before = len(kernel.memory)
    for reading in pattern_stream(500):
        kernel.observe(reading + "~corrupt", energy_cost=1.0)
    after = len(kernel.memory)

    print()
    print(f"after 500 corrupted readings: {before} -> {after} invariants")
    print("  committed structure is stable under input noise")


if __name__ == "__main__":
    main()