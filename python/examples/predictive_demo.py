"""Predictive demo: committed invariants drive one-step prediction.

Trains on a repeating experience cycle, then asks the kernel to predict the next
experience from each current one. Accuracy shows that memory is doing work, not
just storing.

Run:  python examples/predictive_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

CYCLE = [f"s{i}" for i in range(8)]


def main() -> None:
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    for i in range(4000):
        kernel.observe(CYCLE[i % len(CYCLE)], energy_cost=1.0)

    print(f"trained invariants: {len(kernel.memory)}")

    correct = 0
    for i, experience in enumerate(CYCLE):
        expected = CYCLE[(i + 1) % len(CYCLE)]
        predicted = kernel.predict(experience)
        ok = predicted == expected
        correct += ok
        print(f"  {experience} -> predicted {predicted!r} "
              f"(expected {expected!r}) {'ok' if ok else 'MISS'}")

    print(f"prediction accuracy: {correct}/{len(CYCLE)}")


if __name__ == "__main__":
    main()