# 08: Limitations and Future Work

A reference release is only useful if it is honest about what it does not claim.
This document states the boundaries of VCCS as clearly as the claims.

## 8.1 What VCCS is

- A physics-respecting cognitive substrate.
- A sparse invariant-discovery machine.
- A stable intent-to-action loop.
- A memory hierarchy with explicit control over energy, memory, and time.

## 8.2 What VCCS is not

- **Not a neural network.** There are no learned dense weights.
- **Not a symbolic planner.** There is no search over a stored model.
- **Not a reinforcement learner** in the conventional sense. There is no reward
 maximization; there is feasibility filtering and repetition.
- **Not a moral or ethical agent.** The Guardian enforces physics, not values.
 Agency emerges only at the interface between intent and feasibility.

## 8.3 Known limitations

1. **Domain suitability.** VCCS suits *procedural*, physically-grounded
 interaction (sensorimotor loops, safety-critical control). It is not designed
 for open-domain language or one-shot declarative recall.
2. **Temporal assumptions.** The stability theorem assumes a well-defined fastest
 meaningful environmental change `T_system`. Environments without a clear
 timescale are outside the model.
3. **Invariance detection scope.** The system finds *relations that survive
 repetition*; it does not guarantee those relations are the ones a human would
 name. Grounding is the user's responsibility.
4. **Initialization sensitivity.** The seed and experience stream shape which region
 of the crystal is explored first. Different seeds explore different regions;
 this is by design, but it means results are seed-dependent.
5. **Comparative trade-offs.** VCCS gives up one-shot learning, episodic recall,
 and statistical generalization in exchange for determinism and provable
 stability. For some tasks that trade is wrong.

## 8.4 The trade, stated plainly

| What we give up | What we gain |
| :--- | :--- |
| One-shot learning | No overfitting to noise |
| Episodic recall | Focus on structural invariants |
| Statistical generalization | Deterministic behaviour |
| Unbounded computation | Stability guarantees |
| Cloud dependency | Complete autonomy |

This is not a compromise; it is the engineering choice for systems that must not
fail.

## 8.5 Future work

1. **Damage tolerance.** Prove behaviour under controlled bit-flips and partial
 memory loss.
2. **Topological crowding.** When memory regions become too dense, force merging
 or annihilation, abstraction through physics rather than optimization.
3. **Phase-locked swarms.** Multiple kernels sharing a phase space achieving
 coherence without communication.
4. **Energy-paced cognition.** Let energy dissipation advance cognitive phase, not
 a clock, cognition as a physical process rather than a computational one.

## 8.6 How to falsify VCCS

The claims are meant to be tested. Concretely:

- **Bounded memory:** run `python/examples/scaling_demo.py` for increasing step
 counts; `N_mem / N_visited` should fall toward zero.
- **Stability:** the committed set and cone size must remain bounded under
 continuous operation; no oscillation should appear.
- **Learning rate:** `python/examples/associative_learning_demo.py` should commit
 associations in `O(10)` repetitions.
- **Determinism:** identical `(seed, experience)` must yield identical
 coordinates and identical committed sets (covered by the test suite).

If any of these fail on the reference implementation, that is a bug in the
implementation or a refutation of the claim, either way, it is progress.