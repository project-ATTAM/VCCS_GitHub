"""Generalisation demo: the metric layer lets a novel-but-similar experience
reuse what was learned for a known one.

Run:  python examples/generalisation_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402

SEQ = ["warm motor rise", "cold motor rise", "warm motor fall", "cold motor fall"]


def main() -> None:
    kernel = VCCSKernel(policy=None, energy=1000.0, harvest=1.0)
    for i in range(4000):
        kernel.observe(SEQ[i % len(SEQ)], energy_cost=1.0)

    novel = "warm motor climb"
    print(f"trained on: {SEQ}")
    print(f"novel experience: {novel!r}")
    print(f"similar known: {kernel.similar(novel, threshold=0.2)}")
    print(f"generalised prediction: {kernel.predict_generalised(novel)!r}")
    print("a never-seen but similar experience reuses learned structure")


if __name__ == "__main__":
    main()