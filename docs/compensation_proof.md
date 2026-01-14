# Compensation Principle for Circuits

> **Status**: VALIDATED (with nuance)

## The Hypothesis

**L can compensate for B deficiency, but the reverse is limited by physics.**

From neural networks:
- Global L (full connectivity) compensates for weak B (soft decision boundaries)
- Local L cannot be compensated by sharper B

For circuits:
- **B** = mode transition sharpness (comparator vs linear amplifier)
- **L** = signal path connectivity (single stage vs cascaded stages)

---

## Experiment: Comparator Approximation

**Task**: Achieve sharp step-function transition at threshold (comparator behavior)

**B deficiency**: Using linear amplifiers with limited gain instead of ideal comparator

**L compensation**: Cascading multiple stages

### Results

| Configuration | Error | Improvement |
|---------------|-------|-------------|
| Single soft stage (local L) | 0.1290 | baseline |
| 5-stage cascade (global L) | 0.0158 | **87.8%** |
| 10-stage cascade | 0.0158 | 87.8% |
| Ideal comparator | 0.0000 | 100% |

**VALIDATED**: Cascading stages (adding L) compensates for soft transitions (weak B).

---

## The Compensation Mechanism

```
Single stage (local L):
  v_out = clip(A × (v_in - v_ref) + 0.5, 0, 1)

  With A = 5:
    Transition width = 0.16V (soft)

Cascaded stages (global L):
  Each stage: v = clip(A × (v - 0.5) + 0.5, 0, 1)

  After N stages:
    Effective gain ≈ A^N in linear region
    But clipping happens earlier at each stage

  With 5 stages:
    Transition width → 0 (sharp)
```

**Why it works**: Each stage "sharpens" the transition by amplifying the region near threshold. Cascading distributes the gain-bandwidth product efficiently.

---

## The Asymmetry: Why B Cannot Fully Compensate for L

### Ideal Model

In pure math, a single stage with gain = 3125 matches a 5-stage cascade.

### Physical Constraints

But in real circuits:

| Constraint | Why Cascading Wins |
|------------|-------------------|
| **Bandwidth** | Single high-gain stage: BW = f_t/A. Cascade: BW = f_t/A per stage, but signal stays within band |
| **Noise** | High gain amplifies input noise. Cascade: early stages filter before later amplification |
| **Stability** | Single high-gain stage needs careful compensation. Cascade: each stage is inherently stable |
| **Power** | Achieving A=3125 in one stage requires massive bias current. Cascade: distributed, efficient |

**The asymmetry emerges from physics, not just math.**

---

## Connection to Neural Networks

| Domain | L Compensation Works? | B Compensation Works? |
|--------|----------------------|----------------------|
| Neural Networks | ✓ Global L approximates complex B | ✗ Local L can't see global patterns |
| Circuits | ✓ Cascade compensates for soft stages | Limited by bandwidth/noise/stability |

The principle is the same, but circuits have additional physical constraints.

---

## Practical Implications

### Why Op-Amps Use Multiple Stages

An op-amp needs gain > 100,000. Options:

1. **Single mega-stage**: Theoretically possible, practically unstable
2. **Cascaded stages**: 3 stages with gain 50 each = 125,000, stable

Op-amps universally choose (2). This is L compensating for B.

### ADC Architectures

| Architecture | Strategy |
|--------------|----------|
| **Flash ADC** | Many comparators (perfect B per unit) |
| **Sigma-Delta** | Cascaded integrators (global L compensates) |
| **SAR** | Iterative refinement (temporal L) |

Flash uses B directly. Sigma-delta and SAR use L compensation.

---

## Summary

**VALIDATED with nuance:**

1. **L → B compensation**: Works beautifully (87.8% error reduction)
2. **B → L compensation**: Theoretically possible, physically limited

The compensation principle holds for circuits, but the asymmetry is softer than in neural networks due to the mathematical equivalence. Physics (bandwidth, noise, stability) enforces the practical asymmetry.

---

## Reproduction

```bash
cd ~/src/bld-circuits
source .venv/bin/activate
python experiments/compensation_proof.py
```

---

## See Also

- [D×L Scaling Proof](./d_scaling_proof.md) — D multiplies L, not B
- [Neural Network Alignment](../../information-geometry/docs/applications/neural-network-alignment.md) — Original compensation finding
- [Glossary](../../information-geometry/docs/glossary.md) — Compensation principle definition
