"""The Excitation Cone: the bounded active region (hard cap 512, distinct)."""

from __future__ import annotations

from collections import deque

from .types import MAX_ACTIVE, Vec3


class ExcitationCone:
    def __init__(self, max_points: int = MAX_ACTIVE) -> None:
        self.max_points = max_points
        self.active: deque[int] = deque(maxlen=max_points)
        self.center = Vec3()
        self.intent = Vec3()
        self.radius = 1.0

    def reset(self) -> None:
        self.active.clear()
        self.center = Vec3()
        self.intent = Vec3()
        self.radius = 1.0

    def set_intent(self, intent: Vec3) -> None:
        self.intent = intent

    def update(self, node: int) -> None:
        # Keep the active set distinct: re-activating a node moves it to the front.
        if node in self.active:
            self.active.remove(node)
        self.active.append(node)

    def contains(self, node: int) -> bool:
        return node in self.active

    def __len__(self) -> int:
        return len(self.active)

    @property
    def is_full(self) -> bool:
        return len(self.active) >= self.max_points