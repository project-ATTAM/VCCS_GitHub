# 07: Developmental Cognition

This document frames VCCS as a *developmental* system: one whose structure is
carved by interaction over time rather than specified in advance. It introduces
the four commitments that make a system cognitive in this sense, and the
embodiment-transfer results that follow.

## 7.1 The four commitments

A system is *cognitive* in the VCCS sense when it makes four commitments:

1. **Bounded attention.** A hard cap on what is active at any instant.
2. **Deferred commitment.** Structure is written to memory only after repeated,
 reliable evidence, never one-shot.
3. **Physical feasibility.** Actions and commits pass a feasibility filter.
4. **Timescale separation.** Fast, medium, and slow loops are isolated.

These are not performance optimizations; they are the definition. A system that
drops any one of them is not a smaller VCCS, it is a different kind of system.

## 7.2 The developmental law set (minimal)

The minimal developmental law set that the reference model implements:

- **Law of Bounded Activation**, `|C(t)| ≤ 512`.
- **Law of Repetition**, commit requires `k` coherent survivals.
- **Law of Stability**, commit requires low cost variance.
- **Law of Feasibility**, commit and action require Guardian approval.
- **Law of Isolation**, slow operations never delay fast ones.

Everything else in the architecture is elaboration on these five.

## 7.3 Homology, not just performance

A stronger claim than "VCCS performs well" is "VCCS is *homologous* to
biological sparse coding": it shares structure, not just scores. The testable
predictions that follow from homology:

- Learning curves should match animal data in *order of magnitude* (roughly ten
 repetitions for a new association).
- Memory should stay flat while experience grows (the `log t` prediction).
- Forgetting should be graceful and structured, not catastrophic.

These are exercised in the Python demos; they are stated as predictions precisely
so they can fail.

## 7.4 Embodiment-specific learning and transfer

Because memory is carved from interaction, an VCCS agent's knowledge is specific
to its embodiment (its sensorimotor geometry). The framework separates:

- **Embodiment-specific learning**, the invariants that depend on the body.
- **Portable structure**, the invariants that survive a change of body.

### The learning perimeter

Learning is confined to a *perimeter* around the current embodiment. Invariants
inside the perimeter are candidates for commitment; invariants outside it are not
even evaluated. This keeps the active region bounded and makes transfer a matter
of re-deriving the perimeter, not replaying experience.

### Transfer protocol (informal)

A snapshot captures the committed invariant set plus the seed and phase. A new
embodiment loads the snapshot, re-derives its perimeter, and continues. Structure
that is genuinely embodiment-independent transfers directly; structure that is not
is simply not in the snapshot. See `python/examples/associative_learning_demo.py`
for the minimal version of "copy, paste, continue."

### Continuous identity across embodiments

Because the crystal is deterministic in `(seed, experience)`, two embodiments
that share a seed and are fed the same experience stream occupy the same region
of the same possibility space. "Identity" in VCCS is therefore the shared seed
plus the committed invariant set, not a stored self-model.

## 7.5 The developmental guarantee

> A developmental VCCS system, started from a seed and run long enough under
> physically feasible interaction, converges to a stable invariant set whose size
> grows like `log t` and whose contents are exactly the relations that survived
> the commitment criteria.

This is a guarantee about *stability and sparsity*, not about *intelligence*. It
says the system will not blow up and will not overfit; it does not say the
invariants it finds are the ones a human would call "true." That distinction is
the subject of [08, Limitations](08-limitations-and-future-work.md).