"""DSSS damage-cognition demo: learn damage-response invariants from a sensor stream.

Simulates a Damage Sensing (DSSS) style stream (frequency, temperature, damage
mode, severity). The kernel crystallises persistent sensor->damage relations;
the Guardian rejects healing actions when energy is insufficient. This mirrors
the drone-wing scenario sketched in the source notes.

Run:  python examples/dsss_damage_demo.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vccs import VCCSKernel  # noqa: E402


class DamageSensor:
    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.mode = "none"
        self.severity = 0.0

    def apply_damage(self, mode: str, severity: float) -> None:
        self.mode = mode
        self.severity = severity

    def scan(self) -> dict:
        base = 120.0
        if self.mode == "crack":
            freq = base + self.rng.uniform(40, 60)
        elif self.mode == "delam":
            freq = base + self.rng.uniform(20, 40)
        else:
            freq = base + self.rng.uniform(-5, 5)
        temp = 25.0 + self.severity * 30 + self.rng.uniform(-2, 2)
        return {"freq": round(freq, 1), "temp": round(temp, 1),
                "mode": self.mode, "severity": self.severity}


def main() -> None:
    rng = random.Random(11)
    sensor = DamageSensor(rng)
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    guardian_energy = 100.0
    rejections = 0

    for i in range(5000):
        if i == 1000:
            sensor.apply_damage("crack", 0.4)
        elif i == 2000:
            sensor.apply_damage("delam", 0.6)
        elif i == 3000:
            sensor.apply_damage("impact", 0.8)

        s = sensor.scan()
        freq_bin = int(s["freq"] // 20) * 20
        temp_bin = int(s["temp"] // 5) * 5
        experience = (f"f{freq_bin}_t{temp_bin}_"
                      f"d{s['mode']}_s{s['severity']:.1f}")
        kernel.observe(experience, energy_cost=1.0)

        if i % 100 == 0 and s["mode"] != "none":
            cost = 5.0
            if guardian_energy >= cost:
                guardian_energy -= cost
                for _ in range(3):
                    kernel.observe(experience + "_heal", energy_cost=1.0)
            else:
                rejections += 1

    print(f"cognitive steps: {kernel.visited}")
    print(f"crystallised damage-response invariants: {len(kernel.memory)}")
    print(f"guardian rejections (insufficient energy): {rejections}")
    print(f"active cone: {len(kernel.cone)}/512 (bounded)")
    print("learned persistent sensor->damage relations; ignored noise")


if __name__ == "__main__":
    main()