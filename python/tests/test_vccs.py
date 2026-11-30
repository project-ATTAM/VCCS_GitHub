"""Test suite for the VCCS reference model.

Run:  python -m pytest -q
"""

from __future__ import annotations

from vccs import (
    CommitPolicy,
    ExcitationCone,
    Guardian,
    Snapshot,
    VCCSKernel,
    VirtualCrystal,
    Vec3,
)


def test_coordinate_is_deterministic():
    assert VirtualCrystal.is_deterministic(42, "warm:motor:rise")
    a = VirtualCrystal(42).generate("warm:motor:rise")
    b = VirtualCrystal(42).generate("warm:motor:rise")
    assert a == b


def test_same_experience_is_same_node():
    crystal = VirtualCrystal(7)
    first = crystal.generate("scene:alpha")
    for _ in range(100):
        assert crystal.generate("scene:alpha") == first


def test_different_seed_differs():
    a = VirtualCrystal(1).generate("scene:alpha")
    b = VirtualCrystal(2).generate("scene:alpha")
    assert a != b


def test_cone_is_hard_bounded():
    cone = ExcitationCone(max_points=512)
    for i in range(2000):
        cone.update(i)
    assert len(cone) == 512
    assert cone.is_full


def test_memory_grows_naturally():
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    palette = [f"state:{i}" for i in range(8)]
    for i in range(4000):
        kernel.observe(palette[i % len(palette)], energy_cost=1.0)
    assert len(kernel.memory) > 0


def test_commit_requires_repetition_threshold():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3),
                        energy=1000.0, harvest=1.0)
    for step in range(1, 6):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    assert not kernel.memory.contains(
        kernel.crystal.generate("A"), kernel.crystal.generate("B"))

    kernel.observe("B", energy_cost=1.0)
    assert kernel.memory.contains(
        kernel.crystal.generate("A"), kernel.crystal.generate("B"))


def test_memory_is_sublinear():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=10),
                        energy=1000.0, harvest=1.0)
    palette = [f"state:{i}" for i in range(256)]
    for i in range(200_000):
        kernel.observe(palette[i % 256], energy_cost=1.0)
    ratio = len(kernel.memory) / kernel.visited
    assert 0.0 < ratio < 0.05
    assert len(kernel.cone) <= 512


def test_guardian_blocks_forbidden_region():
    guardian = Guardian(energy=100.0)
    guardian.add_forbidden(Vec3(0.0, 0.0, 0.0), radius=1.0)
    assert not guardian.region_allowed(Vec3(0.1, 0.0, 0.0))
    assert guardian.region_allowed(Vec3(5.0, 0.0, 0.0))


def test_snapshot_roundtrip():
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    for step in range(1, 40):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    snap = kernel.snapshot()

    restored = VCCSKernel(energy=1000.0, harvest=1.0)
    restored.load(snap)
    assert restored.crystal.seed == kernel.crystal.seed
    assert restored.phase == kernel.phase
    assert set(restored.memory.edges) == set(kernel.memory.edges)


def test_energy_bounds_commit():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3))
    kernel.guardian.energy = 0.0
    for step in range(1, 20):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    assert len(kernel.memory) == 0


def test_span_gate_blocks_short_edges():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3,
                                            span_threshold=1000),
                        energy=1000.0, harvest=1.0)
    for step in range(1, 60):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    assert len(kernel.memory) == 0


def test_span_gate_allows_persistent_edges():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3,
                                            span_threshold=4),
                        energy=1000.0, harvest=1.0)
    for step in range(1, 30):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    assert len(kernel.memory) > 0


def test_crowding_merge_keeps_memory_bounded():
    policy = CommitPolicy(repetition_threshold=1, crowding=True)
    kernel = VCCSKernel(policy=policy, energy=1000.0, harvest=1.0)
    kernel.memory.capacity = 20
    palette = [f"state:{i}" for i in range(64)]
    for i in range(5000):
        kernel.observe(palette[i % len(palette)], energy_cost=1.0)
    assert len(kernel.memory) <= 20
    assert kernel.abstractions > 0


def test_guardian_projection_clamps_and_pushes_out():
    guardian = Guardian(energy=100.0, max_rate=1.0)
    guardian.add_forbidden(Vec3(0.0, 0.0, 0.0), radius=1.0)
    projected = guardian.project(Vec3(5.0, 0.0, 0.0))
    assert abs((projected.x ** 2 + projected.y ** 2 + projected.z ** 2) ** 0.5
               - 1.0) < 1e-6
    inside = guardian.project(Vec3(0.1, 0.0, 0.0))
    assert guardian.region_allowed(inside)


def test_predict_after_training():
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    cycle = [f"s{i}" for i in range(8)]
    for i in range(4000):
        kernel.observe(cycle[i % len(cycle)], energy_cost=1.0)
    for i, experience in enumerate(cycle):
        expected = cycle[(i + 1) % len(cycle)]
        assert kernel.predict(experience) == expected


def test_energy_paces_phase():
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    cycle = [f"s{i}" for i in range(8)]
    phase0 = kernel.phase
    for i in range(200):
        kernel.observe(cycle[i % len(cycle)], energy_cost=0.0)
    assert kernel.phase == phase0
    assert len(kernel.memory) == 0

    for i in range(2000):
        kernel.observe(cycle[i % len(cycle)], energy_cost=1.0)
    assert kernel.phase > phase0
    assert len(kernel.memory) > 0


def test_hash_vectors_cross_language():
    # These exact 64-bit FNV-1a values are asserted identically in the C++ suite
    # (firmware/tests/test_guarantees.cpp), proving cross-substrate identity.
    assert VirtualCrystal(42).generate("scene:alpha") == 0x1B2ACBD8C10E0BB
    assert VirtualCrystal(0x6A6E65).generate("A") == 0xD58D994CC6DAD8B3
    assert VirtualCrystal(7).generate("warm:motor:rise") == 0x43A746B9D9EEFD07


def test_prediction_prefers_stronger_successor():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3),
                        energy=1000.0, harvest=1.0)
    # A->C is noisy (low confidence) and inserted first; A->B is stable (high).
    for i in range(10):
        kernel.observe("A", energy_cost=1.0)
        kernel.observe("C", energy_cost=1.0 if i % 2 else 5.0)
    for _ in range(10):
        kernel.observe("A", energy_cost=1.0)
        kernel.observe("B", energy_cost=1.0)
    assert kernel.predict("A") == "B"


def test_outcome_plasticity():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3),
                        energy=1000.0, harvest=1.0)
    a = kernel.crystal.generate("A")
    b = kernel.crystal.generate("B")
    for step in range(1, 7):
        kernel.observe("A" if step % 2 else "B", energy_cost=1.0)
    w0 = kernel.memory.edges[(a, b)].weight
    kernel.feedback(True)
    w1 = kernel.memory.edges[(a, b)].weight
    kernel.feedback(False)
    w2 = kernel.memory.edges[(a, b)].weight
    assert w1 > w0
    assert w2 < w1


def test_random_fuzz_invariants():
    import random
    rng = random.Random(1)
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=5),
                        energy=1000.0, harvest=1.0)
    for _ in range(20_000):
        kernel.observe(f"e{rng.randrange(300)}", energy_cost=1.0)
        assert len(kernel.cone) <= 512
        assert len(kernel.memory) <= kernel.memory.capacity
    assert kernel.visited == 20_000


def test_determinism_under_fuzz():
    import random

    def run():
        rng = random.Random(99)
        k = VCCSKernel(seed=5, policy=CommitPolicy(repetition_threshold=4),
                       energy=1000.0, harvest=1.0)
        for _ in range(5000):
            k.observe(f"e{rng.randrange(200)}", energy_cost=1.0)
        return set(k.memory.edges)

    assert run() == run()


def test_closed_loop_settles_without_delay():
    from vccs.plant import FirstOrderPlant

    plant = FirstOrderPlant()
    kernel = VCCSKernel(energy=1000.0, harvest=1.0)
    kernel.guardian.max_rate = 2.0
    setpoint, kp, dt = 1.0, 30.0, 0.01
    for _ in range(3000):
        u = kernel.guardian.project(Vec3(kp * (setpoint - plant.y), 0.0, 0.0)).x
        plant.step(u, dt)
        kernel.observe(f"y{plant.y:.3f}", energy_cost=1.0)
    assert abs(setpoint - plant.y) < 0.05


def test_snapshot_json_roundtrip_full_state():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3),
                        energy=1000.0, harvest=1.0)
    cycle = [f"s{i}" for i in range(8)]
    for i in range(4000):
        kernel.observe(cycle[i % len(cycle)], energy_cost=1.0)

    restored = VCCSKernel()
    restored.load(Snapshot.from_json(kernel.snapshot().to_json()))

    assert restored.phase == kernel.phase
    assert restored.visited == kernel.visited
    assert restored.guardian.energy == kernel.guardian.energy
    assert restored.harvest == kernel.harvest
    assert list(restored.cone.active) == list(kernel.cone.active)
    assert set(restored.memory.edges) == set(kernel.memory.edges)
    for i, experience in enumerate(cycle):
        assert restored.predict(experience) == kernel.predict(experience)


def test_generalisation_to_similar_experience():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=3),
                        energy=1000.0, harvest=1.0)
    seq = ["warm motor rise", "cold motor rise",
           "warm motor fall", "cold motor fall"]
    for i in range(4000):
        kernel.observe(seq[i % len(seq)], energy_cost=1.0)

    similar = kernel.similar("warm motor climb", threshold=0.2)
    assert any("warm" in s and "motor" in s for s in similar)
    assert kernel.predict_generalised("warm motor climb") is not None


def test_flash_rate_limit():
    policy = CommitPolicy(repetition_threshold=1, commit_interval_ticks=100,
                          commit_budget=2)
    kernel = VCCSKernel(policy=policy, energy=1000.0, harvest=1.0)
    palette = [f"s{i}" for i in range(50)]
    for i in range(2000):
        kernel.observe(palette[i % len(palette)], energy_cost=1.0)
    assert 0 < kernel.memory.writes <= 2 * (2000 // 100 + 1)


def test_adaptive_threshold_runs():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=5,
                                            adaptive=True),
                        energy=1000.0, harvest=1.0)
    for i in range(2000):
        kernel.observe(f"s{i % 300}", energy_cost=1.0)
    assert kernel.policy.repetition_threshold >= 2
    assert len(kernel.memory) > 0


def test_similarity_crowding_merge():
    kernel = VCCSKernel(policy=CommitPolicy(repetition_threshold=1),
                        energy=1000.0, harvest=1.0)
    kernel.memory.capacity = 3
    seq = ["warm motor rise", "warm motor fall",
           "cold motor rise", "cold motor fall"]
    for i in range(2000):
        kernel.observe(seq[i % len(seq)], energy_cost=1.0)
    assert len(kernel.memory) <= 3
    assert kernel.abstractions > 0


def test_swarm_coherence_metric():
    def edges(seed):
        k = VCCSKernel(seed=seed, energy=1000.0, harvest=1.0)
        for i in range(3000):
            k.observe(f"scene:{i % 8}", energy_cost=1.0)
        return set(k.memory.edges)

    assert edges(0x6A6E65) == edges(0x6A6E65)
    assert edges(1) != edges(2)