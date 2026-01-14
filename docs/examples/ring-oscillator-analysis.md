# Ring Oscillator: BLD Analysis

> **Status**: Reference Example - D×L Timing Demonstration

The ring oscillator is an odd number of inverters connected in a ring. It demonstrates D×L scaling most directly: **period = 2 × N × t_pd** where N is the stage count (D).

---

## Circuit Schematic

```
N-Stage Ring Oscillator (N must be odd):

    ┌─────────────────────────────────────────────────────┐
    │                                                     │
    │   ┌─────┐    ┌─────┐    ┌─────┐         ┌─────┐    │
    └───┤ INV ├────┤ INV ├────┤ INV ├── ··· ──┤ INV ├────┘
        │  1  │    │  2  │    │  3  │         │  N  │
        └─────┘    └─────┘    └─────┘         └─────┘
           │          │          │               │
           ▼          ▼          ▼               ▼
          V₁         V₂         V₃              V_N

Example: 3-stage ring:

    ┌──────────────────────────────────┐
    │                                  │
    │   ┌───┐       ┌───┐       ┌───┐  │
    └───┤ 1 ├───────┤ 2 ├───────┤ 3 ├──┘
        └───┘       └───┘       └───┘
```

---

## BLD Structure Extraction

### Q1: Where does behavior partition? (Boundaries)

**Ask**: "What values cause different interpretations or behaviors?"

Each inverter has the same boundaries:

| Boundary | Discriminator | Threshold | Regions |
|----------|--------------|-----------|---------|
| **B1: Switching** | V_in | V_th_inv ≈ VDD/2 | {output_high, output_low} |
| **B2: NMOS mode** | V_gs_n - V_th_n | V_th_n | {cutoff, conducting} |
| **B3: PMOS mode** | V_sg_p - V_th_p | V_th_p | {cutoff, conducting} |

**Total B count for N-stage ring**: Still effectively 3 boundary types (repeated N times, but each is identical)

**Key insight**: The **B per stage is constant**. Adding more stages doesn't create new types of boundaries - it just repeats the same pattern.

**B scaling**: B_count = 3 (invariant with N)

---

### Q2: What connects to what? (Links)

**Ask**: "What references, affects, or depends on what?"

**Per-stage Links:**

| Link | Source | Target | Type | Value |
|------|--------|--------|------|-------|
| **L1: Input capacitance** | V_in | inverter | Capacitive | C_in |
| **L2: Output drive** | inverter | V_out | Resistive | R_on |
| **L3: Load capacitance** | V_out | next stage | Capacitive | C_load |

**Ring Links (cascade connections):**

| Link | Source | Target |
|------|--------|--------|
| **L_ring_1** | Stage 1 output | Stage 2 input |
| **L_ring_2** | Stage 2 output | Stage 3 input |
| ... | ... | ... |
| **L_ring_N** | Stage N output | Stage 1 input (closes ring) |

**Total L count**: 3×N per-stage links + N ring links = **4N links**

**L scaling**: L_count = 4N (scales linearly with D)

---

### Q3: What repeats? (Dimensions)

**Ask**: "What has multiple homogeneous instances?"

| Dimension | Extent | Description |
|-----------|--------|-------------|
| **D_stages** | N | Number of inverter stages |

Each stage is **homogeneous**:
- Same transistor sizes
- Same delay t_pd
- Same power consumption

**D = N** (the stage count)

---

## D×L Scaling: The Ring Oscillator Equation

### Propagation Delay per Stage

```
t_pd = 0.69 × R_on × C_load
```

Where:
- R_on = effective on-resistance (L property)
- C_load = input capacitance of next stage (L property)

### Period of Oscillation

For a signal to complete one full cycle:
1. Rising edge propagates through all N stages
2. Falling edge propagates through all N stages

```
T = 2 × N × t_pd
```

**This IS the D×L formula**:
```
T = D × L_delay    where D = 2N (edges) and L_delay = t_pd
```

### Frequency

```
f = 1 / T = 1 / (2 × N × t_pd)
```

**Frequency scales inversely with D**.

---

## D×L Verification: Numerical Example

### 3-Stage Ring

Parameters (65nm CMOS):
- t_pd = 10 ps per stage
- N = 3 stages

```
T = 2 × 3 × 10 ps = 60 ps
f = 1 / 60 ps = 16.7 GHz
```

### 5-Stage Ring

Same t_pd:
```
T = 2 × 5 × 10 ps = 100 ps
f = 10 GHz
```

### 11-Stage Ring

```
T = 2 × 11 × 10 ps = 220 ps
f = 4.5 GHz
```

**Results:**

| N | T | f | T/T₃ |
|---|---|---|------|
| 3 | 60 ps | 16.7 GHz | 1.00× |
| 5 | 100 ps | 10.0 GHz | 1.67× |
| 7 | 140 ps | 7.1 GHz | 2.33× |
| 11 | 220 ps | 4.5 GHz | 3.67× |

**D×L verified**: Period scales linearly with stage count.

---

## B Invariance Verification

### Switching Threshold

```
V_th_inv = (V_th_n + VDD - |V_th_p|) / 2
```

For 3-stage ring: V_th_inv ≈ VDD/2
For 11-stage ring: V_th_inv ≈ VDD/2

**Same threshold regardless of stage count**.

### Signal Swing

In steady-state oscillation:
- Each node swings between 0 and VDD
- This is independent of N

**B invariance verified**: Mode boundaries don't change with D.

---

## Physical Interpretation

### Why D×L Works Here

Each inverter stage contributes:
1. **One t_pd of delay** (L contribution)
2. **One switching event per cycle** (B unchanged)

Total delay = sum of individual delays = N × t_pd

**The delays ADD because the stages are in series.**

This is why:
```
T = D × L_delay
```

### Why Odd Number Required

For oscillation, the loop must provide inversion:
- Even stages: final output = input (no inversion, no oscillation)
- Odd stages: final output = inverted input (oscillation)

**This is a B property** - it's about the topology (odd vs even), not the size.

---

## Power Consumption

### Dynamic Power per Stage

```
P_stage = C_load × VDD² × f
```

### Total Power

```
P_total = N × P_stage = N × C_load × VDD² × f
```

But f = 1 / (2 × N × t_pd), so:

```
P_total = N × C_load × VDD² × 1/(2 × N × t_pd)
        = C_load × VDD² / (2 × t_pd)
```

**Interesting result**: Total power is **independent of N**!

This is because:
- More stages → more capacitance (D×L)
- More stages → lower frequency (1/D)
- Effects cancel

---

## Jitter Analysis

### Per-Stage Jitter

```
σ_stage = √(kT × C_load) × (some factor)
```

### Total Jitter (N stages)

For uncorrelated noise:
```
σ_total = √N × σ_stage
```

But period also scales with N, so:
```
σ_total / T = √N × σ_stage / (2N × t_pd) ∝ 1/√N
```

**Jitter improves (relatively) with more stages** - another D×L effect.

---

## Compensation Principle Application

### Problem: High-Frequency Oscillation Needed

A single inverter in a loop would oscillate at:
```
f_max = 1 / (2 × t_pd) (minimum period = 2 inverter delays)
```

But this requires gain > 1 around the loop, which a single inverter provides only at the switching point.

### Solution: Multiple Stages

More stages provide:
1. **More total gain** (product of gains)
2. **More total delay** (sum of delays)
3. **Lower frequency** (controllable)

**L (cascading) enables controlled oscillation frequency.**

The ring oscillator is a controlled oscillator because D (stage count) determines frequency:
```
f = 1 / (2 × D × t_pd)
```

---

## Summary

| Primitive | Ring Oscillator Manifestation | Scales with D? |
|-----------|------------------------------|----------------|
| **B** | V_th_inv, switching threshold | No (topological) |
| **L** | t_pd, C_load, R_on | Yes (geometric) |
| **D** | Stage count N | Multiplier |

**BLD Formula for Ring Oscillator**:
```
Period T = 2 × D × L_delay
         = 2 × N × t_pd

Frequency f = 1 / (2 × D × L_delay)
            = 1 / (2 × N × t_pd)
```

**This is the clearest D×L demonstration**:
- Period scales **linearly** with stage count
- Each stage contributes one t_pd of delay
- Threshold voltage (B) is independent of N

---

## Practical Applications

### Process Characterization

Ring oscillators are used to measure t_pd in IC manufacturing:

```
Measured: f_osc
Known: N (stage count)
Calculated: t_pd = 1 / (2 × N × f_osc)
```

### Voltage-Controlled Oscillator (VCO)

By varying the supply voltage or adding current starving:
```
t_pd(V) = function of supply
f(V) = 1 / (2 × N × t_pd(V))
```

The frequency is controlled by L (delay per stage), while D (stage count) sets the base frequency.

---

## See Also

- [Inverter Analysis](./inverter-analysis.md) - Single stage details
- [D×L Scaling Proof](../d_scaling_proof.md) - Mathematical proof
- [Compensation Proof](../compensation_proof.md) - L compensating for B
