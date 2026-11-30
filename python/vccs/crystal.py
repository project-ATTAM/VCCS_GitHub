"""The Virtual Crystal: a lazy, deterministic, content-addressed state space.

A coordinate is a pure function of ``(seed, experience)``: the same experience
always grows the same node, on any substrate, at any time. This is the "DNA"
property — the seed is the genome, the experience is the environment, and the
node is the phenotype grown from the two. Unvisited regions cost nothing.

The hash is **FNV-1a 64-bit**, specified once and implemented identically in the
firmware C++ core, so a node is the same 64-bit value in Python and on-device.
See ``tests`` for cross-language test vectors.
"""

from __future__ import annotations

FNV_OFFSET = 0xCBF29CE484222325
FNV_PRIME = 0x100000001B3
MASK64 = 0xFFFFFFFFFFFFFFFF


class VirtualCrystal:
    def __init__(self, seed: int = 0x6A6E65) -> None:
        self.seed = seed & MASK64

    def generate(self, experience: object) -> int:
        h = FNV_OFFSET ^ self.seed
        for byte in str(experience).encode("utf-8"):
            h ^= byte
            h = (h * FNV_PRIME) & MASK64
        return h

    @staticmethod
    def is_deterministic(seed: int, experience: object) -> bool:
        a = VirtualCrystal(seed).generate(experience)
        b = VirtualCrystal(seed).generate(experience)
        return a == b