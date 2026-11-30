# 09: Figures

These figures are generated reproducibly from the recorded test runs and
measurements in the source documents, plus a live run of the reference model.
Regenerate them with:

```bash
cd python
python figures/make_figures.py
```

All images are written to `python/figures/output/`.

---

## Memory scaling

![Memory scaling](../python/figures/output/fig1_memory_scaling.png)

**Recorded 1,000,000-step run.** The active cone stays pinned at 512 while
committed memory grows like `O(log t)`; the committed/experience ratio falls
toward zero (0.0063 → 0.0020 across the run). Source: Part 1, "The Infinite Room,
Tiny Light" output block.

## Energy efficiency

![Energy efficiency](../python/figures/output/fig2_energy.png)

**Left:** active power draw, 45 mW idle, 82 mW for VCCS cognition, 210 mW for a
comparable TinyML model. **Right:** energy per cognitive step on a log scale, 
VCCS at ~0.1 µJ versus a mouse brain (~100 µJ), SLAM (~10⁴ µJ/frame), and GPT-3
(~10⁶ µJ/token). Sources: Part 2 §8.3 and Part 6 §5.

## Learning efficiency

![Learning efficiency](../python/figures/output/fig3_learning.png)

**Repetitions to criterion on a maze task.** VCCS learns in ~12±3 repetitions,
Q-learning in ~85±15, and a TinyML network fails to converge within 200. Source:
Part 2 §8.2.

## Seizure boundary

![Seizure boundary](../python/figures/output/fig4_seizure_boundary.png)

**Cross-domain oscillatory overload.** For each case the corrective latency is
compared against the half-period threshold `½·T_system`. When latency exceeds the
threshold the system is in a seizure basin. Source: Part 2, "Casebook of the
Seizure".

## Persistence across gaps

![Persistence decay](../python/figures/output/fig5_persistence_decay.png)

**Temporal commitment gate.** The persistence weight `W(t) = W₀·e^(−λΔt)` decays
between encounters and is reinforced at each one; only a pattern that recurs
across a meaningful gap crosses the commit threshold (Monday → Wednesday →
following Monday). Source: Part 2, "Memory as Invariant Carving (Revised)".

## Memory footprint

![Memory footprint](../python/figures/output/fig6_footprint.png)

**Projected STM32H7 footprint.** ~12 KB for the active cone plus ~48 KB for
~2,000 invariant edges, ~60 KB worst case. Source: Part 4 §14.

## Live dashboard

![Live dashboard](../python/figures/output/fig7_dashboard.png)

**Regenerated from the reference model** (`vccs/`), mirroring the 2×2
visualisation sketched in the source documents: bounded active set, `O(log t)`
memory growth, Guardian action enforcement, and energy use.

## Damage tolerance

![Damage tolerance](../python/figures/output/fig8_damage_tolerance.png)

**Graceful degradation under partial memory loss.** After deleting a third of the
committed edges the kernel retains the rest and re-crystallises the lost
structure through continued operation. See
[10, Capabilities](10-capabilities.md).