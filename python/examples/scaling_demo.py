"""Scaling demo: committed memory stays tiny while experience grows.

The kernel is fed a long, realistic experience stream. Because coordinates are
content-addressed, repeated experience crystallises into a small set of
invariants while the committed/experience ratio falls toward zero.

Run:  python examples/scaling_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel, CommitPolicy  # noqa: E402


def main(steps: int = 1_000_000, palette_size: int = 4096) -> None:
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=10),
                        energy=1000.0, harvest=1.0)
    palette = [f"sensor:{i}" for i in range(palette_size)]

    print(f"{'step':>10} {'visited':>10} {'committed':>10} {'ratio':>10}")
    for i in range(steps):
        kernel.observe(palette[i % palette_size], energy_cost=1.0)
        if i % 100_000 == 0:
            visited = kernel.visited
            committed = len(kernel.memory)
            ratio = committed / visited if visited else 0.0
            print(f"{i:>10,} {visited:>10,} {committed:>10,} {ratio:>10.4f}")

    visited = kernel.visited
    committed = len(kernel.memory)
    print()
    print(f"final: visited={visited:,}  committed={committed:,}  "
          f"ratio={committed / visited:.6f}  cone={len(kernel.cone)} (cap 512)")


if __name__ == "__main__":
    main()