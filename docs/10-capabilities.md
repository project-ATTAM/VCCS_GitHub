# 10: Capabilities

What the v1.0 substrate does, as implemented in the Python executable spec
(`python/vccs/`) and mirrored in the firmware C++ core.

## Content-addressed growth

A coordinate is `node = H(seed, experience)`, FNV-1a 64, implemented identically
in both languages. The same experience grows the same node on any substrate. The
seed is the genome; the experience is the environment; the node is the phenotype.
The full state space is never materialised.

## Bounded active region

The excitation cone holds at most **512 distinct** nodes (recency with
deduplication). Per-step work is bounded by the cone, not by the size of the
crystal.

## Commitment

An edge becomes an invariant only when it passes all gates: repetition count,
temporal span, inverse-coefficient-of-variation confidence, persistence weight,
Guardian feasibility, energy availability, and the flash rate/budget window.

## Crowding abstraction

When memory is full, the weakest edge is folded into the most similar edge (by
endpoint experience, via the metric layer) with weight transfer, abstraction
through physics, not a hard wall.

## Guardian

A physics filter (energy, rate, forbidden regions) plus **projection** to the
closest feasible action, not just binary rejection.

## Prediction and generalisation

Committed edges form a per-node adjacency index; `predict()` returns the
weight-ranked successor in O(out-degree). The metric layer (token shingles +
Jaccard, MinHash LSH on host; bounded linear scan on device) lets
`predict_generalised()` reuse structure for a novel-but-similar experience.

## Outcome plasticity

`feedback(success)` reinforces the last committed edge on success and weakens it
on rejection (forgetting below a floor), closing the action→memory loop.

## Energy and pacing

Cognition is paced by energy dissipation: the phase advances only when energy is
spent, zero-energy steps neither advance nor learn, and harvested energy
sustains indefinite operation.

## Flash wear model

Commits are rate-limited by a window/budget and tracked with an endurance
counter (`endurance_remaining`), matching the flash-endurance arithmetic.

## Adaptive thresholds

The repetition threshold scales with experience density, keeping commitment
sensitive in sparse regimes and conservative in crowded ones.

## Swarm coherence

Agents sharing a seed occupy the same phase space with no communication; coherence
is measured as Jaccard overlap of committed-edge sets.

## Closed loop

A first-order plant driven through the Guardian shows the loop settling at low
delay and oscillating past the seizure boundary, the stability claim exercised,
not just asserted.

## Snapshots

A versioned JSON codec captures the full state (seed, policy, phase, energy,
cone, known map, weighted invariants) and resumes exactly.

## Portability

The same core runs on host, STM32H723, and ESP32-S3 through a thin Platform
Abstraction Layer; only the substrate differs.