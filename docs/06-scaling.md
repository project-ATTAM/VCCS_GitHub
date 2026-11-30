# 06: Scaling

A single VCCS kernel running on a microcontroller is the minimal case. This
document describes how the same architecture scales, first to many kernels on
one chip, then to heterogeneous CPU-GPU fabrics, and finally to phase-locked
swarms.

## 6.1 The scaling challenge: from MCU to swarm

The architecture is *defined* by its bounds, so "scaling" does not mean growing
the active region. It means replicating bounded kernels and coupling them without
relaxing any bound. Three regimes:

1. **Single core (MCU).** One excitation cone, one consolidation buffer, one
 flash region. The reference firmware target.
2. **Many cores (SoC / multi-MCU).** Multiple cones share a crystal via a
 deterministic seed, so they explore the same possibility space without
 communicating.
3. **Swarm (many MCUs).** Identical seeds produce mathematically aligned phase
 spaces; coherence is a property of the seed, not of a network link.

## 6.2 Why replication is cheap

Because per-step cost is bounded by the cone (a constant) and memory grows like
`log t`, replicating the kernel is an additive cost, not a multiplicative one.
A thousand kernels cost a thousand times the per-kernel constant, not a thousand
times a growing quantity. This is the structural reason the design scales.

## 6.3 Heterogeneous CPU-GPU fusion

For workloads that need more throughput than one MCU can supply, the natural
mapping is **kernel fusion** across a CPU-GPU fabric:

| Stage | Runs on | Why |
| :--- | :--- | :--- |
| Coordinate generation | GPU (data-parallel) | Independent hashes per (experience) |
| Cone update / action scoring | CPU (latency-critical) | Bounded, branchy, must stay in the fast loop |
| Consolidation statistics | GPU (throughput) | Large, independent accumulators |
| Commit / flash | CPU (rare, gated) | Must respect endurance and energy budget |

The key constraint is that **the fast loop stays on the CPU**. The GPU may
generate candidate coordinates and accumulate statistics in bulk, but it may not
enter the decision path. This preserves the timescale firewall of
[05, Hardware](05-hardware-embedded.md) at the scale of a datacenter.

## 6.4 Benefits and implications

- **Throughput without bound relaxation.** More silicon, same bounds.
- **Energy proportionality.** Idle kernels cost ~0; only active cones draw power.
- **Graceful degradation.** Losing a kernel loses only its cone, not the shared
 crystal.
- **Verifiability at scale.** Every kernel is the same small, provable object.

## 6.5 What scaling does *not* change

The three stability conditions of [04, Stability](04-stability.md) are
per-kernel and therefore hold for every replica. Scaling out does not create a new
loop that can oscillate; it creates more copies of a loop that cannot. This is why
VCCS can claim stability at the swarm scale without a new proof.