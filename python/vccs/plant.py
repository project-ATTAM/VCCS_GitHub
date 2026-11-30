"""A minimal simulated plant for closed-loop experiments.

A first-order lag ``y' = -a y + b u`` is the simplest plant that can be
destabilised by loop delay, which lets the seizure-boundary claim be exercised
rather than only asserted.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FirstOrderPlant:
    a: float = 1.0
    b: float = 1.0
    y: float = 0.0

    def step(self, u: float, dt: float) -> float:
        self.y += dt * (-self.a * self.y + self.b * u)
        return self.y