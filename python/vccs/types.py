"""Core value types and constants for the VCCS reference model."""

from __future__ import annotations

from dataclasses import dataclass, field

MAX_ACTIVE = 512
INVALID_NODE = 0xFFFFFFFFFFFFFFFF


@dataclass(frozen=True)
class Vec3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


@dataclass
class EdgeCandidate:
    """Constant-time persistence register for a candidate edge."""

    from_node: int
    to_node: int
    mean_cost: float = 0.0
    m2: float = 0.0
    repetitions: int = 0
    first_seen: int = 0
    last_seen: int = 0
    persistence: float = 0.0
    last_update: int = 0

    def observe(self, cost: float, tick: int) -> None:
        if self.repetitions == 0:
            self.first_seen = tick
        self.repetitions += 1
        delta = cost - self.mean_cost
        self.mean_cost += delta / self.repetitions
        self.m2 += delta * (cost - self.mean_cost)
        self.last_seen = tick

    def decay(self, lam: float, tick: int) -> None:
        if lam > 0.0 and self.last_update:
            dt = tick - self.last_update
            if dt > 0:
                import math
                self.persistence *= math.exp(-lam * dt)
        self.persistence += 1.0
        self.last_update = tick

    @property
    def variance(self) -> float:
        if self.repetitions < 2:
            return 0.0
        return self.m2 / (self.repetitions - 1)

    @property
    def confidence(self) -> float:
        """Inverse coefficient of variation: mean / std (dimensionless)."""
        import math
        std = math.sqrt(self.variance)
        return self.mean_cost / std if std > 1e-6 else 1e6

    @property
    def span(self) -> int:
        return self.last_seen - self.first_seen


@dataclass
class EdgeRecord:
    from_node: int
    to_node: int
    stable_cost: float
    confidence: float
    flags: int = 0
    merged: int = 1
    weight: float = 1.0


@dataclass
class CommitPolicy:
    repetition_threshold: int = 10
    variance_threshold: float = 0.1
    confidence_threshold: float = 0.95
    check_interval_ms: int = 5000
    daily_budget: int = 500
    span_threshold: int = 0
    persistence_lambda: float = 0.0
    persistence_threshold: float = 0.0
    crowding: bool = True
    commit_interval_ticks: int = 0   # flash rate limit window (0 = off)
    commit_budget: int = 0           # max commits per window (0 = off)
    adaptive: bool = False           # adapt repetition threshold to density


@dataclass
class Snapshot:
    """Serializable capture of a kernel for transfer across embodiments.

    A snapshot is the genome: seed + policy + committed invariants (with weights)
    plus enough working state (cone, energy, phase, known map) to resume exactly.
    """

    seed: int
    phase: int
    committed: list[EdgeRecord] = field(default_factory=list)
    visited: int = 0
    energy: float = 0.0
    harvest: float = 0.0
    cone: list[int] = field(default_factory=list)
    previous: int | None = None
    last_edge: tuple[int, int] | None = None
    policy: dict = field(default_factory=dict)
    known: list[tuple[int, str]] = field(default_factory=list)
    version: int = 1

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "seed": self.seed,
            "phase": self.phase,
            "visited": self.visited,
            "energy": self.energy,
            "harvest": self.harvest,
            "cone": list(self.cone),
            "previous": self.previous,
            "last_edge": list(self.last_edge) if self.last_edge else None,
            "policy": dict(self.policy),
            "known": [[c, e] for c, e in self.known],
            "committed": [
                {
                    "from": r.from_node,
                    "to": r.to_node,
                    "stable_cost": r.stable_cost,
                    "confidence": r.confidence,
                    "weight": r.weight,
                    "flags": r.flags,
                    "merged": r.merged,
                }
                for r in self.committed
            ],
        }

    def to_json(self) -> str:
        import json
        return json.dumps(self.to_dict())

    @staticmethod
    def from_dict(d: dict) -> "Snapshot":
        committed = [
            EdgeRecord(
                from_node=r["from"],
                to_node=r["to"],
                stable_cost=r["stable_cost"],
                confidence=r["confidence"],
                flags=r.get("flags", 0),
                merged=r.get("merged", 1),
                weight=r.get("weight", 1.0),
            )
            for r in d.get("committed", [])
        ]
        return Snapshot(
            seed=d["seed"],
            phase=d["phase"],
            committed=committed,
            visited=d.get("visited", 0),
            energy=d.get("energy", 0.0),
            harvest=d.get("harvest", 0.0),
            cone=list(d.get("cone", [])),
            previous=d.get("previous"),
            last_edge=tuple(d["last_edge"]) if d.get("last_edge") else None,
            policy=dict(d.get("policy", {})),
            known=[(c, e) for c, e in d.get("known", [])],
            version=d.get("version", 1),
        )

    @staticmethod
    def from_json(text: str) -> "Snapshot":
        import json
        return Snapshot.from_dict(json.loads(text))