# Current Mirror: BLD Analysis

> **Status**: Reference Example

The current mirror is a fundamental analog building block that copies a reference current to an output.

---

## Circuit Schematic

```
         VDD                    VDD
          │                      │
          │                      │
      ┌───┴───┐              ┌───┴───┐
      │ PMOS  │ M1           │ PMOS  │ M2
      │  ├────┤              │  ├────┤
      │  │    │              │  │    │
      └──┼────┴──────────────┼──┤    │
         │                   │  │    │
   I_ref │                   │  └────┴──┬── I_out
         │                   │          │
         ▼                   │        R_load
                             │          │
                            GND        GND

Gate voltage V_G is shared between M1 and M2.
M1 is diode-connected (gate tied to drain).
```

---

## BLD Structure Extraction

### Q1: Where does behavior partition? (Boundaries)

**Ask**: "What values cause different interpretations or behaviors?"

| Boundary | Discriminator | Threshold | Regions |
|----------|--------------|-----------|---------|
| **B1: M1 saturation** | V_ds1 - V_dsat1 | V_dsat1 | {linear, saturation} |
| **B2: M2 saturation** | V_ds2 - V_dsat2 | V_dsat2 | {linear, saturation} |
| **B3: M1 on/off** | V_gs1 - V_th | V_th | {cutoff, conducting} |
| **B4: M2 on/off** | V_gs2 - V_th | V_th | {cutoff, conducting} |

**Critical B for operation**: Both M1 and M2 must be in **saturation** for proper current mirroring.

```
Requirement: V_ds > V_gs - V_th (saturation)
```

**Total B count**: 4 boundaries (2 per transistor)

**B is topological**: Adding more mirror outputs (M3, M4, ...) adds 2 boundaries per transistor, but each transistor's individual boundaries remain unchanged.

---

### Q2: What connects to what? (Links)

**Ask**: "What references, affects, or depends on what?"

| Link | Source | Target | Type | Value |
|------|--------|--------|------|-------|
| **L1: Gate coupling** | V_G (M1 gate) | M2 gate | Resistive | ~0 (short) |
| **L2: M1 gate capacitance** | V_G | M1 drain | Capacitive | C_gs1 + C_gd1 |
| **L3: M2 gate capacitance** | V_G | M2 source | Capacitive | C_gs2 |
| **L4: M2 output capacitance** | I_out | load | Capacitive | C_load |
| **L5: Current transfer** | I_ref | I_out | Signal | (W/L)₂/(W/L)₁ |

**Key link**: The gate connection (L1) is what makes this a "mirror" - it couples the two transistors.

**Current ratio**:
```
I_out / I_ref = (W/L)₂ / (W/L)₁ × (1 + λV_ds2) / (1 + λV_ds1)
```

For matched devices: I_out ≈ I_ref × (W/L ratio)

---

### Q3: What repeats? (Dimensions)

**Ask**: "What has multiple homogeneous instances?"

| Configuration | D | Description |
|---------------|---|-------------|
| Basic mirror | 2 | 1 reference + 1 output |
| Multi-output mirror | N | 1 reference + (N-1) outputs |
| Cascode mirror | 4 | 2 stages × 2 transistors |

**Scaling with D**:

For N output transistors:

```
C_gate_total = N × C_gs      # L scales with D ✓
V_th = constant              # B is invariant ✓
I_out_total = N × I_single   # Current scales with D ✓
```

---

## D×L Scaling Verification

### Parallel Outputs (N-output mirror)

```
         VDD              VDD              VDD
          │                │                │
         M1               M2               M3
          │                │                │
    I_ref ▼          I_out1 ▼         I_out2 ▼
```

**L scaling**:
```
C_gate_total = C_gs1 + C_gs2 + C_gs3 + ... = N × C_gs
```
Each additional output adds one more gate capacitance to the shared node.

**B invariance**:
```
V_th(N=2) = V_th(N=10) = V_th (material property)
```
The saturation condition for each transistor is the same regardless of how many outputs exist.

### Width Scaling (Ratio Matching)

If M2 has W₂ = K × W₁:

```
I_out = K × I_ref           # Current scales with K (D=K)
C_gs2 = K × C_gs1           # Capacitance scales with K (L scales)
V_th2 = V_th1               # Threshold unchanged (B invariant)
```

---

## Physical Interpretation

### Why the Mirror Works

The mirror works because V_gs is **linked** (shared) between transistors:

```
M1: I_ref = (1/2)μCox(W/L)₁(V_gs - V_th)²
M2: I_out = (1/2)μCox(W/L)₂(V_gs - V_th)²

Dividing:
I_out/I_ref = (W/L)₂/(W/L)₁
```

The **Link** (gate connection) enforces the same V_gs, which enforces the current ratio.

### Why B Matters: Output Compliance

The mirror only works when M2 is in saturation:

```
V_out_min = V_gs - V_th = V_dsat
```

Below this, M2 enters linear region and the mirror breaks. This is a **Boundary** constraint.

**Key insight**: The B constraint (saturation) defines WHERE the mirror works. The L properties (capacitance, current gain) define HOW MUCH current flows and how fast it responds.

---

## Cost Predictions

### Settling Time

```
τ = C_load / g_m2

where g_m2 = √(2μCox(W/L)₂I_out)
```

For D parallel outputs (each with same W/L):
```
C_total = D × C_gs          # Load increases
g_m_total = D × g_m         # Transconductance increases
τ = same                    # Settling time unchanged!
```

**Interesting result**: D×L scaling here cancels out in the ratio.

### Compliance Range

```
V_out_min = V_dsat = √(2I_out / (μCox(W/L)))
```

This depends on I_out and W/L, but NOT on the number of mirror outputs.

**B (compliance boundary) is invariant with D**.

---

## Cascode Mirror: Compensation Example

```
         VDD
          │
         M3 ←── V_bias
          │
         M1 ←─┐
          │   │ Gate coupling
    I_ref ▼   │
              │
         VDD  │
          │   │
         M4 ←─┘ V_bias
          │
         M2 ←─┘
          │
    I_out ▼
```

**Why cascode?**

Single mirror has output resistance:
```
r_o = 1 / (λ I_out)
```

Cascode mirror has output resistance:
```
r_o_cascode = g_m × r_o² ≈ (g_m × r_o) × r_o
```

**This is L compensating for B**:
- Each stage has limited output resistance (a form of "soft" B - the current isn't perfectly flat vs V_out)
- Cascading stages (adding L connectivity) multiplies the output resistance
- Similar to cascading amplifiers to increase gain

---

## Summary

| Primitive | Current Mirror Manifestation | Scales with D? |
|-----------|------------------------------|----------------|
| **B** | V_th, V_dsat (saturation boundary) | No (topological) |
| **L** | C_gs, gate coupling, current ratio | Yes (geometric) |
| **D** | Output count, width ratio | Multiplier |

**BLD Formula for Current Mirror**:
```
I_total = D × I_single       # Current scales with D
C_gate = D × C_gs           # Capacitance scales with D
V_dsat = invariant          # Compliance unchanged
```

**Validated**: D multiplies L, not B.

---

## See Also

- [Differential Pair Analysis](./diff-pair-analysis.md) - Uses current mirror as tail
- [Op-Amp Analysis](./opamp-analysis.md) - Mirrors throughout
- [D×L Scaling Proof](../d_scaling_proof.md) - Mathematical proof
