# 04: Stability

The stability claim is the strongest thing VCCS asserts, so it is stated most
carefully. This document defines the **seizure boundary**, the **three-layer time
model**, and the resulting **stability theorem**.

## 4.1 The seizure boundary

Across domains, neurology, mechanics, robotics, instability appears when loop
latency approaches the system's own response time:

```
τ_loop ≥ ½ · T_system
```

This is the **seizure boundary**. A tonic-clonic seizure, regenerative chatter in
precision machining, high-speed vehicle wobble, servo limit-cycle ringing, and
flash-crash feedback loops are all the same failure mode observed in different
substrates: a feedback path whose delay is a large fraction of the period of the
dynamics it is trying to control.

VCCS does not try to tune its way around this boundary. It avoids it **by
construction**:

- The excitation cone bounds loop complexity (at most 512 points are ever in the
 loop).
- Learning occurs off the fast path (consolidation and memory are firewalled by
 DMA / object separation).
- Memory writes are deferred and gated (they cannot occur in the fast loop).

There is no parameter setting that can induce runaway oscillation without first
violating a hard architectural limit. That is the sense in which stability is
"architectural, not statistical."

## 4.2 Three layers of time

A recurring source of confusion is that "creation" and "discovery" appear
simultaneous while "processing" and "storage" clearly take real time. Both are
true, they are simply different layers.

| Layer | What is synchronous | What has latency |
| :--- | :--- | :--- |
| **Logical** | Creation & discovery (within a tick) | None |
| **Physical** | Nothing | Processing & storage |
| **Architectural** | Completion deadlines | Execution time |

1. **Logical time (synchronous creation-discovery).** World generation and
 invariant testing happen within a single tick with no causal dependency
 crossing the tick boundary. This eliminates temporal asymmetry in learning.
2. **Physical time (processing latency).** Cone updates, Guardian filtering, DMA
 transfers, and flash writes take real time. These latencies must respect the
 seizure boundary.
3. **Architectural time (timescale separation).** The fast loop (thinking),
 medium loop (learning), and slow loop (memory) each have a deadline, and each
 must complete before its deadline to preserve stability.

## 4.3 The key insight: latency moves up a level

In a traditional sense→think→act→learn pipeline, latency sits *between*
cognitive steps:

```
Sense → [latency] → Think → [latency] → Act → [latency] → Learn
```

In VCCS, creation and discovery are co-resident within a tick, and latency sits
*after* cognitive completion:

```
At tick t:
 generate world
 perceive & test invariants # logically simultaneous
 [physical latency] → process & store
```

The latency has not been ignored; it has been moved outside the learning loop.

## 4.4 The stability theorem

> **Theorem (VCCS Stability).** A VCCS system is stable if and only if:
>
> 1. **Logical synchrony**, no creation-discovery dependency spans a tick
> boundary.
> 2. **Physical boundedness**, all processing completes within its allocated
> slice:
> `τ_think + τ_learn + τ_store < ½ · T_system`, where `T_system` is the
> fastest meaningful environmental change.
> 3. **Architectural isolation**, timescale separation prevents slow operations
> from delaying fast ones.
>
> All three conditions are necessary; missing any one leads to instability.

The half-period rule still applies, but to a different segment of the pipeline.
In a traditional system it bounds `τ_sense→act`. In VCCS it bounds
`τ_process` (logical decision to physical completion). The seizure boundary has
not disappeared; it has been relocated to the part of the pipeline that can
actually oscillate.

## 4.5 What this buys, and what it costs

By acknowledging all three layers, VCCS keeps the breakthrough (no learning
asymmetry), answers the valid criticism (physical latency matters), and remains
physically realizable (it runs on real hardware). The cost is capability: the
system gives up one-shot learning, episodic recall, and statistical
generalization in exchange for deterministic, provable stability. For embedded
systems that must not fail, that is the right trade, see
[08, Limitations](08-limitations-and-future-work.md).

## 4.6 Empirical check

The claim is not only asserted, it is exercised. `examples/closed_loop_demo.py`
runs the substrate in a real control loop against a first-order plant through the
Guardian. With no loop delay the error settles; as the delay grows past the
half-period threshold the loop oscillates. That is the seizure boundary observed,
not postulated. The formal proof remains a target; the experiment is the evidence
that the boundary is real.