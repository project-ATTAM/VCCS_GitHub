# Figures

Reproducible matplotlib figures for ATTAM/VCCS, generated from the recorded
results in the source documents plus a live run of the reference model.

## Generate

```bash
cd python
python figures/make_figures.py
```

Outputs land in `figures/output/`:

| File | What it shows | Source |
| :--- | :--- | :--- |
| `fig1_memory_scaling.png` | Committed memory `O(log t)` vs experience | Part 1 |
| `fig2_energy.png` | Power draw and energy/step comparisons | Part 2, Part 6 |
| `fig3_learning.png` | Repetitions to learn (VCCS vs Q-learning vs NN) | Part 2 |
| `fig4_seizure_boundary.png` | Latency vs half-period across domains | Part 2 |
| `fig5_persistence_decay.png` | Persistence weight across temporal gaps | Part 2 |
| `fig6_footprint.png` | Projected STM32H7 memory footprint | Part 4 |
| `fig7_dashboard.png` | Live 2×2 dashboard from the reference model | Part 6 |
| `fig8_damage_tolerance.png` | Graceful degradation and recovery under memory loss | this repo |

## Layout

```
figures/
├── recorded_results.py Data transcribed from the source docs (with provenance)
├── make_figures.py Generates every figure
└── output/ Generated PNGs
```

`recorded_results.py` holds the numbers copied from the original
`Physics_Bounded_Cognitive_Substrate_Part_*.md` files, each with a comment naming
the part and section. `make_figures.py` plots those and also runs the `vccs/`
package to regenerate the live dashboard.

Requires `matplotlib` and `numpy` (already used by the demos). The figures are
embedded in [../docs/09-figures.md](../docs/09-figures.md).