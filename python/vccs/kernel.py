"""The VCCS kernel: the four components wired into one bounded step.

The coordinate is grown from the *experience* (content-addressed), so repeated
experience returns to the same node and edges can crystallise naturally. The
phase advances with energy and serves as the developmental clock.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import asdict

from .crystal import VirtualCrystal
from .excitation_cone import ExcitationCone
from .guardian import Guardian
from .memory import ConsolidationBuffer, InvariantMemory
from .metric import SimilarityIndex, jaccard, shingles
from .types import CommitPolicy, Snapshot

COMMIT_COST = 0.02
KNOWN_CAP = 4096
WEIGHT_CAP = 100.0
WEIGHT_FLOOR = 0.1


class VCCSKernel:
    def __init__(self, seed: int = 0x6A6E65,
                 policy: CommitPolicy | None = None,
                 energy: float = 1000.0,
                 harvest: float = 0.0) -> None:
        self.policy = policy or CommitPolicy()
        self.harvest = harvest
        self._base_threshold = self.policy.repetition_threshold
        self.crystal = VirtualCrystal(seed)
        self.cone = ExcitationCone()
        self.experience = ConsolidationBuffer(
            decay_lambda=self.policy.persistence_lambda)
        self.memory = InvariantMemory(self.policy)
        self.memory.crowd_merge = self._crowd_merge_similar
        self.guardian = Guardian(energy=energy)
        self.phase = 0
        self.visited = 0
        self._previous: int | None = None
        self._last_edge: tuple[int, int] | None = None
        self._known: OrderedDict[int, object] = OrderedDict()
        self._adj: dict[int, dict[int, float]] = {}
        self._sim = SimilarityIndex()

    def reset(self) -> None:
        self.cone.reset()
        self.experience = ConsolidationBuffer(
            decay_lambda=self.policy.persistence_lambda)
        self.memory = InvariantMemory(self.policy)
        self.memory.crowd_merge = self._crowd_merge_similar
        self.phase = 0
        self.visited = 0
        self._previous = None
        self._last_edge = None
        self._known = OrderedDict()
        self._adj = {}
        self._sim = SimilarityIndex()

    def step(self, experience: object, energy_cost: float = 1.0) -> int:
        return self._advance(experience, energy_cost)

    def observe(self, experience: object, energy_cost: float = 1.0) -> int:
        return self._advance(experience, energy_cost)

    def _advance(self, experience: object, energy_cost: float) -> int:
        if energy_cost > 0:
            self.phase += 1
            if self.harvest > 0.0:
                self.guardian.add_energy(self.harvest)
            if self.policy.adaptive and self.visited % 500 == 0:
                self._adapt()

        coord = self.crystal.generate(experience)
        self.cone.update(coord)
        self.visited += 1
        self._remember(coord, experience)

        if (self._previous is not None and energy_cost > 0
                and self.cone.contains(self._previous)):
            self.experience.observe(self._previous, coord, energy_cost,
                                    self.phase)
            self._try_commit(self._previous, coord)

        self._previous = coord
        if energy_cost > 0:
            self.guardian.spend(energy_cost)
        return coord

    def _adapt(self) -> None:
        density = len(self.experience) / max(1, self.experience.capacity)
        scaled = self._base_threshold * (0.5 + density)
        self.policy.repetition_threshold = max(2, int(scaled))

    def _crowd_merge_similar(self) -> int:
        """Abstraction through physics: fold the weakest edge into the most
        similar edge (by endpoint experience) instead of deleting it."""
        edges = self.memory.edges
        if len(edges) < 2:
            return InvariantMemory.crowd_merge(self.memory)
        weakest = min(edges, key=lambda k: edges[k].weight)
        sa = shingles(self._known.get(weakest[0], ""))
        sb = shingles(self._known.get(weakest[1], ""))
        best = None
        best_score = 0.3
        for key in edges:
            if key == weakest:
                continue
            score = max(
                jaccard(sa, shingles(self._known.get(key[0], ""))),
                jaccard(sb, shingles(self._known.get(key[1], ""))),
            )
            if score > best_score:
                best_score = score
                best = key
        if best is not None:
            edges[best].weight = min(WEIGHT_CAP,
                                     edges[best].weight + edges[weakest].weight)
            del edges[weakest]
            self._adj.setdefault(best[0], {})[best[1]] = edges[best].weight
            self._adj.get(weakest[0], {}).pop(weakest[1], None)
            self.memory.merge_count += 1
            return 1
        return InvariantMemory.crowd_merge(self.memory)

    def _remember(self, coord: int, experience: object) -> None:
        self._known[coord] = experience
        self._known.move_to_end(coord)
        if len(self._known) > KNOWN_CAP:
            self._known.popitem(last=False)
        self._sim.add(coord, shingles(experience))

    def _try_commit(self, from_node: int, to_node: int) -> None:
        if self.memory.contains(from_node, to_node):
            return
        reg = self.experience.find(from_node, to_node)
        if reg is None:
            return
        available = self.guardian.energy_available(COMMIT_COST)
        if self.memory.should_commit(reg, COMMIT_COST, available):
            if self.memory.commit(reg, self.phase):
                rec = self.memory.edges[(from_node, to_node)]
                self._adj.setdefault(from_node, {})[to_node] = rec.weight
                self._last_edge = (from_node, to_node)

    def feedback(self, success: bool) -> None:
        """Outcome-driven plasticity: reinforce the last committed edge on
        success, weaken it on rejection (forgetting it below the floor)."""
        if self._last_edge is None:
            return
        rec = self.memory.edges.get(self._last_edge)
        if rec is None:
            return
        if success:
            rec.weight = min(WEIGHT_CAP, rec.weight * 1.1)
        else:
            rec.weight *= 0.9
            if rec.weight < WEIGHT_FLOOR:
                del self.memory.edges[self._last_edge]
                self._adj.get(self._last_edge[0], {}).pop(self._last_edge[1],
                                                          None)
                self._last_edge = None
                return
        self._adj.setdefault(rec.from_node, {})[rec.to_node] = rec.weight

    @property
    def abstractions(self) -> int:
        return self.memory.merge_count

    def predict(self, experience: object) -> object | None:
        """Associative recall: the strongest committed successor of ``experience``.

        Uses the per-node adjacency index (O(out-degree)), ranked by the edge
        weight (which outcome plasticity adjusts).
        """
        node = self.crystal.generate(experience)
        successors = self._adj.get(node)
        if not successors:
            return None
        best = max(successors, key=successors.get)
        return self._known.get(best, best)

    def similar(self, experience: object, k: int = 5,
                threshold: float = 0.3) -> list[object]:
        """Known experiences similar to ``experience`` (Jaccard >= threshold)."""
        sh = shingles(experience)
        scored = []
        for coord in self._sim.query(sh):
            exp = self._known.get(coord)
            if exp is None:
                continue
            score = jaccard(sh, shingles(exp))
            if score >= threshold:
                scored.append((score, exp))
        scored.sort(key=lambda p: p[0], reverse=True)
        return [exp for _, exp in scored[:k]]

    def predict_generalised(self, experience: object) -> object | None:
        """Predict via exact match, else via the most similar known experience."""
        exact = self.predict(experience)
        if exact is not None:
            return exact
        for exp in self.similar(experience):
            successor = self.predict(exp)
            if successor is not None:
                return successor
        return None

    def snapshot(self) -> Snapshot:
        return Snapshot(
            seed=self.crystal.seed,
            phase=self.phase,
            committed=list(self.memory.edges.values()),
            visited=self.visited,
            energy=self.guardian.energy,
            harvest=self.harvest,
            cone=list(self.cone.active),
            previous=self._previous,
            last_edge=self._last_edge,
            policy=asdict(self.policy),
            known=[(c, e) for c, e in self._known.items()],
        )

    def load(self, snap: Snapshot) -> None:
        self.crystal = VirtualCrystal(snap.seed)
        self.phase = snap.phase
        self.visited = snap.visited
        self.guardian.energy = snap.energy
        self.harvest = snap.harvest
        if snap.policy:
            self.policy = CommitPolicy(**snap.policy)
        self.memory = InvariantMemory(self.policy)
        self.memory.crowd_merge = self._crowd_merge_similar
        self.experience = ConsolidationBuffer(
            decay_lambda=self.policy.persistence_lambda)
        self.cone.reset()
        for coord in snap.cone:
            self.cone.update(coord)
        self._previous = snap.previous
        self._last_edge = snap.last_edge
        self._known = OrderedDict((c, e) for c, e in snap.known)
        self._last_edge = None
        self._adj = {}
        self._sim = SimilarityIndex()
        for coord, exp in self._known.items():
            self._sim.add(coord, shingles(exp))
        for rec in snap.committed:
            self.memory.edges[(rec.from_node, rec.to_node)] = rec
            self._adj.setdefault(rec.from_node, {})[rec.to_node] = rec.weight