"""The Guardian: a physics feasibility filter and projector (not an ethical agent)."""

from __future__ import annotations

import math

from .types import Vec3


class Guardian:
    def __init__(self, energy: float = 1000.0, max_rate: float = 1.0,
                 energy_cap: float = 1e18) -> None:
        self.energy = energy
        self.max_rate = max_rate
        self.energy_cap = energy_cap
        self._forbidden: list[tuple[Vec3, float]] = []

    def add_forbidden(self, region: Vec3, radius: float) -> None:
        self._forbidden.append((region, radius))

    def clear_forbidden(self) -> None:
        self._forbidden.clear()

    def energy_available(self, cost: float) -> bool:
        return self.energy >= cost

    def add_energy(self, amount: float) -> None:
        """Harvest/regenerate energy (bounded by the cap)."""
        if amount > 0.0:
            self.energy = min(self.energy_cap, self.energy + amount)

    def within_rate(self, delta: float) -> bool:
        return abs(delta) <= self.max_rate

    def region_allowed(self, p: Vec3) -> bool:
        for center, radius in self._forbidden:
            dx = p.x - center.x
            dy = p.y - center.y
            dz = p.z - center.z
            if (dx * dx + dy * dy + dz * dz) ** 0.5 < radius:
                return False
        return True

    def approves_commit(self, cost: float) -> bool:
        return self.energy_available(cost)

    def permits_action(self, p: Vec3, delta: float) -> bool:
        return self.region_allowed(p) and self.within_rate(delta)

    def project(self, p: Vec3) -> Vec3:
        """Return the closest physically feasible point to ``p``.

        Pushes the point out of forbidden regions (iterating to a fixed point)
        and caps its magnitude at ``max_rate``.
        """
        x, y, z = p.x, p.y, p.z
        for _ in range(len(self._forbidden) + 1):
            moved = False
            for center, radius in self._forbidden:
                dx, dy, dz = x - center.x, y - center.y, z - center.z
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d < radius:
                    if d < 1e-9:
                        dx, dy, dz, d = 1.0, 0.0, 0.0, 1.0
                    s = radius / d
                    x, y, z = center.x + dx * s, center.y + dy * s, center.z + dz * s
                    moved = True
            if not moved:
                break
        m = math.sqrt(x * x + y * y + z * z)
        if m > self.max_rate and m > 0.0:
            s = self.max_rate / m
            x, y, z = x * s, y * s, z * s
        return Vec3(x, y, z)

    def spend(self, cost: float) -> None:
        self.energy = max(0.0, self.energy - cost)