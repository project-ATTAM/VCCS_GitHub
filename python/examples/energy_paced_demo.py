"""Energy-paced cognition demo: cognition advances with energy, not a clock.

When energy_cost is zero the phase does not advance and nothing is learned; when
energy is spent the phase advances and memory crystallises. Cognition is paced by
energy dissipation, not wall-clock time.

Run:  python examples/energy_paced_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

CYCLE = [f"s{i}" for i in range(8)]


def main() -> None:
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)

    phase0 = kernel.phase
    for i in range(500):
        kernel.observe(CYCLE[i % len(CYCLE)], energy_cost=0.0)
    print(f"after 500 zero-energy steps: phase {phase0} -> {kernel.phase}, "
          f"invariants={len(kernel.memory)}")

    for i in range(4000):
        kernel.observe(CYCLE[i % len(CYCLE)], energy_cost=1.0)
    print(f"after 4000 energy-spending steps: phase={kernel.phase}, "
          f"invariants={len(kernel.memory)}")
    print("cognition is paced by energy dissipation, not a clock")


if __name__ == "__main__":
    main()