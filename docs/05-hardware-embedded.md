# 05: Hardware: Embedded Mapping

VCCS is designed to map onto commodity embedded hardware. This document describes
the reference target, the **STM32H723ZGT6** (Cortex-M7 @ 550 MHz), and how each
architectural layer lands on a physical resource. The mapping is **structural, not
coincidental**: the silicon already enforces a separation of timescales, which is
exactly what the architecture requires.

## 5.1 Why this chip

Key resources used explicitly:

**On-chip memory**

- Flash: 1 MB internal
- SRAM:
 - 128 KB DTCM (zero-wait, CPU only)
 - 512 KB AXI SRAM (shared, DMA-capable)
 - 64 KB SRAM4 (backup / low priority)

**Accelerators**

- CORDIC (trig, vector magnitude, normalization)
- DMA (MDMA + BDMA + DMA1/2)
- FPU (double precision)

**Buses**

- AXI (CPU ↔ SRAM ↔ DMA)
- AHB/APB (peripherals)

## 5.2 Cognitive meaning by physical address

| Function | Hardware | Tier |
| :--- | :--- | :--- |
| Excitation cone | DTCM / cache SRAM | Tier 0, thinking |
| Consolidation | AXI SRAM + DMA | Tier 1, experience |
| Memory | Flash / NVM | Tier 2, knowledge |
| Vector math | CORDIC / FPU | - |
| Timescale separation | DMA + bus arbitration | - |

### Tier 0, Excitation Cone (fast thought)

Lives in **DTCM** (128 KB): single-cycle access, no DMA interference,
deterministic latency. Contents: cone center, intent, radius, the ≤512 active
node indices, local traversal counters, and Guardian state. This region mutates
every cycle, has zero persistence, and never touches flash. It is *thinking*, not
*remembering*.

### Tier 1, Consolidation Buffer (experience)

Lives in **AXI SRAM** (512 KB): DMA-accessible, large enough for probabilistic
evidence, CPU-visible but non-blocking. An append-only ring buffer of
`EdgeCandidate` records indexed by `hash(from, to)`. Written by DMA burst from
DTCM when a traversal threshold is crossed, so the CPU never stalls. This region
is noise-heavy, redundant, time-decaying, and replaceable. It is *experience*, not
*knowledge*.

### Tier 2, Invariant Memory (knowledge)

Lives in **internal Flash** (1 MB), laid out as:

```
[ Bootloader ]
[ Firmware ]
[ Crystal Memory Region ]
 ├── Header
 ├── Node Table
 ├── Edge Log (append-only)
 └── Invariant Metadata
```

Writes are sequential, append-only, and rare, and occur only when
`repetitions ≥ k`, `variance < ε`, the Guardian approves, and the energy budget
allows. Records are immutable once written and power-fail safe. This is memory
that *earned permanence*.

## 5.3 The commit rate is set by flash endurance

Flash endurance, not convenience, sets the commit rate. For the STM32H7
(10k erase cycles, 32-byte program width, 10-year continuous lifetime):

```
MAX_WRITES_PER_SECOND =
 (FLASH_ERASE_CYCLES * FLASH_SECTOR_SIZE / FLASH_PROGRAM_WIDTH)
 / (SYSTEM_LIFETIME_HOURS * 3600)
 ≈ 0.0058 writes/second (≈ 1 write every 172 seconds)
```

The commit path therefore includes a rate limiter and a daily write budget in
addition to the repetition / variance / confidence / feasibility criteria. See
`firmware/src/invariant_memory.cpp`.

## 5.4 CORDIC: cheap, deterministic math

CORDIC is used in the fast loop for vector normalization (intent), distance
computation, and dot products for action scoring. It replaces `sqrt()` and the
trig library with a deterministic, lower-power, fixed-latency primitive, which is
what makes "physics-respecting math" embedded-safe. See
`firmware/src/cordic.cpp`.

## 5.5 DMA as a timescale firewall

DMA is not an I/O convenience here; it is the **timescale firewall**. It moves
traversal statistics to AXI SRAM, compacts candidate edges, snapshots
consolidation buffers, and prepares flash write payloads. Its guarantees:

- learning never blocks acting,
- memory growth never destabilizes control,
- flash writes never occur in ISR context.

This is the concrete mechanism by which the system avoids cognitive "seizure" by
construction (see [04, Stability](04-stability.md)).

## 5.6 Execution loop (hard real-time)

```c
while (1) {
 read_sensors(); // 1. sense
 update_intent_cordic(); // 2. update intent
 update_active_nodes(); // 3. update excitation cone
 score_candidates(); // 4. score actions
 select_feasible_action(); // 5. Guardian filter
 execute_action(); // 6. act
 increment_local_counter(); // 7. record traversal
 maybe_dma_to_consolidation(); // 8. DMA trigger if threshold crossed
}
```

Flash writes never appear in this loop. They are scheduled separately.

## 5.7 Load analysis

- **CPU:** mostly vector math and branching; well under budget at 550 MHz.
- **DTCM:** ~40-60 KB used of 128 KB.
- **AXI SRAM:** scalable, mostly empty.
- **Flash:** infrequent writes, localized reads, endurance preserved.
- **Power:** active region bounded, no runaway memory, no quadratic scaling.

The design fits comfortably on the H723. The linker script in
`firmware/linker/STM32H723VCCS.ld` places each tier in its physical region and
asserts that the excitation cone stays within its DTCM budget.