"""Associative learning demo: repetition -> commitment, and the eviction gate.

Run:  python examples/associative_learning_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

A, B = "warm", "motor"


def learn_persistent_pair() -> None:
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    a_node = kernel.crystal.generate(A)
    b_node = kernel.crystal.generate(B)
    committed_at = None
    for step in range(1, 41):
        kernel.observe(A if step % 2 else B, energy_cost=1.0)
        if kernel.memory.contains(a_node, b_node) and committed_at is None:
            committed_at = step
    print(f"persistent pair (A,B): committed after {committed_at} presentations")
    print(f"  memory size: {len(kernel.memory)}")


def high_frequency_does_not_commit() -> None:
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    palette = [f"noise:{i}" for i in range(2000)]
    for step in range(5000):
        kernel.observe(palette[step % len(palette)], energy_cost=1.0)
    print(f"high-frequency stream (palette=2000): committed={len(kernel.memory)}")
    print("  endpoints are evicted from the 512-cone before they can repeat")


def main() -> None:
    learn_persistent_pair()
    print()
    high_frequency_does_not_commit()


if __name__ == "__main__":
    main()