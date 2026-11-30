# VCCS Python Reference Model

A small, dependency-light implementation of the Virtual Crystal Cognitive
Substrate. It is the **executable specification**: if the docs and the code ever
disagree, the code plus its tests win, and the docs are the bug.

No third-party runtime dependencies, only the standard library. `pytest` is used
for the tests.

## Install

```bash
python -m pip install -e .
```

## Run the tests

```bash
python -m pytest -q
```

## Run the demos

```bash
python examples/scaling_demo.py # memory stays flat as experience grows
python examples/associative_learning_demo.py # repetition -> commitment
python examples/damage_cognition_demo.py # stable structure under input noise
python examples/damage_tolerance_demo.py # graceful degradation + recovery
python examples/swarm_coherence_demo.py # identical seeds, no communication
python examples/predictive_demo.py # memory drives one-step prediction
python examples/energy_paced_demo.py # cognition paced by energy, not a clock
python examples/closed_loop_demo.py # control a plant; seizure boundary
python examples/generalisation_demo.py # novel-but-similar experience
python examples/dsss_damage_demo.py # learn damage-response invariants
```

## Package layout

```
vccs/
├── types.py Vec3, EdgeCandidate, EdgeRecord, CommitPolicy, Snapshot
├── crystal.py VirtualCrystal, lazy deterministic coordinate generator
├── excitation_cone.py ExcitationCone, bounded active region (<=512)
├── memory.py ConsolidationBuffer + InvariantMemory (crowding merge)
├── guardian.py Guardian, filter + project to closest feasible action
└── kernel.py VCCSKernel, the four components in one bounded step
```

## The model in 20 lines

```python
from vccs import VCCSKernel

k = VCCSKernel(seed=42)
for tick in range(10_000):
 k.step(f"scene:{tick % 8}", energy_cost=0.001)

print(len(k.memory), "invariants carved from", k.visited, "steps")
```

## What the demos show

- **scaling_demo**, `committed / visited` falls toward zero; the cone stays
 pinned at 512.
- **associative_learning_demo**, a persistent pair commits after ~`k`
 presentations, while a high-frequency stream whose endpoints are evicted from
 the cone never commits.
- **damage_cognition_demo**, once structure is crystallised, corrupted input
 does not erase it.
- **damage_tolerance_demo**, structure survives partial memory loss and
 re-crystallises.
- **swarm_coherence_demo**, agents sharing a seed stay 100% coherent with no
 communication.
- **predictive_demo**, committed invariants drive one-step prediction (8/8).
- **energy_paced_demo**, cognition advances with energy, not a clock.
- **dsss_damage_demo**, persistent sensor→damage relations crystallise while
 noise is ignored.

See [../docs/](../docs/) for the theory (including
[10, Capabilities](../docs/10-capabilities.md)) and
[../firmware/README.md](../firmware/README.md) for the embedded C++ version.