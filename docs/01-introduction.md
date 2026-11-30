# 01: Introduction

## The problem

Most artificial cognitive systems implicitly assume that memory and computation
scale with the size of the problem space. That assumption leads to architectures
that are each unsatisfactory in a different way:

- **Dense and energy-intensive**, e.g. neural networks, whose activation and
 parameter memory grow with model and input size.
- **Brittle and combinatorial**, e.g. symbolic planners, whose search space
 grows exponentially with depth.
- **Unstable under feedback and delay**, e.g. high-gain adaptive controllers,
 which oscillate once loop latency approaches the system time constant.

Biological systems do not operate this way. Brains do not activate all neurons
simultaneously, nor do they store complete world models. They maintain small,
moving regions of activity and commit structure to memory only when interaction
is repeated and reliable.

VCCS formalizes that observation into a concrete architecture and argues that
it is not merely biologically plausible but **physically necessary**.

## Core claim

> Cognition is only stable when active processing is strictly bounded in space,
> time, and energy, and when long-term memory is limited to invariants extracted
> through repetition.

The Virtual Crystal Cognitive Substrate (VCCS) makes these bounds **explicit and
architectural** rather than emergent. They are not learned, tuned, or hoped for;
they are structural properties of the machine.

## The cognitive trilemma

The three unsatisfactory families above can be read as three corners of a
trilemma. A cognitive system appears to be forced to pick two of the following
three properties and sacrifice the third:

1. **Bounded active cost**, per-step work does not grow with experience.
2. **Open-ended reach**, the space of representable situations is unbounded.
3. **Stability**, the system does not enter runaway feedback.

Dense networks buy reach and (statistically) stability at the cost of active
cost. Symbolic planners buy reach and bounded per-step logic at the cost of
combinatorial blow-up. High-gain controllers buy bounded cost and reach at the
cost of stability.

VCCS's thesis is that the trilemma is only a trilemma if memory is allowed to
scale with the problem. If memory is restricted to invariants carved by
repetition, and the active region is hard-capped, all three properties hold at
once:

- Active cost is bounded by the **excitation cone** (a constant).
- Reach is unbounded because the **virtual crystal** is generated lazily and
 never enumerated.
- Stability is guaranteed because the loop that can oscillate is the bounded
 cone, and slow operations are architecturally firewalled from it.

## What follows

The rest of the documentation makes each of these statements precise:

- [02, Architecture](02-architecture.md) defines the four components.
- [03, Memory and Learning](03-memory-and-learning.md) defines commitment.
- [04, Stability](04-stability.md) states the stability theorem and the role of
 latency.
- [05, Hardware](05-hardware-embedded.md) shows the mapping onto real silicon.
- [08, Limitations](08-limitations-and-future-work.md) states what is *not*
 claimed.

## The plain-language summary

> VCCS is a machine that explores an infinite space using a small moving window,
> remembers only what proves itself repeatedly, and never allows learning to
> destabilize action.