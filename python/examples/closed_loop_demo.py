"""Closed-loop demo: the substrate controlling a plant, and the seizure boundary.

A proportional controller drives a first-order plant through the Guardian (which
clamps the action to the feasible rate). With no loop delay the error settles; as
the delay approaches half the plant's response time the loop crosses the seizure
boundary and oscillates. The kernel runs alongside, crystallising invariants.

Run:  python examples/closed_loop_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel, Vec3  # noqa: E402
from vccs.plant import FirstOrderPlant  # noqa: E402


def run(delay_steps: int, steps: int = 3000, setpoint: float = 1.0,
        kp: float = 30.0, max_rate: float = 2.0, dt: float = 0.01):
    plant = FirstOrderPlant()
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    kernel.guardian.max_rate = max_rate
    history: list[float] = []
    errors: list[float] = []

    for _ in range(steps):
        y = plant.y
        u = kernel.guardian.project(Vec3(kp * (setpoint - y), 0.0, 0.0)).x
        history.append(u)
        u_apply = history[-1 - delay_steps] if len(history) > delay_steps else 0.0
        y = plant.step(u_apply, dt)
        kernel.observe(f"y{y:.3f}_sp{setpoint}", energy_cost=1.0)
        errors.append(abs(setpoint - y))

    tail = errors[-300:]
    return max(tail), sum(tail) / len(tail), kernel


def main() -> None:
    for delay in (0, 10, 30, 60):
        peak, mean, kernel = run(delay)
        state = "oscillating" if peak > 0.5 else "settling"
        print(f"delay={delay:>3} steps  peak_err={peak:.3f}  "
              f"mean_err={mean:.3f}  {state}  invariants={len(kernel.memory)}")

    print("\nsmall delay settles; large delay crosses the seizure boundary")


if __name__ == "__main__":
    main()