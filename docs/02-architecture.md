# 02: Architecture

VCCS is built from four irreducible components. Each has a precise role and
maps directly onto a hardware resource.

1. **Virtual Crystal**, the unbounded latent state space.
2. **Excitation Cone**, the bounded active region.
3. **Invariant Memory**, sparse, repetition-carved structure.
4. **Guardian**, the physical feasibility filter.

The central invariant that ties them together:

> All per-step computation scales with `|C(t)|` (the excitation cone), never
> with `|X|` (the crystal).

## 2.1 The Virtual Crystal (state space)

Let `X` be the state space. `X` is **not enumerated**. States are generated
lazily from a deterministic function of `(experience)`; unvisited regions
consume zero energy and zero memory.

The crystal is a *possibility space*, not a database. This is the fundamental
difference from maps, graphs, or tensors that are stored in full: storing the
whole map is what makes conventional SLAM grow without bound, whereas the
crystal is only ever sampled.

A coordinate generator must be:

- **Deterministic**, identical `(seed, experience)` yields an identical
 coordinate. This is what makes the system reproducible and what lets two
 agents with the same seed share a phase space.
- **Lazy**, no coordinate is materialized until it is visited.

See `python/vccs/crystal.py` and `firmware/src/coordinate.cpp`.

## 2.2 The Excitation Cone (active cognition)

At time `t`, cognition is restricted to a finite subset

```
C(t) ⊂ X
```

with the following properties:

- `|C(t)| ≤ 512`, a **hard cap**, not a target.
- Defined by a **center** (focus / intent) and a **radius** (exploration vs.
 execution).
- Moves continuously through `X`.

Only states inside `C(t)` are evaluated, compared, and used for action
selection. Because the cap is structural, per-step cost is constant regardless
of how long the system has run or how large `X` is.

The cone is maintained as a bounded FIFO with energy decay: newest points are
most "active", old points fade and are evicted. See
`python/vccs/excitation_cone.py` and `firmware/src/excitation_cone.cpp`.

## 2.3 Timescale separation

The architecture enforces three distinct timescales. The separation is
**critical**: learning is forbidden from destabilizing action.

| Layer | Function | Mutability | Storage |
| :--- | :--- | :--- | :--- |
| Excitation | Acting & thinking | Every cycle | Fast SRAM (DTCM) |
| Consolidation | Evidence accumulation | Slow | DRAM / AXI SRAM |
| Memory | Invariants | Rare | Flash / NVM |

Each layer has a deadline, and a slower layer may never delay a faster one. The
mechanism that enforces this on real hardware is DMA (see
[05, Hardware](05-hardware-embedded.md)); in the reference model it is simply
the separation of the `ExcitationCone`, `ConsolidationBuffer`, and
`InvariantMemory` objects.

## 2.4 Memory as invariant carving

Memory does not store states. It stores **relations that survive repetition**.
An edge `e_ij` is committed to memory only if:

1. it has been traversed at least `k` times,
2. its cost variance is below a threshold,
3. it passes the Guardian's feasibility constraints, and
4. the energy budget allows persistence.

Formally memory is a sparse subset `M ⊂ X × X` with `|M| ≪ |X|`, and its growth
is sublinear in experience. The details, including the persistence register and
the temporal commitment gate, are in
[03, Memory and Learning](03-memory-and-learning.md).

## 2.5 The Guardian (physical feasibility)

The Guardian is **not** ethical, symbolic, or goal-driven. It enforces:

- energy limits,
- actuation constraints,
- forbidden regions,
- rate-of-change bounds.

An action is permitted only if it is physically feasible *at that moment*. This
converts physics into a first-class computational constraint. The Guardian never
reasons; it only filters. See `python/vccs/guardian.py` and
`firmware/src/guardian.cpp`.

## 2.6 How it fits together

```
 intent
 │
 ▼
 ┌─────────────┐ sample ┌──────────────────┐
 │ Crystal │──(experience)──▶│ Excitation Cone │ ≤512, DTCM
 │ (lazy X) │ │ (thinking) │
 └─────────────┘ └───────┬──────────┘
 │ traversal
 ▼
 ┌──────────────────┐
 │Consolidation Buf │ AXI SRAM
 │ (experience) │
 └───────┬──────────┘
 │ commit (rare, gated)
 ▼
 ┌──────────────────┐
 │ Invariant Memory │ Flash
 │ (knowledge) │
 └──────────────────┘
 Guardian ── filters actions and commits at every stage
```

The arrows point from fast to slow. Nothing points back up quickly enough to
destabilize the cone, that is the whole point of the timescale firewall.