"""Metric layer: a real notion of similarity between experiences.

Coordinates are content hashes (exact identity), but hashes have no topology. This
module adds one: experiences are tokenised into shingles, compared with Jaccard
distance, and indexed with MinHash LSH so neighbours are found in ~O(1). That is
what lets the substrate generalise from known to novel-but-similar experience.
"""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(experience: object) -> list[str]:
    return _TOKEN.findall(str(experience).lower())


def shingles(experience: object, k: int = 2) -> set[str]:
    tokens = tokenize(experience)
    if len(tokens) < k:
        return set(tokens)
    return {" ".join(tokens[i:i + k]) for i in range(len(tokens) - k + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / len(a | b)


def _h(salt: bytes, value: str) -> int:
    digest = hashlib.blake2b(value.encode("utf-8"), digest_size=8,
                             person=salt).digest()
    return int.from_bytes(digest, "big")


class SimilarityIndex:
    """MinHash + LSH index over experience shingles (sublinear neighbour search)."""

    def __init__(self, num_perm: int = 64, bands: int = 32) -> None:
        self.num_perm = num_perm
        self.bands = bands
        self.rows = max(1, num_perm // bands)
        self.salts = [f"vccs{i}".encode() for i in range(num_perm)]
        self.buckets: list[dict[tuple, set]] = [defaultdict(set) for _ in range(bands)]

    def _signature(self, sh: set[str]) -> tuple[int, ...]:
        if not sh:
            return tuple([0] * self.num_perm)
        return tuple(min(_h(salt, s) for s in sh) for salt in self.salts)

    def add(self, key: object, sh: set[str]) -> None:
        sig = self._signature(sh)
        for b in range(self.bands):
            band = sig[b * self.rows:(b + 1) * self.rows]
            self.buckets[b][band].add(key)

    def query(self, sh: set[str]) -> set:
        sig = self._signature(sh)
        candidates: set = set()
        for b in range(self.bands):
            band = sig[b * self.rows:(b + 1) * self.rows]
            candidates |= self.buckets[b].get(band, set())
        return candidates