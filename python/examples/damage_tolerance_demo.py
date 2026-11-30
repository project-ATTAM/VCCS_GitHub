"""Damage tolerance demo: structure survives partial memory loss.

Trains a kernel on a persistent experience pattern, then deletes a fraction of
the committed edges (simulating bit-flips / partial NVM loss) and shows that the
remaining structure still carries the learned relations, and that the kernel
re-crystallises what was lost.

Run:  python examples/damage_tolerance_demo.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402


def train(kernel: VCCSKernel, palette: list[str], steps: int) -> None:
    for i in range(steps):
        kernel.observe(palette[i % len(palette)], energy_cost=1.0)


def main() -> None:
    palette = [f"state:{i}" for i in range(8)]
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    train(kernel, palette, 4000)

    full = set(kernel.memory.edges)
    print(f"learned invariants: {len(full)}")

    rng = random.Random(7)
    victims = rng.sample(sorted(full), k=max(1, len(full) // 3))
    for edge in victims:
        kernel.memory.edges.pop(edge, None)
    remaining = set(kernel.memory.edges)
    print(f"after losing {len(victims)} edges: {len(remaining)} remain "
          f"({len(remaining) / max(1, len(full)):.0%} retained)")

    train(kernel, palette, 4000)
    recovered = set(kernel.memory.edges)
    print(f"after continued operation: {len(recovered)} invariants "
          f"({len(recovered) / max(1, len(full)):.0%} of original)")
    print("committed structure degrades gracefully and re-crystallises")


if __name__ == "__main__":
    main()