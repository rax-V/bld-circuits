# BLD for Electrical Circuits

> **Status**: Foundational

## The Core Insight

**D multiplies L, not B.**

This principle, validated in variational inference and neural networks, applies directly to circuits:

| Primitive | Circuit Meaning | Scales with D? |
|-----------|-----------------|----------------|
| **B** | Operating modes (cutoff, linear, saturation) | **NO** - topological |
| **L** | Coupling (resistance, capacitance, inductance) | **YES** - geometric |
| **D** | Array size, parallel instances, stages | Multiplier on L |

## What This Means

A 10-transistor array has:
- **Same mode structure** as 1 transistor (B invariant)
  - Still 3 modes: cutoff, linear, saturation
  - The *topology* of the operating space doesn't change
- **10× the coupling** (L scales with D)
  - 10× gate capacitance
  - 10× drain capacitance
  - 10× thermal mass

## The Formula

```
Total_Cost = B_cost + D × L_cost
```

Where:
- **B_cost**: Mode transition overhead (fixed, topological)
- **L_cost**: Per-element coupling cost (geometric)
- **D**: Dimension multiplier

## Why B is Topological

Consider a MOSFET's operating regions:

```
                    V_ds →
         ┌────────────────────────┐
         │                        │
    V_gs │  CUTOFF                │
      │  │                        │
      ↓  ├────────────────────────┤ V_gs = V_th
         │         │              │
         │  LINEAR │  SATURATION  │
         │         │              │
         └─────────┼──────────────┘
                 V_dsat

This topology is invariant under scaling.
1 transistor or 1000: same 3 regions.
```

The boundaries (V_th, V_dsat) define a **topological structure**—the number and arrangement of regions. This doesn't multiply when you add more transistors.

## Why L is Geometric

Consider gate capacitance:

```
C_gate = C_ox × W × L × n_fingers

For a 10-finger transistor:
  C_gate(10) = 10 × C_gate(1)

This is geometric scaling.
```

Every coupling mechanism (R, C, L, thermal) scales with the number of physical instances. This is why D multiplies L.

## Practical Implications

### 1. Optimization Leverage

Reducing L costs has **D× impact**:

| Optimization | Impact |
|--------------|--------|
| Reduce capacitance | D× dynamic power reduction |
| Reduce resistance | D× I²R loss reduction |
| Reduce thermal resistance | D× temperature reduction |

Reducing B costs has **constant impact**:

| Optimization | Impact |
|--------------|--------|
| Better biasing | Stability improvement (independent of D) |
| Hysteresis | Mode transition robustness |

### 2. Architecture Selection

When designing for scale (large D):
- Prioritize L optimization (it compounds)
- B structure matters less (it's fixed overhead)

When designing for low power at small scale:
- B and L are comparable
- Mode efficiency (B) matters more

### 3. Early-Stage Prediction

Without detailed simulation, you can estimate:

```python
# Power scales as D × C × V² × f
dynamic_power = D * total_capacitance * vdd**2 * frequency

# Delay scales as D × R × C
delay = D * driving_resistance * total_capacitance

# But mode complexity (B) is fixed
modes = count_operating_regions()  # Independent of D
```

## Connection to BLD Theory

This is the same principle validated in:

### Variational Inference
- **B** = mode count (multimodal vs unimodal)
- **L** = correlation structure
- **D** = dimension of random variables
- **Result**: L_gap scales linearly with D, B_gap invariant

### Neural Networks
- **B** = decision boundary complexity
- **L** = receptive field / connectivity
- **D** = tensor dimensions
- **Result**: L costs scale with D, B is topological

### Circuits (this tool)
- **B** = operating mode structure
- **L** = electrical coupling
- **D** = array/parallel instances
- **Result**: Capacitance scales with D, mode count invariant

## The Discovery Method

Apply the three questions to any circuit:

### Q1: Where does behavior partition? (→ B)

Look for:
- Threshold voltages (V_th, V_be)
- Saturation boundaries (V_dsat, V_ce_sat)
- Supply rails (clipping, limiting)
- Mode transitions (on/off, conducting/blocking)

### Q2: What connects to what? (→ L)

Look for:
- Resistive paths (current flow)
- Capacitive coupling (dV/dt sensitivity)
- Inductive coupling (dI/dt sensitivity)
- Thermal paths (power → temperature)

### Q3: What repeats? (→ D)

Look for:
- Parallel transistors (finger count)
- Cascaded stages (amplifier chains)
- Array structures (memory cells, DAC elements)
- Multi-phase circuits (converters)

## Example Analysis

### CMOS Inverter

```
BLD Structure:
  B: [PMOS_mode, NMOS_mode]  → 2 boundaries (each has 3 regions)
  L: [C_in, C_out, R_p, R_n] → 4 coupling paths
  D: 1 (single instance)

Cost: B + 1×L = B + L
```

### 4× Parallel Inverter

```
BLD Structure:
  B: [PMOS_mode, NMOS_mode]  → Same 2 boundaries!
  L: [C_in, C_out, R_p, R_n] → Same 4 coupling types
  D: 4 (parallel instances)

Cost: B + 4×L = B + 4L

Note: B unchanged (topological), L multiplied by 4 (geometric)
```

## Validation

The tool validates this through:

1. **Capacitance scaling test**: 4× transistors → 4× capacitance
2. **Mode count test**: 4× transistors → same mode structure
3. **Cost formula test**: Total = B + D×L (not B×D + L×D)

Run: `pytest tests/test_d_scaling.py -v`

## See Also

- [Glossary](../../information-geometry/docs/glossary.md) — Compensation principle
- [Neural Network Alignment](../../information-geometry/docs/applications/neural-network-alignment.md) — D×L validation
- [Structural Language](../../information-geometry/docs/theory/structural-language.md) — B/L/D definitions
