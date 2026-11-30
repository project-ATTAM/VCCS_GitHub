# VCCS Documentation

This directory is the conceptual and mathematical description of VCCS. It is
written to be read in order, but each document stands on its own.

| # | Document | What it covers |
| :-- | :--- | :--- |
| 00 | [Project-ATTAM and VCCS](00-project-attam.md) | The wider ATTAM programme, the biological blueprint, and why VCCS is released |
| 01 | [Introduction](01-introduction.md) | The problem, the core claim, and the cognitive trilemma |
| 02 | [Architecture](02-architecture.md) | The four components and how they fit together |
| 03 | [Memory and Learning](03-memory-and-learning.md) | Invariant carving, the persistence register, temporal commitment |
| 04 | [Stability](04-stability.md) | The seizure boundary and the three-layer time model |
| 05 | [Hardware: Embedded Mapping](05-hardware-embedded.md) | STM32H723ZGT6 memory map, DMA, CORDIC, Guardian |
| 06 | [Scaling](06-scaling.md) | From MCU to swarm; heterogeneous CPU-GPU fusion |
| 07 | [Developmental Cognition](07-developmental-cognition.md) | The four commitments and embodiment transfer |
| 08 | [Limitations and Future Work](08-limitations-and-future-work.md) | What this does *not* claim, and where it goes next |
| 09 | [Figures](09-figures.md) | Reproducible plots of the recorded results |
| 10 | [Capabilities](10-capabilities.md) | What the v1.0 substrate does |
| - | [Glossary](glossary.md) | Terms used throughout |

## How to read this

- If you want the **short version**, read the top-level [README](../README.md)
 and then [02: Architecture](02-architecture.md).
- If you want the **theory**, read 01 → 04 in order.
- If you want to **build it**, read 05 and then the
 [firmware README](../firmware/README.md).
- If you want to **run it in an afternoon**, read the
 [python README](../python/README.md).

## A note on tone

VCCS deliberately avoids the language of products and roadmaps. It is an
architecture and a set of falsifiable claims. Where a claim rests on an
assumption, the assumption is stated. Where a bound is a hard architectural
limit rather than a tunable parameter, that distinction is made explicit.