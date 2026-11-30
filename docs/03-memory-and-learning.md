# 03: Memory and Learning

Memory in VCCS is not a store of states. It is the residue of repeated,
reliable interaction. This document defines *commitment*, the moment an
experience becomes knowledge, and the machinery that supports it.

## 3.1 Why memory must stay sparse

If memory grew with experience, VCCS would be an ordinary growing-map system and
would inherit the scaling problems described in [01](01-introduction.md). Instead,
memory is bounded by a simple requirement: an edge is only kept if it keeps
proving itself.

Let:

- `N_active = 512`, cone size, constant.
- `N_visited(t)`, unique coordinates visited by time `t`.
- `N_mem(t)`, committed memories by time `t`.

**Theorem (Sparse Memory).**

```
N_mem(t) / N_visited(t) ~ log t / t → 0 as t → ∞
```

*Sketch.* Commitment requires `k` repetitions of the same edge. Under
exploratory behaviour the probability of `k` repetitions decays roughly as
`t^-(k-1)`, so most edges are traversed once and forgotten. Memory therefore
becomes vanishingly sparse relative to experience.

The reference demo `python/examples/scaling_demo.py` illustrates this: after one
million steps only a fraction of a percent of experience is committed.

## 3.2 The commitment criteria

An edge `e = (from, to)` becomes a candidate for permanent memory only when **all**
of the following hold:

| Criterion | Symbol | Meaning |
| :--- | :--- | :--- |
| Repetition | `repetitions ≥ k` | seen often enough (default `k = 10`) |
| Stability | `variance < ε` | cost is consistent, not noise |
| Confidence | `confidence ≥ c` | inverse coefficient of variation is high enough |
| Feasibility | `Guardian.approves(e)` | physically realizable |
| Energy | `energy_available` | budget allows a flash write |

The repetition threshold is not arbitrary. A flash-friendly commit rate (see
[05](05-hardware-embedded.md)) combined with a 10-year lifetime yields roughly one
commit every few minutes, which in turn sets a natural repetition bar. The number
`k ≈ 10` also matches the order of magnitude at which a dog learns a new
association, the system is not tuned to beat biology at data efficiency so much
as to sit at the same sparse-coding operating point.

## 3.3 The persistence register

To evaluate the repetition and stability criteria in `O(1)` per step, each
candidate edge carries a small **persistence register** in the consolidation
buffer:

```c
typedef struct {
 uint16_t from_node;
 uint16_t to_node;
 float mean_cost; // running mean
 float variance; // running variance (Welford)
 uint16_t repetitions; // consecutive survivals
 uint32_t last_seen; // tick of last observation
} EdgeCandidate;
```

The register is updated with constant-time running statistics; no history is
kept. This is what makes "experience" cheap and "knowledge" rare.

## 3.4 Temporal commitment gate

Repetition alone is not enough, the repetitions must be *temporally coherent*.
An edge that is seen `k` times but spread across a span in which the underlying
relationship has drifted is not an invariant; it is a coincidence.

The **temporal commitment gate** therefore requires that the `k` survivals occur
within a bounded temporal window, and that the edge remains within the active set
long enough to accumulate them. This is why the reference kernel uses a
consecutive-survival counter rather than a lifetime count: an edge whose
endpoints are evicted from the 512-point cone before it can repeat is never
committed, regardless of how often the pair appears in the raw stream.

The practical consequence (demonstrated in `python/examples/associative_learning_demo.py`):
fast, high-frequency test patterns that evict their own endpoints before
`k` consecutive survivals accumulate will *not* commit. Slower, persistent
sensorimotor patterns will. This is a feature: the gate rejects exactly the kind
of aliased, high-frequency noise that would otherwise pollute memory.

## 3.5 Associative learning

The same machinery supports associative links. When two coordinates are
co-active, the edge between them accumulates strength; once the strength crosses
the commitment threshold the association is carved into memory. Because the
threshold is on the order of ten repetitions, associations form at roughly the
same rate as animal learning and orders of magnitude below dense embedding
schemes, see `python/examples/associative_learning_demo.py`.

## 3.6 What memory is not

- It is **not** episodic recall. Individual experiences are not retained.
- It is **not** a world model. There is no stored map.
- It is **not** statistical generalization in the learned-embedding sense. The
 behaviour is deterministic given the seed and the experience stream.

What survives is structure: relations that held up under repetition and passed
the feasibility filter. That is the residue VCCS calls *knowledge*.