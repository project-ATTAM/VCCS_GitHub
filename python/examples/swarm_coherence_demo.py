"""Swarm coherence demo: shared seeds share a phase space; divergent seeds don't.

Coherence is measured as Jaccard overlap of committed-instruction sets
(|intersection| / |union|), not just asserted as "100%".

Run:  python examples/swarm_coherence_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

TICKS = 5000
PALETTE = [f"scene:{i}" for i in range(8)]


def run(seeds: list[int]) -> list[set]:
    kernels = [VCCSKernel(seed=s, energy=1000.0, harvest=1.0) for s in seeds]
    for tick in range(TICKS):
        experience = PALETTE[tick % len(PALETTE)]
        for k in kernels:
            k.step(experience, energy_cost=1.0)
    return [set(k.memory.edges) for k in kernels]


def coherence(sets: list[set]) -> float:
    union = set().union(*sets)
    if not union:
        return 1.0
    inter = set.intersection(*sets)
    return len(inter) / len(union)


def main() -> None:
    same = run([0x6A6E65] * 4)
    diff = run([1, 2, 3, 4])
    print(f"same seed  : coherence = {coherence(same):.0%}")
    print(f"diff seeds : coherence = {coherence(diff):.0%}")
    print("coherence is a property of the seed, not of a network link")


if __name__ == "__main__":
    main()