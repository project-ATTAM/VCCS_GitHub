# Glossary

| Term | Definition |
| :--- | :--- |
| **ATTAM** | *All Things To All Machines*, the physics-first research programme. |
| **VCCS** | Virtual Crystal Cognitive Substrate, ATTAM's edge-AI component; the subject of this repository. |
| **Virtual Crystal** | The unbounded, lazily-generated state space `X`. Never enumerated. |
| **Coordinate** | A point in `X`, generated deterministically from `(seed, experience)`. |
| **Excitation Cone** | The bounded active region `C(t)`, hard-capped at 512 points. The locus of all per-step computation. |
| **Center / Intent** | The focus of the cone; the goal gradient that moves it through `X`. |
| **Radius** | Exploration-vs-execution scale of the cone. |
| **Consolidation Buffer** | The experience layer (AXI SRAM) holding `EdgeCandidate` statistics. |
| **Invariant Memory** | The knowledge layer (Flash) holding committed edges. |
| **Edge** | A relation `e_ij` between two nodes; the unit of memory. |
| **Commitment** | The act of promoting a candidate edge to invariant memory after it passes all criteria. |
| **Persistence Register** | The constant-time running statistics attached to a candidate edge. |
| **Commit Threshold (`k`)** | Minimum coherent repetitions before an edge may commit (default 10). |
| **Guardian** | The physical feasibility filter (energy, actuation, forbidden regions, rate bounds). Not an ethical agent. |
| **Seizure Boundary** | The instability condition `τ_loop ≥ ½·T_system`. |
| **Timescale Firewall** | The DMA / object separation that prevents slow operations from delaying fast ones. |
| **DTCM** | Tightly-coupled memory on STM32H7; zero-wait, CPU-only. Tier 0. |
| **AXI SRAM** | Shared, DMA-capable SRAM on STM32H7. Tier 1. |
| **CORDIC** | A shift-and-add algorithm for trig/vector math; used for deterministic, cheap vector operations. |
| **Logical / Physical / Architectural time** | The three temporal layers of the stability model. |
| **Developmental cognition** | The framing of VCCS as structure carved by interaction over time. |
| **Learning perimeter** | The region around the current embodiment within which invariants are candidates for commitment. |
| **Snapshot** | A serializable capture of `(seed, phase, committed invariants)` for transfer across embodiments. |
| **Phase** | A physical (energy-advancing) counter, not a wall clock. |