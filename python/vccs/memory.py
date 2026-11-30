"""Memory: the consolidation buffer (experience) and invariant store (knowledge)."""

from __future__ import annotations

import math

from .types import CommitPolicy, EdgeCandidate, EdgeRecord


class ConsolidationBuffer:
    """Append-only evidence accumulation with O(1) persistence registers.

    Bounded: when full, the least-recently-updated candidate is evicted (LRU),
    so the buffer never silently freezes.
    """

    def __init__(self, capacity: int = 4096, decay_lambda: float = 0.0) -> None:
        self.capacity = capacity
        self.decay_lambda = decay_lambda
        self._regs: dict[tuple[int, int], EdgeCandidate] = {}

    def observe(self, from_node: int, to_node: int, cost: float,
                tick: int) -> None:
        key = (from_node, to_node)
        reg = self._regs.get(key)
        if reg is None:
            if len(self._regs) >= self.capacity:
                victim = min(self._regs, key=lambda k: self._regs[k].last_update)
                del self._regs[victim]
            reg = EdgeCandidate(from_node, to_node)
            self._regs[key] = reg
        reg.observe(cost, tick)
        reg.decay(self.decay_lambda, tick)

    def find(self, from_node: int, to_node: int) -> EdgeCandidate | None:
        return self._regs.get((from_node, to_node))

    def __len__(self) -> int:
        return len(self._regs)


class InvariantMemory:
    """Sparse store of committed edges (knowledge) with crowding abstraction."""

    def __init__(self, policy: CommitPolicy | None = None,
                 capacity: int = 2048) -> None:
        self.policy = policy or CommitPolicy()
        self.capacity = capacity
        self.edges: dict[tuple[int, int], EdgeRecord] = {}
        self.merge_count = 0
        self.writes = 0
        self.window_start = 0
        self.window_writes = 0

    def contains(self, from_node: int, to_node: int) -> bool:
        return (from_node, to_node) in self.edges

    def should_commit(self, reg: EdgeCandidate, energy_cost: float,
                      energy_available: bool) -> bool:
        if reg.repetitions < self.policy.repetition_threshold:
            return False
        if (self.policy.span_threshold > 0
                and reg.span < self.policy.span_threshold):
            return False
        if reg.variance > self.policy.variance_threshold:
            return False
        if reg.confidence < self.policy.confidence_threshold:
            return False
        if (self.policy.persistence_threshold > 0
                and reg.persistence < self.policy.persistence_threshold):
            return False
        if energy_cost > 0 and not energy_available:
            return False
        return True

    def commit(self, reg: EdgeCandidate, now_tick: int = 0) -> bool:
        key = (reg.from_node, reg.to_node)
        if key in self.edges:
            return False
        interval = self.policy.commit_interval_ticks
        budget = self.policy.commit_budget
        if interval > 0 and budget > 0:
            if now_tick - self.window_start >= interval:
                self.window_start = now_tick
                self.window_writes = 0
            if self.window_writes >= budget:
                return False
        if len(self.edges) >= self.capacity:
            if not self.policy.crowding:
                return False
            self.crowd_merge()
            if len(self.edges) >= self.capacity:
                return False
        self.edges[key] = EdgeRecord(
            from_node=reg.from_node,
            to_node=reg.to_node,
            stable_cost=reg.mean_cost,
            confidence=reg.confidence,
            weight=1.0,
        )
        self.writes += 1
        self.window_writes += 1
        return True

    def endurance_remaining(self, cycles: int) -> int:
        """Remaining flash writes before the endurance budget is exhausted."""
        return max(0, cycles - self.writes)

    def crowd_merge(self) -> int:
        """Abstraction through physics: drop the weakest edges when crowded."""
        if not self.edges:
            return 0
        order = sorted(self.edges.items(),
                       key=lambda kv: (kv[1].confidence, kv[0]))
        drop = max(1, len(order) // 10)
        for k, _ in order[:drop]:
            del self.edges[k]
        self.merge_count += drop
        return drop

    def __len__(self) -> int:
        return len(self.edges)